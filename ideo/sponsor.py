from pathlib import Path

from ideo.common import load_json


def read_json(job: Path, name: str, default):
    path = job / name
    if not path.exists():
        return default
    try:
        return load_json(path)
    except (ValueError, OSError):
        return default


def _ranges(value) -> list[tuple[float, float]]:
    out = []
    for r in value if isinstance(value, list) else []:
        try:
            out.append((float(r["s"]), float(r["e"])))
        except (KeyError, TypeError, ValueError):
            continue
    return out


def sponsor_ranges(job: Path, info) -> tuple[list, list]:
    skip = read_json(job, "skip.json", {})
    skip = skip if isinstance(skip, dict) else {}
    segments = skip.get("segments") if "segments" in skip else (info.get("skip") if isinstance(info, dict) else [])
    hidden = _ranges(skip.get("hidden"))
    return hidden, hidden + _ranges(segments)
