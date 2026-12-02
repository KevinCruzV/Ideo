from pathlib import Path

import pytest

from ideo import common, face, photo, scene_schema, timeline

VISION = face._boxes


def test_the_largest_face_is_kept_with_a_top_left_origin(monkeypatch):
    monkeypatch.setattr(face, "_boxes", lambda path: [(0.1, 0.7, 0.1, 0.1), (0.2, 0.4, 0.5, 0.3)])
    assert face.detect(Path("x.jpg")) == pytest.approx([0.2, 0.3, 0.5, 0.3])


def test_a_box_crossing_the_edges_is_clamped(monkeypatch):
    monkeypatch.setattr(face, "_boxes", lambda path: [(-0.1, 0.8, 0.4, 0.3)])
    assert face.detect(Path("x.jpg")) == pytest.approx([0.0, 0.0, 0.3, 0.2])


def test_no_face_gives_none(monkeypatch):
    monkeypatch.setattr(face, "_boxes", lambda path: [])
    assert face.detect(Path("x.jpg")) is None


@pytest.mark.parametrize("error", [ImportError("Vision"), ValueError("objc"), OSError("disque")])
def test_any_failure_gives_none(monkeypatch, error):
    def boom(path):
        raise error

    monkeypatch.setattr(face, "_boxes", boom)
    assert face.detect(Path("x.jpg")) is None


def test_an_unreadable_file_gives_none(tmp_path, monkeypatch):
    monkeypatch.setattr(face, "_boxes", VISION)
    bad = tmp_path / "photo.jpg"
    bad.write_bytes(b"pas une image")
    assert face.detect(bad) is None


def test_the_size_is_read_from_sips(monkeypatch):
    monkeypatch.setattr(face, "_sips", lambda path: "/x/photo.jpg\n  pixelWidth: 814\n  pixelHeight: 1145\n")
    assert face.size(Path("photo.jpg")) == [814, 1145]


@pytest.mark.parametrize("output", ["", "pixelWidth: 0\npixelHeight: 10\n", "pixelWidth: 12\n"])
def test_an_unknown_size_gives_none(monkeypatch, output):
    monkeypatch.setattr(face, "_sips", lambda path: output)
    assert face.size(Path("photo.jpg")) is None


def test_sips_failure_gives_none(monkeypatch):
    def boom(path):
        raise OSError("sips absent")

    monkeypatch.setattr(face, "_sips", boom)
    assert face.size(Path("photo.jpg")) is None


@pytest.fixture
def job(tmp_path):
    path = tmp_path / "job"
    path.mkdir()
    return path


def test_a_manual_portrait_stores_its_face(job, tmp_path, monkeypatch):
    monkeypatch.setattr(face, "detect", lambda path: [0.2, 0.3, 0.4, 0.3])
    local = tmp_path / "portrait.jpg"
    local.write_bytes(b"jpg")
    photo.add_manual(job, "Jeanne Martin", local, "Collection personnelle")
    assert common.load_json(job / "photo-jeanne-martin.json")["face"] == [0.2, 0.3, 0.4, 0.3]


def test_a_logo_or_a_portrait_without_face_has_no_face_key(job, tmp_path, monkeypatch):
    local = tmp_path / "logo.png"
    local.write_bytes(b"png")
    monkeypatch.setattr(face, "detect", lambda path: [0.2, 0.3, 0.4, 0.3])
    photo.add_manual(job, "Marque X", local, "site officiel", kind=photo.LOGO)
    assert "face" not in common.load_json(job / "photo-marque-x.json")
    monkeypatch.setattr(face, "detect", lambda path: None)
    photo.add_manual(job, "Jeanne Martin", local, "Collection personnelle")
    assert "face" not in common.load_json(job / "photo-jeanne-martin.json")


def test_a_downloaded_portrait_stores_its_face(job, monkeypatch):
    found = {"kind": photo.PERSON, "person": "Ada Lovelace", "title": "Ada Lovelace", "author": "A", "license": "CC0",
             "license_url": "", "source_url": "https://x", "file_url": "https://x/a.jpg", "extension": "jpg"}
    monkeypatch.setattr(photo, "find", lambda name, lang: dict(found))
    monkeypatch.setattr(photo, "_download", lambda url, dest: dest.write_bytes(b"jpg"))
    monkeypatch.setattr(face, "detect", lambda path: [0.1, 0.2, 0.3, 0.4])
    photo.run(job, "Ada Lovelace")
    assert common.load_json(job / "photo-ada-lovelace.json")["face"] == [0.1, 0.2, 0.3, 0.4]
    monkeypatch.setattr(photo, "find", lambda name, lang: {**found, "kind": photo.ARTWORK, "person": "La nuit"})
    photo.run(job, "La nuit")
    assert "face" not in common.load_json(job / "photo-la-nuit.json")


def test_staging_reads_the_size_of_photos_with_a_face(job, tmp_path, monkeypatch):
    out = tmp_path / "part"
    out.mkdir()
    common.save_json(job / "photo-a-b.json", {"person": "A B", "extension": "jpg", "face": [0.2, 0.3, 0.4, 0.3]})
    (job / "photo-a-b.jpg").write_bytes(b"jpg")
    common.save_json(job / "photo-c-d.json", {"person": "C D", "extension": "jpg"})
    (job / "photo-c-d.jpg").write_bytes(b"jpg")
    seen = []
    monkeypatch.setattr(face, "size", lambda path: seen.append(path.name) or [800, 1200])
    staged = {p["person"]: p for p in timeline._stage_photo(job, out)}
    assert staged["A B"]["photo_size"] == [800, 1200]
    assert "photo_size" not in staged["C D"]
    assert seen == ["photo-a-b.jpg"]
    monkeypatch.setattr(face, "size", lambda path: None)
    assert "photo_size" not in {p["person"]: p for p in timeline._stage_photo(job, out)}["A B"]


