import re
import shutil
import subprocess
import sys
from pathlib import Path

from ideo import common, face, fetch, photo, sponsor

FACE_SHARE = 0.04
FLAT_STD = 12.0
TEXT_SHARE = 0.03
STEP = 0.5
HALF_WINDOW = 15.0
MIN_CLIP = 4.0
MAX_CLIP = 6.0
CUT_MARGIN = 0.04
EDGE = 2.0
MIN_SHOT = 3.0
CUT_THRESHOLD = 10
PREFIX = "archive-"
KIND = "archive"
TMP = ".archive-tmp"
FORMAT = "bv*[height<=1080][vcodec^=avc1]/bv*[height<=1080]"
BAND = "crop=ih*9/16:ih"
GRAY_W = 90
GRAY_H = 160
NONE = "aucun plan sans visage"
OPTIONS = frozenset({"visages", "entier"})
WHOLE_FACE = 0.12
ON_BLUR = ("split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=24:4,eq=brightness=-0.18[bg];"
           "[b]{crop}scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2")
FRAMINGS = {"bande": f"{BAND},scale=1080:1920", "carre": ON_BLUR.format(crop="crop=ih:ih,"), "entier": ON_BLUR.format(crop="")}

_MOMENT = re.compile(r"^\s*(\d+(?::\d{1,2}){1,2})\s+(\S.*?)\s*$")


def parse_options(arg: str) -> tuple[str, set[str]]:
    parts = (arg or "").split()
    found = {part[1:] for part in parts if part.startswith("+")}
    unknown = sorted(found - OPTIONS)
    if unknown:
        raise common.IdeoError(f"Option inconnue : « +{unknown[0]} ». Options possibles en fin de moment : +visages, +entier.")
    return " ".join(part for part in parts if not part.startswith("+")), found


def framing(boxes: list, options: set[str]) -> str:
    if "entier" in options:
        return "entier"
    close = any(w * h > WHOLE_FACE for frame in boxes for _, _, w, h in frame or [])
    return "carre" if close else "bande"


def parse_moment(arg: str, duration: float | None) -> tuple[float, str]:
    found = _MOMENT.match(arg or "")
    if not found:
        raise common.IdeoError(f"Moment mal écrit : « {arg} ». Écris l'heure puis l'étiquette, par exemple « 0:35 fridge ».")
    parts = [int(p) for p in found.group(1).split(":")]
    if any(p >= 60 for p in parts[1:]):
        raise common.IdeoError(f"Heure mal écrite : {found.group(1)}. Les minutes et les secondes vont de 0 à 59.")
    seconds = 0
    for part in parts:
        seconds = seconds * 60 + part
    if duration is not None and seconds > duration:
        raise common.IdeoError(f"{found.group(1)} dépasse la durée de la vidéo source.")
    return float(seconds), " ".join(found.group(2).split())


def window(at: float, duration: float | None) -> tuple[float, float]:
    start = max(0.0, at - HALF_WINDOW)
    end = at + HALF_WINDOW
    if duration is not None:
        end = min(end, float(duration))
    return float(start), float(end)


def bad_frame(boxes: list[tuple[float, float, float, float]] | None, spread: float,
              texts: list[tuple[float, float, float, float]] | None, faces: bool = False) -> bool:
    if boxes is None or texts is None:
        return True
    if not faces and any(w * h > FACE_SHARE for _, _, w, h in boxes):
        return True
    if sum(w * h for _, _, w, h in texts) > TEXT_SHARE:
        return True
    return spread < FLAT_STD


def in_skip(t: float, skip: list[tuple[float, float]]) -> bool:
    return any(s <= t < e for s, e in skip)


def pick(good: list[bool], start: float, at: float) -> tuple[float, float] | None:
    runs = []
    i = 0
    while i < len(good):
        if not good[i]:
            i += 1
            continue
        j = i
        while j < len(good) and good[j]:
            j += 1
        runs.append((start + i * STEP, start + (j - 1) * STEP))
        i = j
    if not runs:
        return None

    def rank(run: tuple[float, float]) -> tuple[float, float]:
        s, e = run
        return (-min(e - s, MAX_CLIP), max(s - at, at - e, 0.0))

    s, e = min(runs, key=rank)
    length = min(MAX_CLIP, e - s)
    if length < MIN_CLIP:
        return None
    centre = min(max(at, s + length / 2), e - length / 2)
    return centre - length / 2, centre + length / 2


