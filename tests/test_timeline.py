from pathlib import Path
import math

import pytest

from ideo import align, assemble, common, face, illustration, timeline


def test_anchor_found_with_normalisation():
    words = [{"w": "Il", "s": 0.0, "e": 0.2}, {"w": "verrouille,", "s": 0.3, "e": 0.8}]
    assert timeline.anchor_frame(words, "verrouille", seg_start=10.0, seg_dur=1.0, say="Il verrouille") == 309


def test_anchor_accents_and_case_are_normalised():
    words = [{"w": "La", "s": 0.0, "e": 0.2}, {"w": "Mémoire.", "s": 1.0, "e": 1.5}]
    assert timeline.anchor_frame(words, "memoire", 0.0, 2.0, "La mémoire") == 30


def test_anchor_missing_falls_back_to_proportional_position():
    words = [{"w": "En", "s": 0.0, "e": 0.2}, {"w": "mille", "s": 0.3, "e": 0.6},
             {"w": "huit", "s": 0.7, "e": 0.9}, {"w": "cent", "s": 1.0, "e": 1.2},
             {"w": "quatre-vingt-cinq", "s": 1.3, "e": 2.0}, {"w": "il", "s": 2.2, "e": 2.4},
             {"w": "commence", "s": 2.5, "e": 3.0}]
    f = timeline.anchor_frame(words, "1885", seg_start=0.0, seg_dur=4.0, say="En 1885 il commence")
    assert 15 <= f <= 45


def test_anchor_fallback_uses_seg_start_and_never_raises_on_empty_words():
    f = timeline.anchor_frame([], "1885", seg_start=2.0, seg_dur=4.0, say="En 1885 il commence")
    assert 75 <= f <= 105


def test_anchor_fallback_when_anchor_not_in_say_is_segment_start():
    assert timeline.anchor_frame([], "zzz", seg_start=1.0, seg_dur=4.0, say="rien") == 30


def test_anchor_elision_matches_inside_contraction():
    words = [{"w": "Sur", "s": 0.0, "e": 0.2}, {"w": "l'oubli", "s": 0.5, "e": 1.0}]
    assert timeline.anchor_frame(words, "oubli", 0.0, 2.0, "Sur l'oubli") == 15


def test_anchor_with_apostrophe_matches_split_retranscription():
    words = [{"w": "Sur", "s": 0.0, "e": 0.2}, {"w": "l", "s": 0.5, "e": 0.6}, {"w": "oubli", "s": 0.6, "e": 1.0}]
    assert timeline.anchor_frame(words, "l'oubli", 0.0, 2.0, "Sur l'oubli") == 15


def test_anchor_of_several_words_uses_first_word():
    words = [{"w": "Le", "s": 0.0, "e": 0.2}, {"w": "mur", "s": 0.4, "e": 0.7}, {"w": "de", "s": 0.8, "e": 0.9},
             {"w": "Berlin", "s": 1.0, "e": 1.5}]
    assert timeline.anchor_frame(words, "mur de Berlin", 0.0, 2.0, "Le mur de Berlin") == 12


def test_anchor_occurring_twice_first_wins():
    words = [{"w": "chat", "s": 0.2, "e": 0.4}, {"w": "et", "s": 0.5, "e": 0.6}, {"w": "chat", "s": 1.0, "e": 1.4}]
    assert timeline.anchor_frame(words, "chat", 0.0, 2.0, "chat et chat") == 6


def test_sous_titre_garde_une_phrase_courte_entiere():
    texte = "Le 19 novembre, l'Arcom secoue les influenceurs.".split()
    words = [{"w": w, "s": i * 0.3, "e": i * 0.3 + 0.2} for i, w in enumerate(texte)]
    groups = timeline.caption_groups(words)
    assert len(groups) == 1
    assert [w["w"] for w in groups[0]["words"]] == texte


def test_sous_titre_coupe_une_longue_phrase_sans_depasser_64():
    texte = [f"mot{i:02d}" for i in range(25)]
    words = [{"w": w, "s": i * 0.3, "e": i * 0.3 + 0.2} for i, w in enumerate(texte)]
    groups = timeline.caption_groups(words)
    assert len(groups) > 1
    rendus = [[w["w"] for w in g["words"]] for g in groups]
    assert all(rendus)
    assert all(len(" ".join(g)) <= timeline.MAX_GROUP_CHARS for g in rendus)
    assert [w for g in rendus for w in g] == texte


def test_sous_titre_ajoute_des_groupes_quand_les_mots_ordinaires_depassent_64():
    tailles = [11, 10, 10, 12, 7, 6, 8, 10, 14, 9, 10, 9]
    texte = ["a" * t for t in tailles]
    words = [{"w": w, "s": i * 0.3, "e": i * 0.3 + 0.2} for i, w in enumerate(texte)]
    groups = timeline.caption_groups(words)
    rendus = [[w["w"] for w in g["words"]] for g in groups]
    assert all(len(" ".join(g)) <= timeline.MAX_GROUP_CHARS for g in rendus)
    assert [w for g in rendus for w in g] == texte


def test_caption_groups_break_on_pause():
    words = [{"w": "avant", "s": 0.0, "e": 0.2}, {"w": "la", "s": 0.3, "e": 0.5},
             {"w": "apres", "s": 3.0, "e": 3.2}, {"w": "pause", "s": 3.3, "e": 3.5}]
    groups = timeline.caption_groups(words)
    assert [[w["w"] for w in g["words"]] for g in groups] == [["avant", "la"], ["apres", "pause"]]


def test_caption_groups_break_on_final_punctuation():
    words = [{"w": "Un", "s": 0.0, "e": 0.2}, {"w": "deux.", "s": 0.3, "e": 0.5}, {"w": "Trois", "s": 0.6, "e": 0.8},
             {"w": "quatre", "s": 0.9, "e": 1.1}]
    groups = timeline.caption_groups(words)
    assert [[w["w"] for w in g["words"]] for g in groups] == [["Un", "deux."], ["Trois", "quatre"]]


