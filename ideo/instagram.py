import itertools
import math
import shutil
import wave
from pathlib import Path

import numpy as np

from ideo import assemble, common, config, i18n, render

FPS = render.FPS
RATE = assemble.RATE
RECAP_HOOK_MAX = 6.0
HOOK_PAD = 12
RECAP_SCENE_MAX = 8.0
ENDINGS = ".!?…"
CLOSERS = "»”\"’)   "
OUTRO_SEG = "seg_99_outro"
MIN_FADE = 0.05
FADE_IN = 0.02
MAX_PARTS = 4
MAX_SPEED = 1.05


def ends_sentence(text) -> bool:
    text = str(text or "").rstrip(CLOSERS)
    return bool(text) and text[-1] in ENDINGS


def boundaries(names: list[str], scenes: dict) -> list[int]:
    found = []
    for k in range(2, len(names)):
        if names[k] == OUTRO_SEG:
            continue
        before, after = scenes.get(names[k - 1]), scenes.get(names[k])
        if not before or not after or not ends_sentence(before.get("say")):
            continue
        if before.get("tension") is True and after.get("tension") is True:
            continue
        found.append(k)
    return found


def recap_length(starts: list[int], k: int, hook: int) -> int:
    return hook + starts[k] - starts[k - 1] if hook else 0


def short_recaps(starts: list[int], candidates: list[int]) -> list[int]:
    short = [k for k in candidates if starts[k] - starts[k - 1] <= RECAP_SCENE_MAX * FPS]
    return short or candidates


def part_lengths(starts: list[int], cuts: tuple[int, ...], content_end: int, tail: int, hook: int = 0) -> list[int]:
    stops = [starts[k] for k in cuts] + [content_end]
    sizes = [stops[0] + tail]
    for i, k in enumerate(cuts):
        sizes.append(recap_length(starts, k, hook) + stops[i + 1] - starts[k] + tail)
    return sizes


def choose_cuts(starts: list[int], candidates: list[int], content_end: int, count: int, tail: int, hook: int = 0) -> tuple[int, ...] | None:
    options = list(itertools.combinations(sorted(candidates), count - 1))
    if not options:
        return None

    def spread(cuts):
        sizes = part_lengths(starts, cuts, content_end, tail, hook)
        return max(sizes) - min(sizes), max(sizes), cuts

    return min(options, key=spread)


def choose_parts(starts: list[int], candidates: list[int], content_end: int, limit: int, tail: int, hook: int = 0) -> tuple[int, ...] | None:
    best = None
    for count in range(2, MAX_PARTS + 1):
        cuts = choose_cuts(starts, candidates, content_end, count, tail, hook)
        if cuts is None:
            break
        longest = max(part_lengths(starts, cuts, content_end, tail, hook))
        if longest <= limit:
            return cuts
        if best is None or longest < best[0]:
            best = (longest, cuts)
    return best[1] if best else None


def cliffhangers(names: list[str], scenes: dict, candidates: list[int]) -> list[int]:
    return [k for k in candidates if (scenes.get(names[k - 1]) or {}).get("suite") is True]


def pick_cuts(starts: list[int], candidates: list[int], cliffs: list[int], content_end: int, limit: int, tail: int,
              hook: int = 0) -> tuple[tuple[int, ...] | None, bool]:
    if cliffs:
        ks = choose_parts(starts, cliffs, content_end, limit, tail, hook)
        if ks and max(part_lengths(starts, ks, content_end, tail, hook)) <= limit:
            return ks, True
    return choose_parts(starts, candidates, content_end, limit, tail, hook), False


def shift_segment(segment: dict, offset: int) -> dict:
    out = {**segment, "from": segment["from"] - offset, "to": segment["to"] - offset}
    if segment.get("items"):
        out["items"] = [{**item, "at": item["at"] - offset} for item in segment["items"]]
    if segment.get("beats"):
        out["beats"] = [b - offset for b in segment["beats"]]
    if segment.get("clicks"):
        out["clicks"] = [c - offset for c in segment["clicks"]]
    if isinstance(segment.get("audio"), dict):
        out["audio"] = {**segment["audio"], "from": segment["audio"]["from"] - offset, "to": segment["audio"]["to"] - offset}
    return out


def shift_caption(group: dict, offset: int) -> dict:
    words = [{**w, "from": w["from"] - offset, "to": w["to"] - offset} for w in group["words"]]
    return {**group, "words": words, "from": group["from"] - offset, "to": group["to"] - offset}