def trim_to_cuts(a: float, b: float, cuts: list[float]) -> tuple[float, float]:
    start, end = a, b
    for c in cuts:
        if a - STEP < c <= a + EDGE:
            start = max(start, round(c + CUT_MARGIN, 2))
        if b - EDGE <= c < b + STEP:
            end = min(end, round(c - CUT_MARGIN, 2))
    for s, e in ((start, end), (start, b), (a, end)):
        if e - s >= MIN_SHOT:
            return s, e
    return a, b


def slug(label: str) -> str:
    return photo._slug(label)


def _name(label: str) -> str:
    return f"{PREFIX}{slug(label)}"


def _has_video(job: Path, meta: dict) -> bool:
    video = meta.get("video")
    return isinstance(video, str) and bool(video) and (Path(job) / video).is_file()


def _raw(job: Path, label: str) -> dict | None:
    path = Path(job) / f"{_name(label)}.json"
    if not path.exists():
        return None
    return common.load_json(path)


def stored(job: Path, label: str) -> dict | None:
    meta = _raw(job, label)
    return meta if meta and _has_video(job, meta) else None


def all_stored(job: Path) -> list[dict]:
    found = (common.load_json(p) for p in sorted(Path(job).glob(f"{PREFIX}*.json")))
    return [meta for meta in found if isinstance(meta, dict) and _has_video(job, meta)]


def _forget(job: Path, label: str) -> None:
    (job / f"{_name(label)}.mp4").unlink(missing_ok=True)
    (job / f"{_name(label)}.json").unlink(missing_ok=True)


def _ffmpeg() -> str:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise common.IdeoError("ffmpeg est introuvable : installez-le (par exemple avec brew install ffmpeg).")
    return ffmpeg


def _download(url: str, start: float, end: float, tmp: Path, log: Path) -> Path:
    _ffmpeg()
    tmp.mkdir(parents=True, exist_ok=True)
    offset = log.stat().st_size if log.exists() else 0
    cmd = [
        sys.executable, "-m", "yt_dlp", "--no-playlist", "--newline", "--progress-delta", "10",
        "-f", FORMAT,
        "--download-sections", f"*{start:.2f}-{end:.2f}",
        "--force-keyframes-at-cuts",
        "-o", str(tmp / "src.%(ext)s"),
        *fetch.JS_RUNTIME,
        "--", url,
    ]
    try:
        common.run(cmd, log)
    except common.IdeoError as err:
        tail = fetch._read_new(log, offset)
        raise common.IdeoError(fetch.explain_ytdlp_error(tail if tail.strip() else str(err))) from err
    videos = [p for p in sorted(tmp.glob("src.*")) if p.suffix not in (".part", ".ytdl")]
    if not videos:
        raise common.IdeoError(f"Le téléchargement de l'extrait n'a rien produit. Voir {log}")
    return videos[0]