def test_caption_groups_frames_are_integers_and_do_not_overlap():
    words = [{"w": f"m{i}", "s": i * 0.21, "e": i * 0.21 + 0.19} for i in range(11)]
    groups = timeline.caption_groups(words)
    for g in groups:
        assert isinstance(g["from"], int) and isinstance(g["to"], int) and g["to"] > g["from"]
        for a, b in zip(g["words"], g["words"][1:]):
            assert a["to"] == b["from"]
        assert g["words"][-1]["to"] == g["to"]
    for a, b in zip(groups, groups[1:]):
        assert a["to"] <= b["from"]


def test_caption_groups_empty():
    assert timeline.caption_groups([]) == []


def build(job):
    return common.load_json(timeline.build_timeline(job, 1, 3))


def test_timeline_has_hook_first_last_scene_last_and_watermark(job_with_offsets):
    tl = build(job_with_offsets)
    assert tl["segments"][0]["kind"] == "hook" and tl["segments"][-1]["kind"] == "scene"
    assert tl["watermark"] == "@idevideos" and tl["width"] == 1080 and tl["height"] == 1920
    assert tl["chapter"] == {"part": 1, "total": 3, "title": "L'oubli", "label": "Partie"}
    assert tl["fps"] == 30 and tl["lang"] == "fr" and tl["audio"] == "part.wav"
    assert common.read_status(job_with_offsets)["steps"]["timeline-01"]["ok"] is True


def test_mood_dark_goes_into_the_timeline_and_nothing_otherwise(job_with_offsets):
    assert "mood" not in build(job_with_offsets)
    plan = common.load_json(job_with_offsets / "plan.json")
    plan["mood"] = "dark"
    common.save_json(job_with_offsets / "plan.json", plan)
    assert build(job_with_offsets)["mood"] == "dark"


def test_single_part_plan_has_chapter_total_one(job_with_offsets):
    tl = common.load_json(timeline.build_timeline(job_with_offsets, 1, 1))
    assert tl["chapter"]["part"] == 1 and tl["chapter"]["total"] == 1


def test_timeline_segments_are_contiguous_and_cover_the_part(job_with_offsets):
    tl = build(job_with_offsets)
    segs = tl["segments"]
    assert segs[0]["from"] == 0
    for a, b in zip(segs, segs[1:]):
        assert a["to"] == b["from"]
    assert segs[-1]["to"] == tl["durationInFrames"]
    offsets = common.load_json(job_with_offsets / "parts" / "01" / "offsets.json")
    assert tl["durationInFrames"] == math.ceil(round(offsets[-1]["end"] * 30, 6))
    assert [s["kind"] for s in segs] == ["hook", "scene", "scene", "scene", "scene", "scene"]
    assert [s.get("type") for s in segs[1:]] == ["key-title", "shape-diagram", "fact-chips", "stack-list", "quote"]
    assert segs[0]["props"]["text"].startswith("Dis-moi")
    assert all(s["kind"] != "outro" for s in segs)
    assert not any("abonne" in str(s["props"]).lower() for s in segs)


def test_timeline_items_anchor_on_found_and_missing_words(job_with_offsets):
    tl = build(job_with_offsets)
    scene = tl["segments"][2]
    offsets = common.load_json(job_with_offsets / "parts" / "01" / "offsets.json")
    start = offsets[2]["start"]
    lundi, jeudi = scene["items"]
    assert (lundi["el"], jeudi["el"]) == ("values.0", "values.3")
    assert lundi["at"] == round((start + 1.0 / 14) * 30)
    assert scene["from"] <= lundi["at"] < jeudi["at"] < scene["to"]
    assert scene["props"]["shape"] == "circle"


def test_timeline_has_no_captions_during_quote_or_sfx(job_with_offsets):
    tl = build(job_with_offsets)
    offsets = common.load_json(job_with_offsets / "parts" / "01" / "offsets.json")
    quote_clip = offsets[5]["clip"]
    sfx_clip = offsets[3]["clip"]
    in_quote = [g for g in tl["captions"] if quote_clip["start"] * 30 <= g["from"] < quote_clip["end"] * 30]
    assert in_quote == []
    assert not [g for g in tl["captions"] if sfx_clip["start"] * 30 <= g["from"] < sfx_clip["end"] * 30]
    first = tl["captions"][0]
    assert first["words"][0]["w"] == "Dis-moi" and first["from"] == 0
    for a, b in zip(tl["captions"], tl["captions"][1:]):
        assert a["to"] <= b["from"]


def test_timeline_is_idempotent(job_with_offsets):
    first = timeline.build_timeline(job_with_offsets, 1, 3).read_text(encoding="utf-8")
    assert timeline.build_timeline(job_with_offsets, 1, 3).read_text(encoding="utf-8") == first


def test_timeline_without_offsets_is_french_error(job_with_voice_fixtures):
    with pytest.raises(common.IdeoError, match="offsets"):
        timeline.build_timeline(job_with_voice_fixtures, 1, 3)
    assert common.read_status(job_with_voice_fixtures)["steps"]["timeline-01"]["ok"] is False


def test_first_item_of_a_scene_appears_within_nine_frames(job_with_offsets):
    from ideo import common as c

    plan = c.load_json(job_with_offsets / "plan.json")
    plan["parts"][0]["scenes"][1]["items"] = [{"el": "values.3", "on": "oublie"}, {"el": "values.0", "on": "rien"}]
    c.save_json(job_with_offsets / "plan.json", plan)
    tl = build(job_with_offsets)
    scene = tl["segments"][2]
    assert scene["items"][0]["at"] <= scene["from"] + 9
    assert scene["items"][0]["at"] <= scene["items"][1]["at"]


def test_numeric_anchor_is_accepted():
    words = [{"w": "En", "s": 0.0, "e": 0.2}, {"w": "1991", "s": 0.5, "e": 0.9}]
    assert timeline.anchor_frame(words, 1991, 0.0, 2.0, "En 1991") == 15


def test_captions_show_the_written_words(job_with_offsets):
    tl = build(job_with_offsets)
    shown = [w["w"] for g in tl["captions"] for w in g["words"]]
    assert "Dis-moi" in shown and "Aujourd'hui" in shown
    assert not any(w.startswith("'") or w == "-" for w in shown)


def test_caption_groups_stay_short(job_with_offsets):
    tl = build(job_with_offsets)
    assert all(g["words"] and len(" ".join(w["w"] for w in g["words"])) <= timeline.MAX_GROUP_CHARS for g in tl["captions"])