def trim_segment(segment: dict, stop: int) -> dict:
    out = {**segment, "to": min(segment["to"], stop)}
    if segment.get("items"):
        out["items"] = [item for item in segment["items"] if item["at"] < stop]
    for key in ("beats", "clicks"):
        if segment.get(key):
            out[key] = [v for v in segment[key] if v < stop]
    audio = segment.get("audio")
    if isinstance(audio, dict):
        if audio["from"] >= stop:
            out.pop("audio")
        else:
            out["audio"] = {**audio, "to": min(audio["to"], stop)}
    return out


def trim_caption(group: dict, stop: int) -> dict | None:
    words = [w for w in group["words"] if w["from"] < stop]
    if not words:
        return None
    words[-1] = {**words[-1], "to": min(words[-1]["to"], stop)}
    return {**group, "words": words, "to": min(group["to"], stop)}


def recap_hook(timeline: dict) -> tuple[int, int]:
    end = timeline["segments"][1]["from"]
    words = [w for g in timeline["captions"] if g["from"] < end for w in g["words"] if w["from"] < end]
    voice = words[-1]["to"] if words else end
    if end <= RECAP_HOOK_MAX * FPS:
        return end, voice
    for word in words[:-1]:
        if ends_sentence(word["w"]):
            return min(end, word["to"] + HOOK_PAD), word["to"]
    return end, voice


def recap_timeline(timeline: dict, hook: int, previous: int, cut: int, stop: int, frames: int) -> dict:
    segments, captions = timeline["segments"], timeline["captions"]
    start = hook + cut - previous
    opening = trim_segment(segments[0], hook)
    before = next(s for s in segments if s["from"] == previous)
    before = {**shift_segment(before, previous - hook), "to": start}
    rest = [shift_segment(s, cut - start) for s in segments if cut <= s["from"] < stop]
    if not rest:
        raise common.IdeoError("aucune scène après la coupe.")
    rest[-1]["to"] = frames
    kept = [c for c in (trim_caption(g, hook) for g in captions if g["from"] < hook) if c]
    kept += [shift_caption(g, previous - hook) for g in captions if previous <= g["from"] < cut]
    kept += [shift_caption(g, cut - start) for g in captions if cut <= g["from"] < stop]
    return {**timeline, "durationInFrames": frames, "segments": [opening, before] + rest, "captions": kept}


def slice_timeline(timeline: dict, start: int, stop: int, frames: int) -> dict:
    segments = [shift_segment(s, start) for s in timeline["segments"] if start <= s["from"] < stop]
    if not segments:
        raise common.IdeoError("aucune scène dans cette partie Instagram.")
    segments[-1]["to"] = frames
    captions = [shift_caption(g, start) for g in timeline["captions"] if start <= g["from"] < stop]
    return {**timeline, "durationInFrames": frames, "segments": segments, "captions": captions}


PHOTO_KEYS = ("photo", "image", "backdrop")
PICTURES = (".jpg", ".jpeg", ".png", ".webp")


def next_photo(segments: list[dict], cut: int) -> str | None:
    names = [value for s in segments if s["from"] >= cut for key in PHOTO_KEYS
             if isinstance(value := (s.get("props") or {}).get(key), str) and value.lower().endswith(PICTURES)]
    for prefix in ("photo-", "illus-"):
        found = next((name for name in names if name.startswith(prefix)), None)
        if found:
            return found
    return None


def next_cover(lang: str, n: int, photo: str | None) -> dict:
    accent = f"{i18n.t('part_label', lang).lower()} {n + 1}"
    cover = {"title": f"{i18n.t('next_cover', lang)} {accent}", "part": n, "total": 1,
             "label": i18n.t("part_label", lang), "accent": accent}
    if photo:
        cover["photo"] = photo
    return cover


def end_card(lang: str, n: int, count: int, segments: list[dict], cut: int | None) -> dict:
    card = i18n.end_card(lang, n, count)
    if n < count and cut is not None:
        card["cover"] = next_cover(lang, n, next_photo(segments, cut))
    return card


def series_plan(plan: dict, part: dict, count: int) -> dict:
    base = {key: part[key] for key in ("title", "accent", "cover", "scenes", "hook") if key in part}
    return {**plan, "parts": [{**base, "n": n} for n in range(1, count + 1)]}


TAIL_FRAMES = math.ceil(round(assemble.TAIL * FPS, 6))


