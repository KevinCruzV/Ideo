import hashlib
import math
import re
import wave
from pathlib import Path

import shutil

import numpy as np

from ideo import align, archive, clic, cutout, face, illustration, plan_check, common, i18n, openverse, photo, textmatch, voice

FPS = 30
WIDTH = 1080
HEIGHT = 1920
PAUSE = 0.5
MAX_GROUP_CHARS = 64
FIRST_ITEM_FRAMES = 9
UNCAPPED = frozenset({"object-state"})
VARIED = frozenset({"stamp", "counter"})
BACKDROP_TYPES = frozenset({"counter", "shape-diagram", "quote", "stamp", "key-title", "fact-chips", "stack-list",
                            "timeline", "object-state", "mascot"})
VARIANTS = 3
SENTENCE_END = (".", "!", "?", "…")
CLOSERS = "»”\"')]"
BEAT_GAP = round(2.5 * FPS)
BEAT_MARGIN = 20
FINAL_PUNCT = (".", "!", "?", "…", ";", ":")
CARD_MAX = 45
CARD_SHARE = 0.45
APOSTROPHES = re.compile("['’‘ʼ`´]")


def _frame(seconds: float, fps: int = FPS) -> int:
    return round(round(seconds * fps, 6))


def _word_index(words: list[dict], anchor: str) -> int | None:
    span = textmatch.find_span([w["w"] for w in words], anchor)
    if span is not None:
        return span[0]
    tokens, owner = [], []
    for i, w in enumerate(words):
        for part in APOSTROPHES.split(w["w"]):
            if part:
                tokens.append(part)
                owner.append(i)
    needle = APOSTROPHES.sub(" ", anchor)
    span = textmatch.find_span(tokens, needle)
    if span is not None:
        return owner[span[0]]
    return None


def anchor_frame(seg_words: list[dict], anchor: str, seg_start: float, seg_dur: float, say: str,
                 fps: int = FPS) -> int:
    anchor = textmatch.anchor_text(anchor) or ""
    index = _word_index(seg_words, anchor) if seg_words and anchor else None
    if index is not None:
        return _frame(seg_start + seg_words[index]["s"], fps)
    pos = say.lower().find(anchor.lower())
    ratio = pos / len(say) if pos >= 0 and say else 0.0
    return _frame(seg_start + ratio * seg_dur, fps)