def test_object_state_first_item_keeps_its_own_word(job_with_offsets):
    from ideo import common as c

    plan = c.load_json(job_with_offsets / "plan.json")
    scene = plan["parts"][0]["scenes"][3]
    scene["type"] = "object-state"
    scene["props"] = {"object": "door", "states": ["fermée", "ouverte"]}
    scene["items"] = [{"el": "states.1", "on": "simples"}]
    c.save_json(job_with_offsets / "plan.json", plan)
    tl = build(job_with_offsets)
    seg = tl["segments"][4]
    assert seg["type"] == "object-state"
    assert seg["items"][0]["at"] > seg["from"] + 9


def words_at(texts_and_times):
    return [{"w": w, "s": s, "e": s + 0.2} for w, s in texts_and_times]


def test_sentence_starts_become_beats_except_the_first():
    say = "Il est parti. Elle reste ici ! Ensuite quoi ? Rien."
    words = align.script_words(say)
    seg = words_at(zip(words, [0.0, 0.3, 0.6, 1.0, 1.3, 1.6, 1.9, 2.2, 2.5]))
    beats = timeline.beat_frames(say, seg, 10.0, 3.0, 300, 400, [])
    assert beats == [round((10.0 + t) * 30) for t in (1.0, 1.9, 2.5)]


def test_no_sentence_break_no_beat_in_a_short_scene():
    say = "Une seule phrase courte"
    seg = words_at([(w, i * 0.4) for i, w in enumerate(align.script_words(say))])
    assert timeline.beat_frames(say, seg, 0.0, 2.0, 0, 60, []) == []


def test_midpoint_beat_in_any_gap_over_two_and_a_half_seconds_on_a_word_start():
    say = "un deux trois quatre cinq six sept huit neuf dix onze douze treize"
    seg = words_at([(w, i * 1.0) for i, w in enumerate(align.script_words(say))])
    beats = timeline.beat_frames(say, seg, 0.0, 13.0, 0, 390, [])
    starts = {round(i * 30) for i in range(13)}
    assert beats and all(b in starts for b in beats)
    points = [0] + beats + [390]
    assert all(b - a <= timeline.BEAT_GAP for a, b in zip(points, points[1:]))
    assert beats == sorted(beats)


def test_gaps_are_measured_between_items_and_beats_too():
    say = "un deux trois quatre cinq six sept huit neuf dix onze douze"
    seg = words_at([(w, i * 1.0) for i, w in enumerate(align.script_words(say))])
    beats = timeline.beat_frames(say, seg, 0.0, 12.0, 0, 360, [180])
    points = sorted([0, 180, 360] + beats)
    assert all(b - a <= 120 for a, b in zip(points, points[1:]))


def test_never_within_twenty_frames_of_an_item():
    say = "Une phrase. Une autre phrase. Encore une. Et la fin."
    words = align.script_words(say)
    seg = words_at([(w, i * 0.5) for i, w in enumerate(words)])
    plain = timeline.beat_frames(say, seg, 0.0, 6.0, 0, 180, [])
    assert plain
    item = plain[0] + 10
    beats = timeline.beat_frames(say, seg, 0.0, 6.0, 0, 180, [item])
    assert all(abs(b - item) >= 20 for b in beats)


def test_beats_are_inside_the_scene_and_stop_before_a_source_clip():
    say = "Une phrase. Une autre phrase. Encore une. Et la fin de la scene."
    seg = words_at([(w, i * 1.2) for i, w in enumerate(align.script_words(say))])
    beats = timeline.beat_frames(say, seg, 0.0, 14.0, 100, 300, [])
    assert all(100 < b < 300 for b in beats)


def test_proportional_fallback_when_word_counts_differ():
    say = "Une phrase. Une autre phrase."
    beats = timeline.beat_frames(say, [{"w": "x", "s": 0.0, "e": 1.0}], 0.0, 4.0, 0, 120, [])
    assert len(beats) == 1 and 40 <= beats[0] <= 80


def test_scene_segments_carry_increasing_beats_clear_of_items(job_with_offsets):
    tl = build(job_with_offsets)
    for seg in tl["segments"]:
        beats = seg.get("beats", [])
        assert beats == sorted(set(beats))
        assert all(seg["from"] < b < seg["to"] for b in beats)
        assert all(abs(b - i["at"]) >= 20 for b in beats for i in seg.get("items", []))
        if seg["kind"] != "scene":
            assert "beats" not in seg


def test_beats_follow_the_second_sentence_of_a_scene(job_with_offsets):
    from ideo import common as c

    plan = c.load_json(job_with_offsets / "plan.json")
    plan["parts"][0]["scenes"][3]["say"] = "Heureusement il existe des gestes simples. Voici le premier."
    c.save_json(job_with_offsets / "plan.json", plan)
    from tests.conftest import VOICE_WORDS, _timed_words

    words = ["Heureusement", "il", "existe", "des", "gestes", "simples.", "Voici", "le", "premier."]
    c.save_json(job_with_offsets / "parts" / "01" / "seg_04.words.json", _timed_words(words, 1.0))
    tl = build(job_with_offsets)
    offsets = c.load_json(job_with_offsets / "parts" / "01" / "offsets.json")
    seg = tl["segments"][4]
    assert seg["beats"][0] == round((offsets[4]["start"] + 6 * (1.0 / 9)) * 30)


def test_captions_show_the_space_before_high_punctuation_and_anchors_still_work(job_with_offsets):
    from ideo import common as c

    plan = c.load_json(job_with_offsets / "plan.json")
    plan["parts"][0]["scenes"][3]["say"] = "Heureusement il existe des gestes simples ! Voici le premier ?"
    plan["parts"][0]["scenes"][3]["items"] = [{"el": "items.1", "on": "simples"}]
    c.save_json(job_with_offsets / "plan.json", plan)
    from tests.conftest import _timed_words

    shown = align.script_words(plan["parts"][0]["scenes"][3]["say"])
    c.save_json(job_with_offsets / "parts" / "01" / "seg_04.words.json", _timed_words(shown, 1.0))
    tl = build(job_with_offsets)
    texts = [w["w"] for g in tl["captions"] for w in g["words"]]
    assert "simples !" in texts and "premier ?" in texts
    offsets = c.load_json(job_with_offsets / "parts" / "01" / "offsets.json")
    seg = tl["segments"][4]
    assert seg["items"][0]["at"] == min(round((offsets[4]["start"] + 5 * (1.0 / 9)) * 30), seg["from"] + 9)
    assert seg["items"][0]["at"] > seg["from"] + 5


