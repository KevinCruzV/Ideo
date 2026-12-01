import pytest

from ideo import archive, common


def test_parse_moment_reads_minutes_and_hours():
    assert archive.parse_moment("0:35 fridge", 600) == (35.0, "fridge")
    assert archive.parse_moment("1:02:03  lidar  sensor ", None) == (3723.0, "lidar sensor")


@pytest.mark.parametrize("arg", ["35 fridge", "0:75 fridge", "0:35", "fridge", "9:00 fridge"])
def test_parse_moment_refuses_bad_input(arg):
    with pytest.raises(common.IdeoError):
        archive.parse_moment(arg, 500)


def test_window_is_clamped():
    assert archive.window(5, 600) == (0.0, 20.0)
    assert archive.window(595, 600) == (580.0, 600.0)
    assert archive.window(100, None) == (85.0, 115.0)


def test_bad_frame_rejects_big_face_and_flat_picture():
    assert archive.bad_frame([(0.3, 0.3, 0.25, 0.2)], 40, []) is True
    assert archive.bad_frame([(0.1, 0.1, 0.1, 0.1)], 40, []) is False
    assert archive.bad_frame([(0.1, 0.1, 0.1, 0.1)], 5, []) is True
    assert archive.bad_frame([], 5, []) is True
    assert archive.bad_frame([], 40, []) is False


def test_bad_frame_rejects_title_cards():
    assert archive.bad_frame([], 40, [(0.1, 0.4, 0.5, 0.05), (0.1, 0.3, 0.4, 0.05)]) is True
    assert archive.bad_frame([], 40, [(0.1, 0.1, 0.2, 0.05)]) is False


def test_in_skip():
    skip = [{"s": 10.0, "e": 20.0, "kind": "sponsor"}]
    assert archive.in_skip(15, skip) and not archive.in_skip(25, skip)


def test_pick_takes_longest_run_centred_and_capped():
    good = [False] * 4 + [True] * 20 + [False] * 6
    assert archive.pick(good, 100.0, 105.0) == (104.0, 110.0)


def test_pick_breaks_ties_by_distance_to_moment():
    good = [True] * 10 + [False] + [True] * 10
    assert archive.pick(good, 0.0, 9.0) == (5.5, 10.5)


def test_pick_refuses_short_runs():
    assert archive.pick([True] * 7 + [False] * 10, 0.0, 1.0) is None


def test_slug_matches_openverse():
    assert archive.slug("Lidar Sensor!") == "lidar-sensor"


def make_job(tmp_path, duration=600, skip=None):
    job = tmp_path / "job"
    job.mkdir()
    common.save_json(job / "info.json", {"webpage_url": "https://www.youtube.com/watch?v=abc", "duration": duration, "skip": skip or []})
    return job


def write_stored(job, label, at, start, end):
    name = f"archive-{archive.slug(label)}"
    (job / f"{name}.mp4").write_bytes(b"x")
    common.save_json(job / f"{name}.json", {"label": label, "at": at, "start": start, "end": end, "video": f"{name}.mp4", "kind": "archive"})


def fake_download(url, start, end, tmp, log):
    tmp.mkdir(parents=True, exist_ok=True)
    video = tmp / "src.mp4"
    video.write_bytes(b"x")
    return video


def fake_cut(video, a, b, start, dest, log):
    dest.write_bytes(b"clip")


def test_find_reuses_existing_clip(tmp_path, monkeypatch):
    job = make_job(tmp_path, duration=600)
    write_stored(job, "fridge", at=35.0, start=40.0, end=45.0)
    monkeypatch.setattr(archive, "_download", lambda *a: pytest.fail("ne doit pas télécharger"))
    assert archive.find(job, "0:35 fridge") == "OK archive : « fridge » : 5,0 s trouvées à 0:40"


def test_find_replaces_clip_when_moment_changes(tmp_path, monkeypatch):
    job = make_job(tmp_path, duration=600)
    write_stored(job, "fridge", at=35.0, start=40.0, end=45.0)
    monkeypatch.setattr(archive, "_download", fake_download)
    monkeypatch.setattr(archive, "_frames", lambda *a: [([], [], 40.0)] * 60)
    monkeypatch.setattr(archive, "_cut", fake_cut)
    archive.find(job, "2:00 fridge")
    assert archive.stored(job, "fridge")["at"] == 120.0
    assert not (job / ".archive-tmp").exists()


