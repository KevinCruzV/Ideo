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


def test_bad_frame_rejects_failed_detection():
    assert archive.bad_frame(None, 40, []) is True
    assert archive.bad_frame([], 40, None) is True


def test_bad_frame_rejects_title_cards():
    assert archive.bad_frame([], 40, [(0.1, 0.4, 0.5, 0.05), (0.1, 0.3, 0.4, 0.05)]) is True
    assert archive.bad_frame([], 40, [(0.1, 0.1, 0.2, 0.05)]) is False


def test_in_skip():
    skip = [(10.0, 20.0)]
    assert archive.in_skip(15, skip) and not archive.in_skip(25, skip)


def test_pick_centres_on_the_moment_inside_the_run():
    good = [False] * 4 + [True] * 20 + [False] * 6
    assert archive.pick(good, 100.0, 105.0) == (102.0, 108.0)


def test_pick_stays_inside_the_run_near_its_end():
    good = [False] * 4 + [True] * 20 + [False] * 6
    assert archive.pick(good, 100.0, 120.0) == (105.5, 111.5)


def test_pick_breaks_ties_by_distance_to_moment():
    good = [True] * 10 + [False] + [True] * 10
    assert archive.pick(good, 0.0, 9.0) == (5.5, 10.0)


def test_pick_prefers_the_nearest_run_once_both_are_long_enough():
    good = [True] * 13 + [False] + [True] * 30
    assert archive.pick(good, 0.0, 3.0) == (0.0, 6.0)


def test_pick_refuses_short_runs():
    assert archive.pick([True] * 8 + [False] * 10, 0.0, 1.0) is None
    assert archive.pick([True] * 9 + [False] * 10, 0.0, 1.0) == (0.0, 4.0)


@pytest.mark.parametrize("good", [
    [False] * 4 + [True] * 20 + [False] * 6,
    [True] * 9 + [False] + [True] * 12 + [False],
    [True] * 13 + [False] + [True] * 30,
    [False] + [True] * 9 + [False] * 3,
    [True] * 60,
])
@pytest.mark.parametrize("at", [0.0, 3.0, 7.5, 12.0, 30.0])
def test_pick_never_covers_a_rejected_sample(good, at):
    chosen = archive.pick(good, 0.0, at)
    assert chosen is not None
    a, b = chosen
    assert archive.MIN_CLIP <= b - a <= archive.MAX_CLIP
    for i, ok in enumerate(good):
        if a - 1e-9 <= i * archive.STEP <= b + 1e-9:
            assert ok, (i, a, b)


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


@pytest.fixture(autouse=True)
def exact_duration(monkeypatch):
    monkeypatch.setattr(archive, "_duration", lambda path: None)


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
    assert line == "OK archive : « oil rig » : 6,0 s trouvées à 0:54"
    assert archive.stored(job, "oil rig") == {"label": "oil rig", "at": 60.0, "start": 53.5, "end": 59.5, "video": "archive-oil-rig.mp4", "kind": "archive"}
    assert (job / "archive-oil-rig.mp4").exists()


def test_find_says_none_when_all_faces(tmp_path, monkeypatch):
    job = make_job(tmp_path, duration=600)
    write_stored(job, "fridge", at=10.0, start=12.0, end=17.0)
    monkeypatch.setattr(archive, "_download", fake_download)
    monkeypatch.setattr(archive, "_frames", lambda *a: [([(0.2, 0.2, 0.4, 0.4)], [], 40.0)] * 60)
    monkeypatch.setattr(archive, "_cut", lambda *a: pytest.fail("ne doit pas couper"))
    assert archive.find(job, "0:35 fridge") == "OK archive : « fridge » : aucun plan sans visage"
    assert archive.stored(job, "fridge") is None
    assert archive.all_stored(job) == []
    assert not (job / "archive-fridge.mp4").exists()


