import json
import os
import shutil
import signal
import socket
import subprocess
import tempfile
from pathlib import Path

import numpy as np

from ideo import common, i18n, photo, plan_check, splice, textmatch

REPO = Path(__file__).resolve().parent.parent
FPS = 30
WIDTH = 1080
HEIGHT = 1920
DURATION_TOLERANCE = 0.2
EXCERPT_WORDS = 8
COVER_FRAME = 59
SCAN_SIZE = (72, 128)
TILES = (8, 6)
GLITCH_JUMP = 12
STEADY_RATIO = 3
KEPT = "rendus"
SPLICE_SHARE = 0.6
SPLICE_CRF = 12
SPLICE_DRIFT = 8
SPLICE_CHECKS = 10
SPLICE_MAX = 3


def _plan(job: Path) -> dict:
    path = Path(job) / "plan.json"
    if not path.exists():
        raise common.IdeoError("plan.json est introuvable : écrivez d'abord le plan.")
    return common.load_json(path)


def _single(plan: dict) -> bool:
    return len(plan["parts"]) == 1


def mp4_path(job: Path, plan: dict, n: int) -> Path:
    name = "video.mp4" if _single(plan) else f"partie-{n:02d}.mp4"
    return Path(job) / "out" / name


def description_path(job: Path, plan: dict, n: int) -> Path:
    name = "description.txt" if _single(plan) else f"description-{n:02d}.txt"
    return Path(job) / "out" / name


def cover_path(job: Path, plan: dict, n: int) -> Path:
    name = "cover.png" if _single(plan) else f"cover-{n:02d}.png"
    return Path(job) / "out" / name


def _render_src_version() -> float:
    src = REPO / "render" / "src"
    return max((p.stat().st_mtime for p in src.rglob("*") if p.is_file()), default=0.0)


def _words(text) -> set[str]:
    return {textmatch.normalize(t) for t in textmatch.SPLIT.split(str(text or ""))}


def _cover_cards(part: dict) -> list[dict]:
    cards = [s for s in part.get("scenes") or []
             if isinstance(s, dict) and s.get("type") == "person-card" and isinstance(s.get("props"), dict)]
    wanted = {w for w in _words(part.get("hook")) if len(w) >= 4}

    def shared(card: dict) -> int:
        props = card["props"]
        return len(wanted & (_words(props.get("name")) | _words(props.get("role"))))

    return sorted(cards, key=shared, reverse=True)


def cover_photo(job: Path, part: dict) -> str | None:
    query = part.get("cover")
    if isinstance(query, str) and query.strip():
        for found in photo.of_kind(photo.all_stored(job), photo.IMAGE):
            if found.get("person") == query:
                return found["image"]
    stored = photo.of_kind(photo.all_stored(job), photo.PERSON)
    if not stored:
        return None
    for scene in _cover_cards(part):
        props = scene["props"]
        if props.get("photo") is not True:
            continue
        name = props.get("name")
        found = photo.match(stored, name) if isinstance(name, str) else None
        if found:
            return found["image"]
    return None


def series_cover_photo(job: Path, plan: dict, part: dict) -> str | None:
    parts = [p for p in plan.get("parts") or [] if isinstance(p, dict)]
    if len(parts) < 2:
        return cover_photo(job, part)
    for candidate in sorted(parts, key=lambda p: p.get("n", 0)):
        picture = cover_photo(job, candidate)
        if picture:
            return picture
    return None


def cover_props(plan: dict, part: dict, job: Path | None = None) -> dict:
    lang = plan.get("lang") or "fr"
    props = {
        "title": part["title"],
        "part": part["n"],
        "total": len(plan["parts"]),
        "label": i18n.t("part_label", lang),
    }
    if part.get("accent"):
        props["accent"] = part["accent"]
    final = i18n.STRINGS.get(lang, {}).get("final_tag")
    if final and props["total"] > 1 and props["part"] == props["total"]:
        props["finalTag"] = final
    if plan.get("mood") == "dark":
        props["mood"] = "dark"
    if job is not None:
        picture = series_cover_photo(Path(job), plan, part)
        if picture:
            props["photo"] = picture
    return props


