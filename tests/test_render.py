import json
import math
import os
import shutil
import time
import wave
from pathlib import Path

import pytest

from ideo import common, render

INFO = {
    "id": "abcdefghijk",
    "title": "Pourquoi on oublie",
    "channel": "Chaîne Test",
    "webpage_url": "https://www.youtube.com/watch?v=abcdefghijk",
    "duration": 1800,
}


@pytest.fixture
def job_sources(job_with_plan):
    common.save_json(job_with_plan / "info.json", INFO)
    plan = common.load_json(job_with_plan / "plan.json")
    plan["parts"][0]["scenes"][1]["src"] = "12:30"
    common.save_json(job_with_plan / "plan.json", plan)
    return job_with_plan


def two_part_plan(job):
    plan = common.load_json(job / "plan.json")
    second = json.loads(json.dumps(plan["parts"][0]))
    second["n"] = 2
    second["title"] = "La suite"
    plan["parts"].append(second)
    common.save_json(job / "plan.json", plan)


def test_sources_links_use_seconds(job_sources):
    path = render.write_sources(job_sources)
    text = path.read_text()
    assert path == job_sources / "out" / "sources.md"
    assert "watch?v=abcdefghijk&t=750s" in text
    assert "watch?v=abcdefghijk&t=2s" in text
    assert "shape-diagram" in text
    assert "Scène 2" in text


def test_sources_one_section_per_part(job_sources):
    two_part_plan(job_sources)
    text = render.write_sources(job_sources).read_text()
    assert text.count("## Partie") == 2


def test_description_credits_quoted_voices_not_channel(job_sources):
    text = render.write_description(job_sources, 1)
    assert text == "L'oubli\n\nVoix citées : Ebbinghaus\n"
    assert "Chaîne Test" not in text and "youtube" not in text
    assert "#" not in text
    assert (job_sources / "out" / "description.txt").read_text() == text


def test_description_lists_unique_speakers_in_order(job_sources):
    plan = common.load_json(job_sources / "plan.json")
    scenes = plan["parts"][0]["scenes"]
    quote = scenes[4]
    scenes.append(dict(quote, props={"text": quote["props"]["text"], "speaker": "France Inter"}))
    scenes.append(dict(quote))
    scenes.append(dict(quote, props={"text": quote["props"]["text"], "speaker": ""}))
    common.save_json(job_sources / "plan.json", plan)
    assert render.write_description(job_sources, 1) == "L'oubli\n\nVoix citées : Ebbinghaus, France Inter\n"


def test_description_without_named_voice_is_title_only(job_sources):
    plan = common.load_json(job_sources / "plan.json")
    plan["parts"][0]["scenes"][4]["props"]["speaker"] = ""
    common.save_json(job_sources / "plan.json", plan)
    assert render.write_description(job_sources, 1) == "L'oubli\n"


def test_sources_never_print_channel(job_sources):
    assert "Chaîne Test" not in render.write_sources(job_sources).read_text()


def test_description_naming_with_several_parts(job_sources):
    two_part_plan(job_sources)
    render.write_description(job_sources, 2)
    assert (job_sources / "out" / "description-02.txt").read_text().startswith("La suite\n\n")
    assert not (job_sources / "out" / "description.txt").exists()


def prepare_render(job, frames=120):
    part_dir = job / "parts" / "01"
    part_dir.mkdir(parents=True, exist_ok=True)
    (part_dir / "part.wav").write_bytes(b"x")
    common.save_json(part_dir / "timeline.json", {"durationInFrames": frames})


def fake_run(calls):
    def run(cmd, log):
        calls.append(cmd)
        out = next(c for c in cmd if c.endswith(".mp4"))
        Path(out).write_bytes(b"mp4")

    return run


GOOD = {"width": 1080, "height": 1920, "fps": 30.0, "duration": 4.0, "video_codec": "h264", "has_audio": True}


def test_single_part_renders_video_mp4(job_sources, monkeypatch):
    calls = []
    prepare_render(job_sources, 120)
    monkeypatch.setattr(common, "run", fake_run(calls))
    monkeypatch.setattr(render, "probe_media", lambda p: dict(GOOD))
    out = render.render_part(job_sources, 1)
    assert out == job_sources / "out" / "video.mp4"
    cmd = calls[0]
    assert cmd[1:3] == ["--dir", str(render.REPO / "render")]
    assert cmd[3:7] == ["exec", "remotion", "render", "Short"]
    assert f"--public-dir={job_sources / 'parts' / '01'}" in cmd
    assert f"--props={job_sources / 'parts' / '01' / 'timeline.json'}" in cmd
    assert common.read_status(job_sources)["steps"]["render-01"]["ok"] is True


