import hashlib
import json
import os
import shutil
import time
from pathlib import Path

from ideo import archive, assemble, common, config, compact, fetch, illustration, photo, plan_check, render, suivi, timeline, transcribe, voice

PREPARED_FILES = ("info.json", "words.json", "lang.txt", "sfx.json", "skip.json", "transcript_compact.md")
AUDIO_FILES = ("source.wav", "source.m4a")
PREPARE_STEPS = ("fetch", "transcribe", "transcript")
PART_STEPS = ("voice", "assemble", "timeline", "render")
ASSEMBLY_FILES = ("part.wav", "offsets.json", "timeline.json", "music.json")
VOICE_FILES = ("voice-info.json", "voice-quality.json", "voice-prosody.json", "voice-hook.json")
PART_FILES = ASSEMBLY_FILES + VOICE_FILES
SCORE_FILES = ("voice-quality.json", "voice-prosody.json")
RENDER_CODE = ("align", "archive", "assemble", "clic", "countries", "face", "i18n", "illustration", "music", "openverse", "pacing", "photo", "render",
               "scene_schema", "sfx", "splice", "timeline")
VOICE_CODE = ("align", "eleven", "fidelity", "hookvoice", "lexicon", "numbers", "pacing", "prosody", "textmatch", "voice")
REPO = Path(__file__).resolve().parent.parent
REDONE: set[int] = set()
ILLUSTRATIONS = {"generated": 0, "cached": 0, "failed": 0}


def resolve_job(arg: str) -> Path:
    candidates = [Path(arg).expanduser(), common.JOBS / arg]
    match = common.VIDEO_ID.search(arg)
    if match:
        candidates.append(common.JOBS / match.group(1))
    for path in candidates:
        if path.is_dir():
            return path.resolve()
    raise common.IdeoError(f"job introuvable : {arg}. Lance d'abord prepare <url>.")


def progress(job: Path, line: str) -> None:
    common.progress(job, line)


def prepare(url: str) -> tuple[Path, dict]:
    job = common.job_dir(url).resolve()
    with suivi.etape(job, "fetch") as step:
        fetch.fetch(url)
        step.detail = "audio et métadonnées"
    with suivi.etape(job, "transcribe") as step:
        words = transcribe.transcribe(job)
        step.detail = f"{len(words)} mots"
    with suivi.etape(job, "transcript") as step:
        info = compact.prepare_transcript(job)
        refusal = voice.unsupported(info["lang"])
        if refusal:
            common.mark(job, "transcript", False, refusal)
            raise common.IdeoError(refusal)
        step.detail = f"{info['paragraphs']} paragraphes, {info['sfx']} sons"
    info["illustrations"] = illustration.capability()
    common.save_json(job / "illustrations.json", info["illustrations"])
    return job, info


def _steps(job: Path) -> dict:
    return common.read_status(job)["steps"]


def _ok(steps: dict, name: str) -> bool:
    return bool(steps.get(name, {}).get("ok"))


def prepared(job: Path) -> bool:
    steps = _steps(job)
    return all(_ok(steps, s) for s in PREPARE_STEPS) and (job / "transcript_compact.md").exists()


def voiced_scene(scene: dict) -> dict:
    if scene.get("type") == "quote":
        return scene
    return {k: v for k, v in scene.items() if k != "src"}


def _voice_settings(lang: str, job: Path | None = None) -> dict:
    chosen = config.engine(job)
    if chosen == "elevenlabs":
        return {"engine": "elevenlabs", "voice": config.eleven_voice_id(job), "model": config.eleven_model(job),
                **config.eleven_settings(job)}
    if lang in voice.KYUTAI_LANGS and chosen == "kyutai":
        settings = {"engine": "kyutai", "voice": config.kyutai_voice(), "padding": config.kyutai_padding_bonus()}
        hook = [config.kyutai_hook_temp(), config.kyutai_hook_padding_bonus()]
        if hook != [config.DEFAULT_HOOK_TEMP, config.DEFAULT_HOOK_PADDING]:
            settings["hook"] = hook
        return settings
    return {"engine": "edge", "voice": config.voice_for(lang), "rate": config.rate()}


def _fingerprint(files: list[Path]) -> str:
    digest = hashlib.sha256()
    for path in sorted(files):
        digest.update(path.relative_to(REPO).as_posix().encode("utf-8"))
        try:
            digest.update(path.read_bytes())
        except OSError:
            continue
    return digest.hexdigest()[:16]