def test_find_writes_clip_and_json(tmp_path, monkeypatch):
    job = make_job(tmp_path, duration=600)
    monkeypatch.setattr(archive, "_download", fake_download)
    frames = [([(0.2, 0.2, 0.4, 0.4)], [], 40.0)] * 10 + [([], [], 40.0)] * 20 + [([(0.2, 0.2, 0.4, 0.4)], [], 40.0)] * 30
    monkeypatch.setattr(archive, "_frames", lambda *a: frames)
    monkeypatch.setattr(archive, "_cut", fake_cut)
    line = archive.find(job, "1:00 oil rig")
    assert line == "OK archive : « oil rig » : 6,0 s trouvées à 0:52"
    assert archive.stored(job, "oil rig") == {"label": "oil rig", "at": 60.0, "start": 52.0, "end": 58.0, "video": "archive-oil-rig.mp4", "kind": "archive"}
    assert (job / "archive-oil-rig.mp4").exists()


def test_find_says_none_when_all_faces(tmp_path, monkeypatch):
    job = make_job(tmp_path, duration=600)
    write_stored(job, "fridge", at=10.0, start=12.0, end=17.0)
    monkeypatch.setattr(archive, "_download", fake_download)
    monkeypatch.setattr(archive, "_frames", lambda *a: [([(0.2, 0.2, 0.4, 0.4)], [], 40.0)] * 60)
    monkeypatch.setattr(archive, "_cut", lambda *a: pytest.fail("ne doit pas couper"))
    assert archive.find(job, "0:35 fridge") == "OK archive : « fridge » : aucun plan sans visage"
    assert archive.stored(job, "fridge") is None
    assert not (job / "archive-fridge.mp4").exists()


def test_find_skips_sponsor_segments(tmp_path, monkeypatch):
    job = make_job(tmp_path, duration=600, skip=[{"s": 20.0, "e": 50.0, "kind": "sponsor"}])
    monkeypatch.setattr(archive, "_download", fake_download)
    monkeypatch.setattr(archive, "_frames", lambda *a: [([], [], 40.0)] * 60)
    monkeypatch.setattr(archive, "_cut", lambda *a: pytest.fail("ne doit pas couper"))
    assert archive.find(job, "0:35 fridge") == "OK archive : « fridge » : aucun plan sans visage"


def test_find_cleans_tmp_on_error(tmp_path, monkeypatch):
    job = make_job(tmp_path, duration=600)
    monkeypatch.setattr(archive, "_download", fake_download)

    def broken(*a):
        raise common.IdeoError("ffmpeg en panne")

    monkeypatch.setattr(archive, "_frames", broken)
    with pytest.raises(common.IdeoError):
        archive.find(job, "0:35 fridge")
    assert not (job / ".archive-tmp").exists()


def test_all_stored_lists_archive_json(tmp_path):
    job = make_job(tmp_path)
    write_stored(job, "fridge", at=35.0, start=40.0, end=45.0)
    write_stored(job, "oil rig", at=60.0, start=52.0, end=58.0)
    assert sorted(s["label"] for s in archive.all_stored(job)) == ["fridge", "oil rig"]


def test_run_needs_a_moment(tmp_path):
    with pytest.raises(common.IdeoError):
        archive.run(make_job(tmp_path), [])


def test_run_checks_every_moment_first(tmp_path, monkeypatch):
    job = make_job(tmp_path)
    monkeypatch.setattr(archive, "_download", lambda *a: pytest.fail("ne doit pas télécharger"))
    with pytest.raises(common.IdeoError):
        archive.run(job, ["0:35 fridge", "oil rig"])


def test_failed_download_keeps_previous_clip(tmp_path, monkeypatch):
    job = make_job(tmp_path, duration=600)
    write_stored(job, "fridge", at=35.0, start=40.0, end=45.0)

    def offline(*a):
        raise common.IdeoError("YouTube injoignable")

    monkeypatch.setattr(archive, "_download", offline)
    with pytest.raises(common.IdeoError):
        archive.find(job, "2:00 fridge")
    assert archive.stored(job, "fridge")["at"] == 35.0
    assert (job / "archive-fridge.mp4").exists()


def test_run_refuses_same_label_twice(tmp_path, monkeypatch):
    job = make_job(tmp_path)
    monkeypatch.setattr(archive, "_download", lambda *a: pytest.fail("ne doit pas télécharger"))
    with pytest.raises(common.IdeoError, match="deux fois"):
        archive.run(job, ["0:35 Oil rig", "1:00 oil  rig!"])