def test_several_parts_render_partie_mp4(job_sources, monkeypatch):
    two_part_plan(job_sources)
    prepare_render(job_sources, 120)
    monkeypatch.setattr(common, "run", fake_run([]))
    monkeypatch.setattr(render, "probe_media", lambda p: dict(GOOD))
    assert render.render_part(job_sources, 1) == job_sources / "out" / "partie-01.mp4"


def test_render_is_idempotent(job_sources, monkeypatch):
    calls = []
    prepare_render(job_sources, 120)
    monkeypatch.setattr(common, "run", fake_run(calls))
    monkeypatch.setattr(render, "probe_media", lambda p: dict(GOOD))
    render.render_part(job_sources, 1)
    render.render_part(job_sources, 1)
    assert len(calls) == 1
    timeline = job_sources / "parts" / "01" / "timeline.json"
    future = timeline.stat().st_mtime + 10
    os.utime(timeline, (future, future))
    render.render_part(job_sources, 1)
    assert len(calls) == 2


def test_render_is_redone_when_the_render_code_changed_since(job_sources, monkeypatch):
    calls = []
    prepare_render(job_sources, 120)
    monkeypatch.setattr(common, "run", fake_run(calls))
    monkeypatch.setattr(render, "probe_media", lambda p: dict(GOOD))
    render.render_part(job_sources, 1)
    render.render_part(job_sources, 1)
    assert len(calls) == 1
    monkeypatch.setattr(render, "_render_src_version", lambda: time.time() + 3600)
    render.render_part(job_sources, 1)
    assert len(calls) == 2


@pytest.mark.parametrize(
    "override, message",
    [
        ({"duration": 5.0}, "dure"),
        ({"has_audio": False}, "audio"),
        ({"video_codec": None, "width": None, "height": None}, "vidéo"),
        ({"width": 720, "height": 1280}, "720x1280"),
    ],
)
def test_render_fails_when_probe_rejects(job_sources, monkeypatch, override, message):
    prepare_render(job_sources, 120)
    monkeypatch.setattr(common, "run", fake_run([]))
    monkeypatch.setattr(render, "probe_media", lambda p: {**GOOD, **override})
    with pytest.raises(common.IdeoError, match=message):
        render.render_part(job_sources, 1)
    assert common.read_status(job_sources)["steps"]["render-01"]["ok"] is False


def test_render_requires_pnpm(job_sources, monkeypatch):
    prepare_render(job_sources, 120)
    monkeypatch.setattr(shutil, "which", lambda name: None)
    with pytest.raises(common.IdeoError, match="pnpm"):
        render.render_part(job_sources, 1)


def write_tone(path, seconds, rate=48000):
    n = int(rate * seconds)
    frames = b"".join(
        int(6000 * math.sin(2 * math.pi * 330 * i / rate)).to_bytes(2, "little", signed=True) for i in range(n)
    )
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(frames)


@pytest.fixture
def job_with_timeline_fixture(job_sources):
    part_dir = job_sources / "parts" / "01"
    part_dir.mkdir(parents=True, exist_ok=True)
    write_tone(part_dir / "part.wav", 4.0)
    words = [
        {"w": "Dis-moi", "from": 0, "to": 15},
        {"w": "pourquoi", "from": 15, "to": 30},
        {"w": "tu", "from": 30, "to": 40},
        {"w": "oublies", "from": 40, "to": 60},
    ]
    timeline = {
        "fps": 30, "width": 1080, "height": 1920, "durationInFrames": 120, "lang": "fr",
        "audio": "part.wav", "watermark": "@idevideos",
        "chapter": {"part": 1, "total": 1, "title": "L'oubli", "label": "Partie"},
        "segments": [
            {"kind": "hook", "from": 0, "to": 45, "props": {"text": "Dis-moi pourquoi tu oublies"}, "items": []},
            {"kind": "scene", "type": "shape-diagram", "from": 45, "to": 90, "props": {},
             "items": [{"el": "values.0", "at": 55}]},
            {"kind": "hook", "from": 90, "to": 120, "props": {"text": "Et toi, tu oublies quoi ?"}, "items": []},
        ],
        "captions": [{"words": words, "from": 0, "to": 60}],
    }
    common.save_json(part_dir / "timeline.json", timeline)
    return job_sources