def _frame(seconds: float) -> int:
    return int(round(seconds * FPS))


def _read_wav(path: Path) -> np.ndarray:
    with wave.open(str(path)) as w:
        if w.getframerate() != RATE or w.getnchannels() != 1 or w.getsampwidth() != 2:
            raise common.IdeoError(f"{path.name} n'est pas un son mono 16 bits à {RATE} Hz.")
        return np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float32)


def _write_wav(path: Path, samples: np.ndarray) -> None:
    pcm = np.clip(np.round(samples), -32768, 32767).astype("<i2").tobytes()
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(pcm)


def _fit(samples: np.ndarray, frames: int) -> np.ndarray:
    size = int(round(frames / FPS * RATE))
    if len(samples) >= size:
        return samples[:size]
    return np.concatenate([samples, np.zeros(size - len(samples), dtype=np.float32)])


def _sample(frame: int) -> int:
    return int(round(frame / FPS * RATE))


def clip_audio(samples: np.ndarray, start: int, stop: int, voice_end: float, fade_in: bool) -> np.ndarray:
    first = _sample(start)
    piece = _fit(samples[first:_sample(stop)].copy(), stop - start)
    if fade_in:
        ramp = min(len(piece), int(FADE_IN * RATE))
        piece[:ramp] *= np.linspace(0.0, 1.0, ramp, dtype=np.float32)
    fade_from = min(int(round(voice_end * RATE)) - first, len(piece) - int(MIN_FADE * RATE))
    fade_from = max(0, fade_from)
    piece[fade_from:] *= np.linspace(1.0, 0.0, len(piece) - fade_from, dtype=np.float32)
    return piece


def first_audio(samples: np.ndarray, cut: int, voice_end: float, frames: int) -> np.ndarray:
    return _fit(clip_audio(samples, 0, cut, voice_end, False), frames)


def last_audio(samples: np.ndarray, cut: int, frames: int) -> np.ndarray:
    tail = samples[int(round(cut / FPS * RATE)):].copy()
    ramp = min(len(tail), int(FADE_IN * RATE))
    tail[:ramp] *= np.linspace(0.0, 1.0, ramp, dtype=np.float32)
    return _fit(tail, frames)


def recap_audio(samples: np.ndarray, cut: dict, n: int) -> np.ndarray:
    hook, here = cut["hook"], cut["cuts"][n - 2]
    pieces = [
        clip_audio(samples, 0, hook, cut["hook_voice"] / FPS, False),
        clip_audio(samples, here["previous"], here["cut"], here["voice_end"], True),
    ]
    rest = cut["frames"][n - 1] - (hook + here["cut"] - here["previous"])
    if n - 1 < len(cut["cuts"]):
        after = cut["cuts"][n - 1]
        body = _fit(clip_audio(samples, here["cut"], after["cut"], after["voice_end"], True), rest)
    else:
        body = last_audio(samples, here["cut"], rest)
    return np.concatenate(pieces + [body])


def outputs(job: Path) -> list[Path]:
    out = Path(job) / "out"
    return sorted(out.glob("instagram-[0-9]*.mp4")) + sorted(out.glob("instagram-cover-[0-9]*.png"))


def clear(job: Path, keep: int = 0) -> None:
    for path in outputs(job):
        if int(path.stem.rsplit("-", 1)[1]) > keep:
            path.unlink(missing_ok=True)


def _stamp(seconds: float) -> str:
    whole = int(round(seconds))
    return f"{whole // 60}:{whole % 60:02d}"


def _voice_end(entry: dict) -> float:
    clip = entry.get("clip")
    return max(entry["end"], clip["end"]) if clip else entry["end"]


