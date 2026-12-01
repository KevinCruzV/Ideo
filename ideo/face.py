import re
import subprocess
from pathlib import Path

SIPS_TIMEOUT = 20
DIGITS = 4
SECOND_FACE_SHARE = 0.5
WIDTH = re.compile(r"pixelWidth:\s*(\d+)")
HEIGHT = re.compile(r"pixelHeight:\s*(\d+)")


def _boxes(path: Path) -> list[tuple[float, float, float, float]]:
    import Vision
    from Foundation import NSDictionary, NSURL

    url = NSURL.fileURLWithPath_(str(path))
    handler = Vision.VNImageRequestHandler.alloc().initWithURL_options_(url, NSDictionary.dictionary())
    request = Vision.VNDetectFaceRectanglesRequest.alloc().init()
    ok, _ = handler.performRequests_error_([request], None)
    if not ok:
        return []
    boxes = []
    for result in request.results() or []:
        box = result.boundingBox()
        boxes.append((box.origin.x, box.origin.y, box.size.width, box.size.height))
    return boxes


def text_boxes(path: Path) -> list[tuple[float, float, float, float]]:
    import Vision
    from Foundation import NSDictionary, NSURL

    url = NSURL.fileURLWithPath_(str(path))
    handler = Vision.VNImageRequestHandler.alloc().initWithURL_options_(url, NSDictionary.dictionary())
    request = Vision.VNDetectTextRectanglesRequest.alloc().init()
    ok, _ = handler.performRequests_error_([request], None)
    if not ok:
        return []
    boxes = []
    for result in request.results() or []:
        box = result.boundingBox()
        boxes.append((box.origin.x, box.origin.y, box.size.width, box.size.height))
    return boxes


def _clamp(value: float) -> float:
    return min(1.0, max(0.0, value))


def detect(path: Path) -> list[float] | None:
    try:
        boxes = _boxes(Path(path))
    except Exception:
        return None
    if not boxes:
        return None
    ranked = sorted(boxes, key=lambda b: b[2] * b[3], reverse=True)
    x, y, w, h = ranked[0]
    if len(ranked) > 1 and ranked[1][2] * ranked[1][3] >= SECOND_FACE_SHARE * w * h:
        return None
    left, top = _clamp(x), _clamp(1 - y - h)
    right, bottom = _clamp(x + w), _clamp(1 - y)
    if right <= left or bottom <= top:
        return None
    return [round(left, DIGITS), round(top, DIGITS), round(right - left, DIGITS), round(bottom - top, DIGITS)]


def _sips(path: Path) -> str:
    done = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", str(path)],
                          capture_output=True, text=True, timeout=SIPS_TIMEOUT, check=True)
    return done.stdout


def size(path: Path) -> list[int] | None:
    try:
        output = _sips(Path(path))
    except (OSError, subprocess.SubprocessError):
        return None
    width, height = WIDTH.search(output), HEIGHT.search(output)
    if not width or not height:
        return None
    pair = [int(width.group(1)), int(height.group(1))]
    return pair if min(pair) > 0 else None