@pytest.mark.slow
def test_render_fixture_part(job_with_timeline_fixture):
    job = job_with_timeline_fixture
    mp4 = render.render_part(job, 1)
    assert mp4 == job / "out" / "video.mp4"
    probe = render.probe_media(mp4)
    assert (probe["width"], probe["height"], probe["fps"]) == (1080, 1920, 30)
    assert abs(probe["duration"] - 4.0) < 0.1
    assert probe["has_audio"] is True
    assert (job / "logs" / "render-01.log").exists()


def test_real_duration_outside_bounds_is_flagged_in_progress_log(job_sources, monkeypatch):
    prepare_render(job_sources, 120)
    monkeypatch.setattr(common, "run", fake_run([]))
    monkeypatch.setattr(render, "probe_media", lambda p: dict(GOOD))
    render.render_part(job_sources, 1)
    log = (job_sources / "logs" / "progress.log").read_text(encoding="utf-8")
    assert "ATTENTION partie 01 : durée réelle 4.0 s, hors de 65 à 300 s" in log


def test_real_duration_inside_bounds_is_not_flagged(job_sources, monkeypatch):
    prepare_render(job_sources, 2700)
    monkeypatch.setattr(common, "run", fake_run([]))
    monkeypatch.setattr(render, "probe_media", lambda p: {**GOOD, "duration": 90.0})
    render.render_part(job_sources, 1)
    progress = job_sources / "logs" / "progress.log"
    assert not progress.exists() or "ATTENTION" not in progress.read_text(encoding="utf-8")


@pytest.mark.parametrize("lang,label", [("fr", "Voix citées : "), ("en", "Quoted voices: "), ("de", "Zitierte Stimmen: ")])
def test_description_voices_label_follows_the_language(job_sources, lang, label):
    plan = common.load_json(job_sources / "plan.json")
    plan["lang"] = lang
    common.save_json(job_sources / "plan.json", plan)
    assert render.write_description(job_sources, 1) == f"L'oubli\n\n{label}Ebbinghaus\n"


def fake_still(calls):
    def run(cmd, log):
        calls.append(cmd)
        out = next(c for c in cmd if c.endswith(".png"))
        Path(out).write_bytes(b"png")

    return run


def test_cover_props_take_title_part_and_mood(job_sources):
    plan = common.load_json(job_sources / "plan.json")
    plan["mood"] = "dark"
    common.save_json(job_sources / "plan.json", plan)
    props = render.cover_props(plan, plan["parts"][0])
    assert props["title"] == plan["parts"][0]["title"]
    assert not {"hook", "picto", "look"} & set(props)
    assert "watermark" not in props
    assert props["mood"] == "dark"
    assert props["part"] == 1 and props["total"] == 1


def test_last_part_cover_says_final_part(job_sources):
    plan = common.load_json(job_sources / "plan.json")
    first = plan["parts"][0]
    plan["parts"] = [{**first, "n": n} for n in (1, 2, 3)]
    plan["lang"] = "fr"
    assert render.cover_props(plan, plan["parts"][2])["finalTag"] == "Partie finale"
    assert "finalTag" not in render.cover_props(plan, plan["parts"][1])
    plan["parts"] = plan["parts"][:1]
    assert "finalTag" not in render.cover_props(plan, plan["parts"][0])


def store_photo(job, person, image="photo.jpg"):
    common.save_json(job / Path(image).with_suffix(".json").name, {"person": person, "extension": Path(image).suffix[1:]})
    (job / image).write_bytes(b"jpg")


def person_card(name, photo=True):
    props = {"name": name, "role": "savant"}
    if photo:
        props["photo"] = True
    return {"type": "person-card", "say": "x", "props": props}


def test_cover_shows_the_photo_of_the_main_person(job_sources):
    store_photo(job_sources, "Hermann Ebbinghaus")
    plan = common.load_json(job_sources / "plan.json")
    plan["parts"][0]["scenes"].append(person_card("Hermann Ebbinghaus"))
    props = render.cover_props(plan, plan["parts"][0], job_sources)
    assert props["photo"] == "photo.jpg"
    assert "photo" not in render.cover_props(plan, plan["parts"][0])


