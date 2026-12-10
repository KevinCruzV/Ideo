from pathlib import Path

from ideo import cutout


def test_a_failing_vision_gives_no_cutout(tmp_path, monkeypatch):
    def boom(src, dst):
        raise RuntimeError("no vision")

    monkeypatch.setattr(cutout, "_mask", boom)
    assert cutout.cut(tmp_path / "a.jpg", tmp_path / "a.png") is False


def test_no_subject_gives_no_cutout(tmp_path, monkeypatch):
    monkeypatch.setattr(cutout, "_mask", lambda src, dst: False)
    assert cutout.cut(tmp_path / "a.jpg", tmp_path / "a.png") is False


def _fake_mask(share):
    def mask(src, dst):
        Path(dst).write_bytes(b"png")
        return True

    return mask


def test_a_subject_too_small_or_covering_everything_is_refused(tmp_path, monkeypatch):
    for share in (0.02, 0.95):
        monkeypatch.setattr(cutout, "_mask", _fake_mask(share))
        monkeypatch.setattr(cutout, "_share", lambda png, s=share: s)
        dst = tmp_path / "a.png"
        assert cutout.cut(tmp_path / "a.jpg", dst) is False
        assert not dst.exists()


def test_a_clear_subject_is_kept(tmp_path, monkeypatch):
    monkeypatch.setattr(cutout, "_mask", _fake_mask(0.3))
    monkeypatch.setattr(cutout, "_share", lambda png: 0.3)
    dst = tmp_path / "a.png"
    assert cutout.cut(tmp_path / "a.jpg", dst) is True
    assert dst.exists()


def test_the_cutout_is_computed_once_per_photo(tmp_path, monkeypatch):
    job = tmp_path / "job"
    job.mkdir()
    image = job / "photo-a.jpg"
    image.write_bytes(b"jpeg-a")
    other = job / "photo-b.jpg"
    other.write_bytes(b"jpeg-b")
    calls = []

    def fake_cut(src, dst):
        calls.append(Path(src).name)
        if Path(src).name == "photo-b.jpg":
            return False
        Path(dst).write_bytes(b"png")
        return True

    monkeypatch.setattr(cutout, "cut", fake_cut)
    first = cutout.cached(job, image)
    assert first is not None and first.exists()
    assert cutout.cached(job, image) == first
    assert cutout.cached(job, other) is None
    assert cutout.cached(job, other) is None
    assert calls == ["photo-a.jpg", "photo-b.jpg"]