def test_stamps_and_counters_take_turns_between_variants(job_with_offsets):
    plan = common.load_json(job_with_offsets / "plan.json")
    scenes = plan["parts"][0]["scenes"]
    scenes[0].update(type="stamp", props={"text": "Un"}, items=[])
    scenes[1].update(type="counter", props={"to": 5}, items=[])
    scenes[2].update(type="stamp", props={"text": "Deux"}, items=[])
    scenes[3].update(type="counter", props={"to": 9}, items=[])
    common.save_json(job_with_offsets / "plan.json", plan)
    first = build(job_with_offsets)
    variants = {kind: [s["props"]["variant"] for s in first["segments"] if s.get("type") == kind] for kind in ("stamp", "counter")}
    for kind, found in variants.items():
        assert len(found) == 2 and found[0] != found[1]
        assert all(v in range(timeline.VARIANTS) for v in found)
    assert build(job_with_offsets)["segments"] == first["segments"]
    saved = common.load_json(job_with_offsets / "plan.json")["parts"][0]["scenes"]
    assert all("variant" not in s["props"] for s in saved)


def test_une_image_marquee_plein_reste_plein_ecran_sans_decaler_les_autres(job_with_offsets):
    plan = common.load_json(job_with_offsets / "plan.json")
    scenes = plan["parts"][0]["scenes"]
    scenes[0].update(type="image", props={"query": "a", "plein": True}, items=[])
    scenes[1].update(type="stamp", props={"text": "Un"}, items=[])
    scenes[2].update(type="image", props={"query": "b"}, items=[])
    scenes[3].update(type="counter", props={"to": 9}, items=[])
    scenes[4].update(type="image", props={"query": "c", "plein": True}, items=[])
    common.save_json(job_with_offsets / "plan.json", plan)
    tl = build(job_with_offsets)
    frames = [s["props"]["frame"] for s in tl["segments"] if s.get("type") == "image"]
    assert frames == ["plein", "plein", "plein"]


def test_les_scenes_image_alternent_cadre_et_plein(job_with_offsets):
    plan = common.load_json(job_with_offsets / "plan.json")
    scenes = plan["parts"][0]["scenes"]
    scenes[0].update(type="image", props={"query": "a"}, items=[])
    scenes[1].update(type="stamp", props={"text": "Un"}, items=[])
    scenes[2].update(type="image", props={"query": "b"}, items=[])
    scenes[3].update(type="counter", props={"to": 9}, items=[])
    scenes[4].update(type="image", props={"query": "c"}, items=[])
    common.save_json(job_with_offsets / "plan.json", plan)
    tl = build(job_with_offsets)
    frames = [s["props"]["frame"] for s in tl["segments"] if s.get("type") == "image"]
    assert frames == ["cadre", "plein", "cadre"]
    assert all("frame" not in s["props"] for s in tl["segments"] if s.get("type") not in ("image",) and s.get("kind") == "scene")
    saved = common.load_json(job_with_offsets / "plan.json")["parts"][0]["scenes"]
    assert all("frame" not in s["props"] for s in saved)


def test_other_scene_types_get_no_variant(job_with_offsets):
    assert all("variant" not in s.get("props", {}) for s in build(job_with_offsets)["segments"]
               if s.get("type") not in timeline.VARIED)


def write_wav(path, chunks, rate=48000):
    import wave

    import numpy as np

    pcm = np.concatenate([np.full(int(rate * s), a, dtype=np.float32) * np.sin(np.arange(int(rate * s)) / 5)
                          for s, a in chunks])
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes((pcm * 32767).astype("<i2").tobytes())


def test_audio_levels_suit_le_volume_image_par_image(tmp_path):
    wav = tmp_path / "part.wav"
    write_wav(wav, [(1.0, 0.0), (1.0, 0.8)])
    levels = timeline.audio_levels(wav, 0.5, 1.5)
    assert len(levels) == 30
    assert max(levels) == 1.0 and all(0 <= v <= 1 for v in levels)
    assert max(levels[:12]) < 0.05 and min(levels[18:]) > 0.9


def test_les_scenes_avec_un_extrait_audio_portent_son_onde(job_with_offsets):
    tl = build(job_with_offsets)
    offsets = common.load_json(job_with_offsets / "parts" / "01" / "offsets.json")
    with_audio = [s for s in tl["segments"] if "audio" in s]
    assert len(with_audio) == 2
    for seg, entry in zip(with_audio, [offsets[3], offsets[5]]):
        clip = entry["clip"]
        audio = seg["audio"]
        assert audio["kind"] == clip["kind"]
        assert seg["from"] <= audio["from"] < audio["to"] <= seg["to"]
        assert len(audio["levels"]) == audio["to"] - audio["from"]
    assert all("audio" not in s for s in tl["segments"] if s["kind"] != "scene")


def test_paper_passe_dans_la_timeline(job_with_offsets):
    assert "paper" not in build(job_with_offsets)
    plan = common.load_json(job_with_offsets / "plan.json")
    plan["paper"] = "journal"
    common.save_json(job_with_offsets / "plan.json", plan)
    assert build(job_with_offsets)["paper"] == "journal"


def test_the_hook_opens_on_the_first_photo_and_the_question_ends_on_the_main_person():
    scenes = {
        "seg_01": {"type": "stamp", "props": {"text": "x"}},
        "seg_02": {"type": "person-card", "props": {"name": "A B", "photo": True}},
        "seg_03": {"type": "image", "props": {"query": "oil rig"}},
        "seg_04": {"type": "counter", "props": {"to": 3}},
    }
    staged = [{"person": "A B", "image": "photo-a-b.jpg"}, {"person": "oil rig", "image": "photo-img-oil-rig.jpg", "kind": "image"}]
    assert timeline._bookend_photos(scenes, staged) == ("photo-img-oil-rig.jpg", "photo-a-b.jpg")
    card_first = {"seg_01": scenes["seg_02"], "seg_02": scenes["seg_03"], "seg_03": scenes["seg_04"]}
    assert timeline._bookend_photos(card_first, staged) == ("photo-img-oil-rig.jpg", "photo-a-b.jpg")
    assert timeline._bookend_photos(scenes, []) == (None, None)
    no_card = {k: v for k, v in scenes.items() if k != "seg_02"}
    assert timeline._bookend_photos(no_card, staged) == ("photo-img-oil-rig.jpg", "photo-img-oil-rig.jpg")