def test_cover_takes_the_image_named_by_cover_before_the_person(job_sources):
    store_photo(job_sources, "Hermann Ebbinghaus")
    common.save_json(job_sources / "photo-img-brain.json", {"kind": "image", "person": "human brain", "extension": "jpg"})
    (job_sources / "photo-img-brain.jpg").write_bytes(b"jpg")
    plan = common.load_json(job_sources / "plan.json")
    part = plan["parts"][0]
    part["scenes"].append(person_card("Hermann Ebbinghaus"))
    part["cover"] = "human brain"
    assert render.cover_props(plan, part, job_sources)["photo"] == "photo-img-brain.jpg"
    part["cover"] = "unknown query"
    assert render.cover_props(plan, part, job_sources)["photo"] == "photo.jpg"


def test_every_part_of_a_series_shares_the_cover_photo_of_the_first_part(job_sources):
    store_photo(job_sources, "Hermann Ebbinghaus", "photo-hermann-ebbinghaus.jpg")
    store_photo(job_sources, "Sylvain Durif", "photo-sylvain-durif.jpg")
    plan = common.load_json(job_sources / "plan.json")
    first = plan["parts"][0]
    first["scenes"].append(person_card("Hermann Ebbinghaus"))
    second = {**first, "n": 2, "scenes": [person_card("Sylvain Durif")]}
    plan["parts"].append(second)
    for part in plan["parts"]:
        props = render.cover_props(plan, part, job_sources)
        assert props["photo"] == "photo-hermann-ebbinghaus.jpg"
        assert props["total"] == 2


def test_cover_has_no_photo_without_a_photo_card_or_a_stored_photo(job_sources):
    plan = common.load_json(job_sources / "plan.json")
    plan["parts"][0]["scenes"].append(person_card("Hermann Ebbinghaus", photo=False))
    assert "photo" not in render.cover_props(plan, plan["parts"][0], job_sources)
    plan["parts"][0]["scenes"].append(person_card("Hermann Ebbinghaus"))
    assert "photo" not in render.cover_props(plan, plan["parts"][0], job_sources)


def test_cover_props_never_send_a_drawn_look(job_sources):
    plan = common.load_json(job_sources / "plan.json")
    plan["parts"][0]["scenes"].append(person_card("Hermann Ebbinghaus", photo=False))
    props = render.cover_props(plan, plan["parts"][0], job_sources)
    assert "photo" not in props and "look" not in props


def test_cover_takes_the_first_person_who_has_a_photo(job_sources):
    store_photo(job_sources, "Hermann Ebbinghaus")
    store_photo(job_sources, "Marie Curie", "photo-marie-curie.jpg")
    plan = common.load_json(job_sources / "plan.json")
    plan["parts"][0]["scenes"] += [person_card("Marie Curie"), person_card("Hermann Ebbinghaus")]
    assert render.cover_props(plan, plan["parts"][0], job_sources)["photo"] == "photo-marie-curie.jpg"


def test_cover_still_can_read_the_photo_from_the_part_folder(job_sources, monkeypatch):
    store_photo(job_sources, "Hermann Ebbinghaus")
    plan = common.load_json(job_sources / "plan.json")
    plan["parts"][0]["scenes"].append(person_card("Hermann Ebbinghaus"))
    common.save_json(job_sources / "plan.json", plan)
    calls = []
    monkeypatch.setattr(common, "run", fake_still(calls))
    render.write_cover(job_sources, 1)
    part_dir = job_sources / "parts" / "01"
    assert common.load_json(part_dir / "cover.json")["photo"] == "photo.jpg"
    assert (part_dir / "photo.jpg").read_bytes() == b"jpg"
    assert f"--public-dir={part_dir}" in calls[0]


def test_cover_renders_a_still_of_the_cover_composition(job_sources, monkeypatch):
    calls = []
    monkeypatch.setattr(common, "run", fake_still(calls))
    out = render.write_cover(job_sources, 1)
    assert out == job_sources / "out" / "cover.png" and out.read_bytes() == b"png"
    cmd = calls[0]
    assert cmd[3:7] == ["exec", "remotion", "still", "Cover"]
    assert f"--props={job_sources / 'parts' / '01' / 'cover.json'}" in cmd
    assert f"--frame={render.COVER_FRAME}" in cmd