def plan_cut(job: Path) -> dict | None:
    job = Path(job)
    limit = config.instagram_max_seconds()
    if limit is None:
        raise common.IdeoError("ajoute « instagram_max_seconds » dans config.json (durée maximale d'un Reel, en secondes).")
    plan = common.load_json(job / "plan.json")
    if len(plan["parts"]) != 1:
        return {"already_series": True}
    part = plan["parts"][0]
    part_dir = job / "parts" / f"{part['n']:02d}"
    video = render.mp4_path(job, plan, part["n"])
    for needed in (part_dir / "timeline.json", part_dir / "offsets.json", part_dir / "part.wav", video):
        if not needed.exists():
            raise common.IdeoError(f"{needed.name} est introuvable : lance d'abord produce.")
    timeline = common.load_json(part_dir / "timeline.json")
    offsets = common.load_json(part_dir / "offsets.json")
    total = timeline["durationInFrames"]
    speed = reel_speed(total, limit)
    if speed is not None:
        return {"short": True, "seconds": total / FPS, "limit": limit, "part_dir": part_dir, "timeline": timeline,
                "speed": speed}
    names = [o["seg"] for o in offsets]
    if len(names) != len(timeline["segments"]):
        raise common.IdeoError("timeline.json ne correspond plus à offsets.json : relance produce.")
    scenes = {f"seg_{i:02d}": scene for i, scene in enumerate(part["scenes"], start=1)}
    starts = [s["from"] for s in timeline["segments"]]
    content_end = _frame(offsets[-1]["end"] - assemble.TAIL)
    hook, hook_voice = recap_hook(timeline)
    found = boundaries(names, scenes)
    cliffs = cliffhangers(names, scenes, found)
    ks, on_cliffs = pick_cuts(starts, short_recaps(starts, found), cliffs, content_end, int(limit * FPS), TAIL_FRAMES, hook)
    if ks is None:
        raise common.IdeoError("aucune fin de phrase entre deux scènes où couper la vidéo.")
    frames = part_lengths(starts, ks, content_end, TAIL_FRAMES, hook)
    cuts = [{"scene": k, "cut": starts[k], "previous": starts[k - 1], "voice_end": _voice_end(offsets[k - 1]),
             "recap": recap_length(starts, k, hook)} for k in ks]
    return {"plan": plan, "part": part, "part_dir": part_dir, "timeline": timeline,
            "series": series_plan(plan, part, len(frames)), "cuts": cuts, "frames": frames, "limit": limit,
            "hook": hook, "hook_voice": hook_voice, "cliffs": bool(cliffs), "on_cliffs": on_cliffs}


def build(job: Path, cut: dict) -> list[dict]:
    timeline, plan = cut["timeline"], cut["plan"]
    lang = plan["lang"]
    count = len(cut["frames"])
    covers = [render.cover_props(cut["series"], p, job) for p in cut["series"]["parts"]]
    stops = [c["cut"] for c in cut["cuts"]] + [timeline["durationInFrames"]]
    pieces = []
    for n, (frames, cover) in enumerate(zip(cut["frames"], covers), start=1):
        if n == 1:
            sliced = slice_timeline(timeline, 0, stops[0], frames)
        else:
            here = cut["cuts"][n - 2]
            sliced = recap_timeline(timeline, cut["hook"], here["previous"], here["cut"], stops[n - 1], frames)
        sliced.update({
            "audio": f"instagram-{n}.wav",
            "watermark": common.WATERMARK_INSTAGRAM,
            "endCard": end_card(lang, n, count, timeline["segments"], stops[n - 1] if n < count else None),
            "chapter": {**timeline["chapter"], "part": n, "total": count, "label": i18n.t("part_label", lang)},
        })
        pieces.append({"n": n, "timeline": sliced, "cover": cover})
    return pieces


def _fresh(out: Path, props_path: Path, props: dict, sources: list[Path]) -> bool:
    if not out.exists() or not props_path.exists():
        return False
    try:
        if common.load_json(props_path) != props:
            return False
    except (OSError, ValueError):
        return False
    newest = max([render._render_src_version()] + [p.stat().st_mtime for p in sources if p.exists()])
    return out.stat().st_mtime >= newest


def reel_speed(total: int, limit: float) -> float | None:
    ratio = total / (limit * FPS)
    if ratio <= 1:
        return 1.0
    if ratio > MAX_SPEED:
        return None
    return math.ceil(round(ratio * 100, 6)) / 100


def speed_up(video: Path, speed: float, log: Path) -> None:
    video = Path(video)
    temp = video.with_name(f"{video.stem}.vite{video.suffix}")
    common.run(
        ["ffmpeg", "-y", "-i", str(video), "-filter_complex",
         f"[0:v]setpts=PTS/{speed},fps={FPS}[v];[0:a]atempo={speed}[a]", "-map", "[v]", "-map", "[a]",
         "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "320k",
         "-movflags", "+faststart", str(temp)],
        log,
    )
    if not temp.exists():
        raise common.IdeoError(f"l'accélération du Reel a échoué : voir {log}")
    temp.replace(video)