def test_an_old_plan_question_is_never_written_big_at_the_end(job_with_offsets):
    plan = common.load_json(job_with_offsets / "plan.json")
    plan["parts"][0]["question"] = "Et toi, tu relis tes cours ou tu les oublies ?"
    common.save_json(job_with_offsets / "plan.json", plan)
    assemble.assemble_part(job_with_offsets, 1)
    segs = build(job_with_offsets)["segments"]
    assert segs[-1]["props"]["text"] == "Et toi, tu relis tes cours ou tu les oublies ?"
    assert segs[-1]["props"]["role"] == "question"
    assert "role" not in segs[0]["props"]


def test_only_segments_that_show_a_photo_get_clicks():
    assert timeline._shows_photo({"kind": "scene", "type": "image", "props": {"image": "photo-img-x.jpg"}})
    assert timeline._shows_photo({"kind": "scene", "type": "person-card", "props": {"photo": "photo-a.jpg"}})
    assert timeline._shows_photo({"kind": "hook", "props": {"text": "x", "photo": "photo-a.jpg"}})
    assert not timeline._shows_photo({"kind": "scene", "type": "image", "props": {"query": "x"}})
    assert not timeline._shows_photo({"kind": "scene", "type": "person-card", "props": {"photo": True}})
    assert not timeline._shows_photo({"kind": "scene", "type": "counter", "props": {"to": 3}})


def test_text_scenes_have_no_clicks_and_the_shutter_sound_is_staged(job_with_offsets):
    segs = build(job_with_offsets)["segments"]
    assert all("clicks" not in s for s in segs if s["kind"] == "scene")
    assert (job_with_offsets / "parts" / "01" / "clic.wav").exists()


def test_board_nodes_take_the_stored_photo_of_their_person():
    scene = {"type": "board", "props": {"nodes": [{"label": "Claude Guéant", "photo": True}, {"label": "Un avocat", "photo": True}, {"label": "Panama"}]}}
    staged = [{"person": "Claude Guéant", "image": "photo-claude-gueant.jpg"}]
    nodes = timeline._with_photo(scene, staged)["props"]["nodes"]
    assert nodes[0]["photo"] == "photo-claude-gueant.jpg"
    assert "photo" not in nodes[1] and "photo" not in nodes[2]
    assert nodes[1]["person"] is True
    assert "person" not in nodes[0] and "person" not in nodes[2]



def test_a_generated_illustration_is_copied_into_the_part_dir(tmp_path):
    job, out = tmp_path / "job", tmp_path / "out"
    (job / "illustrations").mkdir(parents=True)
    out.mkdir()
    name = illustration.key("a room", "argile")
    (job / "illustrations" / f"{name}.png").write_bytes(b"png")
    scene = {"type": "illustration", "props": {"prompt": "a room", "style": "argile", "tag": "Le créateur"}}
    props = timeline._with_illustration(scene, job, out)["props"]
    assert props["image"] == f"illus-{name}.png" and props["tag"] == "Le créateur"
    assert (out / f"illus-{name}.png").read_bytes() == b"png"


def test_a_missing_illustration_leaves_the_props_without_image(tmp_path):
    job, out = tmp_path / "job", tmp_path / "out"
    job.mkdir()
    out.mkdir()
    scene = {"type": "illustration", "props": {"prompt": "a room", "style": "argile"}}
    assert timeline._with_illustration(scene, job, out) == scene
    assert list(out.iterdir()) == []


def test_illustrations_get_no_clicks():
    assert not timeline._shows_photo({"kind": "scene", "type": "illustration", "props": {"image": "illus-a.png"}})


def test_the_card_length_follows_the_renderer_rounding():
    assert timeline.card_length(200) == 45
    assert timeline.card_length(10) == 5
    assert timeline.card_length(50) == 23
    assert timeline.card_length(1) == 0


def test_the_card_constants_match_the_renderer():
    source = (common.REPO_ROOT / "render" / "src" / "chrome" / "ChapterCard.tsx").read_text(encoding="utf-8")
    assert f"export const CARD_MAX = {timeline.CARD_MAX};" in source
    assert f"export const CARD_SHARE = {timeline.CARD_SHARE};" in source


def test_clicks_start_after_the_act_card():
    segment = {"kind": "scene", "type": "image", "from": 100, "to": 300, "break": True, "props": {"kicker": "Acte 2 : la fuite", "image": "photo-img-x.jpg"}}
    assert timeline.click_start(segment) == 145
    assert timeline.click_start({**segment, "from": 100, "to": 110}) == 105
    assert timeline.click_start({**segment, "props": {"kicker": "   ", "image": "photo-img-x.jpg"}}) == 100
    assert timeline.click_start({**segment, "props": {"image": "photo-img-x.jpg"}}) == 100
    no_break = {k: v for k, v in segment.items() if k != "break"}
    assert timeline.click_start(no_break) == 100
    assert timeline.click_start({**segment, "break": "oui"}) == 100


def _photo(kind_type, photo, frm, to, **extra):
    key = "photo" if kind_type == "person-card" else "image"
    return {"kind": "scene", "type": kind_type, "from": frm, "to": to, "props": {key: photo}, "items": [], **extra}


def _hook(frm, to, photo="photo-a.jpg", role=None):
    props = {"text": "x", "photo": photo, **({"role": role} if role else {})}
    return {"kind": "hook", "from": frm, "to": to, "props": props, "items": []}


def test_clicks_only_on_the_hook_the_first_card_of_each_person_and_act_openings():
    segments = [
        _hook(0, 100),
        _photo("person-card", "photo-a.jpg", 100, 200),
        _photo("image", "photo-img-1.jpg", 200, 300),
        _photo("person-card", "photo-a.jpg", 300, 400),
        _photo("person-card", "photo-b.jpg", 400, 500),
        _photo("artwork", "photo-img-2.jpg", 500, 600),
        _photo("image", "photo-img-3.jpg", 600, 700, **{"break": True}),
        _hook(700, 800, "photo-a.jpg", "question"),
    ]
    timeline.assign_clicks(segments)
    flags = ["clicks" in s for s in segments]
    assert flags == [True, True, False, False, True, False, True, False]