def test_cover_is_not_rendered_again_when_nothing_changed(job_sources, monkeypatch):
    calls = []
    monkeypatch.setattr(common, "run", fake_still(calls))
    render.write_cover(job_sources, 1)
    render.write_cover(job_sources, 1)
    assert len(calls) == 1
    plan = common.load_json(job_sources / "plan.json")
    plan["parts"][0]["title"] = "Un autre titre"
    common.save_json(job_sources / "plan.json", plan)
    render.write_cover(job_sources, 1)
    assert len(calls) == 2


def test_cover_is_rendered_again_when_the_render_code_changed_since(job_sources, monkeypatch):
    calls = []
    monkeypatch.setattr(common, "run", fake_still(calls))
    render.write_cover(job_sources, 1)
    assert len(calls) == 1
    monkeypatch.setattr(render, "_render_src_version", lambda: time.time() + 3600)
    render.write_cover(job_sources, 1)
    assert len(calls) == 2


def test_several_parts_get_one_cover_each(job_sources, monkeypatch):
    two_part_plan(job_sources)
    monkeypatch.setattr(common, "run", fake_still([]))
    assert render.write_cover(job_sources, 2) == job_sources / "out" / "cover-02.png"
    props = common.load_json(job_sources / "parts" / "02" / "cover.json")
    assert props["part"] == 2 and props["total"] == 2 and props["title"] == "La suite"


def test_cover_without_output_is_an_error(job_sources, monkeypatch):
    monkeypatch.setattr(common, "run", lambda cmd, log: None)
    with pytest.raises(common.IdeoError, match="couverture"):
        render.write_cover(job_sources, 1)


def test_cover_photo_prefers_the_person_named_by_the_hook(job_sources):
    store_photo(job_sources, "Nathalie Arthaud", "photo-nathalie.jpg")
    store_photo(job_sources, "Sylvain Durif", "photo-sylvain.jpg")
    part = {"hook": "Le Christ cosmique veut devenir président", "scenes": [
        {"type": "person-card", "props": {"name": "Nathalie Arthaud", "role": "Lutte ouvrière", "photo": True}},
        {"type": "person-card", "props": {"name": "Sylvain Durif", "role": "Se dit « Christ cosmique »", "photo": True}},
    ]}
    assert render.cover_photo(job_sources, part) == "photo-sylvain.jpg"


def test_cover_photo_keeps_the_first_card_when_the_hook_names_nobody(job_sources):
    store_photo(job_sources, "Nathalie Arthaud", "photo-nathalie.jpg")
    store_photo(job_sources, "Sylvain Durif", "photo-sylvain.jpg")
    part = {"hook": "Pourquoi tant de candidats ?", "scenes": [
        {"type": "person-card", "props": {"name": "Nathalie Arthaud", "photo": True}},
        {"type": "person-card", "props": {"name": "Sylvain Durif", "photo": True}},
    ]}
    assert render.cover_photo(job_sources, part) == "photo-nathalie.jpg"


def test_cover_props_recopie_accent(job_sources):
    plan = common.load_json(job_sources / "plan.json")
    plan["parts"][0]["accent"] = "peur"
    props = render.cover_props(plan, plan["parts"][0])
    assert props["accent"] == "peur"
    plan["parts"][0].pop("accent")
    assert "accent" not in render.cover_props(plan, plan["parts"][0])


def test_orphan_render_browsers_are_found_by_their_parent():
    shell = str(render.REPO / "render" / "node_modules" / ".remotion" / "chrome-headless-shell" / "x" / "chrome-headless-shell")
    testing = str(render.REPO / "render" / "node_modules" / ".remotion" / "chrome-for-testing" / "x" / "Google Chrome for Testing")
    listing = "\n".join([
        f"  101     1 {shell} about:blank",
        f"  102   101 {shell} --type=renderer",
        f"  201   900 {shell} about:blank",
        "  301     1 /usr/bin/other",
        f"  401     1 {testing} --headless",
        f"  402   401 {testing} --type=renderer",
    ])
    assert render.orphan_browsers(listing) == [101, 401]


def still_tiles(*frames):
    import numpy as np

    return np.array([np.full(render.TILES, v, dtype=np.int16) for v in frames])


