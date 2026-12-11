from pathlib import Path

from ideo import photo

MIN_SHARE = 0.04
MAX_SHARE = 0.80
ALPHA_SOLID = 128
FOLDER = "cutouts"


def _mask(src: Path, dst: Path) -> bool:
    import Quartz
    import Vision
    from Foundation import NSDictionary, NSURL

    url = NSURL.fileURLWithPath_(str(src))
    handler = Vision.VNImageRequestHandler.alloc().initWithURL_options_(url, NSDictionary.dictionary())
    request = Vision.VNGenerateForegroundInstanceMaskRequest.alloc().init()
    ok, _ = handler.performRequests_error_([request], None)
    results = request.results() if ok else None
    if not results:
        return False
    found = results[0]
    instances = found.allInstances()
    if instances is None or instances.count() == 0:
        return False
    buffer, _ = found.generateMaskedImageOfInstances_fromRequestHandler_croppedToInstancesExtent_error_(instances, handler, False, None)
    if buffer is None:
        return False
    image = Quartz.CIImage.imageWithCVPixelBuffer_(buffer)
    context = Quartz.CIContext.contextWithOptions_(None)
    picture = context.createCGImage_fromRect_(image, image.extent())
    if picture is None:
        return False
    target = Quartz.CGImageDestinationCreateWithURL(NSURL.fileURLWithPath_(str(dst)), "public.png", 1, None)
    if target is None:
        return False
    Quartz.CGImageDestinationAddImage(target, picture, None)
    return bool(Quartz.CGImageDestinationFinalize(target))


def _share(png: Path) -> float:
    import numpy as np
    from AppKit import NSBitmapImageRep

    rep = NSBitmapImageRep.imageRepWithContentsOfFile_(str(png))
    if rep is None or not rep.hasAlpha():
        return 0.0
    width, height = rep.pixelsWide(), rep.pixelsHigh()
    per_pixel, per_row = rep.samplesPerPixel(), rep.bytesPerRow()
    if rep.bitsPerSample() != 8 or per_pixel < 2 or width == 0 or height == 0:
        return 0.0
    raw = np.frombuffer(bytes(rep.bitmapData()[: per_row * height]), dtype=np.uint8).reshape(height, per_row)
    pixels = raw[:, : width * per_pixel].reshape(height, width, per_pixel)
    alpha_first = bool(rep.bitmapFormat() & 1)
    alpha = pixels[:, :, 0] if alpha_first else pixels[:, :, per_pixel - 1]
    return float((alpha > ALPHA_SOLID).mean())


def cut(src: Path, dst: Path) -> bool:
    dst = Path(dst)
    try:
        if not _mask(Path(src), dst):
            dst.unlink(missing_ok=True)
            return False
        share = _share(dst)
    except Exception:
        dst.unlink(missing_ok=True)
        return False
    if not MIN_SHARE <= share <= MAX_SHARE:
        dst.unlink(missing_ok=True)
        return False
    return True


def cached(job: Path, image: Path) -> Path | None:
    folder = Path(job) / FOLDER
    folder.mkdir(exist_ok=True)
    key = photo.digest(image)
    done = folder / f"{key}.png"
    missing = folder / f"{key}.none"
    if done.exists():
        return done
    if missing.exists():
        return None
    if cut(image, done):
        return done
    missing.write_text("", encoding="utf-8")
    return None