def write_cover(job: Path, n: int) -> Path:
    job = Path(job)
    plan = _plan(job)
    part = next((p for p in plan["parts"] if p["n"] == n), None)
    if part is None:
        raise common.IdeoError(f"partie {n} introuvable dans plan.json")
    props = cover_props(plan, part, job)
    part_dir = job / "parts" / f"{n:02d}"
    part_dir.mkdir(parents=True, exist_ok=True)
    shown = None
    if props.get("photo"):
        shutil.copyfile(job / props["photo"], part_dir / props["photo"])
        shown = photo.digest(job / props["photo"])
    props_path = part_dir / "cover.json"
    digest_path = part_dir / "cover.digest"
    out = cover_path(job, plan, n)
    if (
        out.exists()
        and props_path.exists()
        and common.load_json(props_path) == props
        and (digest_path.read_text() if digest_path.exists() else None) == shown
        and out.stat().st_mtime >= _render_src_version()
    ):
        return out
    common.save_json(props_path, props)
    if shown is None:
        digest_path.unlink(missing_ok=True)
    else:
        digest_path.write_text(shown)
    return still_cover(props_path, part_dir, out, job / "logs" / f"cover-{n:02d}.log")


def still_cover(props_path: Path, public_dir: Path, out: Path, log: Path) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    out.unlink(missing_ok=True)
    log.parent.mkdir(parents=True, exist_ok=True)
    common.run(
        [_pnpm(), "--dir", str(REPO / "render"), "exec", "remotion", "still", "Cover", str(Path(out).resolve()),
         f"--props={Path(props_path).resolve()}", f"--public-dir={Path(public_dir).resolve()}", f"--frame={COVER_FRAME}"],
        log,
    )
    if not out.exists():
        raise common.IdeoError(f"la couverture n'a pas été produite : voir {log}")
    return out


def _pnpm() -> str:
    path = shutil.which("pnpm")
    if not path:
        raise common.IdeoError("pnpm est introuvable : installez-le (par exemple avec brew install pnpm).")
    return path


