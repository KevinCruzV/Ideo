import math
import shutil
import wave
from pathlib import Path

import numpy as np

from ideo import assemble, common, config, frappe, i18n, render

FPS = render.FPS
RATE = assemble.RATE
INTRO = 40
INTRO_FADE = 10
RECAP_HOOK_MAX = 6.0
HOOK_PAD = 12
RECAP_SCENE_MAX = 8.0
ENDINGS = ".!?…"
CLOSERS = "»”\"’)   "
OUTRO_SEG = "seg_99_outro"
MIN_FADE = 0.05
FADE_IN = 0.02
COUNT = 2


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


def lengths(starts: list[int], k: int, content_end: int, first_extra: int, second_extra: int, hook: int = 0) -> tuple[int, int]:
    return starts[k] + first_extra, recap_length(starts, k, hook) + content_end - starts[k] + second_extra


def choose_cut(starts: list[int], candidates: list[int], content_end: int, first_extra: int, second_extra: int,
               hook: int = 0) -> int | None:
    if not candidates:
        return None
    sizes = {k: lengths(starts, k, content_end, first_extra, second_extra, hook) for k in candidates}
    return min(candidates, key=lambda k: (abs(sizes[k][0] - sizes[k][1]), k))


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


def part_two_timeline(timeline: dict, hook: int, previous: int, cut: int, frames: int) -> dict:
    segments, captions = timeline["segments"], timeline["captions"]
    start = hook + cut - previous + INTRO
    opening = trim_segment(segments[0], hook)
    before = next(s for s in segments if s["from"] == previous)
    before = {**shift_segment(before, previous - hook), "to": start}
    rest = [shift_segment(s, cut - start) for s in segments if s["from"] >= cut]
    if not rest:
        raise common.IdeoError("aucune scène après la coupe.")
    rest[-1]["to"] = frames
    kept = [c for c in (trim_caption(g, hook) for g in captions if g["from"] < hook) if c]
    kept += [shift_caption(g, previous - hook) for g in captions if previous <= g["from"] < cut]
    kept += [shift_caption(g, cut - start) for g in captions if g["from"] >= cut]
    return {**timeline, "durationInFrames": frames, "segments": [opening, before] + rest, "captions": kept}


def slice_timeline(timeline: dict, start: int, stop: int, frames: int) -> dict:
    segments = [shift_segment(s, start) for s in timeline["segments"] if start <= s["from"] < stop]
    if not segments:
        raise common.IdeoError("aucune scène dans cette partie Instagram.")
    segments[-1]["to"] = frames
    captions = [shift_caption(g, start) for g in timeline["captions"] if start <= g["from"] < stop]
    return {**timeline, "durationInFrames": frames, "segments": segments, "captions": captions}


def series_plan(plan: dict, part: dict) -> dict:
    base = {key: part[key] for key in ("title", "accent", "cover", "scenes", "hook") if key in part}
    return {**plan, "parts": [{**base, "n": n} for n in range(1, COUNT + 1)]}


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


def next_cover(series: dict, n: int, photo: str | None) -> dict:
    lang = series["lang"]
    title = f"{i18n.t('next_part', lang)} {n + 1}"
    cover = {"title": title, "part": n, "total": 1, "label": i18n.t("part_label", lang),
             "accent": f"{i18n.t('next_part_accent', lang)} {n + 1}"}
    if photo:
        cover["photo"] = photo
    return cover


def end_card(series: dict, n: int, photo: str | None = None, last: int = COUNT) -> dict:
    card = frappe.series_card(series, series["parts"][n - 1])
    card["sound"] = f"frappe-instagram-{n}.wav"
    if n < last:
        lang = series["lang"]
        frappe.add_outro(card, f"{i18n.t('next_part', lang)} {n + 1}", f"{i18n.t('next_part_accent', lang)} {n + 1}",
                         next_cover(series, n, photo))
    return card


def tail_frames(card: dict) -> int:
    return math.ceil(round(frappe.card_tail(card, assemble.TAIL) * FPS, 6))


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


def second_audio(samples: np.ndarray, cut: int, frames: int) -> np.ndarray:
    tail = samples[int(round(cut / FPS * RATE)):].copy()
    ramp = min(len(tail), int(FADE_IN * RATE))
    tail[:ramp] *= np.linspace(0.0, 1.0, ramp, dtype=np.float32)
    return _fit(tail, frames)


def part_two_audio(samples: np.ndarray, cut: dict) -> np.ndarray:
    hook, previous, at = cut["hook"], cut["previous"], cut["cut"]
    pieces = [
        clip_audio(samples, 0, hook, cut["hook_voice"] / FPS, False),
        clip_audio(samples, previous, at, cut["voice_end"], True),
        np.zeros(_sample(INTRO), dtype=np.float32),
    ]
    rest = cut["frames"][1] - (hook + at - previous + INTRO)
    return np.concatenate(pieces + [second_audio(samples, at, rest)])


