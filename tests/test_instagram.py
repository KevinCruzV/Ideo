import json
import wave

import numpy as np
import pytest

from ideo import cli, common, config, instagram


def _names(count: int, outro: bool = False) -> list[str]:
    names = ["seg_00_hook"] + [f"seg_{i:02d}" for i in range(1, count + 1)]
    return names + (["seg_99_outro"] if outro else [])


def _scenes(count: int, **overrides) -> dict:
    scenes = {f"seg_{i:02d}": {"type": "image", "say": f"Phrase numéro {i}."} for i in range(1, count + 1)}
    for name, extra in overrides.items():
        scenes[name] = {**scenes[name], **extra}
    return scenes


def test_cut_goes_to_the_scene_boundary_nearest_the_middle():
    starts = [0, 100, 200, 300, 450, 520, 700]
    names = _names(6)
    (k,) = instagram.choose_cuts(starts, instagram.boundaries(names, _scenes(6)), 900, 2, 0, 0)
    assert starts[k] == 450


def test_cut_balances_the_parts_with_the_end_cards_they_gain():
    starts = [0, 100, 200, 300, 400, 500, 600]
    names = _names(6)
    candidates = instagram.boundaries(names, _scenes(6))
    assert starts[instagram.choose_cuts(starts, candidates, 800, 2, 0, 0)[0]] == 400
    assert starts[instagram.choose_cuts(starts, candidates, 800, 2, 0, 200)[0]] == 500


def test_cut_never_leaves_the_hook_alone_nor_separates_the_closing_question():
    names = _names(2, outro=True)
    assert instagram.boundaries(names, _scenes(2)) == [2]
    assert 1 not in instagram.boundaries(_names(5), _scenes(5))


def test_cut_never_falls_in_the_middle_of_a_sentence():
    scenes = _scenes(4, seg_02={"say": "Et pendant ce temps,"}, seg_03={"say": "il signe le contrat :"})
    assert instagram.boundaries(_names(4), scenes) == [2]


def test_sentence_ends_after_closing_quotes_and_ellipsis():
    assert instagram.ends_sentence("Il a dit « non. »")
    assert instagram.ends_sentence("Et puis…")
    assert instagram.ends_sentence("Pourquoi ? ")
    assert not instagram.ends_sentence("Il a dit « non »,")
    assert not instagram.ends_sentence("")


def test_cut_stays_out_of_a_run_of_tense_scenes():
    scenes = _scenes(5, seg_02={"tension": True}, seg_03={"tension": True}, seg_04={"tension": True})
    assert instagram.boundaries(_names(5), scenes) == [2, 5]


def test_balanced_cut_gives_the_shortest_longer_part():
    starts = [0, 100, 395, 600]
    sizes = {k: max(instagram.part_lengths(starts, (k,), 800, 30, 0)) for k in (2, 3)}
    assert instagram.choose_cuts(starts, [2, 3], 800, 2, 30, 0) == (min(sizes, key=sizes.get),)


def test_cut_goes_after_a_cliffhanger_scene_when_the_parts_fit():
    starts = [0, 100, 200, 300, 400, 500, 600]
    names = _names(6)
    scenes = _scenes(6, seg_02={"suite": True})
    found = instagram.boundaries(names, scenes)
    cliffs = instagram.cliffhangers(names, scenes, found)
    assert cliffs == [3]
    ks, on_cliffs = instagram.pick_cuts(starts, found, cliffs, 800, 600, 0, 0)
    assert ks == (3,) and on_cliffs is True
    ks, on_cliffs = instagram.pick_cuts(starts, found, cliffs, 800, 450, 0, 0)
    assert ks == (4,) and on_cliffs is False
    ks, on_cliffs = instagram.pick_cuts(starts, found, [], 800, 600, 0, 0)
    assert ks == (4,) and on_cliffs is False


def test_cut_returns_nothing_without_a_sentence_boundary():
    assert instagram.choose_cuts([0, 100, 400, 500], [], 900, 2, 0, 0) is None
    assert instagram.choose_parts([0, 100, 400, 500], [], 900, 300, 0, 0) is None