def test_an_act_opening_photo_clicks_after_its_card():
    segment = _photo("image", "photo-img-x.jpg", 100, 300, **{"break": True})
    segment["props"]["kicker"] = "Acte 2 : la fuite"
    timeline.assign_clicks([segment])
    assert segment["clicks"][0] == 145


def test_no_burst_without_a_main_person_or_an_act_opening_photo():
    segments = [
        _photo("image", "photo-img-1.jpg", 0, 100),
        _photo("artwork", "photo-img-2.jpg", 100, 200),
        _photo("illustration", "illus-a.png", 200, 300),
    ]
    segments[2]["props"] = {"image": "illus-a.png"}
    timeline.assign_clicks(segments)
    assert all("clicks" not in s for s in segments)


def test_at_most_five_bursts_per_part_the_first_ones_in_order():
    segments = [_photo("image", f"photo-img-{i}.jpg", i * 100, i * 100 + 100, **{"break": True}) for i in range(8)]
    timeline.assign_clicks(segments)
    assert [("clicks" in s) for s in segments] == [True] * 5 + [False] * 3


def test_every_first_person_card_clicks_even_after_five_bursts():
    segments = [_photo("image", f"photo-img-{i}.jpg", i * 100, i * 100 + 100, **{"break": True}) for i in range(5)]
    segments.append(_photo("person-card", "photo-late.jpg", 500, 600))
    segments.append(_photo("image", "photo-img-9.jpg", 600, 700, **{"break": True}))
    timeline.assign_clicks(segments)
    assert [("clicks" in s) for s in segments] == [True] * 6 + [False]

def test_photo_and_illustration_scenes_alternate_the_drift_direction():
    segments = [
        _hook(0, 100),
        _photo("person-card", "photo-a.jpg", 100, 200),
        {"kind": "scene", "type": "counter", "from": 200, "to": 250, "props": {"to": 3}, "items": []},
        _photo("image", "photo-img-1.jpg", 250, 300),
        {"kind": "scene", "type": "illustration", "from": 300, "to": 400, "props": {"image": "illus-a.png"}, "items": []},
        _hook(400, 500, "photo-a.jpg", "question"),
    ]
    timeline.assign_drift(segments)
    assert [s["props"].get("drift") for s in segments] == [0, 1, None, 2, 3, 4]


def pic(name):
    return {"type": "illustration", "props": {"image": name}}


def text(kind, **extra):
    return {"type": kind, "props": {}, **extra}


def img(kind, name):
    return {"type": kind, "props": {"image": name}}


def card(name):
    return {"type": "person-card", "props": {"photo": name}}
















def test_pas_de_fond_sans_image():
    assert timeline._backdrops([text("counter"), text("quote")]) == [None, None]




def test_pas_de_fond_avec_l_illustration_voisine(job_with_offsets):
    plan = common.load_json(job_with_offsets / "plan.json")
    scenes = plan["parts"][0]["scenes"]
    name = illustration.key("a room", "argile")
    (job_with_offsets / "illustrations").mkdir(exist_ok=True)
    (job_with_offsets / "illustrations" / f"{name}.png").write_bytes(b"png")
    scenes[0].update(type="counter", props={"to": 9}, items=[])
    scenes[1].update(type="illustration", props={"prompt": "a room", "style": "argile"}, items=[])
    scenes[2].update(type="shape-diagram", props={"values": [1, 2]}, items=[])
    common.save_json(job_with_offsets / "plan.json", plan)
    tl = build(job_with_offsets)
    found = {s["type"]: s["props"] for s in tl["segments"] if s.get("kind") == "scene"}
    assert "backdrop" not in found["counter"]
    assert "backdrop" not in found["shape-diagram"]
    assert "backdrop" not in found["illustration"]
    saved = common.load_json(job_with_offsets / "plan.json")["parts"][0]["scenes"]
    assert all("backdrop" not in s["props"] for s in saved)




def test_une_photo_qui_ouvre_une_partie_est_en_plein_ecran(job_with_offsets):
    plan = common.load_json(job_with_offsets / "plan.json")
    scenes = plan["parts"][0]["scenes"]
    scenes[1].update(type="image", props={"query": "eiffel tower", "kicker": "Mai 2007"}, items=[], **{"break": True})
    common.save_json(job_with_offsets / "plan.json", plan)
    (job_with_offsets / "photo-img-eiffel-tower.jpg").write_bytes(b"jpg")
    (job_with_offsets / "photo-img-eiffel-tower.json").write_text('{"kind": "image", "person": "eiffel tower", "extension": "jpg"}', encoding="utf-8")
    tl = build(job_with_offsets)
    images = [s for s in tl["segments"] if s.get("type") == "image"]
    assert images and all(s["props"].get("frame") == "plein" for s in images if s.get("break"))



def test_le_fond_vient_d_une_image_deja_vue_au_moins_trois_scenes_avant():
    scenes = [pic("a.png"), text("quote"), text("stamp"), text("quote"), text("key-title"), text("mascot")]
    assert timeline._backdrops(scenes) == [None, None, None, None, "a.png", None]


def test_jamais_une_image_qui_arrive_plus_tard():
    scenes = [text("counter"), text("stamp"), text("quote"), text("key-title"), pic("a.png")]
    assert timeline._backdrops(scenes) == [None, None, None, None, None]


def test_pas_de_fond_venu_de_trop_loin():
    scenes = [pic("a.png")] + [text("quote"), text("stamp")] * 4
    assert all(b is None for b in timeline._backdrops(scenes)[6:])


def test_un_ecran_de_chiffres_prend_toujours_une_image_deja_vue():
    scenes = [pic("a.png"), text("quote"), pic("b.png"), text("counter")]
    assert timeline._backdrops(scenes)[3] == "b.png"
    loin = [pic("a.png")] + [text("map")] * 8 + [text("counter")]
    assert timeline._backdrops(loin)[-1] == "a.png"