def _frames(video: Path, start: float, log: Path) -> list[tuple[list[tuple[float, float, float, float]], list[tuple[float, float, float, float]], float]]:
    import numpy as np

    frames_dir = video.parent / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)
    gray = video.parent / "gray.raw"
    graph = f"[0:v]fps={1 / STEP:g},{BAND},split=2[img][g];[g]scale={GRAY_W}:{GRAY_H},format=gray[gray]"
    common.run([_ffmpeg(), "-y", "-i", str(video), "-filter_complex", graph,
                "-map", "[img]", "-q:v", "3", str(frames_dir / "f%05d.jpg"),
                "-map", "[gray]", "-f", "rawvideo", str(gray)], log)
    images = sorted(frames_dir.glob("f*.jpg"))
    if not images or not gray.exists():
        raise common.IdeoError(f"Impossible de lire les images de l'extrait. Voir {log}")
    pixels = np.fromfile(gray, dtype=np.uint8)
    spreads = [float(f.std()) for f in pixels[: pixels.size // (GRAY_W * GRAY_H) * GRAY_W * GRAY_H].reshape(-1, GRAY_H, GRAY_W)]
    try:
        boxes = [face._boxes(image) for image in images[: len(spreads)]]
        texts = [face.text_boxes(image) for image in images[: len(spreads)]]
    except Exception as err:
        raise common.IdeoError(f"La détection de visages ou de texte ne marche pas ({type(err).__name__} : {err}).") from err
    return list(zip(boxes, texts, spreads))


def _cuts(video: Path, start: float, log: Path) -> list[float]:
    found = video.parent / "cuts.txt"
    try:
        common.run([_ffmpeg(), "-y", "-i", str(video), "-an", "-vf",
                    f"scdet=threshold={CUT_THRESHOLD},metadata=print:key=lavfi.scd.time:file={found}", "-f", "null", "-"], log)
    except common.IdeoError:
        return []
    if not found.exists():
        return []
    times = re.findall(r"lavfi\.scd\.time=([0-9.]+)", found.read_text(encoding="utf-8", errors="replace"))
    return [start + float(t) for t in times]


def _cut(video: Path, a: float, b: float, start: float, dest: Path, log: Path, framed: str = "bande") -> None:
    common.run([_ffmpeg(), "-y", "-ss", f"{a - start:.3f}", "-i", str(video), "-t", f"{b - a:.3f}",
                "-an", "-vf", FRAMINGS[framed], "-c:v", "libx264", "-pix_fmt", "yuv420p", str(dest)], log)
    if not dest.exists() or dest.stat().st_size == 0:
        raise common.IdeoError(f"La coupe de l'extrait a échoué. Voir {log}")


def _duration(path: Path) -> float | None:
    probe = shutil.which("ffprobe")
    if not probe:
        return None
    try:
        out = subprocess.run([probe, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                             capture_output=True, text=True, timeout=30)
        value = float(out.stdout.strip())
    except (OSError, subprocess.SubprocessError, ValueError):
        return None
    return value if value > 0 else None


def _clock(t: float) -> str:
    seconds = int(round(t))
    return f"{seconds // 60}:{seconds % 60:02d}"


def _found(meta: dict) -> str:
    length = f"{meta['end'] - meta['start']:.1f}".replace(".", ",")
    return f"OK archive : « {meta['label']} » : {length} s trouvées à {_clock(meta['start'])}"


def find(job: Path, arg: str) -> str:
    job = Path(job)
    info = common.load_json(job / "info.json")
    duration = info.get("duration")
    arg, options = parse_options(arg)
    at, label = parse_moment(arg, duration)
    asked = {"options": sorted(options)} if options else {}
    old = _raw(job, label)
    if old and old.get("at") == at and set(old.get("options") or []) == options:
        if old.get("video") is None:
            return f"OK archive : « {label} » : {NONE}"
        if _has_video(job, old):
            return _found(old)
    start, end = window(at, duration)
    _, skip = sponsor.sponsor_ranges(job, info)
    log = job / "logs" / "archive.log"
    tmp = job / TMP
    shutil.rmtree(tmp, ignore_errors=True)
    try:
        video = _download(info["webpage_url"], start, end, tmp, log)
        frames = _frames(video, start, log)
        good = [not bad_frame(boxes, spread, texts, "visages" in options) and not in_skip(start + i * STEP, skip)
                for i, (boxes, texts, spread) in enumerate(frames)]
        chosen = pick(good, start, at)
        if chosen is None:
            _forget(job, label)
            if all(boxes is not None and texts is not None for boxes, texts, _ in frames):
                common.save_json(job / f"{_name(label)}.json", {"label": label, "at": at, "video": None, "kind": KIND, **asked})
            return f"OK archive : « {label} » : {NONE}"
        a, b = trim_to_cuts(*chosen, _cuts(video, start, log))
        clip = tmp / "clip.mp4"
        shown = frames[max(0, int((a - start) / STEP)):int((b - start) / STEP) + 1]
        framed = framing([boxes for boxes, _, _ in shown], options)
        if framed == "bande":
            _cut(video, a, b, start, clip, log)
        else:
            _cut(video, a, b, start, clip, log, framed=framed)
        real = _duration(clip)
        if real is not None:
            b = a + real
        _forget(job, label)
        dest = job / f"{_name(label)}.mp4"
        shutil.move(str(clip), dest)
        meta = {"label": label, "at": at, "start": round(a, 2), "end": round(b, 2), "video": dest.name, "kind": KIND,
                **asked, **({"framing": framed} if framed != "bande" else {})}
        common.save_json(job / f"{_name(label)}.json", meta)
        return _found(meta)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def run(job: Path, args: list[str]) -> list[str]:
    job = Path(job)
    moments = [m for m in (" ".join(a.split()) for a in args) if m]
    if not moments:
        raise common.IdeoError("donne au moins un moment : ideo archive <job> \"0:35 fridge\" \"16:39 lidar sensor\".")
    duration = common.load_json(job / "info.json").get("duration")
    seen = set()
    for moment in moments:
        _, label = parse_moment(parse_options(moment)[0], duration)
        if slug(label) in seen:
            raise common.IdeoError(f"L'étiquette « {label} » est donnée deux fois : chaque moment doit avoir sa propre étiquette.")
        seen.add(slug(label))
    return [find(job, moment) for moment in moments]