def test_find_remembers_none_without_downloading_again(tmp_path, monkeypatch):
    job = make_job(tmp_path, duration=600)
    monkeypatch.setattr(archive, "_download", fake_download)
    monkeypatch.setattr(archive, "_frames", lambda *a: [([(0.2, 0.2, 0.4, 0.4)], [], 40.0)] * 60)
    assert archive.find(job, "0:35 fridge") == "OK archive : « fridge » : aucun plan sans visage"
    monkeypatch.setattr(archive, "_download", lambda *a: pytest.fail("ne doit pas télécharger"))
    assert archive.find(job, "0:35 fridge") == "OK archive : « fridge » : aucun plan sans visage"
    assert archive.stored(job, "fridge") is None and archive.all_stored(job) == []
    monkeypatch.setattr(archive, "_download", fake_download)
    monkeypatch.setattr(archive, "_frames", lambda *a: [([], [], 40.0)] * 60)
    monkeypatch.setattr(archive, "_cut", fake_cut)
    assert archive.find(job, "0:40 fridge").startswith("OK archive : « fridge » : 6,0 s")


def test_find_does_not_remember_none_when_detection_failed(tmp_path, monkeypatch):
    job = make_job(tmp_path, duration=600)
    monkeypatch.setattr(archive, "_download", fake_download)
    monkeypatch.setattr(archive, "_frames", lambda *a: [(None, [], 40.0)] * 60)
    assert archive.find(job, "0:35 fridge") == "OK archive : « fridge » : aucun plan sans visage"
    assert not (job / "archive-fridge.json").exists()


def test_find_stores_the_real_clip_duration(tmp_path, monkeypatch):
    job = make_job(tmp_path, duration=600)
    monkeypatch.setattr(archive, "_download", fake_download)
    monkeypatch.setattr(archive, "_frames", lambda *a: [([], [], 40.0)] * 60)
    monkeypatch.setattr(archive, "_cut", fake_cut)
    monkeypatch.setattr(archive, "_duration", lambda path: 5.967)
    archive.find(job, "0:35 fridge")
    meta = archive.stored(job, "fridge")
    assert meta["start"] == 32.0 and meta["end"] == 37.97


def test_find_skips_hidden_ranges_of_skip_json(tmp_path, monkeypatch):
    job = make_job(tmp_path, duration=600)
    common.save_json(job / "skip.json", {"version": 4, "hidden": [{"s": 20.0, "e": 50.0}], "segments": []})
    monkeypatch.setattr(archive, "_download", fake_download)
    monkeypatch.setattr(archive, "_frames", lambda *a: [([], [], 40.0)] * 60)
    monkeypatch.setattr(archive, "_cut", lambda *a: pytest.fail("ne doit pas couper"))
    assert archive.find(job, "0:35 fridge") == "OK archive : « fridge » : aucun plan sans visage"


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


def test_all_stored_ignores_a_clip_whose_video_is_missing(tmp_path):
    job = make_job(tmp_path)
    write_stored(job, "fridge", at=35.0, start=40.0, end=45.0)
    (job / "archive-fridge.mp4").unlink()
    assert archive.all_stored(job) == [] and archive.stored(job, "fridge") is None


def test_parse_moment_example_is_in_english():
    with pytest.raises(common.IdeoError, match="0:35 fridge"):
        archive.parse_moment("fridge", 600)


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


def test_part_hash_follows_the_stored_clip(tmp_path):
    from ideo import pipeline
    job = make_job(tmp_path)
    plan = {"lang": "fr", "parts": [{"n": 1, "title": "t", "hook": "Accroche.", "scenes": [{"type": "archive", "say": "Un extrait.", "props": {"label": "fridge"}}]}]}
    part = plan["parts"][0]
    write_stored(job, "fridge", at=35.0, start=40.0, end=45.0)
    before = pipeline.part_hash(plan, part, job)
    write_stored(job, "fridge", at=120.0, start=118.0, end=124.0)
    assert pipeline.part_hash(plan, part, job) != before
    assert pipeline.part_hash(plan, part) == pipeline.part_hash(plan, part)