def beat_frames(say: str, seg_words: list[dict], seg_start: float, seg_dur: float, begin: int, limit: int,
                item_ats: list[int]) -> list[int]:
    words = align.script_words(say)
    if not words:
        return []
    if len(seg_words) == len(words):
        frames = [_frame(seg_start + w["s"]) for w in seg_words]
    else:
        total = max(len(say), 1)
        cursor, frames = 0, []
        for word in words:
            pos = say.find(word, cursor)
            pos = cursor if pos < 0 else pos
            frames.append(_frame(seg_start + pos / total * seg_dur))
            cursor = pos + len(word)

    def clear(frame: int) -> bool:
        return begin < frame < limit and all(abs(frame - a) >= BEAT_MARGIN for a in item_ats)

    beats = sorted({frames[i] for i in range(1, len(words)) if words[i - 1].rstrip(CLOSERS).endswith(SENTENCE_END)
                    and clear(frames[i])})
    stuck: set = set()
    while True:
        points = sorted({begin, limit, *item_ats, *beats})
        gap = next(((a, b) for a, b in zip(points, points[1:]) if b - a > BEAT_GAP and (a, b) not in stuck), None)
        if gap is None:
            return beats
        a, b = gap
        options = [f for f in frames if a < f < b and clear(f)]
        if not options:
            stuck.add(gap)
            continue
        beats = sorted({*beats, min(options, key=lambda f: abs(f - (a + b) // 2))})


def _runs(words: list[dict]) -> list[list[dict]]:
    runs, current = [], []
    for i, w in enumerate(words):
        current.append(w)
        last = i == len(words) - 1
        if last or w["w"].rstrip().endswith(FINAL_PUNCT) or words[i + 1]["s"] - w["e"] > PAUSE:
            runs.append(current)
            current = []
    return runs


def _split_run(run: list[dict]) -> list[list[dict]]:
    lengths = [len(w["w"]) for w in run]
    total = sum(lengths) + len(run) - 1
    count = min(len(run), max(1, math.ceil(total / MAX_GROUP_CHARS)))

    def span(i: int, j: int) -> int:
        return sum(lengths[i:j]) + (j - i - 1)

    best = {(0, 0): (0, 0, [])}
    for k in range(1, len(run) + 1):
        for j in range(k, len(run) + 1):
            options = []
            for i in range(k - 1, j):
                prev = best.get((k - 1, i))
                if prev is None:
                    continue
                size = span(i, j)
                options.append((max(prev[0], size), prev[1] + size * size, prev[2] + [(i, j)]))
            if options:
                best[(k, j)] = min(options, key=lambda o: (o[0], o[1]))
        if k >= count and best[(k, len(run))][0] <= MAX_GROUP_CHARS:
            return [run[i:j] for i, j in best[(k, len(run))][2]]
    return [run[i:j] for i, j in best[(len(run), len(run))][2]]


def audio_levels(wav: Path, start: float, end: float, fps: int = FPS) -> list[float]:
    with wave.open(str(wav), "rb") as w:
        rate, channels = w.getframerate(), w.getnchannels()
        w.setpos(min(int(start * rate), w.getnframes()))
        raw = w.readframes(max(0, int((end - start) * rate)))
    pcm = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    if channels > 1:
        pcm = pcm[: len(pcm) // channels * channels].reshape(-1, channels).mean(axis=1)
    count = max(0, _frame(end, fps) - _frame(start, fps))
    step = rate / fps
    levels = []
    for i in range(count):
        chunk = pcm[int(i * step): int((i + 1) * step)]
        levels.append(float(np.sqrt(np.mean(chunk ** 2))) if len(chunk) else 0.0)
    peak = max(levels, default=0.0)
    return [round(v / peak, 2) if peak > 0 else 0.0 for v in levels]


def caption_groups(words: list[dict], fps: int = FPS) -> list[dict]:
    groups = []
    for run in _runs(words):
        for chunk in _split_run(run):
            items = []
            for i, w in enumerate(chunk):
                start = _frame(w["s"], fps)
                items.append({"w": w["w"], "from": start})
            for i, item in enumerate(items):
                if i + 1 < len(items):
                    end = items[i + 1]["from"]
                else:
                    end = _frame(chunk[-1]["e"], fps)
                item["to"] = max(end, item["from"] + 1) if i + 1 == len(items) else end
            groups.append({"words": items, "from": items[0]["from"], "to": items[-1]["to"]})
    for a, b in zip(groups, groups[1:]):
        if a["to"] > b["from"]:
            a["to"] = max(b["from"], a["from"])
            a["words"][-1]["to"] = max(min(a["words"][-1]["to"], a["to"]), a["words"][-1]["from"])
    return groups


def _shift(words: list[dict], offset: float) -> list[dict]:
    return [{"w": w["w"], "s": w["s"] + offset, "e": w["e"] + offset} for w in words]


LOOK_KEYS = ("hair", "hair_color", "facial", "hat", "glasses", "outfit", "skin")


def _share_looks(scenes: dict) -> dict:
    seen: dict = {}
    out = {}
    for name, scene in scenes.items():
        if scene.get("type") != "person-card":
            out[name] = scene
            continue
        props = dict(scene.get("props", {}))
        who = textmatch.normalize(str(props.get("name", "")))
        known = seen.setdefault(who, {k: props[k] for k in LOOK_KEYS if k in props})
        for key, value in known.items():
            props.setdefault(key, value)
        out[name] = {**scene, "props": props}
    return out


def _backfill_face(job: Path, entry: dict) -> dict:
    if entry.get("kind", photo.PERSON) != photo.PERSON:
        return entry
    image = Path(job) / entry["image"]
    try:
        current = photo.digest(image)
        if "face" in entry and entry.get("face_of", current) == current:
            return entry
        found = face.detect(image)
        meta = image.with_suffix(".json")
        stored = {k: v for k, v in common.load_json(meta).items() if k not in ("face", "face_of")}
        clean = {k: v for k, v in entry.items() if k not in ("face", "face_of")}
        if not found:
            common.save_json(meta, stored)
            return clean
        common.save_json(meta, {**stored, "face": found, "face_of": current})
    except Exception:
        return entry
    return {**clean, "face": found, "face_of": current}


CUT_KINDS = (photo.PERSON, photo.IMAGE)
CUT_PREFIX = "cut-"


def _stage_cutout(job: Path, out_dir: Path, entry: dict) -> dict:
    if entry.get("kind", photo.PERSON) not in CUT_KINDS:
        return entry
    found = cutout.cached(job, Path(job) / entry["image"])
    if found is None:
        return entry
    name = f"{CUT_PREFIX}{Path(entry['image']).stem}.png"
    shutil.copyfile(found, out_dir / name)
    return {**entry, "cutout": name}


def _stage_photo(job: Path, out_dir: Path) -> list[dict]:
    for stale in [*out_dir.glob("photo*.*"), *out_dir.glob(f"{CUT_PREFIX}*.png")]:
        stale.unlink()
    staged = []
    for entry in photo.all_stored(job):
        entry = _backfill_face(job, entry)
        shutil.copyfile(Path(job) / entry["image"], out_dir / entry["image"])
        entry = _stage_cutout(job, out_dir, entry)
        found = face.size(Path(job) / entry["image"]) if "face" in entry or "cutout" in entry else None
        staged.append({**entry, "photo_size": found} if found else entry)
    return staged


def _stage_archive(job: Path, out_dir: Path) -> list[dict]:
    for stale in out_dir.glob(f"{archive.PREFIX}*.mp4"):
        stale.unlink()
    staged = []
    for entry in archive.all_stored(job):
        source = Path(job) / str(entry.get("video", ""))
        if not entry.get("video") or not source.is_file():
            continue
        shutil.copyfile(source, out_dir / entry["video"])
        staged.append(entry)
    return staged


def _with_archive(scene: dict, staged: list[dict]) -> dict:
    props = scene.get("props", {})
    if scene.get("type") != "archive" or not isinstance(props.get("label"), str):
        return scene
    wanted = archive.slug(props["label"])
    found = next((e for e in staged if isinstance(e.get("label"), str) and archive.slug(e["label"]) == wanted), None)
    if found is None:
        return scene
    if not _numbers([found.get("start"), found.get("end")], 2):
        return {**scene, "props": {**props, "video": found["video"]}}
    return {**scene, "props": {**props, "video": found["video"], "clip_seconds": round(found["end"] - found["start"], 3)}}


def _with_photo(scene: dict, staged: list[dict]) -> dict:
    props = scene.get("props", {})
    if scene.get("type") == "image":
        found = openverse.stored(staged, props.get("query", "")) if isinstance(props.get("query"), str) else None
        return {**scene, "props": {**props, "image": found["image"], **_cutout_of(found)}} if found else scene
    if scene.get("type") == "artwork":
        title = props.get("title")
        found = photo.match(photo.of_kind(staged, (photo.ARTWORK, photo.LOGO)), title) if isinstance(title, str) else None
        return {**scene, "props": {**props, "image": found["image"]}} if found else scene
    if scene.get("type") == "board" and isinstance(props.get("nodes"), list):
        people = photo.of_kind(staged, photo.PERSON)
        nodes = []
        for node in props["nodes"]:
            if not isinstance(node, dict):
                nodes.append(node)
                continue
            found = photo.match(people, node["label"]) if node.get("photo") is True and isinstance(node.get("label"), str) else None
            rest = {k: v for k, v in node.items() if k != "photo"}
            if found:
                nodes.append({**rest, "photo": found["image"]})
            else:
                nodes.append({**rest, "person": True} if node.get("photo") is True else rest)
        return {**scene, "props": {**props, "nodes": nodes}}
    if scene.get("type") != "person-card" or props.get("photo") is not True:
        return scene
    name = props.get("name")
    found = photo.match(photo.of_kind(staged, photo.PERSON), name) if isinstance(name, str) else None
    if found is None:
        return {**scene, "props": {k: v for k, v in props.items() if k != "photo"}}
    return {**scene, "props": {**props, "photo": found["image"], **_face_of(found), **_cutout_of(found)}}


def _cutout_of(found: dict) -> dict:
    if not isinstance(found.get("cutout"), str) or not _numbers(found.get("photo_size"), 2):
        return {}
    return {"cutout": found["cutout"], "photo_size": found["photo_size"]}


def _numbers(value, count: int) -> bool:
    return isinstance(value, list) and len(value) == count and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in value)


def _face_of(found: dict) -> dict:
    if not _numbers(found.get("face"), 4) or not _numbers(found.get("photo_size"), 2):
        return {}
    return {"face": found["face"], "photo_size": found["photo_size"]}


def _with_illustration(scene: dict, job: Path, out_dir: Path) -> dict:
    props = scene.get("props", {})
    if scene.get("type") != "illustration" or not isinstance(props.get("prompt"), str) or not isinstance(props.get("style"), str):
        return scene
    name = illustration.key(props["prompt"], props["style"])
    source = Path(job) / "illustrations" / f"{name}.png"
    if not source.exists():
        return scene
    shutil.copyfile(source, out_dir / f"illus-{name}.png")
    return {**scene, "props": {**props, "image": f"illus-{name}.png"}}


SMALL_PHOTO = 720


def _image_frame(job: Path, image: str, seen: int | None) -> str:
    found = face.size(Path(job) / image) if isinstance(image, str) else None
    if found and found[0] < SMALL_PHOTO:
        return "cadre"
    if seen is None:
        return "plein"
    return "cadre" if seen % 2 == 0 else "plein"


def _bookend_photos(scenes: dict, staged: list[dict]) -> tuple[str | None, str | None]:
    found = []
    person = None
    for scene in scenes.values():
        props = _with_photo(scene, staged).get("props", {})
        image = props.get("image") if scene.get("type") in ("image", "artwork") else props.get("photo")
        if isinstance(image, str):
            found.append(image)
            if person is None and scene.get("type") == "person-card":
                person = image
    if not found:
        return (None, None)
    other = next((image for image in found if image != person), None)
    return (other or person, person or found[-1])


def _opening_picture(scenes: list[dict]) -> str | None:
    if not scenes:
        return None
    first = scenes[0]
    if first.get("type") == "person-card" and isinstance(first.get("props", {}).get("photo"), str):
        return first["props"]["photo"]
    return _picture_of(first, ("image", "artwork", "illustration"))


def _picture_of(scene: dict, kinds: tuple[str, ...]) -> str | None:
    image = scene.get("props", {}).get("image")
    return image if scene.get("type") in kinds and isinstance(image, str) else None


MAX_BACKDROP_USES = 1
NEAR = 3


def _neighbours(pictures: list[str | None], i: int) -> set[str]:
    return {pictures[at] for at in range(i - NEAR, i + NEAR + 1) if at != i and 0 <= at < len(pictures) and pictures[at]}
MAX_BACKDROP_DISTANCE = 5
TEXT_ALONE = frozenset({"key-title", "mascot"})


def _backdrops(scenes: list[dict]) -> list[str | None]:
    pictures = [_picture_of(scene, ("illustration", "image", "artwork")) for scene in scenes]
    drawn = [scene.get("props", {}).get("style") == "trait" for scene in scenes]
    uses: dict[str, int] = {}
    out: list[str | None] = []
    for i, scene in enumerate(scenes):
        if scene.get("type") not in BACKDROP_TYPES:
            out.append(None)
            continue
        ranked = sorted(
            (i - at, drawn[at], pictures[at]) for at in range(i)
            if NEAR < i - at <= MAX_BACKDROP_DISTANCE and pictures[at]
            and pictures[at] not in _neighbours(pictures, i) and pictures[at] not in out[-1:]
            and uses.get(pictures[at], 0) < MAX_BACKDROP_USES)
        choice = ranked[0][2] if ranked else None
        if not choice and scene.get("type") in TEXT_ALONE:
            farther = sorted(
                (uses.get(pictures[at], 0), i - at, pictures[at]) for at in range(i)
                if i - at > NEAR and pictures[at]
                and pictures[at] not in _neighbours(pictures, i) and pictures[at] not in out[-1:])
            choice = farther[0][2] if farther else None
        if not choice and scene.get("type") == "counter":
            nearest = [pictures[at] for at in range(i - 1, -1, -1)
                       if pictures[at] and pictures[at] not in out[-1:] and uses.get(pictures[at], 0) < MAX_BACKDROP_USES]
            choice = nearest[0] if nearest else None
        if not choice and scene.get("type") == "timeline":
            nearest = [pictures[at] for at in range(i - 1, -1, -1) if pictures[at]]
            choice = nearest[0] if nearest else None
        if not choice and scene.get("type") == "key-title":
            nearest = [pictures[at] for at in range(i - 2, -1, -1) if pictures[at] and pictures[at] not in out[-1:]]
            choice = nearest[0] if nearest else None
        if choice:
            uses[choice] = uses.get(choice, 0) + 1
        out.append(choice)
    return out


def _shows_photo(segment: dict) -> bool:
    props = segment.get("props", {})
    if segment.get("kind") == "hook":
        return isinstance(props.get("photo"), str)
    if segment.get("type") in ("image", "artwork"):
        return isinstance(props.get("image"), str)
    return segment.get("type") == "person-card" and isinstance(props.get("photo"), str)


MAX_BURSTS = 5


def card_length(duration: int) -> int:
    return min(CARD_MAX, math.floor(duration * CARD_SHARE + 0.5))


def click_start(segment: dict) -> int:
    kicker = segment.get("props", {}).get("kicker")
    if segment.get("break") is not True or not isinstance(kicker, str) or not kicker.strip():
        return segment["from"]
    return segment["from"] + card_length(max(1, segment["to"] - segment["from"]))


def _moves(segment: dict) -> bool:
    props = segment.get("props", {})
    return _shows_photo(segment) or (
        segment.get("type") == "illustration" and isinstance(props.get("image"), str)) or (
        segment.get("type") == "archive" and isinstance(props.get("video"), str))


def assign_drift(segments: list[dict]) -> None:
    index = 0
    for segment in segments:
        if _moves(segment):
            segment["props"] = {**segment["props"], "drift": index}
            index += 1


MOTION_TYPES = ("person-card", "image", "map")
MOTION_EVERY = 3
MOTION_MAX = 4


def _can_move(segment: dict) -> bool:
    if segment.get("kind") != "scene" or segment.get("type") not in MOTION_TYPES:
        return False
    props = segment.get("props", {})
    if props.get("brut") is True:
        return False
    if segment["type"] == "map":
        return True
    if segment["type"] == "image" and not str(props.get("headline") or "").strip():
        return False
    return isinstance(props.get("cutout"), str)


def assign_motion(segments: list[dict]) -> None:
    turns: dict[str, int] = {}
    previous = False
    count = 0
    for segment in segments:
        moving = False
        if _can_move(segment):
            turn = turns.get(segment["type"], 0)
            turns[segment["type"]] = turn + 1
            moving = turn % MOTION_EVERY == 0 and not previous and count < MOTION_MAX
        if moving:
            count += 1
            segment["props"] = {**segment["props"], "motion": True}
            segment.pop("clicks", None)
        previous = moving


def assign_clicks(segments: list[dict]) -> None:
    seen: set[str] = set()
    bursts = 0
    for segment in segments:
        if not _shows_photo(segment):
            continue
        props = segment.get("props", {})
        if segment.get("kind") == "hook":
            wanted = props.get("role") != "question"
        elif segment.get("type") == "person-card":
            wanted = props["photo"] not in seen
            seen.add(props["photo"])
        else:
            wanted = False
        if segment.get("break") is True:
            wanted = True
        card = segment.get("type") == "person-card" and wanted
        if wanted and (card or bursts < MAX_BURSTS):
            gap = clic.TENSION_GAP if segment.get("tension") else clic.BURST_GAP
            segment["clicks"] = clic.click_frames(click_start(segment), segment["to"], gap)
            if not card:
                bursts += 1


def _first_variant(title: str, kind: str) -> int:
    digest = hashlib.sha256(f"{kind}:{title}".encode("utf-8")).hexdigest()
    return int(digest[:8], 16) % VARIANTS


def build_timeline(job: Path, n: int, total: int) -> Path:
    job = Path(job)
    step = f"timeline-{n:02d}"
    try:
        path = _build(job, n, total)
    except common.IdeoError as err:
        common.mark(job, step, False, str(err))
        raise
    except Exception as err:
        common.mark(job, step, False, str(err))
        raise common.IdeoError(f"la timeline a échoué : {err}") from err
    common.mark(job, step, True)
    return path


def _build(job: Path, n: int, total: int) -> Path:
    plan = common.load_json(job / "plan.json")
    part = next((p for p in plan["parts"] if p["n"] == n), None)
    if part is None:
        raise common.IdeoError(f"partie {n} introuvable dans plan.json")
    lang = plan["lang"]
    out_dir = job / "parts" / f"{n:02d}"
    offsets_path = out_dir / "offsets.json"
    if not offsets_path.exists():
        raise common.IdeoError(f"offsets.json est introuvable : assemblez d'abord l'audio de la partie {n}.")
    offsets = common.load_json(offsets_path)
    texts = dict(voice.segments(plan, part))
    scenes = {f"seg_{i:02d}": scene for i, scene in enumerate(part["scenes"], start=1)}

    expected = list(texts)
    if [o["seg"] for o in offsets] != expected:
        raise common.IdeoError("offsets.json ne correspond plus au plan : relancez l'assemblage audio.")

    duration_sec = offsets[-1]["end"]
    frames = math.ceil(round(duration_sec * FPS, 6))
    starts = [_frame(o["start"]) for o in offsets]
    starts[0] = 0
    ends = starts[1:] + [frames]

    scenes = _share_looks(scenes)
    staged = _stage_photo(job, out_dir)
    clips = _stage_archive(job, out_dir)
    for stale in out_dir.glob("illus-*.png"):
        stale.unlink()
    first_photo, last_photo = _bookend_photos(scenes, staged)
    segments = []
    captions = []
    turns = {kind: _first_variant(part["title"], kind) for kind in VARIED}
    images_seen = 0
    resolved = {key: _with_archive(_with_illustration(_with_photo(scene, staged), job, out_dir), clips) for key, scene in scenes.items()}
    backdrops = dict(zip(resolved, _backdrops(list(resolved.values()))))
    backdrops.update({key: scene["fond"] for key, scene in scenes.items() if isinstance(scene.get("fond"), str)})
    opening = _opening_picture(list(resolved.values()))
    if opening:
        first_photo = opening
    for entry, begin, finish in zip(offsets, starts, ends):
        name = entry["seg"]
        words_path = out_dir / f"{name}.words.json"
        if not words_path.exists():
            raise common.IdeoError(f"{name}.words.json est introuvable : relancez la voix de la partie {n}.")
        seg_words = common.load_json(words_path)
        seg_dur = entry["end"] - entry["start"]
        captions.extend(caption_groups(_shift(seg_words, entry["start"])))
        clip = entry["clip"]
        if name == "seg_00_hook":
            props = {"text": texts[name], "title": part.get("title", ""), "accent": part.get("accent", ""),
                     **({"photo": first_photo} if first_photo else {})}
            segments.append({"kind": "hook", "from": begin, "to": finish, "props": props, "items": []})
        elif name == "seg_99_outro":
            props = {"text": texts[name], "role": "question", **({"photo": last_photo} if last_photo else {})}
            segments.append({"kind": "hook", "from": begin, "to": finish, "props": props, "items": []})
        else:
            scene = resolved[name]
            items = []
            for item in scene.get("items", []):
                at = anchor_frame(seg_words, item["on"], entry["start"], seg_dur, scene["say"])
                at = min(max(at, begin), max(finish - 1, begin))
                if not items and scene["type"] not in UNCAPPED:
                    at = min(at, begin + FIRST_ITEM_FRAMES)
                items.append({"el": item["el"], "at": at})
            props = scene.get("props", {})
            if backdrops.get(name):
                props = {**props, "backdrop": backdrops[name]}
            if scene["type"] in VARIED:
                props = {**props, "variant": turns[scene["type"]] % VARIANTS}
                turns[scene["type"]] += 1
            if scene["type"] == "image" and (scene.get("break") is True or (opening and props.get("image") == opening and name == "seg_01")):
                props = {**props, "frame": _image_frame(job, props.get("image"), None)}
            elif scene["type"] == "image":
                frame = "plein" if props.get("plein") is True else _image_frame(job, props.get("image"), images_seen)
                props = {**props, "frame": frame}
                images_seen += 1
            segment = {"kind": "scene", "type": scene["type"], "from": begin, "to": finish,
                       "props": props, "items": items}
            limit = min(_frame(clip["start"]), finish) if clip else finish
            beats = beat_frames(scene["say"], seg_words, entry["start"], seg_dur, begin, limit, [i["at"] for i in items])
            if beats:
                segment["beats"] = beats
            if scene.get("break") is True:
                segment["break"] = True
            if scene.get("tension") is True:
                segment["tension"] = True
            if clip:
                start, stop = max(_frame(clip["start"]), begin), min(_frame(clip["end"]), finish)
                if stop > start and (out_dir / "part.wav").exists():
                    segment["audio"] = {"kind": clip["kind"], "from": start, "to": stop,
                                        "levels": audio_levels(out_dir / "part.wav", start / FPS, stop / FPS)}
            segments.append(segment)

    assign_clicks(segments)
    assign_drift(segments)
    assign_motion(segments)
    clic.write_shutter(out_dir / "clic.wav")

    timeline = {
        "fps": FPS,
        "width": WIDTH,
        "height": HEIGHT,
        "durationInFrames": frames,
        "lang": lang,
        "audio": "part.wav",
        "watermark": common.WATERMARK,
        "endCard": i18n.end_card(lang, n, total),
        "chapter": {"part": n, "total": total, "title": part["title"], "label": i18n.t("part_label", lang)},
        "segments": segments,
        "captions": captions,
    }
    if plan.get("mood") == "dark":
        timeline["mood"] = "dark"
    if plan.get("paper") in plan_check.PAPERS:
        timeline["paper"] = plan["paper"]
    path = out_dir / "timeline.json"
    common.save_json(path, timeline)
    return path