def test_slice_shifts_every_frame_and_keeps_the_props():
    timeline = {
        "durationInFrames": 400,
        "segments": [
            {"kind": "hook", "from": 0, "to": 100, "props": {"text": "a"}, "items": []},
            {"kind": "scene", "type": "image", "from": 100, "to": 250, "props": {"image": "x.jpg", "frame": "plein"},
             "items": [{"el": "e", "at": 120}], "beats": [130], "clicks": [140, 160],
             "audio": {"kind": "quote", "from": 150, "to": 200, "levels": [0.1]}},
            {"kind": "scene", "type": "quote", "from": 250, "to": 400, "props": {}, "items": []},
        ],
        "captions": [
            {"words": [{"w": "a", "from": 2, "to": 50}], "from": 2, "to": 50},
            {"words": [{"w": "b", "from": 105, "to": 140}], "from": 105, "to": 140},
            {"words": [{"w": "c", "from": 260, "to": 300}], "from": 260, "to": 300},
        ],
    }
    second = instagram.slice_timeline(timeline, 100, 400, 330)
    assert [s["from"] for s in second["segments"]] == [0, 150]
    assert second["segments"][-1]["to"] == 330
    moved = second["segments"][0]
    assert moved["items"] == [{"el": "e", "at": 20}]
    assert moved["beats"] == [30] and moved["clicks"] == [40, 60]
    assert (moved["audio"]["from"], moved["audio"]["to"]) == (50, 100)
    assert moved["props"] == timeline["segments"][1]["props"]
    assert [g["from"] for g in second["captions"]] == [5, 160]
    assert second["captions"][0]["words"][0] == {"w": "b", "from": 5, "to": 40}
    first = instagram.slice_timeline(timeline, 0, 250, 300)
    assert len(first["segments"]) == 2 and first["segments"][-1]["to"] == 300
    assert [g["from"] for g in first["captions"]] == [2, 105]
    assert timeline["segments"][1]["from"] == 100


def test_reels_keep_the_plain_tail():
    assert instagram.TAIL_FRAMES == round(instagram.assemble.TAIL * instagram.FPS)


def test_audio_of_part_one_fades_after_the_last_word_and_part_two_starts_at_the_cut():
    samples = np.full(instagram.RATE * 4, 1000.0, dtype=np.float32)
    head = instagram.first_audio(samples, 60, 1.5, 90)
    assert len(head) == 3 * instagram.RATE
    assert head[int(1.4 * instagram.RATE)] == 1000.0
    assert head[int(1.99 * instagram.RATE)] < 100
    assert not head[2 * instagram.RATE:].any()
    tail = instagram.last_audio(samples, 60, 75)
    assert len(tail) == int(2.5 * instagram.RATE)
    assert tail[0] == 0.0 and tail[instagram.RATE] == 1000.0
    assert not tail[2 * instagram.RATE:].any()


def test_reel_limit_comes_from_config(tmp_path):
    root = common._root()
    (root / "config.json").write_text(json.dumps({"instagram_max_seconds": 90}), encoding="utf-8")
    assert config.instagram_max_seconds() == 90
    (root / "config.json").write_text(json.dumps({"instagram_max_seconds": "trois minutes"}), encoding="utf-8")
    with pytest.raises(common.IdeoError):
        config.instagram_max_seconds()
    (root / "config.json").write_text("{}", encoding="utf-8")
    assert config.instagram_max_seconds() is None


