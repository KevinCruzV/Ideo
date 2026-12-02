import json

from ideo import face, pipeline, timeline


def _plan():
    return {"lang": "fr", "parts": [{"n": 1, "title": "t", "hook": "Accroche.", "scenes": [
        {"type": "person-card", "say": "Une personne.", "props": {"name": "Ada", "role": "r", "photo": True}}]}]}


def _store(job, name, data, meta):
    (job / f"{name}.jpg").write_bytes(data)
    (job / f"{name}.json").write_text(json.dumps(meta), encoding="utf-8")


def test_replacing_a_photo_changes_the_render_fingerprint(tmp_path):
    plan = _plan()
    part = plan["parts"][0]
    _store(tmp_path, "photo-ada", b"one", {"kind": "person", "person": "Ada", "extension": "jpg"})
    before = pipeline.part_hash(plan, part, tmp_path)
    assert pipeline.part_hash(plan, part, tmp_path) == before
    _store(tmp_path, "photo-ada", b"two", {"kind": "person", "person": "Ada", "extension": "jpg"})
    assert pipeline.part_hash(plan, part, tmp_path) != before


def test_a_face_measured_on_another_image_is_measured_again(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(face, "detect", lambda path: calls.append(path) or [0.4, 0.3, 0.2, 0.2])
    _store(tmp_path, "photo-ada", b"cropped", {"kind": "person", "extension": "jpg", "face": [0.1, 0.1, 0.1, 0.1],
                                                "face_of": "old"})
    entry = timeline._backfill_face(tmp_path, {"kind": "person", "image": "photo-ada.jpg", "face": [0.1, 0.1, 0.1, 0.1],
                                               "face_of": "old"})
    assert entry["face"] == [0.4, 0.3, 0.2, 0.2]
    again = timeline._backfill_face(tmp_path, json.loads((tmp_path / "photo-ada.json").read_text()) | {"image": "photo-ada.jpg"})
    assert again["face"] == [0.4, 0.3, 0.2, 0.2]
    assert len(calls) == 1

