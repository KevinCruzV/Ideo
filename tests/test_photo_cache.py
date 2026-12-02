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


def test_a_loud_breath_inside_a_pause_is_muted():
    import numpy as np
    from ideo import pacing
    rate = pacing.RATE
    t = np.arange(int(2.0 * rate)) / rate
    pcm = np.zeros_like(t)
    word = (t < 0.5) | ((t >= 1.3) & (t < 1.8))
    pcm[word] = 8000 * np.sin(2 * np.pi * 150 * t[word])
    breath = (t >= 0.8) & (t < 0.95)
    pcm[breath] = np.random.default_rng(1).normal(0, 2500, breath.sum())
    pcm = pcm.astype(np.int16)
    words = [{"w": "1988 :", "s": 0.0, "e": 0.5}, {"w": "Lassus", "s": 1.3, "e": 1.8}]
    out = pacing.gate_breaths(pcm, words).astype(np.float64)
    gap = out[int(0.8 * rate):int(0.95 * rate)]
    assert np.sqrt((gap ** 2).mean()) < 30
    kept = out[int(1.35 * rate):int(1.75 * rate)]
    assert np.sqrt((kept ** 2).mean()) > 4000