def probe_media(path: Path) -> dict:
    binary = shutil.which("ffprobe")
    if not binary:
        raise common.IdeoError("ffprobe est introuvable : installez ffmpeg (par exemple avec brew install ffmpeg).")
    try:
        result = subprocess.run(
            [binary, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
            capture_output=True, text=True,
        )
        data = json.loads(result.stdout or "{}")
    except (OSError, ValueError) as err:
        raise common.IdeoError(f"{Path(path).name} est illisible : {err}") from err
    streams = data.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    fps = 0.0
    if video:
        num, _, den = str(video.get("avg_frame_rate", "0/1")).partition("/")
        try:
            fps = float(num) / float(den or 1)
        except (ValueError, ZeroDivisionError):
            fps = 0.0
    try:
        duration = float(data.get("format", {}).get("duration"))
    except (TypeError, ValueError):
        duration = 0.0
    return {
        "width": video.get("width") if video else None,
        "height": video.get("height") if video else None,
        "fps": fps,
        "duration": duration,
        "video_codec": video.get("codec_name") if video else None,
        "has_audio": audio is not None,
    }


def verify_mp4(path: Path, frames: int) -> dict:
    probe = probe_media(path)
    name = Path(path).name
    if probe["video_codec"] is None:
        raise common.IdeoError(f"{name} ne contient pas de piste vidéo : le rendu a échoué.")
    if (probe["width"], probe["height"]) != (WIDTH, HEIGHT):
        raise common.IdeoError(
            f"{name} fait {probe['width']}x{probe['height']} au lieu de {WIDTH}x{HEIGHT} : le rendu est incorrect."
        )
    if not probe["has_audio"]:
        raise common.IdeoError(f"{name} ne contient pas de piste audio : le rendu est incorrect.")
    expected = frames / FPS
    if abs(probe["duration"] - expected) > DURATION_TOLERANCE:
        raise common.IdeoError(
            f"{name} dure {probe['duration']:.2f} s au lieu de {expected:.2f} s : le rendu est incorrect."
        )
    return probe


def render_part(job: Path, n: int) -> Path:
    job = Path(job)
    step = f"render-{n:02d}"
    try:
        return _render(job, n)
    except common.IdeoError as err:
        common.mark(job, step, False, str(err))
        raise
    except Exception as err:
        common.mark(job, step, False, str(err))
        raise common.IdeoError(f"le rendu a échoué : {err}") from err


def _render(job: Path, n: int) -> Path:
    plan = _plan(job)
    if not any(p["n"] == n for p in plan["parts"]):
        raise common.IdeoError(f"partie {n} introuvable dans plan.json")
    part_dir = job / "parts" / f"{n:02d}"
    timeline = part_dir / "timeline.json"
    if not timeline.exists():
        raise common.IdeoError(f"timeline.json est introuvable : construisez d'abord la timeline de la partie {n}.")
    if not (part_dir / "part.wav").exists():
        raise common.IdeoError(f"part.wav est introuvable : assemblez d'abord l'audio de la partie {n}.")
    out = mp4_path(job, plan, n)
    step = f"render-{n:02d}"
    if (
        out.exists()
        and out.stat().st_mtime >= timeline.stat().st_mtime
        and out.stat().st_mtime >= _render_src_version()
        and common.read_status(job)["steps"].get(step, {}).get("ok")
    ):
        return out

    log = job / "logs" / f"render-{n:02d}.log"
    probe = None
    try:
        probe = render_spliced(job, n, timeline, part_dir, out, log)
    except Exception as err:
        common.progress(job, f"ATTENTION partie {n:02d} : rendu partiel abandonné ({err}), rendu complet")
    if probe is None:
        probe = render_short(timeline, part_dir, out, log)
    if not plan_check.MIN_SECONDS <= probe["duration"] <= plan_check.MAX_SECONDS:
        common.progress(job, f"ATTENTION partie {n:02d} : durée réelle {probe['duration']:.1f} s, hors de "
                             f"{plan_check.MIN_SECONDS} à {plan_check.MAX_SECONDS} s")
    repaired = probe.get("repaired") or []
    note = f", {len(repaired)} image(s) ratée(s) refaite(s)" if repaired else ""
    if "spliced" in probe:
        note += f", rendu partiel ({round(100 * probe['spliced'])} % des images refaites)"
    video, snapshot = kept_paths(job, n)
    snapshot.parent.mkdir(parents=True, exist_ok=True)
    shown = common.load_json(timeline)
    common.save_json(snapshot, {"timeline": shown, "assets": _assets(shown, part_dir), "size": out.stat().st_size,
                                "splices": probe.get("splices", 0)})
    video.unlink(missing_ok=True)
    common.mark(job, step, True, f"{out.name}, {probe['duration']:.1f} s{note}")
    return out


def kept_paths(job: Path, n: int) -> tuple[Path, Path]:
    folder = Path(job) / KEPT
    return folder / f"{n:02d}.mp4", folder / f"{n:02d}.json"


def _assets(timeline: dict, public_dir: Path) -> dict:
    return {name: photo.digest(Path(public_dir) / name) for name in sorted(splice.files(timeline))
            if (Path(public_dir) / name).is_file()}


def _saved(snapshot: Path) -> dict | None:
    try:
        data = common.load_json(snapshot)
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) and isinstance(data.get("timeline"), dict) else None


def keep_previous(job: Path, n: int, video: Path) -> None:
    video = Path(video)
    if not video.exists():
        return
    kept, snapshot = kept_paths(job, n)
    saved = _saved(snapshot)
    if saved is not None and saved.get("size") == video.stat().st_size:
        video.replace(kept)
    else:
        video.unlink()