def card(**props):
    return {"type": "person-card", "say": "x", "props": {"name": "Ada Lovelace", "photo": True, **props}, "items": []}


def test_the_person_card_gets_the_face_and_the_photo_size():
    staged = [{"person": "Ada Lovelace", "image": "photo-ada.jpg", "face": [0.2, 0.3, 0.4, 0.3], "photo_size": [800, 1200]}]
    props = timeline._with_photo(card(), staged)["props"]
    assert props["photo"] == "photo-ada.jpg"
    assert props["face"] == [0.2, 0.3, 0.4, 0.3] and props["photo_size"] == [800, 1200]


@pytest.mark.parametrize("extra", [{}, {"face": [0.2, 0.3, 0.4, 0.3]}, {"photo_size": [800, 1200]},
                                   {"face": [0.2, 0.3], "photo_size": [800, 1200]}, {"face": [0.2, 0.3, 0.4, 0.3], "photo_size": "800"}])
def test_an_incomplete_face_is_not_copied(extra):
    staged = [{"person": "Ada Lovelace", "image": "photo-ada.jpg", **extra}]
    props = timeline._with_photo(card(), staged)["props"]
    assert props["photo"] == "photo-ada.jpg"
    assert "face" not in props and "photo_size" not in props


def test_the_face_is_a_timeline_prop():
    assert {"face", "photo_size"} <= scene_schema.TIMELINE_PROPS


def test_staging_backfills_the_face_of_older_portraits(job, tmp_path, monkeypatch):
    out = tmp_path / "part"
    out.mkdir()
    common.save_json(job / "photo-a-b.json", {"person": "A B", "extension": "jpg", "title": "t"})
    (job / "photo-a-b.jpg").write_bytes(b"jpg")
    common.save_json(job / "photo-c-d.json", {"kind": photo.ARTWORK, "person": "C D", "extension": "jpg"})
    (job / "photo-c-d.jpg").write_bytes(b"jpg")
    common.save_json(job / "photo-e-f.json", {"person": "E F", "extension": "jpg", "face": [0.5, 0.5, 0.1, 0.1]})
    (job / "photo-e-f.jpg").write_bytes(b"jpg")
    seen = []
    monkeypatch.setattr(face, "_boxes", lambda path: seen.append(path.name) or [(0.2, 0.4, 0.4, 0.3)])
    monkeypatch.setattr(face, "size", lambda path: [800, 1200])
    staged = {p["person"]: p for p in timeline._stage_photo(job, out)}
    assert seen == ["photo-a-b.jpg"]
    assert staged["A B"]["face"] == [0.2, 0.3, 0.4, 0.3] and staged["A B"]["photo_size"] == [800, 1200]
    assert common.load_json(job / "photo-a-b.json") == {"person": "A B", "extension": "jpg", "title": "t", "face": [0.2, 0.3, 0.4, 0.3],
                                                         "face_of": photo.digest(job / "photo-a-b.jpg")}
    assert "face" not in staged["C D"]
    assert staged["E F"]["face"] == [0.5, 0.5, 0.1, 0.1]


def test_staging_backfill_never_raises(job, tmp_path, monkeypatch):
    out = tmp_path / "part"
    out.mkdir()
    common.save_json(job / "photo-a-b.json", {"person": "A B", "extension": "jpg"})
    (job / "photo-a-b.jpg").write_bytes(b"jpg")

    def boom(path):
        raise RuntimeError("vision")

    monkeypatch.setattr(face, "_boxes", boom)
    staged = timeline._stage_photo(job, out)
    assert len(staged) == 1 and "face" not in staged[0]
    assert "face" not in common.load_json(job / "photo-a-b.json")


def test_two_faces_of_similar_size_give_none(monkeypatch):
    monkeypatch.setattr(face, "_boxes", lambda path: [(0.1, 0.1, 0.5, 0.5), (0.6, 0.1, 0.25, 0.5)])
    assert face.detect(Path("x.jpg")) is None
    monkeypatch.setattr(face, "_boxes", lambda path: [(0.6, 0.1, 0.4, 0.4), (0.1, 0.1, 0.5, 0.5)])
    assert face.detect(Path("x.jpg")) is None


def test_a_small_face_in_the_background_does_not_hide_the_main_one(monkeypatch):
    monkeypatch.setattr(face, "_boxes", lambda path: [(0.1, 0.5, 0.5, 0.5), (0.6, 0.1, 0.25, 0.25), (0.7, 0.7, 0.1, 0.1)])
    assert face.detect(Path("x.jpg")) == pytest.approx([0.1, 0.0, 0.5, 0.5])


def test_unreadable_file_signals_a_failed_detection(tmp_path):
    bad = tmp_path / "photo.jpg"
    bad.write_bytes(b"pas une image")
    assert face.text_boxes(bad) is None
    assert VISION(bad) is None


def test_a_failed_face_detection_gives_no_face(monkeypatch):
    monkeypatch.setattr(face, "_boxes", lambda path: None)
    assert face.detect(Path("x.jpg")) is None
