import json
import re

MARGIN = 30
DISSOLVE = 8
MOVING = ("segments", "captions", "durationInFrames")
FILE = re.compile(r"^[\w.-]+\.(?:jpe?g|png|webp|mp4)$", re.IGNORECASE)


def files(value) -> set[str]:
    if isinstance(value, str):
        return {value} if FILE.match(value) else set()
    if isinstance(value, dict):
        value = list(value.values())
    if isinstance(value, list):
        return {name for item in value for name in files(item)}
    return set()


def relative(segment: dict) -> dict:
    start = segment["from"]
    audio = segment.get("audio")
    return {
        **{key: value for key, value in segment.items() if key not in ("from", "to", "items", "beats", "clicks", "audio")},
        "length": segment["to"] - start,
        "items": [{**item, "at": item["at"] - start} if isinstance(item.get("at"), int) else item
                  for item in segment.get("items") or []],
        "beats": [beat - start for beat in segment.get("beats") or []],
        "clicks": [click - start for click in segment.get("clicks") or []],
        "audio": {**audio, "from": audio["from"] - start, "to": audio["to"] - start} if isinstance(audio, dict) else None,
    }


def comparable(new: dict, old: dict, stale=()) -> bool:
    fixed = lambda timeline: {key: value for key, value in timeline.items() if key not in MOVING}
    if files(fixed(new)) & set(stale):
        return False
    return fixed(new) == fixed(old) and len(new["segments"]) == len(old["segments"])


def _backdrop(segment: dict) -> str | None:
    props = segment.get("props")
    found = props.get("backdrop") if isinstance(props, dict) else None
    return found if isinstance(found, str) and found else None


def _run(segments: list[dict], index: int) -> set[int]:
    src = _backdrop(segments[index])
    if not src:
        return {index}
    first = last = index
    while first > 0 and _backdrop(segments[first - 1]) == src:
        first -= 1
    while last + 1 < len(segments) and _backdrop(segments[last + 1]) == src:
        last += 1
    return set(range(first, last + 1))


def _opener(segments: list[dict], index: int) -> int | None:
    return next((k for k in range(index, -1, -1) if segments[k].get("break") is True), None)


def changed(new: dict, old: dict, stale=()) -> list[int]:
    news, olds = new["segments"], old["segments"]
    gone = set(stale)
    direct = {i for i, (a, b) in enumerate(zip(news, olds)) if relative(a) != relative(b) or files(a) & gone}
    found = set(direct)
    for i in direct:
        found |= _run(news, i) | _run(olds, i)
        opener = _opener(news, i)
        if opener is not None:
            found.add(opener)
        if i + 1 < len(news) and (_backdrop(news[i + 1]) or _backdrop(olds[i + 1])):
            found.add(i + 1)
    return sorted(found)


def _shift_at(new: dict, old: dict, frame: int) -> int:
    for a, b in zip(new["segments"], old["segments"]):
        if a["from"] <= frame < a["to"]:
            return a["from"] - b["from"]
    last_new, last_old = new["segments"][-1], old["segments"][-1]
    return last_new["from"] - last_old["from"]


def _moved(group: dict, shift: int) -> str:
    words = [{**word, "from": word["from"] - shift, "to": word["to"] - shift} for word in group.get("words") or []]
    edges = {key: group[key] - shift for key in ("from", "to") if isinstance(group.get(key), int)}
    return json.dumps({**group, **edges, "words": words}, ensure_ascii=False, sort_keys=True)


def _caption_spans(new: dict, old: dict) -> list[tuple[int, int]]:
    known = {_moved(group, 0) for group in old.get("captions") or []}
    spans = []
    for group in new.get("captions") or []:
        words = group.get("words") or []
        if not words:
            continue
        start, end = words[0]["from"], words[-1]["to"]
        if _moved(group, _shift_at(new, old, start)) not in known:
            spans.append((start, end))
    return spans


def ranges(new: dict, old: dict, stale=()) -> list[tuple[int, int]]:
    total = new["durationInFrames"]
    last = len(new["segments"]) - 1
    spans = []
    for i in changed(new, old, stale):
        segment = new["segments"][i]
        spans.append((segment["from"], total - MARGIN if i == last else segment["to"] + DISSOLVE))
    spans += _caption_spans(new, old)
    merged: list[list[int]] = []
    for start, end in sorted((max(0, a - MARGIN), min(total, b + MARGIN)) for a, b in spans):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return [(a, b) for a, b in merged]


def pieces(new: dict, old: dict, spans: list[tuple[int, int]]) -> list[tuple[str, int, int]]:
    total = new["durationInFrames"]
    found = []
    cursor = 0
    for start, end in [*spans, (total, total)]:
        if start > cursor:
            shift = _shift_at(new, old, cursor)
            if _shift_at(new, old, start - 1) != shift:
                raise ValueError("une zone inchangée n'a pas un décalage unique")
            if cursor - shift < 0 or start - shift > old["durationInFrames"]:
                raise ValueError("une zone inchangée sort de l'ancienne vidéo")
            found.append(("old", cursor - shift, start - shift))
        if end > start:
            found.append(("new", start, end))
        cursor = end
    return found


def share(spans: list[tuple[int, int]], total: int) -> float:
    return sum(b - a for a, b in spans) / total if total else 1.0