def test_a_lone_frame_unlike_both_neighbours_is_suspect():
    tiles = still_tiles(40, 40, 40, 40, 40, 40)
    tiles[3][2][1] = 200
    assert render.isolated_frames(tiles) == [3]


def test_a_cut_a_fade_and_a_steady_shot_are_not_suspect():
    assert render.isolated_frames(still_tiles(40, 40, 40, 120, 120, 120)) == []
    assert render.isolated_frames(still_tiles(10, 20, 30, 40, 50, 60)) == []
    assert render.isolated_frames(still_tiles(40, 40, 40, 40)) == []


def repair_setup(tmp_path, monkeypatch, video, alone):
    out = tmp_path / "video.mp4"
    out.write_bytes(b"mp4")
    spliced = []
    stills = {}

    def tiles(path):
        return alone if Path(path).suffix == ".png" else video

    def render_stills(timeline, public_dir, frames, out_dir, log):
        stills["frames"] = list(frames)
        made = {}
        for k in frames:
            made[k] = Path(out_dir) / f"f{k:05d}.png"
            made[k].write_bytes(b"png")
        return made

    monkeypatch.setattr(render, "frame_tiles", tiles)
    monkeypatch.setattr(render, "render_stills", render_stills)
    monkeypatch.setattr(render, "splice_frames", lambda video, fixed, log: spliced.append(sorted(fixed)))
    return out, spliced, stills


def test_a_broken_frame_is_rendered_again_alone_and_swapped_in(tmp_path, monkeypatch):
    video = still_tiles(40, 40, 40, 40, 40)
    video[2][0][0] = 0
    video[2][4][3] = 0
    out, spliced, stills = repair_setup(tmp_path, monkeypatch, video, still_tiles(40))
    fixed = render.repair_frames(tmp_path / "timeline.json", tmp_path, out, tmp_path / "render.log")
    assert stills["frames"] == [2]
    assert spliced == [[2]]
    assert fixed == [2]


def test_a_flash_that_renders_the_same_alone_is_kept(tmp_path, monkeypatch):
    video = still_tiles(40, 40, 230, 40, 40)
    out, spliced, _ = repair_setup(tmp_path, monkeypatch, video, still_tiles(230))
    assert render.repair_frames(tmp_path / "timeline.json", tmp_path, out, tmp_path / "render.log") == []
    assert spliced == []


def test_a_clean_render_asks_for_no_still(tmp_path, monkeypatch):
    out, spliced, stills = repair_setup(tmp_path, monkeypatch, still_tiles(40, 40, 40, 40), still_tiles(40))
    assert render.repair_frames(tmp_path / "timeline.json", tmp_path, out, tmp_path / "render.log") == []
    assert stills == {} and spliced == []


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="ffmpeg absent")
def test_splice_puts_the_still_on_its_frame_only_and_keeps_the_sound(tmp_path):
    import subprocess

    video = tmp_path / "video.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=gray:s=1080x1920:r=30:d=0.3",
                    "-f", "lavfi", "-i", "sine=f=440:d=0.3", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-shortest", str(video)], check=True)
    still = tmp_path / "f00004.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=white:s=1080x1920",
                    "-frames:v", "1", str(still)], check=True)
    before = render.frame_tiles(video)
    render.splice_frames(video, {4: still}, tmp_path / "splice.log")
    after = render.frame_tiles(video)
    assert len(after) == len(before) == 9
    assert after[4].min() > before[4].max() + 50
    assert abs(int(after[3].mean()) - int(before[3].mean())) < 4
    assert abs(int(after[5].mean()) - int(before[5].mean())) < 4
    assert render.probe_media(video)["has_audio"] is True


def test_long_renders_use_fewer_browsers_and_a_longer_timeout():
    assert "--concurrency=2" in render.render_limits(7800)
    assert "--timeout=120000" in render.render_limits(7800)
    assert not any(a.startswith("--concurrency") for a in render.render_limits(2000))


def splice_timeline(lengths):
    segments, cursor = [], 0
    for length in lengths:
        segments.append({"kind": "scene", "type": "image", "from": cursor, "to": cursor + length, "props": {"query": "pont"}})
        cursor += length
    return {"durationInFrames": cursor, "segments": segments, "captions": []}


