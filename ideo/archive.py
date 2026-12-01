import re

from ideo import common, photo

FACE_SHARE = 0.04
FLAT_STD = 12.0
STEP = 0.5
HALF_WINDOW = 15.0
MIN_CLIP = 4.0
MAX_CLIP = 6.0
PREFIX = "archive-"

_MOMENT = re.compile(r"^\s*(\d+(?::\d{1,2}){1,2})\s+(\S.*?)\s*$")


def parse_moment(arg: str, duration: float | None) -> tuple[float, str]:
    found = _MOMENT.match(arg or "")
    if not found:
        raise common.IdeoError(f"Moment mal écrit : « {arg} ». Écris l'heure puis l'étiquette, par exemple « 0:35 frigo ».")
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


def bad_frame(boxes: list[tuple[float, float, float, float]], spread: float) -> bool:
    if any(w * h >= FACE_SHARE for _, _, w, h in boxes):
        return True
    return not boxes and spread < FLAT_STD


def in_skip(t: float, skip: list[dict]) -> bool:
    return any(s["s"] <= t < s["e"] for s in skip)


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
        runs.append((start + i * STEP, start + j * STEP))
        i = j
    if not runs:
        return None

    def rank(run: tuple[float, float]) -> tuple[float, float, float]:
        s, e = run
        gap = max(s - at, at - e, 0.0)
        return (-(e - s), gap, abs((s + e) / 2 - at))

    s, e = min(runs, key=rank)
    if e - s < MIN_CLIP:
        return None
    length = min(MAX_CLIP, e - s)
    centre = (s + e) / 2
    return centre - length / 2, centre + length / 2


def slug(label: str) -> str:
    return photo._slug(label)