def test_une_image_sert_de_fond_une_seule_fois():
    scenes = [pic("a.png"), text("quote"), text("stamp"), text("quote"), text("key-title"), text("mascot")]
    assert timeline._backdrops(scenes).count("a.png") == 1


def test_une_reconstitution_passe_avant_un_dessin_au_trait():
    trait = {"type": "illustration", "props": {"image": "t.png", "style": "trait"}}
    argile = {"type": "illustration", "props": {"image": "a.png", "style": "argile"}}
    scenes = [argile, trait, text("quote"), text("stamp"), text("quote"), text("key-title")]
    assert timeline._backdrops(scenes)[5] == "t.png"
    assert timeline._backdrops([trait, argile, text("quote"), text("stamp"), text("quote"), text("key-title")])[5] == "a.png"


def test_jamais_la_photo_d_une_fiche():
    scenes = [card("p.jpg"), text("counter"), text("stamp"), text("quote"), text("key-title")]
    assert timeline._backdrops(scenes) == [None] * 5


def test_les_types_sans_fond_n_en_recoivent_pas():
    scenes = [pic("a.png"), text("board"), text("list"), text("board"), text("list")]
    assert timeline._backdrops(scenes) == [None] * 5


def test_une_phrase_seule_prend_une_image_plus_ancienne_plutot_que_le_fond_noir():
    scenes = [pic("a.png")] + [text("quote"), text("stamp")] * 3 + [pic("b.png"), text("quote"), text("key-title")]
    assert timeline._backdrops(scenes)[-1] == "a.png"


def test_une_phrase_seule_ne_prend_jamais_l_image_voisine():
    scenes = [text("counter"), pic("b.png"), text("key-title")]
    assert timeline._backdrops(scenes)[-1] is None


def _store_archive(job, label, start, end):
    name = f"archive-{label}"
    (job / f"{name}.mp4").write_bytes(b"mp4")
    common.save_json(job / f"{name}.json", {"label": label, "at": start, "start": start, "end": end,
                                             "video": f"{name}.mp4", "kind": "archive"})


def test_archive_scene_gets_video_and_length(job_with_offsets):
    _store_archive(job_with_offsets, "fridge", 40.0, 45.2)
    stale = job_with_offsets / "parts" / "01" / "archive-old.mp4"
    stale.write_bytes(b"old")
    plan = common.load_json(job_with_offsets / "plan.json")
    plan["parts"][0]["scenes"][1].update(type="archive", props={"label": "fridge"}, items=[])
    plan["parts"][0]["scenes"][2].update(type="archive", props={"label": "lost"}, items=[])
    common.save_json(job_with_offsets / "plan.json", plan)
    tl = build(job_with_offsets)
    found, lost = [s for s in tl["segments"] if s.get("type") == "archive"]
    assert found["props"]["video"] == "archive-fridge.mp4"
    assert found["props"]["clip_seconds"] == 5.2
    assert found["props"]["label"] == "fridge"
    assert "video" not in lost["props"] and "clip_seconds" not in lost["props"]
    assert (job_with_offsets / "parts" / "01" / "archive-fridge.mp4").read_bytes() == b"mp4"
    assert not stale.exists()
    assert "clicks" not in found and isinstance(found["props"]["drift"], int)
    assert "drift" not in lost["props"]


def test_archive_never_used_for_cover(job_with_offsets):
    _store_archive(job_with_offsets, "fridge", 40.0, 45.2)
    plan = common.load_json(job_with_offsets / "plan.json")
    plan["parts"][0]["scenes"][0].update(type="archive", props={"label": "fridge"}, items=[])
    common.save_json(job_with_offsets / "plan.json", plan)
    tl = build(job_with_offsets)
    hooks = [s for s in tl["segments"] if s["kind"] == "hook"]
    assert all("photo" not in s["props"] for s in hooks)
    resolved = timeline._with_archive({"type": "archive", "props": {"label": "fridge"}},
                                      [{"label": "fridge", "start": 40.0, "end": 45.2, "video": "archive-fridge.mp4"}])
    assert timeline._opening_picture([resolved]) is None
    assert timeline._bookend_photos({"seg_01": resolved}, []) == (None, None)
    assert not timeline._shows_photo({"kind": "scene", **resolved})


def test_archive_staging_skips_a_missing_video(tmp_path):
    job, out = tmp_path / "job", tmp_path / "out"
    job.mkdir()
    out.mkdir()
    _store_archive(job, "fridge", 1.0, 5.0)
    common.save_json(job / "archive-gone.json", {"label": "gone", "start": 1.0, "end": 5.0, "video": "archive-gone.mp4", "kind": "archive"})
    staged = timeline._stage_archive(job, out)
    assert [s["video"] for s in staged] == ["archive-fridge.mp4"]
    assert sorted(p.name for p in out.iterdir()) == ["archive-fridge.mp4"]


def test_archive_without_times_keeps_its_video_and_plays_at_normal_speed():
    scene = timeline._with_archive({"type": "archive", "props": {"label": "Fridge"}}, [{"label": "fridge", "video": "archive-fridge.mp4"}])
    assert scene["props"] == {"label": "Fridge", "video": "archive-fridge.mp4"}


def test_timeline_always_gets_nearest_photo_behind():
    def text(kind):
        return {"type": kind, "props": {}}

    def pic(name):
        return {"type": "image", "props": {"image": name}}

    assert timeline._backdrops([pic("a.png"), text("quote"), text("timeline")])[2] == "a.png"
    assert timeline._backdrops([pic("a.png"), text("timeline")])[1] == "a.png"
    assert timeline._backdrops([text("timeline"), text("quote"), pic("b.png")])[0] is None


def test_early_title_gets_nearest_photo_behind():
    def text(kind):
        return {"type": kind, "props": {}}

    pic = {"type": "image", "props": {"image": "a.png"}}
    assert timeline._backdrops([pic, text("quote"), text("key-title")])[2] == "a.png"
    assert timeline._backdrops([pic, text("map"), text("key-title")])[2] == "a.png"
    assert timeline._backdrops([pic, text("key-title")])[1] is None
    assert timeline._backdrops([text("key-title"), pic])[0] is None