def splice_job(job, monkeypatch, calls, lengths=(200, 220, 200, 200), same_pictures=True):
    part_dir = job / "parts" / "01"
    part_dir.mkdir(parents=True, exist_ok=True)
    (part_dir / "part.wav").write_bytes(b"x")
    common.save_json(part_dir / "timeline.json", splice_timeline(lengths))
    kept = job / "rendus"
    kept.mkdir()
    (kept / "01.mp4").write_bytes(b"avant")
    common.save_json(kept / "01.json", {"timeline": splice_timeline([200, 200, 200, 200]), "assets": {}, "size": 5})

    def run(cmd, log):
        calls.append(cmd)
        for arg in cmd:
            if arg.endswith((".mp4", ".wav")) and not Path(arg).exists():
                Path(arg).write_bytes(b"x")

    def probe(path):
        frames = 800 if Path(path).parent.name == "rendus" else sum(lengths)
        return {**GOOD, "duration": frames / 30}

    monkeypatch.setattr(common, "run", run)
    monkeypatch.setattr(render, "probe_media", probe)
    monkeypatch.setattr(render, "close_orphan_browsers", lambda: None)
    monkeypatch.setattr(render, "_matches", lambda *a: same_pictures)
    return kept


def full_renders(job, calls):
    return [c for c in calls if "remotion" in c and str(job / "out" / "video.mp4") in c]


def test_a_changed_scene_is_rendered_alone_and_spliced_into_the_previous_video(job_sources, monkeypatch):
    calls = []
    kept = splice_job(job_sources, monkeypatch, calls)
    out = render.render_part(job_sources, 1)
    assert out.exists() and full_renders(job_sources, calls) == []
    assert [a for c in calls for a in c if a.startswith("--frames=")] == ["--frames=170-457"]
    assert any(c[0] == "ffmpeg" and str(kept / "01.mp4") in c for c in calls)
    assert not (kept / "01.mp4").exists()
    saved = common.load_json(kept / "01.json")
    assert saved["timeline"]["durationInFrames"] == 820 and saved["size"] == out.stat().st_size
    assert "partiel" in common.read_status(job_sources)["steps"]["render-01"]["detail"]


def test_a_sound_only_change_keeps_every_picture(job_sources, monkeypatch):
    calls = []
    splice_job(job_sources, monkeypatch, calls, lengths=(200, 200, 200, 200))
    render.render_part(job_sources, 1)
    assert [a for c in calls for a in c if a.startswith("--frames=")] == []
    join = next(c for c in calls if c[0] == "ffmpeg")
    assert join[join.index("-c:v") + 1] == "copy"


def test_a_splice_whose_pictures_differ_is_rendered_again_in_full(job_sources, monkeypatch):
    calls = []
    splice_job(job_sources, monkeypatch, calls, same_pictures=False)
    render.render_part(job_sources, 1)
    assert len(full_renders(job_sources, calls)) == 1


def test_too_many_changed_pictures_go_straight_to_a_full_render(job_sources, monkeypatch):
    calls = []
    splice_job(job_sources, monkeypatch, calls, lengths=(210, 220, 230, 200))
    render.render_part(job_sources, 1)
    assert len(full_renders(job_sources, calls)) == 1
    assert [a for c in calls for a in c if a.startswith("--frames=")] == []


def test_a_previous_video_older_than_the_render_code_is_not_spliced(job_sources, monkeypatch):
    calls = []
    splice_job(job_sources, monkeypatch, calls)
    monkeypatch.setattr(render, "_render_src_version", lambda: time.time() + 3600)
    render.render_part(job_sources, 1)
    assert len(full_renders(job_sources, calls)) == 1


def test_the_previous_video_is_kept_only_with_its_own_timeline(tmp_path):
    video = tmp_path / "out" / "video.mp4"
    video.parent.mkdir()
    video.write_bytes(b"v")
    render.keep_previous(tmp_path, 1, video)
    assert not video.exists() and not (tmp_path / "rendus" / "01.mp4").exists()
    (tmp_path / "rendus").mkdir()
    common.save_json(tmp_path / "rendus" / "01.json", {"timeline": {}, "assets": {}, "size": 9})
    video.write_bytes(b"v")
    render.keep_previous(tmp_path, 1, video)
    assert not video.exists() and not (tmp_path / "rendus" / "01.mp4").exists()
    common.save_json(tmp_path / "rendus" / "01.json", {"timeline": {}, "assets": {}, "size": 1})
    video.write_bytes(b"v")
    render.keep_previous(tmp_path, 1, video)
    assert not video.exists() and (tmp_path / "rendus" / "01.mp4").read_bytes() == b"v"


