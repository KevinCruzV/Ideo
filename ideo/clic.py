import wave
from pathlib import Path

import numpy as np

RATE = 48000
BURST_GAP = 7
TENSION_GAP = 4
BURST = 3
HOLD = 75
TAIL = 10
LENGTH = 0.18
SECOND_CLICK = 0.065
SEED = 20261128
PEAK = 0.8


def click_frames(begin: int, finish: int, gap: int = BURST_GAP) -> list[int]:
    clicks = []
    for k in range(BURST):
        at = begin + k * gap
        if k == 0 or at <= finish - TAIL:
            clicks.append(at)
    while len(clicks) == BURST and clicks[-1] + HOLD <= finish - HOLD // 2:
        clicks.append(clicks[-1] + HOLD)
    return clicks


def _band(noise: np.ndarray, low: float, high: float) -> np.ndarray:
    spectrum = np.fft.rfft(noise)
    freqs = np.fft.rfftfreq(len(noise), 1 / RATE)
    spectrum[(freqs < low) | (freqs > high)] = 0
    return np.fft.irfft(spectrum, len(noise))


def _click(length: int, start: float, amp: float, decay: float, rng: np.random.RandomState) -> np.ndarray:
    t = np.arange(length) / RATE - start
    env = np.where(t >= 0, np.exp(-np.clip(t, 0, None) / decay), 0.0)
    snap = _band(rng.standard_normal(length), 1500, 9000) * env
    thump = np.sin(2 * np.pi * 170 * np.clip(t, 0, None)) * np.where(t >= 0, np.exp(-np.clip(t, 0, None) / 0.012), 0.0)
    return amp * (snap / max(np.max(np.abs(snap)), 1e-9) + 0.35 * thump)


def shutter() -> np.ndarray:
    rng = np.random.RandomState(SEED)
    length = int(LENGTH * RATE)
    sound = _click(length, 0.0, 1.0, 0.004, rng) + _click(length, SECOND_CLICK, 0.7, 0.006, rng)
    fade = int(0.01 * RATE)
    sound[-fade:] *= np.linspace(1, 0, fade)
    return (sound / np.max(np.abs(sound)) * PEAK).astype(np.float32)


def write_shutter(path: Path) -> Path:
    path = Path(path)
    pcm = (shutter() * 32767).astype("<i2").tobytes()
    with wave.open(str(path), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(RATE)
        out.writeframes(pcm)
    return path