def _rendered_job(tmp_path, frames: int) -> tuple:
    job = tmp_path / "job"
    part_dir = job / "parts" / "01"
    part_dir.mkdir(parents=True)
    (job / "out").mkdir()
    scenes = [{"type": "image", "say": f"Phrase {i}.", "src": "0:00", "props": {}} for i in range(1, 20)]
    plan = {"lang": "fr", "parts": [{"n": 1, "title": "Titre", "hook": "Accroche.", "scenes": scenes}]}
    common.save_json(job / "plan.json", plan)
    starts = [0] + [120 + i * (frames - 120) // 19 for i in range(19)]
    segments = [{"kind": "hook", "from": 0, "to": starts[1], "props": {}, "items": []}]
    segments += [{"kind": "scene", "type": "image", "from": a, "to": b, "props": {}, "items": []}
                 for a, b in zip(starts[1:], starts[2:] + [frames])]
    common.save_json(part_dir / "timeline.json", {
        "fps": 30, "width": 1080, "height": 1920, "durationInFrames": frames, "lang": "fr", "audio": "part.wav",
        "watermark": common.WATERMARK, "endCard": {"text": "Abonnez-vous", "accent": "vous"},
        "chapter": {"part": 1, "total": 1, "title": "Titre", "label": "Partie"}, "segments": segments,
        "captions": [{"words": [{"w": "Accroche.", "from": 2, "to": 100}], "from": 2, "to": 100}]})
    names = ["seg_00_hook"] + [f"seg_{i:02d}" for i in range(1, 20)]
    offsets = [{"seg": n, "start": s / 30, "end": s / 30 + 1.0, "clip": None} for n, s in zip(names, starts)]
    offsets[-1]["end"] = frames / 30
    common.save_json(part_dir / "offsets.json", offsets)
    with wave.open(str(part_dir / "part.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(instagram.RATE)
        w.writeframes(np.zeros(int(frames / 30 * instagram.RATE), dtype="<i2").tobytes())
    (job / "out" / "video.mp4").write_bytes(b"")
    return job, part_dir


def test_short_video_becomes_one_reel_with_the_instagram_signature(tmp_path, monkeypatch):
    (common._root() / "config.json").write_text(json.dumps({"instagram_max_seconds": 180}), encoding="utf-8")
    job, part_dir = _rendered_job(tmp_path, 150 * 30)
    (job / "out" / "instagram-2.mp4").write_bytes(b"old")
    rendered = {}

    def fake_short(timeline, public_dir, out, log):
        rendered[out.name] = common.load_json(timeline)
        out.write_bytes(b"mp4")
        return {}

    monkeypatch.setattr(instagram.render, "render_short", fake_short)
    made, note = instagram.run(job)
    assert [p.name for p in made] == ["instagram-1.mp4"]
    tiktok = common.load_json(part_dir / "timeline.json")
    assert rendered["instagram-1.mp4"] == {**tiktok, "watermark": common.WATERMARK_INSTAGRAM}
    assert "un seul Reel" in note and common.WATERMARK_INSTAGRAM in note
    assert not (job / "out" / "instagram-2.mp4").exists()
    rendered.clear()
    instagram.run(job)
    assert rendered == {}


def test_a_video_just_over_the_limit_becomes_one_faster_reel(tmp_path, monkeypatch):
    (common._root() / "config.json").write_text(json.dumps({"instagram_max_seconds": 180}), encoding="utf-8")
    job, part_dir = _rendered_job(tmp_path, 5572)
    (job / "out" / "instagram-2.mp4").write_bytes(b"old")
    rendered, sped = [], []

    def fake_short(timeline, public_dir, out, log):
        rendered.append(out.name)
        out.write_bytes(b"mp4")
        return {}

    monkeypatch.setattr(instagram.render, "render_short", fake_short)
    monkeypatch.setattr(instagram, "speed_up", lambda video, speed, log: sped.append((video.name, speed)))
    made, note = instagram.run(job)
    assert [p.name for p in made] == ["instagram-1.mp4"]
    assert rendered == ["instagram-1.mp4"] and sped == [("instagram-1.mp4", 1.04)]
    assert "accéléré de 4 %" in note and "un seul Reel" in note
    assert not (job / "out" / "instagram-2.mp4").exists()
    rendered.clear()
    instagram.run(job)
    assert rendered == [] and len(sped) == 1


def test_a_video_far_over_the_limit_is_still_cut_in_parts(tmp_path):
    (common._root() / "config.json").write_text(json.dumps({"instagram_max_seconds": 180}), encoding="utf-8")
    job, _ = _rendered_job(tmp_path, 200 * 30)
    cut = instagram.plan_cut(job)
    assert "short" not in cut and len(cut["frames"]) == 2


def test_the_reel_speed_is_the_smallest_whole_percent_that_fits():
    assert instagram.reel_speed(5572, 180) == 1.04
    assert instagram.reel_speed(5400, 180) == 1.0
    assert instagram.reel_speed(5401, 180) == 1.01
    assert instagram.reel_speed(5616, 180) == 1.04
    assert instagram.reel_speed(5617, 180) is None
    assert instagram.reel_speed(5700, 180) is None


def test_long_video_renders_two_reels_from_the_tiktok_render(tmp_path, monkeypatch):
    (common._root() / "config.json").write_text(json.dumps({"instagram_max_seconds": 180}), encoding="utf-8")
    job, part_dir = _rendered_job(tmp_path, 300 * 30)
    rendered = {}

    def fake_short(timeline, public_dir, out, log):
        rendered[out.name] = common.load_json(timeline)
        out.write_bytes(b"mp4")
        return {}

    def fake_cover(props, public_dir, out, log):
        out.write_bytes(b"png")
        return out

    monkeypatch.setattr(instagram.render, "render_short", fake_short)
    monkeypatch.setattr(instagram.render, "still_cover", fake_cover)
    made, note = instagram.run(job)
    assert [p.name for p in made] == ["instagram-1.mp4", "instagram-cover-1.png", "instagram-2.mp4", "instagram-cover-2.png"]
    first, second = rendered["instagram-1.mp4"], rendered["instagram-2.mp4"]
    assert first["watermark"] == second["watermark"] == common.WATERMARK_INSTAGRAM
    assert "intro" not in first and "intro" not in second
    assert {k: v for k, v in first["endCard"].items() if k != "cover"} == {"text": "Abonnez-vous", "accent": "vous", "next": {"text": "Suite partie 2", "accent": "partie 2"}}
    assert first["endCard"]["cover"]["title"] == "Suite dans la partie 2"
    assert second["endCard"] == {"text": "Abonnez-vous", "accent": "vous"}
    assert second["segments"][0]["from"] == 0 and second["segments"][0]["kind"] == "hook"
    assert second["segments"][1]["from"] == 120
    assert second["segments"][2]["from"] == second["segments"][1]["to"]
    assert first["durationInFrames"] <= 180 * 30 and second["durationInFrames"] <= 180 * 30
    for name in ("instagram-1.wav", "instagram-2.wav"):
        assert (part_dir / name).exists()
    assert "partie 2" in note and "de rappel" in note
    rendered.clear()
    instagram.run(job)
    assert rendered == {}


def test_next_part_ends_on_a_cover_with_the_first_photo_of_the_next_part():
    segments = [{"from": 0, "props": {"photo": "photo-avant.jpg"}},
                {"from": 300, "props": {"video": "archive-salon.mp4"}},
                {"from": 400, "props": {"image": "illus-123.png"}},
                {"from": 500, "props": {"backdrop": "photo-elysee.jpg"}}]
    assert instagram.next_photo(segments, 300) == "photo-elysee.jpg"
    assert instagram.next_photo(segments[:3], 300) == "illus-123.png"
    assert instagram.next_photo(segments[:2], 300) is None
    first = instagram.end_card("fr", 1, 2, segments, 300)
    assert first["cover"] == {"title": "Suite dans la partie 2", "part": 1, "total": 1, "label": "Partie",
                              "accent": "partie 2", "photo": "photo-elysee.jpg"}
    assert "cover" not in instagram.end_card("fr", 2, 2, segments, None)
    assert "photo" not in instagram.end_card("fr", 1, 2, segments[:2], 300)["cover"]


def test_instagram_command_is_known():
    assert "instagram" in cli.COMMANDS
    assert cli.parse(["instagram", "abc"])[:2] == ("instagram", "abc")


def test_produce_makes_the_reels_only_for_the_final_voice_and_never_fails_on_them(tmp_path, monkeypatch):
    job = tmp_path / "job"
    (job / "logs").mkdir(parents=True)
    monkeypatch.setattr(config, "final_engine", lambda: "elevenlabs")
    monkeypatch.setattr(instagram, "run", lambda j: ([job / "out" / "instagram-1.mp4"], "Instagram : coupée"))
    assert cli._instagram_after_produce(job, None) == ([], "Instagram : sortie avec la version finale")
    assert cli._instagram_after_produce(job, 2) == ([], None)
    config.mark_final(job)
    assert cli._instagram_after_produce(job, None) == ([job / "out" / "instagram-1.mp4"], "Instagram : coupée")

    def broken(j):
        raise common.IdeoError("part.wav est introuvable")

    monkeypatch.setattr(instagram, "run", broken)
    assert cli._instagram_after_produce(job, None) == ([], "Instagram : non produite (part.wav est introuvable)")


def _recap_timeline() -> dict:
    return {
        "durationInFrames": 1000,
        "segments": [
            {"kind": "hook", "from": 0, "to": 120, "props": {"title": "T"}, "items": [], "clicks": [0, 7, 110]},
            {"kind": "scene", "type": "image", "from": 120, "to": 400, "props": {}, "items": []},
            {"kind": "scene", "type": "quote", "from": 400, "to": 600, "props": {"text": "q"}, "items": [{"el": "a", "at": 410}],
             "clicks": [420]},
            {"kind": "scene", "type": "image", "from": 600, "to": 1000, "props": {}, "items": []},
        ],
        "captions": [
            {"words": [{"w": "Accroche.", "from": 2, "to": 90}], "from": 2, "to": 90},
            {"words": [{"w": "Avant.", "from": 405, "to": 560}], "from": 405, "to": 560},
            {"words": [{"w": "Après.", "from": 605, "to": 700}], "from": 605, "to": 700},
        ],
    }


def test_part_two_opens_on_the_hook_then_the_last_sentence_before_the_cut_then_goes_on():
    timeline = _recap_timeline()
    out = instagram.recap_timeline(timeline, 120, 400, 600, 1000, 700)
    hook, before, after = out["segments"]
    assert (hook["kind"], hook["from"], hook["to"]) == ("hook", 0, 120)
    assert (before["type"], before["from"]) == ("quote", 120)
    assert before["items"] == [{"el": "a", "at": 130}] and before["clicks"] == [140]
    start = 120 + 200
    assert before["to"] == start
    assert (after["from"], after["to"]) == (start, 700)
    assert [g["from"] for g in out["captions"]] == [2, 125, start + 5]
    assert out["durationInFrames"] == 700
    assert timeline["segments"][2]["from"] == 400


def test_recap_keeps_a_short_hook_whole_and_only_the_first_sentence_of_a_long_one():
    timeline = _recap_timeline()
    assert instagram.recap_hook(timeline) == (120, 90)
    timeline["segments"][0]["to"] = timeline["segments"][1]["from"] = 300
    timeline["captions"][0] = {"words": [{"w": "Un.", "from": 2, "to": 60}, {"w": "Deux", "from": 70, "to": 150},
                                          {"w": "trois.", "from": 150, "to": 280}], "from": 2, "to": 280}
    hook, voice = instagram.recap_hook(timeline)
    assert voice == 60 and hook == 60 + instagram.HOOK_PAD
    trimmed = instagram.recap_timeline(timeline, hook, 400, 600, 1000, 900)
    assert trimmed["segments"][0]["to"] == hook and trimmed["segments"][0]["clicks"] == [0, 7]
    assert [w["w"] for w in trimmed["captions"][0]["words"]] == ["Un.", "Deux"]
    assert trimmed["captions"][0]["to"] <= hook


def test_cut_counts_the_recap_in_the_length_of_part_two():
    starts = [0, 100, 200, 300, 400, 500, 600]
    candidates = [2, 3, 4, 5]
    assert instagram.part_lengths(starts, (4,), 800, 0, 50) == [400, 50 + 100 + 400]
    assert instagram.choose_cuts(starts, candidates, 800, 2, 0, 0) == (4,)
    assert instagram.choose_cuts(starts, candidates, 800, 2, 0, 120) == (5,)


def test_part_two_audio_lines_up_with_its_timeline():
    samples = np.full(instagram.RATE * 40, 1000.0, dtype=np.float32)
    cut = {"hook": 120, "hook_voice": 90, "cuts": [{"previous": 400, "cut": 600, "voice_end": 19.0}], "frames": [0, 900]}
    audio = instagram.recap_audio(samples, cut, 2)
    assert len(audio) == 900 * instagram.RATE // 30
    second = lambda f: int(f / 30 * instagram.RATE)
    assert audio[second(60)] == 1000.0 and audio[second(119)] < 100
    assert audio[second(121)] == 1000.0
    assert audio[second(320 + 15)] == 1000.0


def test_recap_prefers_a_short_scene_before_the_cut():
    starts = [0, 100, 200, 300, 700, 800]
    assert instagram.short_recaps(starts, [2, 3, 4, 5]) == [2, 3, 5]
    assert instagram.short_recaps([0, 100, 600, 1200], [2, 3]) == [2, 3]


def test_two_parts_when_they_fit_three_when_two_would_pass_the_limit():
    starts = list(range(0, 1000, 50))
    candidates = list(range(2, len(starts)))
    two = instagram.choose_parts(starts, candidates, 1000, 600, 0, 0)
    assert len(two) == 1
    three = instagram.choose_parts(starts, candidates, 1000, 400, 0, 0)
    assert len(three) == 2
    assert max(instagram.part_lengths(starts, three, 1000, 0, 0)) <= 400


def test_three_parts_count_a_recap_and_an_end_card_in_parts_two_and_three():
    starts = list(range(0, 1200, 100))
    sizes = instagram.part_lengths(starts, (4, 8), 1200, 30, 60)
    assert sizes == [400 + 30, 60 + 100 + 400 + 30, 60 + 100 + 400 + 30]


def test_three_cuts_are_as_equal_as_possible():
    starts = [0, 100, 200, 300, 400, 500, 600, 700, 800]
    cuts = instagram.choose_cuts(starts, list(range(2, 9)), 900, 3, 0, 0)
    assert [starts[k] for k in cuts] == [300, 600]
    sizes = instagram.part_lengths(starts, cuts, 900, 0, 0)
    assert max(sizes) - min(sizes) == 0


def test_three_cuts_only_on_sentence_ends_and_never_after_the_hook():
    names = _names(8)
    scenes = _scenes(8, seg_03={"say": "Et pendant ce temps,"}, seg_06={"say": "il signe :"})
    candidates = instagram.boundaries(names, scenes)
    assert 4 not in candidates and 7 not in candidates and 1 not in candidates
    starts = [0] + [100 * i for i in range(1, 9)]
    cuts = instagram.choose_cuts(starts, candidates, 900, 3, 0, 0)
    assert set(cuts) <= set(candidates) and len(cuts) == 2


def test_parts_stop_growing_when_nothing_fits():
    starts = [0, 100, 900]
    assert instagram.choose_parts(starts, [2], 1000, 300, 0, 0) == (2,)


def test_middle_part_opens_on_its_recap_and_stops_at_the_next_cut():
    timeline = _recap_timeline()
    out = instagram.recap_timeline(timeline, 120, 120, 400, 600, 500)
    hook, before, middle = out["segments"]
    assert hook["kind"] == "hook" and before["from"] == 120
    start = 120 + 280
    assert (middle["type"], middle["from"], middle["to"]) == ("quote", start, 500)
    assert [g["words"][0]["w"] for g in out["captions"]] == ["Accroche.", "Avant."]


def test_middle_part_audio_fades_before_the_next_cut():
    samples = np.full(instagram.RATE * 40, 1000.0, dtype=np.float32)
    cut = {"hook": 120, "hook_voice": 90, "frames": [0, 900, 900],
           "cuts": [{"previous": 300, "cut": 400, "voice_end": 13.0},
                    {"previous": 500, "cut": 600, "voice_end": 19.0}]}
    audio = instagram.recap_audio(samples, cut, 2)
    assert len(audio) == 900 * instagram.RATE // 30
    second = lambda f: int(f / 30 * instagram.RATE)
    body = 120 + 100
    assert audio[second(body + 30)] == 1000.0
    assert audio[second(body + 199)] < 100
    assert not audio[second(body + 210):].any()


def test_long_video_renders_three_reels_and_drops_a_stale_fourth(tmp_path, monkeypatch):
    (common._root() / "config.json").write_text(json.dumps({"instagram_max_seconds": 180}), encoding="utf-8")
    job, part_dir = _rendered_job(tmp_path, 420 * 30)
    (job / "out" / "instagram-4.mp4").write_bytes(b"old")
    rendered = {}

    def fake_short(timeline, public_dir, out, log):
        rendered[out.name] = common.load_json(timeline)
        out.write_bytes(b"mp4")
        return {}

    def fake_cover(props, public_dir, out, log):
        out.write_bytes(b"png")
        return out

    monkeypatch.setattr(instagram.render, "render_short", fake_short)
    monkeypatch.setattr(instagram.render, "still_cover", fake_cover)
    made, note = instagram.run(job)
    assert [p.name for p in made if p.suffix == ".mp4"] == ["instagram-1.mp4", "instagram-2.mp4", "instagram-3.mp4"]
    assert not (job / "out" / "instagram-4.mp4").exists()
    for n in (1, 2, 3):
        reel = rendered[f"instagram-{n}.mp4"]
        assert reel["durationInFrames"] <= 180 * 30
        assert reel["chapter"]["total"] == 3 and reel["chapter"]["part"] == n
        assert {k: v for k, v in reel["endCard"].items() if k != "cover"} == instagram.i18n.end_card("fr", n, 3)
    assert rendered["instagram-2.mp4"]["endCard"]["next"]["text"] == "Suite partie 3"
    assert rendered["instagram-2.mp4"]["endCard"]["cover"]["title"] == "Suite dans la partie 3"
    assert "next" not in rendered["instagram-3.mp4"]["endCard"]
    assert "cover" not in rendered["instagram-3.mp4"]["endCard"]
    for n in (2, 3):
        reel = rendered[f"instagram-{n}.mp4"]
        assert reel["segments"][0]["kind"] == "hook" and "intro" not in reel
        assert reel["segments"][2]["from"] == reel["segments"][1]["to"]
    assert note.startswith("Instagram : 3 parties") and "partie 3" in note
