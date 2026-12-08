import wave
from pathlib import Path

import numpy as np

from ideo import i18n

FPS = 30
RATE = 48000
LEAD = 12
KEY_GAP = 3
SPACE_GAP = 5
LINE_PAUSE = 16
HOLD = 45
END_FADE = 36
MARGIN = 0.8
KEY_LENGTH = 0.06
SEED = 20261205
PEAK = 0.7
SOUND = "frappe.wav"
OUTRO = 75


def key_frames(title: str, label: str) -> list[int]:
    frames = []
    at = LEAD
    for i, char in enumerate(title):
        frames.append(at)
        at += SPACE_GAP if char == " " else KEY_GAP + (1 if i % 4 == 3 else 0)
    at += LINE_PAUSE
    for char in label:
        frames.append(at)
        at += SPACE_GAP if char == " " else KEY_GAP
    return frames


def card_length(title: str, label: str) -> int:
    return key_frames(title, label)[-1] + HOLD


def series_card(plan: dict, part: dict) -> dict | None:
    if len(plan.get("parts", [])) < 2:
        return None
    title = (plan.get("series_title") or part["title"]).strip()
    label = f"{i18n.t('part_label', plan['lang'])} {part['n']}"
    card = {
        "text": title,
        "accent": part.get("accent", ""),
        "part": label,
        "keys": key_frames(title, label),
        "length": card_length(title, label),
        "sound": SOUND,
    }
    if part["n"] == max(p["n"] for p in plan["parts"]):
        add_outro(card, i18n.t("end_card", plan["lang"]), i18n.t("end_card_accent", plan["lang"]))
    return card


def add_outro(card: dict, text: str, accent: str, cover: dict | None = None) -> dict:
    card["outro"] = {"text": text, "accent": accent, "at": card["length"]}
    if cover:
        card["outro"]["cover"] = cover
    card["length"] += OUTRO
    return card


def card_tail(card: dict | None, default: float) -> float:
    if card is None:
        return default
    return max(default, (card["length"] + END_FADE) / FPS + MARGIN)


def tail_seconds(plan: dict, part: dict, default: float) -> float:
    return card_tail(series_card(plan, part), default)


def _keystroke(rng: np.random.RandomState, space: bool) -> np.ndarray:
    length = int(KEY_LENGTH * RATE)
    t = np.arange(length) / RATE
    noise = rng.standard_normal(length)
    spectrum = np.fft.rfft(noise)
    freqs = np.fft.rfftfreq(length, 1 / RATE)
    low, high = (600, 4000) if space else (1800, 8000)
    spectrum[(freqs < low) | (freqs > high)] = 0
    snap = np.fft.irfft(spectrum, length)
    snap = snap / max(np.max(np.abs(snap)), 1e-9) * np.exp(-t / 0.005)
    thock = np.sin(2 * np.pi * (110 if space else 190) * t) * np.exp(-t / 0.012)
    release = np.zeros(length)
    back = int(0.028 * RATE)
    tail = t[: length - back]
    release[back:] = 0.35 * np.sin(2 * np.pi * 2600 * tail) * np.exp(-tail / 0.003)
    return snap + 0.4 * thock + release


def typing(keys: list[int], text: str, length: int) -> np.ndarray:
    rng = np.random.RandomState(SEED)
    track = np.zeros(int(length / FPS * RATE) + 1)
    for at, char in zip(keys, text):
        stroke = _keystroke(rng, char == " ") * rng.uniform(0.7, 1.0)
        start = int(at / FPS * RATE) + int(rng.uniform(0, 0.012) * RATE)
        end = min(len(track), start + len(stroke))
        track[start:end] += stroke[: end - start]
    peak = np.max(np.abs(track))
    return (track / peak * PEAK if peak > 0 else track).astype(np.float32)


def write_typing(path: Path, card: dict) -> Path:
    path = Path(path)
    sound = typing(card["keys"], card["text"] + card["part"], card["length"])
    pcm = (sound * 32767).astype("<i2").tobytes()
    with wave.open(str(path), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(RATE)
        out.writeframes(pcm)
    return path