def test_part_hash_follows_the_clip_file(tmp_path):
    from ideo import pipeline
    job = make_job(tmp_path)
    plan = {"lang": "fr", "parts": [{"n": 1, "title": "t", "hook": "Accroche.", "scenes": [{"type": "archive", "say": "Un extrait.", "props": {"label": "fridge"}}]}]}
    part = plan["parts"][0]
    write_stored(job, "fridge", at=35.0, start=40.0, end=45.0)
    before = pipeline.part_hash(plan, part, job)
    (job / "archive-fridge.mp4").write_bytes(b"un autre montage")
    assert pipeline.part_hash(plan, part, job) != before


def test_the_render_fingerprint_covers_the_archive_code():
    from ideo import pipeline
    assert "archive" in pipeline.RENDER_CODE


def test_trim_to_cuts_starts_after_a_cut_just_inside_the_clip():
    assert archive.trim_to_cuts(100.0, 105.0, [100.12]) == (100.16, 105.0)


def test_trim_to_cuts_ends_before_a_cut_just_before_the_end():
    assert archive.trim_to_cuts(100.0, 105.0, [104.7]) == (100.0, 104.66)


def test_trim_to_cuts_ignores_cuts_far_from_the_edges():
    assert archive.trim_to_cuts(100.0, 105.0, [98.0, 102.5, 107.0]) == (100.0, 105.0)


def test_trim_to_cuts_keeps_the_clip_when_too_little_would_remain():
    assert archive.trim_to_cuts(100.0, 104.2, [101.9]) == (100.0, 104.2)


def test_trim_to_cuts_drops_a_second_of_the_previous_shot():
    assert archive.trim_to_cuts(100.0, 106.0, [101.43, 101.6]) == (101.64, 106.0)


def test_trim_to_cuts_drops_a_second_of_the_next_shot():
    assert archive.trim_to_cuts(100.0, 106.0, [104.6]) == (100.0, 104.56)


def test_trim_to_cuts_keeps_one_clean_edge_when_both_would_leave_too_little():
    assert archive.trim_to_cuts(100.0, 105.0, [101.5, 103.6]) == (101.54, 105.0)


def test_find_cuts_the_clip_after_the_shot_change(tmp_path, monkeypatch):
    job = tmp_path
    common.save_json(job / "info.json", {"duration": 600, "webpage_url": "u"})
    monkeypatch.setattr(archive.sponsor, "sponsor_ranges", lambda job, info: ([], []))

    def download(url, start, end, tmp, log):
        tmp.mkdir(parents=True, exist_ok=True)
        video = tmp / "video.mp4"
        video.write_bytes(b"x")
        return video

    monkeypatch.setattr(archive, "_download", download)
    monkeypatch.setattr(archive, "_frames", lambda video, start, log: [([], [], 50.0)] * 61)
    monkeypatch.setattr(archive, "_cuts", lambda video, start, log: [start + 12.2])
    cuts = []

    def cut(video, a, b, start, dest, log):
        cuts.append((a, b))
        dest.write_bytes(b"clip")

    monkeypatch.setattr(archive, "_cut", cut)
    monkeypatch.setattr(archive, "_duration", lambda path: None)
    archive.find(job, "0:30 dome")
    assert cuts[0][0] > 27.2


def test_options_are_read_at_the_end_of_a_moment_and_never_enter_the_label():
    assert archive.parse_options("1:52 delon bodyguard +entier") == ("1:52 delon bodyguard", {"entier"})
    assert archive.parse_options("3:10 protest crowd +visages +entier") == ("3:10 protest crowd", {"visages", "entier"})
    assert archive.parse_options("0:35 fridge") == ("0:35 fridge", set())
    with pytest.raises(common.IdeoError):
        archive.parse_options("0:35 fridge +zoom")


