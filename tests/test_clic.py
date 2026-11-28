import wave

import numpy as np

from ideo import clic


def test_a_photo_arrives_with_a_burst_of_three_clicks():
    assert clic.click_frames(100, 160) == [100, 100 + clic.BURST_GAP, 100 + 2 * clic.BURST_GAP]


def test_a_photo_that_stays_long_gets_a_reframing_click():
    clicks = clic.click_frames(0, 200)
    held = 2 * clic.BURST_GAP
    assert clicks[:3] == [0, clic.BURST_GAP, held]
    assert clicks[3:] == [held + clic.HOLD]
    assert all(b - a >= clic.BURST_GAP for a, b in zip(clicks, clicks[1:]))


def test_a_short_photo_keeps_only_the_clicks_that_fit():
    assert clic.click_frames(0, 12) == [0]
    assert clic.click_frames(0, 20) == [0, clic.BURST_GAP]


def test_the_shutter_sound_is_short_and_not_clipped(tmp_path):
    sound = clic.shutter()
    assert 0.08 < len(sound) / clic.RATE < 0.3
    assert 0.3 < float(np.max(np.abs(sound))) <= 0.9
    path = clic.write_shutter(tmp_path / "clic.wav")
    with wave.open(str(path)) as w:
        assert w.getframerate() == clic.RATE and w.getnchannels() == 1


def test_clicks_come_faster_under_tension():
    assert clic.click_frames(0, 60, clic.TENSION_GAP) == [0, clic.TENSION_GAP, 2 * clic.TENSION_GAP]
    assert clic.TENSION_GAP < clic.BURST_GAP