def code_version() -> str:
    files = [REPO / "ideo" / f"{name}.py" for name in RENDER_CODE]
    files += [p for p in (REPO / "render" / "src").rglob("*") if p.is_file()]
    return _fingerprint(files)


def voice_code_version() -> str:
    return _fingerprint([REPO / "ideo" / f"{name}.py" for name in VOICE_CODE])


def voice_hash(plan: dict, job: Path | None = None) -> str:
    settings = _voice_settings(plan["lang"], job)
    content = {"lang": plan["lang"], "voice": settings}
    if settings["engine"] != "elevenlabs":
        content["code"] = voice_code_version()
    return hashlib.sha256(json.dumps(content, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()


def part_hash(plan: dict, part: dict, job: Path | None = None) -> str:
    content = {
        "lang": plan["lang"],
        "voice": voice_hash(plan, job),
        "code": code_version(),
        "total": len(plan["parts"]),
        "title": part["title"],
        "segments": voice.segments(plan, part),
        "scenes": [voiced_scene(scene) for scene in part["scenes"]],
    }
    shown = illustration_files(job, part)
    if shown is not None:
        content["illustrations"] = shown
    clips = archive_clips(job, part)
    if clips is not None:
        content["archives"] = clips
    if job is not None:
        content["photos"] = [[entry["image"], photo.digest(Path(job) / entry["image"])] for entry in photo.all_stored(job)]
    raw = json.dumps(content, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def archive_clips(job: Path | None, part: dict) -> list[dict] | None:
    labels = [s["props"]["label"] for s in part.get("scenes", []) if isinstance(s, dict) and s.get("type") == "archive"
              and isinstance(s.get("props"), dict) and isinstance(s["props"].get("label"), str)]
    if not labels:
        return None
    found = []
    for label in labels:
        meta = archive.stored(job, label) if job is not None else None
        if meta is not None:
            found.append({**{key: meta.get(key) for key in ("label", "at", "start", "end")},
                          "digest": photo.digest(Path(job) / meta["video"])})
    return found


def _illustration_scenes(part: dict) -> list[dict]:
    return [s for s in part.get("scenes", []) if isinstance(s, dict) and s.get("type") == "illustration"
            and isinstance(s.get("props"), dict)]


def illustration_files(job: Path | None, part: dict) -> list[str] | None:
    scenes = _illustration_scenes(part)
    if not scenes:
        return None
    found = []
    for scene in scenes:
        name = illustration.key(scene["props"]["prompt"], scene["props"]["style"])
        if job is not None and (Path(job) / "illustrations" / f"{name}.png").exists():
            found.append(name)
    return found


def generate_illustrations(job: Path, plan: dict, only: int | None = None) -> dict:
    counts = {"generated": 0, "cached": 0, "failed": 0}
    scenes = [scene for part in plan["parts"] if only is None or part["n"] == only for scene in _illustration_scenes(part)]
    if not scenes:
        return counts
    with suivi.etape(job, "illustrations") as step:
        for scene in scenes:
            prompt, style = scene["props"]["prompt"], scene["props"]["style"]
            name = illustration.key(prompt, style)
            if (Path(job) / "illustrations" / f"{name}.png").exists():
                counts["cached"] += 1
                continue
            made = illustration.generate(job, prompt, style, int(name, 16) % 100000)
            counts["generated" if made else "failed"] += 1
        step.detail = f"{counts['generated']} générées, {counts['cached']} en cache, {counts['failed']} ratées"
    return counts


def _part_dir(job: Path, n: int) -> Path:
    return job / "parts" / f"{n:02d}"


def _stored_hash(job: Path, n: int) -> str | None:
    path = _part_dir(job, n) / "plan.hash"
    return path.read_text(encoding="utf-8").strip() if path.exists() else None


def _unmark(job: Path, names: list[str]) -> None:
    status = common.read_status(job)
    for name in names:
        status["steps"].pop(name, None)
    common.save_json(job / "status.json", status)


def _stored_voice_hash(job: Path, n: int) -> str | None:
    path = _part_dir(job, n) / "voice.hash"
    return path.read_text(encoding="utf-8").strip() if path.exists() else None


def keeps_voice(job: Path, plan: dict, n: int) -> bool:
    stored = _stored_voice_hash(job, n)
    if stored is not None:
        return stored == voice_hash(plan, job)
    info = voice.read_info(_part_dir(job, n))
    return info.get("engine") == "elevenlabs" and _voice_settings(plan["lang"], job)["engine"] == "elevenlabs"


def _keep_scores(path: Path, names: set[str]) -> None:
    if not path.exists():
        return
    try:
        data = common.load_json(path)
    except (OSError, ValueError):
        data = None
    kept = {k: v for k, v in data.items() if k in names} if isinstance(data, dict) else {}
    if kept:
        common.save_json(path, kept)
    else:
        path.unlink()


def invalidate(job: Path, n: int, keep_voice: bool = False, wanted: list[str] | None = None) -> None:
    part_dir = _part_dir(job, n)
    for path in [part_dir / name for name in ASSEMBLY_FILES]:
        path.unlink(missing_ok=True)
    if keep_voice:
        names = set(wanted or [])
        for path in part_dir.glob("seg_*"):
            if path.name.split(".")[0] not in names:
                if path.is_dir():
                    shutil.rmtree(path)
                else:
                    path.unlink(missing_ok=True)
        for name in SCORE_FILES:
            _keep_scores(part_dir / name, names)
    else:
        for path in list(part_dir.glob("seg_*")) + [part_dir / name for name in VOICE_FILES]:
            path.unlink(missing_ok=True)
    out = job / "out"
    render.keep_previous(job, n, out / f"partie-{n:02d}.mp4")
    (out / f"description-{n:02d}.txt").unlink(missing_ok=True)
    if n == 1:
        render.keep_previous(job, n, out / "video.mp4")
        (out / "description.txt").unlink(missing_ok=True)
    _unmark(job, [f"{step}-{n:02d}" for step in PART_STEPS])


def rendered_at(job: Path, plan: dict, n: int) -> float | None:
    path = render.mp4_path(job, plan, n)
    return path.stat().st_mtime if path.exists() else None


def _when(stamp: float, today: str, other: str) -> str:
    moment = time.localtime(stamp)
    clock = time.strftime("%H:%M", moment)
    if time.strftime("%Y-%m-%d", moment) == time.strftime("%Y-%m-%d"):
        return f"{today} {clock}"
    return f"{other} {time.strftime('%d/%m', moment)} à {clock}"


def freshness(job: Path, only: int | None = None) -> str:
    job = Path(job)
    plan = common.load_json(job / "plan.json")
    numbers = [p["n"] for p in plan["parts"] if only is None or p["n"] == only]
    single = len(plan["parts"]) == 1
    redone = [n for n in numbers if n in REDONE]
    kept = [n for n in numbers if n not in REDONE]
    label = lambda n: "vidéo" if single else f"partie {n}"
    if not redone:
        stamps = [rendered_at(job, plan, n) for n in numbers]
        stamps = [s for s in stamps if s is not None]
        when = _when(min(stamps), "de", "du") if stamps else "d'une date inconnue"
        return f"Version : AUCUNE nouvelle vidéo, celle-ci date {when} (rien n'a changé depuis)"
    pieces = []
    for n in redone:
        stamp = rendered_at(job, plan, n)
        pieces.append(f"{label(n)} refaite {_when(stamp, 'à', 'le')}" if stamp else f"{label(n)} refaite")
    for n in kept:
        stamp = rendered_at(job, plan, n)
        pieces.append(f"{label(n)} inchangée" + (f" (rendue {_when(stamp, 'à', 'le')})" if stamp else ""))
    return "Version : " + ", ".join(pieces)


def _clean_extra_outputs(job: Path, plan: dict) -> None:
    numbers = {p["n"] for p in plan["parts"]}
    keep = {render.mp4_path(job, plan, n).name for n in numbers}
    keep |= {render.description_path(job, plan, n).name for n in numbers}
    keep |= {render.cover_path(job, plan, n).name for n in numbers}
    out = job / "out"
    if out.is_dir():
        for pattern in ("video.mp4", "partie-*.mp4", "description*.txt", "cover*.png"):
            for path in out.glob(pattern):
                if path.name not in keep:
                    path.unlink()
    parts = job / "parts"
    if parts.is_dir():
        for path in parts.iterdir():
            if path.is_dir() and not (path.name.isdigit() and int(path.name) in numbers):
                shutil.rmtree(path)


def _done(job: Path, plan: dict, n: int, digest: str) -> bool:
    return (_stored_hash(job, n) == digest and _ok(_steps(job), f"render-{n:02d}")
            and render.mp4_path(job, plan, n).exists())


def produce(job: Path, only: int | None = None, pay: bool = False) -> list[Path]:
    job = Path(job)
    config.lock_final_voice(job)
    errors = plan_check.check_plan(job)
    if errors:
        raise common.IdeoError(f"plan.json contient {len(errors)} erreur(s) : lance check et corrige-les avant produce.")
    plan = common.load_json(job / "plan.json")
    parts = plan["parts"]
    if only is not None and not any(p["n"] == only for p in parts):
        raise common.IdeoError(f"partie {only} introuvable dans plan.json")
    _clean_extra_outputs(job, plan)
    REDONE.clear()
    ILLUSTRATIONS.update(generate_illustrations(job, plan, only))
    outputs = []
    for part in parts:
        n = part["n"]
        if only is not None and n != only:
            continue
        digest = part_hash(plan, part, job)
        if _done(job, plan, n, digest) and not voice.stale(job, n) and assemble.mix_current(job, n):
            progress(job, f"OK partie {n:02d} : déjà rendue, inchangée")
        else:
            if _stored_hash(job, n) != digest:
                keep = keeps_voice(job, plan, n)
                voice.guard_redo(job, n, pay, keep)
                invalidate(job, n, keep, voice.done_segments(job, plan, part))
                _part_dir(job, n).mkdir(parents=True, exist_ok=True)
                (_part_dir(job, n) / "plan.hash").write_text(digest, encoding="utf-8")
                (_part_dir(job, n) / "voice.hash").write_text(voice_hash(plan, job), encoding="utf-8")
            with suivi.etape(job, f"voice-{n:02d}"):
                voice.voice_part(job, n, pay=pay)
            with suivi.etape(job, f"assemble-{n:02d}"):
                assemble.assemble_part(job, n)
            with suivi.etape(job, f"timeline-{n:02d}"):
                timeline.build_timeline(job, n, len(parts))
            with suivi.etape(job, f"render-{n:02d}"):
                render.render_part(job, n)
            REDONE.add(n)
        render.write_description(job, n)
        with suivi.etape(job, f"cover-{n:02d}"):
            cover = render.write_cover(job, n)
        outputs += [render.mp4_path(job, plan, n), cover, render.description_path(job, plan, n)]
    with suivi.etape(job, "sources"):
        outputs.append(render.write_sources(job))
    return [p.resolve() for p in outputs]


def status(job: Path) -> str:
    job = Path(job)
    steps = _steps(job)
    failed = [f"{name} ({info.get('detail', '')})" for name, info in steps.items() if not info.get("ok")]
    note = f" ; dernier échec : {failed[-1]}" if failed else ""
    if not prepared(job):
        last = "fetch" if _ok(steps, "fetch") else "rien"
        return f"fait : {last} ; suivant : prepare <url>{note}"
    plan_path, md = job / "plan.json", job / "plan.md"
    if not plan_path.exists():
        return f"fait : prepare ; suivant : écris plan.json puis lance check{note}"
    if not md.exists() or md.stat().st_mtime < plan_path.stat().st_mtime:
        return f"fait : prepare ; suivant : check{note}"
    plan = common.load_json(plan_path)
    todo = [p["n"] for p in plan["parts"] if not _done(job, plan, p["n"], part_hash(plan, p, job))]
    if todo:
        return f"fait : check ; suivant : produce (partie {todo[0]}){note}"
    return f"fait : produce ; suivant : rien, tout est dans {(job / 'out').resolve()}{note}"


def _link(src: Path, dst: Path) -> None:
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


def deepen(job: Path) -> Path:
    job = Path(job)
    if not prepared(job):
        raise common.IdeoError(f"{job.name} n'est pas préparé : lance d'abord prepare <url>.")
    base = job.name[:11]
    k = 2
    while (job.parent / f"{base}-{k}").exists():
        k += 1
    new = job.parent / f"{base}-{k}"
    new.mkdir()
    for name in PREPARED_FILES:
        if (job / name).exists():
            shutil.copy2(job / name, new / name)
    for name in AUDIO_FILES:
        if (job / name).exists():
            _link(job / name, new / name)
    steps = _steps(job)
    common.save_json(new / "status.json", {"steps": {s: steps[s] for s in PREPARE_STEPS}})
    return new.resolve()