def test_a_shot_with_faces_is_accepted_only_when_asked():
    crowd = [(0.3, 0.3, 0.25, 0.2)]
    assert archive.bad_frame(crowd, 40, []) is True
    assert archive.bad_frame(crowd, 40, [], faces=True) is False
    assert archive.bad_frame(crowd, 5, [], faces=True) is True
    assert archive.bad_frame(crowd, 40, [(0, 0, 0.5, 0.5)], faces=True) is True


def test_a_close_face_gets_a_wider_square_and_entier_keeps_the_whole_picture():
    assert archive.framing([[(0.3, 0.3, 0.5, 0.4)]], set()) == "carre"
    assert archive.framing([[(0.3, 0.3, 0.1, 0.1)], []], set()) == "bande"
    assert archive.framing([[]], {"entier"}) == "entier"
    assert archive.FRAMINGS["bande"] == f"{archive.BAND},scale=1080:1920"
    for wide in ("carre", "entier"):
        assert "boxblur" in archive.FRAMINGS[wide] and "overlay" in archive.FRAMINGS[wide]
    assert "crop=ih:ih" in archive.FRAMINGS["carre"] and "crop=ih:ih" not in archive.FRAMINGS["entier"]


def test_find_with_visages_takes_a_shot_full_of_faces_and_remembers_the_options(tmp_path, monkeypatch):
    job = make_job(tmp_path, duration=600)
    monkeypatch.setattr(archive, "_download", fake_download)
    frames = [([(0.3, 0.3, 0.5, 0.4)], [], 40.0)] * 60
    seen = {}
    monkeypatch.setattr(archive, "_frames", lambda *a, **k: frames)
    monkeypatch.setattr(archive, "_cut", lambda video, a, b, start, dest, log, framed="bande": (seen.update(framed=framed), dest.write_bytes(b"clip")))
    assert archive.find(job, "1:00 protest crowd") == "OK archive : « protest crowd » : aucun plan sans visage"
    line = archive.find(job, "1:00 protest crowd +visages")
    assert line.startswith("OK archive : « protest crowd » : 6,0 s trouvées")
    meta = archive.stored(job, "protest crowd")
    assert meta["options"] == ["visages"] and meta["framing"] == "carre" and seen == {"framed": "carre"}
    monkeypatch.setattr(archive, "_download", lambda *a: pytest.fail("téléchargé deux fois"))
    assert archive.find(job, "1:00 protest crowd +visages") == line


def test_download_gives_node_to_ytdlp(tmp_path, monkeypatch):
    commands = []

    def run(cmd, log):
        commands.append(cmd)
        (tmp_path / "clip" / "src.mp4").write_bytes(b"video")

    monkeypatch.setattr(archive, "_ffmpeg", lambda: "ffmpeg")
    monkeypatch.setattr(common, "run", run)
    archive._download("https://www.youtube.com/watch?v=abcdefghijk", 1, 2, tmp_path / "clip", tmp_path / "log")
    assert commands[0][-4:] == ["--js-runtimes", "node", "--", "https://www.youtube.com/watch?v=abcdefghijk"]


def test_refused_clip_is_tried_again(tmp_path, monkeypatch):
    commands, waits = [], []

    def run(cmd, log):
        commands.append(cmd)
        if len(commands) == 1:
            log.write_text("[https @ 0x1] HTTP error 403 Forbidden\nERROR: ffmpeg exited with code 8\n", encoding="utf-8")
            raise common.IdeoError("La commande a échoué (code 1)")
        (tmp_path / "clip" / "src.mp4").write_bytes(b"video")

    monkeypatch.setattr(archive, "_ffmpeg", lambda: "ffmpeg")
    monkeypatch.setattr(common, "run", run)
    monkeypatch.setattr(archive.fetch.time, "sleep", waits.append)
    video = archive._download("https://www.youtube.com/watch?v=abcdefghijk", 1, 2, tmp_path / "clip", tmp_path / "log")
    assert video.name == "src.mp4" and len(commands) == 2 and len(waits) == 1