def test_a_photo_replaced_under_the_same_name_is_rendered_again(job_sources, monkeypatch):
    calls = []
    kept = splice_job(job_sources, monkeypatch, calls, lengths=(200, 200, 200, 200))
    part_dir = job_sources / "parts" / "01"
    for path in (part_dir / "timeline.json", kept / "01.json"):
        data = common.load_json(path)
        timeline = data.get("timeline", data)
        timeline["segments"][2]["props"] = {"image": "photo-img-pont.jpg"}
        if "timeline" in data:
            data["assets"] = {"photo-img-pont.jpg": "ancienne"}
        common.save_json(path, data)
    (part_dir / "photo-img-pont.jpg").write_bytes(b"nouvelle photo")
    render.render_part(job_sources, 1)
    assert [a for c in calls for a in c if a.startswith("--frames=")] == ["--frames=370-637"]
    assert common.load_json(kept / "01.json")["assets"]["photo-img-pont.jpg"] != "ancienne"


def test_any_failure_of_the_splice_falls_back_to_a_full_render(job_sources, monkeypatch):
    calls = []
    kept = splice_job(job_sources, monkeypatch, calls)
    (kept / "01.json").write_text("{pas du json", encoding="utf-8")
    render.render_part(job_sources, 1)
    assert len(full_renders(job_sources, calls)) == 1

    def boom(*a):
        raise KeyError("from")

    monkeypatch.setattr(render, "render_spliced", boom)
    (job_sources / "out" / "video.mp4").unlink()
    render.render_part(job_sources, 1)
    assert len(full_renders(job_sources, calls)) == 2


def test_the_checked_pictures_sit_on_both_sides_of_every_seam():
    parts = [("old", 0, 170), ("new", 170, 458), ("old", 438, 800)]
    assert render.check_frames(parts) == [167, 460, 639]


def test_glitched_frames_of_a_splice_are_repaired_like_a_full_render(job_sources, monkeypatch):
    calls = []
    splice_job(job_sources, monkeypatch, calls)
    monkeypatch.setattr(render, "repair_frames", lambda timeline, public_dir, out, log: [12])
    render.render_part(job_sources, 1)
    assert "1 image(s) ratée(s) refaite(s)" in common.read_status(job_sources)["steps"]["render-01"]["detail"]


def test_a_splice_counts_how_many_times_the_kept_pictures_were_encoded_again(job_sources, monkeypatch):
    calls = []
    kept = splice_job(job_sources, monkeypatch, calls)
    render.render_part(job_sources, 1)
    assert common.load_json(kept / "01.json")["splices"] == 1


def test_a_sound_only_splice_copies_the_pictures_and_is_not_counted(job_sources, monkeypatch):
    calls = []
    kept = splice_job(job_sources, monkeypatch, calls, lengths=(200, 200, 200, 200))
    render.render_part(job_sources, 1)
    assert common.load_json(kept / "01.json")["splices"] == 0


def test_after_three_splices_the_next_render_is_full_and_the_count_starts_again(job_sources, monkeypatch):
    calls = []
    kept = splice_job(job_sources, monkeypatch, calls)
    saved = common.load_json(kept / "01.json")
    common.save_json(kept / "01.json", {**saved, "splices": 3})
    render.render_part(job_sources, 1)
    assert len(full_renders(job_sources, calls)) == 1
    assert [a for c in calls for a in c if a.startswith("--frames=")] == []
    assert common.load_json(kept / "01.json")["splices"] == 0


def test_cover_is_rendered_again_when_its_photo_changed_under_the_same_name(job_sources, monkeypatch):
    calls = []
    monkeypatch.setattr(common, "run", fake_still(calls))
    store_photo(job_sources, "Ada Lovelace")
    plan = common.load_json(job_sources / "plan.json")
    plan["parts"][0]["scenes"][0] = {**plan["parts"][0]["scenes"][0], **person_card("Ada Lovelace")}
    common.save_json(job_sources / "plan.json", plan)
    render.write_cover(job_sources, 1)
    render.write_cover(job_sources, 1)
    assert len(calls) == 1
    (job_sources / "photo.jpg").write_bytes(b"une autre photo")
    render.write_cover(job_sources, 1)
    assert len(calls) == 2
