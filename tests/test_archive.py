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
    assert archive.bad_frame([(0.3, 0.3, 0.25, 0.2)], 40) is True
    assert archive.bad_frame([(0.1, 0.1, 0.1, 0.1)], 40) is False
    assert archive.bad_frame([(0.1, 0.1, 0.1, 0.1)], 5) is True
    assert archive.bad_frame([], 5) is True
    assert archive.bad_frame([], 40) is False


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