def outputs(job: Path) -> list[Path]:
    out = Path(job) / "out"
    return [out / f"instagram-{n}.mp4" for n in range(1, COUNT + 1)] + [out / f"instagram-cover-{n}.png" for n in range(1, COUNT + 1)]


def clear(job: Path) -> None:
    for path in outputs(job):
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
    if total <= limit * FPS:
        return {"short": True, "seconds": total / FPS, "limit": limit, "video": video}
    names = [o["seg"] for o in offsets]
    if len(names) != len(timeline["segments"]):
        raise common.IdeoError("timeline.json ne correspond plus à offsets.json : relance produce.")
    scenes = {f"seg_{i:02d}": scene for i, scene in enumerate(part["scenes"], start=1)}
    starts = [s["from"] for s in timeline["segments"]]
    content_end = _frame(offsets[-1]["end"] - frappe.tail_seconds(plan, part, assemble.TAIL))
    series = series_plan(plan, part)
    cards = [end_card(series, n) for n in range(1, COUNT + 1)]
    extras = [tail_frames(cards[0]), tail_frames(cards[1]) + INTRO]
    hook, hook_voice = recap_hook(timeline)
    candidates = short_recaps(starts, boundaries(names, scenes))
    k = choose_cut(starts, candidates, content_end, extras[0], extras[1], hook)
    if k is None:
        raise common.IdeoError("aucune fin de phrase entre deux scènes où couper la vidéo.")
    frames = list(lengths(starts, k, content_end, extras[0], extras[1], hook))
    photo = next_photo(timeline["segments"], starts[k])
    cards = [end_card(series, n, photo) for n in range(1, COUNT + 1)]
    return {"plan": plan, "part": part, "part_dir": part_dir, "timeline": timeline, "series": series,
            "cards": cards, "cut": starts[k], "previous": starts[k - 1], "scene": k, "frames": frames, "limit": limit,
            "voice_end": _voice_end(offsets[k - 1]), "hook": hook, "hook_voice": hook_voice,
            "recap": recap_length(starts, k, hook)}


def build(job: Path, cut: dict) -> list[dict]:
    part_dir, timeline, plan = cut["part_dir"], cut["timeline"], cut["plan"]
    lang = plan["lang"]
    covers = [render.cover_props(cut["series"], p, job) for p in cut["series"]["parts"]]
    pieces = []
    bounds = [(0, cut["cut"]), (cut["cut"], timeline["durationInFrames"])]
    for n, ((start, stop), card, frames, cover) in enumerate(zip(bounds, cut["cards"], cut["frames"], covers), start=1):
        if n == 1:
            sliced = slice_timeline(timeline, start, stop, frames)
        else:
            sliced = part_two_timeline(timeline, cut["hook"], cut["previous"], cut["cut"], frames)
        sliced.update({
            "audio": f"instagram-{n}.wav",
            "watermark": common.WATERMARK_INSTAGRAM,
            "endCard": card,
            "chapter": {**timeline["chapter"], "part": n, "total": COUNT, "label": i18n.t("part_label", lang)},
        })
        if n > 1:
            sliced["intro"] = {**cover, "from": cut["recap"], "length": INTRO + INTRO_FADE}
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


def run(job: Path) -> tuple[list[Path], str]:
    job = Path(job)
    cut = plan_cut(job)
    if cut.get("already_series"):
        clear(job)
        return [], "Instagram : vidéo déjà en série, poste les parties TikTok telles quelles"
    if cut.get("short"):
        clear(job)
        return [], (f"Instagram : la vidéo dure {cut['seconds']:.0f} s, sous la limite de {cut['limit']:g} s, "
                    f"poste {cut['video'].name} telle quelle")
    part_dir = cut["part_dir"]
    samples = _read_wav(part_dir / "part.wav")
    audios = [first_audio(samples, cut["cut"], cut["voice_end"], cut["frames"][0]),
              part_two_audio(samples, cut)]
    out_dir = job / "out"
    sources = [part_dir / "part.wav", part_dir / "timeline.json"]
    made = []
    for piece, audio in zip(build(job, cut), audios):
        n = piece["n"]
        card = piece["timeline"]["endCard"]
        frappe.write_typing(part_dir / card["sound"], card)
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
    note = (f"Instagram : coupée à {_stamp(cut['cut'] / FPS)} avant la scène {cut['scene']}, "
            f"partie 1 {seconds[0]:.0f} s, partie 2 {seconds[1]:.0f} s dont {cut['recap'] / FPS:.0f} s de rappel")
    over = [str(n) for n, s in enumerate(seconds, start=1) if s > cut["limit"]]
    if over:
        note += f", ATTENTION partie {' et '.join(over)} au-delà de {cut['limit']:g} s"
    return [p.resolve() for p in made], note