def _single_reel(job: Path, cut: dict) -> Path:
    clear(job, keep=1)
    for cover in Path(job).glob("out/instagram-cover-[0-9]*.png"):
        cover.unlink()
    part_dir = cut["part_dir"]
    speed = cut.get("speed", 1.0)
    props = {**cut["timeline"], "watermark": common.WATERMARK_INSTAGRAM}
    props_path = part_dir / "instagram-1.json"
    speed_path = part_dir / "instagram-vitesse.json"
    mp4 = Path(job) / "out" / "instagram-1.mp4"
    same_speed = speed_path.exists() and common.load_json(speed_path) == {"speed": speed}
    if not same_speed or not _fresh(mp4, props_path, props, [part_dir / "part.wav", part_dir / "timeline.json"]):
        log = Path(job) / "logs" / "instagram-1.log"
        common.save_json(props_path, props)
        render.render_short(props_path, part_dir, mp4, log)
        if speed > 1:
            speed_up(mp4, speed, log)
        common.save_json(speed_path, {"speed": speed})
    return mp4


def run(job: Path) -> tuple[list[Path], str]:
    job = Path(job)
    cut = plan_cut(job)
    if cut.get("already_series"):
        clear(job)
        return [], "Instagram : vidéo déjà en série, poste les parties TikTok telles quelles"
    if cut.get("short"):
        reel = _single_reel(job, cut).resolve()
        if cut.get("speed", 1.0) > 1:
            return [reel], (
                f"Instagram : la vidéo dure {cut['seconds']:.0f} s pour une limite de {cut['limit']:g} s, "
                f"un seul Reel accéléré de {round((cut['speed'] - 1) * 100)} %, sans rien couper, "
                f"avec la signature {common.WATERMARK_INSTAGRAM}")
        return [reel], (
            f"Instagram : la vidéo dure {cut['seconds']:.0f} s, sous la limite de {cut['limit']:g} s, "
            f"un seul Reel avec la signature {common.WATERMARK_INSTAGRAM}")
    part_dir = cut["part_dir"]
    samples = _read_wav(part_dir / "part.wav")
    first = cut["cuts"][0]
    audios = [first_audio(samples, first["cut"], first["voice_end"], cut["frames"][0])]
    audios += [recap_audio(samples, cut, n) for n in range(2, len(cut["frames"]) + 1)]
    clear(job, keep=len(cut["frames"]))
    out_dir = job / "out"
    sources = [part_dir / "part.wav", part_dir / "timeline.json"]
    made = []
    for piece, audio in zip(build(job, cut), audios):
        n = piece["n"]
        _write_wav(part_dir / piece["timeline"]["audio"], audio)
        photo = piece["cover"].get("photo")
        if photo and not (part_dir / photo).exists():
            shutil.copyfile(job / photo, part_dir / photo)
        cover_props = {**piece["cover"]}
        cover_json = part_dir / f"instagram-cover-{n}.json"
        cover_png = out_dir / f"instagram-cover-{n}.png"
        if not _fresh(cover_png, cover_json, cover_props, []):
            common.save_json(cover_json, cover_props)
            render.still_cover(cover_json, part_dir, cover_png, job / "logs" / f"instagram-cover-{n}.log")
        props_path = part_dir / f"instagram-{n}.json"
        mp4 = out_dir / f"instagram-{n}.mp4"
        if not _fresh(mp4, props_path, piece["timeline"], sources):
            common.save_json(props_path, piece["timeline"])
            render.render_short(props_path, part_dir, mp4, job / "logs" / f"instagram-{n}.log")
        made += [mp4, cover_png]
    seconds = [f / FPS for f in cut["frames"]]
    stamps = " et ".join(f"{_stamp(c['cut'] / FPS)} avant la scène {c['scene']}" for c in cut["cuts"])
    sizes = ", ".join(f"partie {n} {s:.0f} s" for n, s in enumerate(seconds, start=1))
    recaps = " et ".join(f"{c['recap'] / FPS:.0f}" for c in cut["cuts"])
    note = f"Instagram : {len(seconds)} parties, coupées à {stamps}, {sizes}, dont {recaps} s de rappel"
    if cut.get("on_cliffs"):
        note += ", coupes sur les cliffhangers"
    elif cut.get("cliffs"):
        note += ", coupes hors cliffhangers (parties trop longues)"
    else:
        note += ", aucun cliffhanger marqué"
    over = [str(n) for n, s in enumerate(seconds, start=1) if s > cut["limit"]]
    if over:
        note += f", ATTENTION partie {' et '.join(over)} au-delà de {cut['limit']:g} s"
    return [p.resolve() for p in made], note