def check_frames(parts: list[tuple[str, int, int]]) -> list[int]:
    total = sum(end - start for _, start, end in parts)
    frames = set()
    widest = (0, None)
    cursor = 0
    for kind, start, end in parts:
        length = end - start
        if kind == "old" and length >= 8:
            if cursor > 0:
                frames.add(cursor + 2)
            if cursor + length < total:
                frames.add(cursor + length - 3)
            widest = max(widest, (length, cursor + length // 2), key=lambda found: found[0])
        cursor += length
    if widest[1] is not None:
        frames.add(widest[1])
    return sorted(frames)[:SPLICE_CHECKS]


def _remotion(output: Path, timeline: Path, public_dir: Path, log: Path, *extra: str) -> None:
    common.run(
        [_pnpm(), "--dir", str(REPO / "render"), "exec", "remotion", "render", "Short", str(Path(output).resolve()),
         f"--props={Path(timeline).resolve()}", f"--public-dir={Path(public_dir).resolve()}", f"--port={_free_port()}",
         f"--timeout={RENDER_TIMEOUT_MS}", *extra],
        log,
    )
    if not Path(output).exists():
        raise common.IdeoError(f"le rendu partiel n'a pas produit {Path(output).name} : voir {log}")


def _join(previous: Path, parts: list[tuple[str, int, int]], clips: list[Path], sound: Path, out: Path, log: Path) -> None:
    sound_codec = ["-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", str(out)]
    if not clips:
        common.run(["ffmpeg", "-y", "-i", str(previous), "-i", str(sound), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", *sound_codec], log)
        return
    olds = [p for p in parts if p[0] == "old"]
    graph = [f"[0:v]split={len(olds)}" + "".join(f"[o{i}]" for i in range(len(olds)))] if olds else []
    inputs = ["-i", str(previous)]
    labels = []
    old_index = 0
    for kind, start, end in parts:
        label = f"[p{len(labels)}]"
        if kind == "old":
            graph.append(f"[o{old_index}]trim=start_frame={start}:end_frame={end},setpts=PTS-STARTPTS{label}")
            old_index += 1
        else:
            graph.append(f"[{len(inputs) // 2}:v]setpts=PTS-STARTPTS,format=yuv420p{label}")
            inputs += ["-i", str(clips[len(inputs) // 2 - 1])]
        labels.append(label)
    graph.append("".join(labels) + f"concat=n={len(labels)}:v=1:a=0[v]")
    common.run(["ffmpeg", "-y", *inputs, "-i", str(sound), "-filter_complex", ";".join(graph), "-map", "[v]",
                "-map", f"{len(inputs) // 2}:a", "-r", str(FPS), "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p",
                *sound_codec], log)


def _matches(timeline: Path, public_dir: Path, out: Path, parts: list[tuple[str, int, int]], log: Path) -> bool:
    frames = check_frames(parts)
    if not frames:
        return True
    tiles = frame_tiles(out)
    with tempfile.TemporaryDirectory(dir=Path(out).parent) as tmp:
        stills = render_stills(timeline, public_dir, frames, Path(tmp), log)
        for k in frames:
            alone = frame_tiles(stills[k]) if k in stills else []
            if len(alone) != 1 or k >= len(tiles) or int(np.abs(alone[0] - tiles[k]).max()) > SPLICE_DRIFT:
                return False
    return True


def render_spliced(job: Path, n: int, timeline: Path, public_dir: Path, out: Path, log: Path) -> dict | None:
    previous, snapshot = kept_paths(job, n)
    saved = _saved(snapshot)
    if saved is None or not previous.exists() or previous.stat().st_size != saved.get("size"):
        return None
    if previous.stat().st_mtime < _render_src_version():
        return None
    count = int(saved.get("splices") or 0)
    if count >= SPLICE_MAX:
        return None
    new, old = common.load_json(timeline), saved["timeline"]
    total = new["durationInFrames"]
    before, now = saved.get("assets") or {}, _assets(new, public_dir)
    stale = {name for name in set(before) | set(now) if before.get(name) != now.get(name)}
    if not splice.comparable(new, old, stale):
        return None
    spans = splice.ranges(new, old, stale)
    if splice.share(spans, total) > SPLICE_SHARE:
        return None
    try:
        parts = splice.pieces(new, old, spans)
    except ValueError:
        return None
    if abs(probe_media(previous)["duration"] - old["durationInFrames"] / FPS) > DURATION_TOLERANCE:
        return None
    close_orphan_browsers()
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    log.parent.mkdir(parents=True, exist_ok=True)
    log.unlink(missing_ok=True)
    Path(out).unlink(missing_ok=True)
    with tempfile.TemporaryDirectory(dir=previous.parent) as tmp:
        work = Path(tmp)
        sound = work / "son.wav"
        _remotion(sound, timeline, public_dir, log)
        clips = []
        for k, (kind, start, end) in enumerate(parts):
            if kind == "new":
                clips.append(work / f"morceau-{k}.mp4")
                _remotion(clips[-1], timeline, public_dir, log, f"--frames={start}-{end - 1}", "--muted", f"--crf={SPLICE_CRF}")
        _join(previous, parts, clips, sound, Path(out), log)
    if not Path(out).exists():
        raise common.IdeoError(f"le recollage n'a produit aucun fichier : voir {log}")
    probe = verify_mp4(out, total)
    if not _matches(timeline, public_dir, out, parts, log):
        Path(out).unlink(missing_ok=True)
        return None
    repaired = repair_frames(timeline, public_dir, Path(out), log)
    return {**probe, "repaired": repaired, "spliced": splice.share(spans, total), "splices": count + bool(clips)}


LONG_FRAMES = 6000
LONG_CONCURRENCY = 2
RENDER_TIMEOUT_MS = 120000


def render_limits(frames: int) -> list[str]:
    limits = [f"--timeout={RENDER_TIMEOUT_MS}"]
    if frames > LONG_FRAMES:
        limits.append(f"--concurrency={LONG_CONCURRENCY}")
    return limits


def render_short(timeline: Path, public_dir: Path, out: Path, log: Path) -> dict:
    pnpm = _pnpm()
    close_orphan_browsers()
    frames = common.load_json(timeline)["durationInFrames"]
    out.parent.mkdir(parents=True, exist_ok=True)
    log.parent.mkdir(parents=True, exist_ok=True)
    log.unlink(missing_ok=True)
    out.unlink(missing_ok=True)
    common.run(
        [pnpm, "--dir", str(REPO / "render"), "exec", "remotion", "render", "Short", str(Path(out).resolve()),
         f"--props={Path(timeline).resolve()}", f"--public-dir={Path(public_dir).resolve()}", f"--port={_free_port()}", *render_limits(frames)],
        log,
    )
    if not out.exists():
        raise common.IdeoError(f"le rendu n'a produit aucun fichier : voir {log}")
    repaired = repair_frames(timeline, public_dir, out, log)
    return {**verify_mp4(out, frames), "repaired": repaired}


def frame_tiles(path: Path) -> np.ndarray:
    width, height = SCAN_SIZE
    rows, cols = TILES
    empty = np.zeros((0, rows, cols), dtype=np.int16)
    binary = shutil.which("ffmpeg")
    if not binary:
        return empty
    try:
        raw = subprocess.run(
            [binary, "-v", "error", "-i", str(path), "-vf", f"scale={width}:{height},format=gray", "-f", "rawvideo", "-"],
            capture_output=True, check=False,
        ).stdout
    except OSError:
        return empty
    size = width * height
    if not raw or len(raw) % size:
        return empty
    frames = np.frombuffer(raw, np.uint8).reshape(-1, height, width).astype(np.int16)
    tiles = frames.reshape(len(frames), rows, height // rows, cols, width // cols).mean(axis=(2, 4))
    return tiles.astype(np.int16)


def _jump(frame: np.ndarray, before: np.ndarray, after: np.ndarray) -> int:
    return int(min(np.abs(frame - before).max(), np.abs(frame - after).max()))


def isolated_frames(tiles: np.ndarray) -> list[int]:
    found = []
    for k in range(1, len(tiles) - 1):
        jump = _jump(tiles[k], tiles[k - 1], tiles[k + 1])
        steady = int(np.abs(tiles[k - 1] - tiles[k + 1]).max())
        if jump > GLITCH_JUMP and steady * STEADY_RATIO < jump:
            found.append(k)
    return found


def render_stills(timeline: Path, public_dir: Path, frames: list[int], out_dir: Path, log: Path) -> dict[int, Path]:
    common.run(
        [_pnpm(), "--dir", str(REPO / "render"), "exec", "node", "scripts/stills.mjs", str(Path(timeline).resolve()),
         str(Path(out_dir).resolve()), "--frames", ",".join(str(k) for k in frames),
         "--public", str(Path(public_dir).resolve())],
        log,
    )
    paths = {k: Path(out_dir) / f"f{k:05d}.png" for k in frames}
    return {k: p for k, p in paths.items() if p.exists()}


def splice_frames(video: Path, stills: dict[int, Path], log: Path) -> None:
    video = Path(video)
    temp = video.with_name(f"{video.stem}.repare{video.suffix}")
    inputs = ["-i", str(video)]
    chain = []
    last = "0:v"
    for i, (k, still) in enumerate(sorted(stills.items()), start=1):
        inputs += ["-loop", "1", "-i", str(still)]
        chain.append(f"[{i}:v]format=yuv420p[s{i}];[{last}][s{i}]overlay=enable='eq(n\\,{k})':shortest=1[v{i}]")
        last = f"v{i}"
    common.run(
        ["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(chain), "-map", f"[{last}]", "-map", "0:a?",
         "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", str(temp)],
        log,
    )
    if not temp.exists():
        raise common.IdeoError(f"les images ratées n'ont pas pu être remplacées : voir {log}")
    temp.replace(video)


def repair_frames(timeline: Path, public_dir: Path, out: Path, log: Path) -> list[int]:
    tiles = frame_tiles(out)
    suspects = isolated_frames(tiles)
    if not suspects:
        return []
    with tempfile.TemporaryDirectory(dir=Path(out).parent) as tmp:
        stills = render_stills(timeline, public_dir, suspects, Path(tmp), log)
        fixed = {}
        for k, still in stills.items():
            alone = frame_tiles(still)
            if len(alone) == 1 and _jump(alone[0], tiles[k - 1], tiles[k + 1]) <= GLITCH_JUMP:
                fixed[k] = still
        if fixed:
            splice_frames(out, fixed, log)
    return sorted(fixed)


def orphan_browsers(listing: str) -> list[int]:
    browsers = REPO / "render" / "node_modules" / ".remotion"
    shells = tuple(str(browsers / name) for name in ("chrome-headless-shell", "chrome-for-testing"))
    found = []
    for line in listing.splitlines():
        parts = line.split(None, 2)
        if len(parts) == 3 and parts[0].isdigit() and parts[1] == "1" and parts[2].startswith(shells):
            found.append(int(parts[0]))
    return found


def close_orphan_browsers() -> None:
    try:
        listing = subprocess.run(["ps", "-eo", "pid=,ppid=,command="], capture_output=True, text=True, check=False).stdout
    except OSError:
        return
    for pid in orphan_browsers(listing):
        try:
            os.kill(pid, signal.SIGKILL)
        except OSError:
            pass


def _free_port() -> int:
    with socket.create_server(("", 0), family=socket.AF_INET6, dualstack_ipv6=True) as s:
        return s.getsockname()[1]


def _excerpt(say: str) -> str:
    words = say.split()
    text = " ".join(words[:EXCERPT_WORDS])
    return text + ("..." if len(words) > EXCERPT_WORDS else "")


def _music_credit(job: Path) -> str | None:
    from ideo import config, music

    for path in sorted((job / "parts").glob("*/music.json")):
        try:
            info = common.load_json(path)
        except (OSError, ValueError):
            continue
        if isinstance(info, dict) and info.get("track"):
            return music.attribution(Path(info.get("folder") or config.music_dir()), info["track"])
    return None


def write_sources(job: Path) -> Path:
    job = Path(job)
    plan = _plan(job)
    info = common.load_json(job / "info.json")
    video_id = info["id"]
    lines = ["# Sources", ""]
    for part in plan["parts"]:
        lines.append(f"## Partie {part['n']} : {part['title']}")
        lines.append("")
        for i, scene in enumerate(part["scenes"], start=1):
            seconds = int(common.parse_ts(scene["src"]))
            url = f"https://www.youtube.com/watch?v={video_id}&t={seconds}s"
            lines.append(f"- Scène {i} ({scene['type']}) : {_excerpt(scene['say'])} {url}")
        lines.append("")
    credit = _music_credit(job)
    if credit:
        lines += [credit, ""]
    for picture in photo.credit_lines(job):
        lines += [picture, ""]
    path = job / "out" / "sources.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def write_description(job: Path, n: int) -> str:
    job = Path(job)
    plan = _plan(job)
    part = next((p for p in plan["parts"] if p["n"] == n), None)
    if part is None:
        raise common.IdeoError(f"partie {n} introuvable dans plan.json")
    speakers = []
    for scene in part["scenes"]:
        props = scene.get("props") if isinstance(scene.get("props"), dict) else {}
        who = props.get("speaker")
        who = who.strip() if scene.get("type") == "quote" and isinstance(who, str) else ""
        if who and who not in speakers:
            speakers.append(who)
    text = f"{part['title']}\n"
    if speakers:
        text += "\n" + i18n.t("voices_line", plan.get("lang", "en"), names=", ".join(speakers)) + "\n"
    path = description_path(job, plan, n)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return text
