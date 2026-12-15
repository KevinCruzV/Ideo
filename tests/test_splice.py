import re
from pathlib import Path

import pytest

from ideo import splice


def scene(start, end, **more):
    return {"kind": "scene", "type": "image", "from": start, "to": end, "props": {"query": "pont"},
            "items": [{"el": "caption", "at": start + 9}], "beats": [start + 40], **more}


def caption(start, text="mot"):
    return {"words": [{"w": text, "from": start, "to": start + 10}], "from": start, "to": start + 10}


def timeline(lengths, **more):
    segments, cursor = [], 0
    for length in lengths:
        segments.append(scene(cursor, cursor + length))
        cursor += length
    return {"fps": 30, "watermark": "@x", "durationInFrames": cursor, "segments": segments,
            "captions": [caption(s["from"] + 5) for s in segments], **more}


def test_a_scene_keeps_its_relative_shape_when_it_only_moves():
    assert splice.relative(scene(100, 220)) == splice.relative(scene(140, 260))
    assert splice.relative(scene(100, 220)) != splice.relative(scene(100, 230))


def test_the_same_timeline_needs_no_new_picture():
    old = timeline([200, 200, 200, 200])
    assert splice.ranges(old, old) == []
    assert splice.pieces(old, old, []) == [("old", 0, 800)]


def test_a_longer_scene_is_rendered_alone_and_the_rest_slides():
    old = timeline([200, 200, 200, 200])
    new = timeline([200, 220, 200, 200])
    assert splice.changed(new, old) == [1]
    assert splice.ranges(new, old) == [(170, 458)]
    assert splice.pieces(new, old, [(170, 458)]) == [("old", 0, 170), ("new", 170, 458), ("old", 438, 800)]


def test_the_last_scene_is_rendered_to_the_end():
    old = timeline([200, 200, 200])
    new = timeline([200, 200, 260])
    assert splice.ranges(new, old) == [(370, 660)]
    assert splice.pieces(new, old, [(370, 660)]) == [("old", 0, 370), ("new", 370, 660)]


def test_two_close_changes_make_one_range():
    old = timeline([200, 100, 100, 200])
    new = timeline([200, 110, 120, 200])
    assert splice.ranges(new, old) == [(170, 468)]


def test_a_changed_subtitle_is_rendered_even_in_an_unchanged_scene():
    old = timeline([200, 200, 200])
    new = timeline([200, 200, 200])
    new["captions"][1] = caption(205, "autre")
    assert splice.ranges(new, old) == [(175, 245)]


def test_another_signature_or_scene_count_forbids_the_splice():
    old = timeline([200, 200])
    assert splice.comparable(timeline([200, 200]), old) is True
    assert splice.comparable(timeline([200, 200], watermark="@y"), old) is False
    assert splice.comparable(timeline([200, 100, 100]), old) is False


def test_the_share_of_new_pictures():
    assert splice.share([(0, 100), (300, 400)], 800) == pytest.approx(0.25)


def test_the_dissolve_matches_the_renderer():
    flow = (Path(splice.__file__).resolve().parent.parent / "render" / "src" / "docu" / "flow.ts").read_text(encoding="utf-8")
    assert int(re.search(r"export const DISSOLVE = (\d+);", flow).group(1)) == splice.DISSOLVE


def test_subtitles_after_a_longer_scene_only_slide():
    old = timeline([200, 200, 200, 200])
    new = timeline([200, 220, 200, 200])
    assert splice.ranges(new, old) == [(170, 458)]


def test_a_picture_replaced_under_the_same_name_is_rendered_again():
    old = timeline([200, 200, 200, 200])
    old["segments"][2]["props"] = {"image": "photo-img-pont.jpg"}
    new = timeline([200, 200, 200, 200])
    new["segments"][2]["props"] = {"image": "photo-img-pont.jpg"}
    assert splice.ranges(new, old) == []
    assert splice.changed(new, old, {"photo-img-pont.jpg"}) == [2]
    assert splice.ranges(new, old, {"photo-img-pont.jpg"}) == [(370, 638)]


def test_a_replaced_file_used_outside_the_scenes_forbids_the_splice():
    old = timeline([200, 200], endCard={"cover": {"photo": "photo-a.jpg"}})
    new = timeline([200, 200], endCard={"cover": {"photo": "photo-a.jpg"}})
    assert splice.comparable(new, old) is True
    assert splice.comparable(new, old, {"photo-a.jpg"}) is False


def test_scenes_sharing_the_backdrop_of_a_changed_scene_are_rendered_too():
    def build(lengths):
        made = timeline(lengths)
        for i in (1, 2):
            made["segments"][i]["props"] = {"text": "Titre", "backdrop": "photo-img-pont.jpg"}
        return made

    assert splice.changed(build([200, 220, 200, 200]), build([200, 200, 200, 200])) == [1, 2]


def test_the_scene_after_a_changed_one_is_rendered_when_it_has_a_backdrop():
    old = timeline([200, 200, 200, 200])
    new = timeline([200, 220, 200, 200])
    for made in (old, new):
        made["segments"][2]["props"] = {"text": "Titre", "backdrop": "photo-img-rue.jpg"}
    assert splice.changed(new, old) == [1, 2]


def test_the_card_that_opens_the_act_is_rendered_with_a_changed_scene():
    old = timeline([200, 200, 200, 200])
    new = timeline([200, 200, 220, 200])
    for made in (old, new):
        made["segments"][1]["break"] = True
    assert splice.changed(new, old) == [1, 2]


def test_files_named_in_a_scene_are_found():
    found = splice.files({"props": {"image": "photo-img-pont.jpg", "video": "archive-rue.mp4", "text": "Le pont.jpg est beau"},
                          "cutout": {"src": "cut-photo-x.png"}})
    assert found == {"photo-img-pont.jpg", "archive-rue.mp4", "cut-photo-x.png"}