def test_hook_opens_on_portrait_of_first_person_card():
    card = {"type": "person-card", "props": {"name": "Licio Gelli", "photo": "photo-licio-gelli.jpg"}}
    place = {"type": "image", "props": {"query": "prison", "image": "photo-img-prison.jpg"}}
    assert timeline._opening_picture([card, place]) == "photo-licio-gelli.jpg"
    assert timeline._opening_picture([place, card]) == "photo-img-prison.jpg"
    assert timeline._opening_picture([{"type": "person-card", "props": {"name": "Un témoin"}}, place]) is None


def test_a_small_photo_is_never_shown_full_screen(tmp_path, monkeypatch):
    monkeypatch.setattr(timeline.face, "size", lambda path: [400, 300] if Path(path).name == "small.jpg" else [1600, 1200])
    assert timeline._image_frame(tmp_path, "small.jpg", 1) == "cadre"
    assert timeline._image_frame(tmp_path, "small.jpg", 0) == "cadre"
    assert timeline._image_frame(tmp_path, "big.jpg", 1) == "plein"
    assert timeline._image_frame(tmp_path, "big.jpg", 0) == "cadre"
    assert timeline._image_frame(tmp_path, "big.jpg", None) == "plein"
    assert timeline._image_frame(tmp_path, "small.jpg", None) == "cadre"


def _cut(kind_type, frm, cut=True):
    segment = _photo(kind_type, f"photo-{frm}.jpg", frm, frm + 100)
    if cut:
        segment["props"]["cutout"] = f"cut-photo-{frm}.png"
    if kind_type == "image":
        segment["props"]["headline"] = "979 sociétés"
    return segment


def _map(frm):
    return {"kind": "scene", "type": "map", "from": frm, "to": frm + 100, "props": {"focus": "europe", "places": []}, "items": []}


def test_no_scene_ever_moves_even_with_a_cutout():
    kinds = ["person-card", "image", "person-card", "map", "person-card", "map", "image"]
    segments = [_map(i * 100) if k == "map" else _cut(k, i * 100) for i, k in enumerate(kinds)]
    timeline.finish_segments(segments)
    assert not any(s["props"].get("motion") for s in segments)


def test_staging_adds_the_cutout_and_the_scenes_receive_it(tmp_path, monkeypatch):
    from ideo import cutout

    job = tmp_path / "job"
    job.mkdir()
    out = tmp_path / "part"
    out.mkdir()
    common.save_json(job / "photo-a-b.json", {"person": "A B", "extension": "jpg"})
    (job / "photo-a-b.jpg").write_bytes(b"jpg-a")
    common.save_json(job / "photo-img-tower.json", {"person": "tower", "kind": "image", "extension": "jpg"})
    (job / "photo-img-tower.jpg").write_bytes(b"jpg-t")
    common.save_json(job / "photo-logo.json", {"person": "Logo", "kind": "logo", "extension": "png"})
    (job / "photo-logo.png").write_bytes(b"png-l")
    (out / "cut-old.png").write_bytes(b"old")

    def fake_cut(src, dst):
        Path(dst).write_bytes(b"cut")
        return True

    monkeypatch.setattr(cutout, "cut", fake_cut)
    monkeypatch.setattr(face, "size", lambda path: [800, 1200])
    staged = {p["person"]: p for p in timeline._stage_photo(job, out)}
    assert staged["A B"]["cutout"] == "cut-photo-a-b.png"
    assert staged["tower"]["cutout"] == "cut-photo-img-tower.png"
    assert "cutout" not in staged["Logo"]
    assert (out / "cut-photo-a-b.png").exists() and not (out / "cut-old.png").exists()
    card = timeline._with_photo({"type": "person-card", "props": {"name": "A B", "photo": True}}, list(staged.values()))
    assert card["props"]["cutout"] == "cut-photo-a-b.png"
    assert card["props"]["photo_size"] == [800, 1200]


def test_plein_is_obeyed_even_on_a_small_photo_that_opens_the_video_or_an_act(tmp_path, monkeypatch):
    monkeypatch.setattr(timeline.face, "size", lambda path: [400, 300])
    assert timeline._frame_of(tmp_path, {"image": "small.jpg", "plein": True}, None) == "plein"
    assert timeline._frame_of(tmp_path, {"image": "small.jpg", "plein": True}, 0) == "plein"
    assert timeline._frame_of(tmp_path, {"image": "small.jpg"}, None) == "cadre"


def test_a_number_screen_takes_an_older_photo_again_rather_than_a_black_screen():
    scenes = [pic("a.png"), text("counter"), text("quote"), text("stamp"), text("counter")]
    assert timeline._backdrops(scenes) == [None, "a.png", None, None, "a.png"]


def test_a_body_scene_sits_on_a_photo_like_the_other_text_screens():
    scenes = [pic("a.png"), text("quote"), text("stamp"), text("quote"), text("body")]
    assert timeline._backdrops(scenes)[-1] == "a.png"


def test_the_hook_of_a_video_that_opens_on_an_archive_takes_the_cover_picture():
    clip = {"type": "archive", "props": {"clip": "archive-desert.mp4"}}
    desert = {"type": "image", "props": {"query": "desert", "image": "photo-img-desert.jpg"}}
    subject = {"type": "image", "props": {"query": "tower", "image": "photo-img-tower.jpg"}}
    assert timeline._cover_picture({"cover": "tower"}, [clip, desert, subject]) == "photo-img-tower.jpg"
    assert timeline._cover_picture({}, [clip, desert, subject]) is None
    assert timeline._cover_picture({"cover": "tower"}, [desert, subject]) is None



def test_a_board_card_carries_the_face_of_its_photo():
    staged = [{"person": "Licio Gelli", "image": "photo-licio-gelli.jpg", "face": [0.4, 0.02, 0.2, 0.1], "photo_size": [600, 1800]}]
    scene = {"type": "board", "props": {"nodes": [{"label": "Licio Gelli", "photo": True}, {"label": "Un compte"}]}}
    nodes = timeline._with_photo(scene, staged)["props"]["nodes"]
    assert nodes[0] == {"label": "Licio Gelli", "photo": "photo-licio-gelli.jpg", "face": [0.4, 0.02, 0.2, 0.1], "photo_size": [600, 1800]}
    assert nodes[1] == {"label": "Un compte"}
