import re
from typing import Callable

import numpy as np

RATE = 48000
FRAME = 480
THRESHOLD_DB = -32.0
EDGE_DB = -50.0
TAIL_DB = -62.0
END_FADE = 0.03
KEEP_EDGE = 0.03
DECLICK = 0.005
LONG_PAUSE = 0.60
PAUSE = 0.50
SENTENCE_GAP = 0.45
COLON_GAP = 0.35
QUESTION_GAP = 0.80
MID_MAX = 0.30
MID_KEEP = 0.20
MID_SLACK = 0.10
PHRASE_MARKS = (",", ";", ":", ".", "!", "?", "…")
SENTENCE_END = (".", "!", "?", "…")
CLOSERS = "»”\"')]"
MIN_LETTERS = 3
BREATH_TAIL = 0.15
BREATH_LEAD = 0.08
BREATH_MIN_GAP = 0.25
BREATH_FADE = 0.01
BREATH_KEEP = 0.03
BREATH_MIN_MUTE = 0.06
BREATH_MARK_GAP = 0.10
BREATH_WORD_GAP = 0.15
BREATH_FLOOR_DB = -52.0
ONSET_MAX = 0.30
TRAIL_MIN = 0.20
DECAY_MAX = 0.15
TRAIL_SPEECH = 0.10
FRAGMENT_ONSET_DB = -40.0
FRAGMENT_DB = -60.0
FRAGMENT_MAX = 0.25
FRAGMENT_GAP = 0.20
WORD_ONSET = 0.12
FAINT_GAP = 0.12
QUIET_DB = -45.0
HEAD_MAX = 0.05
SOFT_END = 0.08
CUT_FADE = 0.03
SOFT_END_DB = -40.0
HEAD_GAP = 0.06
VOICED = 0.85
HISS = re.compile(r"(ss|c|s|ch|z|x|f|ph)es?$|(ss|ch)ent$")
HISS_MIN_LETTERS = 4
HISS_KEEP = 0.18
PITCH_MIN = 70
PITCH_MAX = 400
HIDDEN_MAX_DB = -30.0
HIDDEN_MIN = 0.12
HIDDEN_DIP = 0.02
HIDDEN_VOICED = 0.25


def _loud(pcm: np.ndarray, db: float = THRESHOLD_DB) -> np.ndarray:
    count = -(-len(pcm) // FRAME)
    padded = np.zeros(count * FRAME, dtype=np.float64)
    padded[:len(pcm)] = pcm
    rms = np.sqrt((padded.reshape(count, FRAME) ** 2).mean(axis=1))
    return rms > 32768.0 * 10 ** (db / 20)


def _joined(words: list[dict]) -> list[dict]:
    out: list[dict] = []
    for w in words:
        if out and not any(c.isalnum() for c in w["w"]):
            out[-1] = {"w": out[-1]["w"] + w["w"], "s": out[-1]["s"], "e": max(out[-1]["e"], w["e"])}
        else:
            out.append(dict(w))
    return out


def _mid_phrase(words: list[dict]) -> list[tuple[float, float]]:
    spans = []
    for word, after in zip(_joined(words), _joined(words)[1:]):
        if not word["w"].rstrip(CLOSERS).endswith(PHRASE_MARKS) and after["s"] - word["e"] > MID_MAX:
            spans.append((word["e"] - MID_SLACK, after["s"] + MID_SLACK))
    return spans


def _cuts(pcm: np.ndarray, words: list[dict] | None = None) -> list[tuple[int, int]]:
    inside = _mid_phrase(words) if words else []
    loud = _loud(pcm)
    if not loud.any():
        return []
    edge = _loud(pcm, EDGE_DB)
    first = min(int(np.argmax(loud)), int(np.argmax(edge)))
    last_loud = len(loud) - 1 - int(np.argmax(loud[::-1]))
    tail = _loud(pcm, TAIL_DB)
    last = max(last_loud, len(tail) - 1 - int(np.argmax(tail[::-1])))
    keep = round(KEEP_EDGE * RATE)
    start = max(0, first * FRAME - keep)
    end = min(len(pcm), (last + 1) * FRAME + keep)
    cuts = []
    if start > 0:
        cuts.append((0, start))
    i = first
    while i <= last_loud:
        if loud[i]:
            i += 1
            continue
        j = i
        while not loud[j]:
            j += 1
        a, b = i * FRAME, j * FRAME
        mid = any(lo <= a / RATE and b / RATE <= hi for lo, hi in inside)
        limit, keep_pause = (MID_MAX, MID_KEEP) if mid else (LONG_PAUSE, PAUSE)
        if b - a > round(limit * RATE):
            side = round(keep_pause * RATE / 2)
            cuts.append((a + side, b - side))
        i = j
    if end < len(pcm):
        cuts.append((end, len(pcm)))
    return cuts


def _fade(part: np.ndarray, fade_in: bool, fade_out: bool) -> np.ndarray:
    n = min(round(DECLICK * RATE), len(part))
    if not n or not (fade_in or fade_out):
        return part
    faded = part.astype(np.float64)
    if fade_in:
        faded[:n] *= np.linspace(0.0, 1.0, n)
    if fade_out:
        faded[-n:] *= np.linspace(1.0, 0.0, n)
    return faded


def _fade_end(pcm: np.ndarray) -> np.ndarray:
    n = min(round(END_FADE * RATE), len(pcm))
    if not n or _frame_db(pcm, max(0, len(pcm) - FRAME)) < TAIL_DB:
        return pcm
    out = pcm.astype(np.float64)
    out[len(out) - n:] *= np.linspace(1.0, 0.0, n)
    return out.astype(pcm.dtype)


def tighten(pcm: np.ndarray, words: list[dict] | None = None) -> tuple[np.ndarray, Callable[[float], float]]:
    cuts = _cuts(pcm, words)
    if not cuts:
        return _fade_end(pcm), lambda t: t
    parts, cursor = [], 0
    for a, b in cuts:
        parts.append(pcm[cursor:a])
        cursor = b
    parts.append(pcm[cursor:])
    faded = [_fade(part, fade_in=i > 0, fade_out=i < len(parts) - 1) for i, part in enumerate(parts)]
    out = _fade_end(np.concatenate(faded).astype(pcm.dtype))

    def mapping(t: float) -> float:
        x = t * RATE
        removed = 0
        for a, b in cuts:
            if x >= b:
                removed += b - a
            elif x > a:
                removed += x - a
                break
            else:
                break
        return max(0.0, (x - removed) / RATE)

    return out, mapping


def remap(words: list[dict], mapping: Callable[[float], float]) -> list[dict]:
    return [{"w": w["w"], "s": mapping(w["s"]), "e": mapping(w["e"])} for w in words]


def _ends_sentence(word: str) -> bool:
    text = word.rstrip(CLOSERS)
    return text.endswith(SENTENCE_END) and sum(c.isalpha() for c in text) >= MIN_LETTERS


def _colon(word: str) -> bool:
    return word.rstrip(CLOSERS).endswith(":") and sum(c.isalpha() or c.isdigit() for c in word) >= 2


def _frame_db(pcm: np.ndarray, at: int) -> float:
    part = pcm[at:at + FRAME].astype(np.float64)
    if not len(part):
        return -120.0
    return 20 * np.log10(max(float(np.sqrt((part ** 2).mean())), 1.0) / 32768.0)


def _first_frame(pcm: np.ndarray, start: int, stop: int, test: Callable[[float], bool]) -> int | None:
    for at in range(max(0, start), min(stop, len(pcm)) - FRAME + 1, FRAME):
        if test(_frame_db(pcm, at)):
            return at
    return None


def _mute(source: np.ndarray, out: np.ndarray, a: int, b: int) -> None:
    fade = round(BREATH_FADE * RATE)
    a, b = max(0, a), min(len(out), b)
    if b - a <= 2 * fade:
        return
    out[a:b] = 0
    if a > 0:
        out[a:a + fade] = (source[a:a + fade] * np.linspace(1.0, 0.0, fade)).astype(out.dtype)
    if b < len(out):
        out[b - fade:b] = (source[b - fade:b] * np.linspace(0.0, 1.0, fade)).astype(out.dtype)


def _longest_quiet(pcm: np.ndarray, start: int, stop: int) -> int:
    best = run = 0
    for at in range(max(0, start), min(stop, len(pcm)) - FRAME + 1, FRAME):
        run = run + FRAME if _frame_db(pcm, at) < QUIET_DB else 0
        best = max(best, run)
    return best


def pause_sentences(pcm: np.ndarray, words: list[dict], question_gap: float | None = None) -> tuple[np.ndarray, Callable[[float], float]]:
    inserts: list[tuple[int, int]] = []
    muted = pcm.copy()
    joined = _joined(words)
    for word, after in zip(joined, joined[1:]):
        gap = after["s"] - word["e"]
        if question_gap and word["w"].rstrip(CLOSERS).endswith("?"):
            wanted = question_gap
        elif _ends_sentence(word["w"]):
            wanted = SENTENCE_GAP
        elif _colon(word["w"]):
            wanted = COLON_GAP
        else:
            continue
        if not 0 <= gap < wanted:
            continue
        if _longest_quiet(pcm, round(word["s"] * RATE), round(after["s"] * RATE)) >= round(wanted * RATE):
            continue
        at = round((word["e"] + (gap / 2 if gap > 0.02 else 0.0)) * RATE)
        end, next_start = round(word["e"] * RATE), round(after["s"] * RATE)
        quiet = _first_frame(pcm, end + 1, next_start, lambda db: db < QUIET_DB)
        if quiet is not None:
            onset = _first_frame(pcm, quiet, next_start, lambda db: db > THRESHOLD_DB)
            _mute(pcm, muted, quiet, min(next_start - round(BREATH_LEAD * RATE), next_start if onset is None else onset))
            at = quiet
        inserts.append((min(len(pcm), at), round((wanted - gap) * RATE)))
    if not inserts:
        return pcm, lambda t: t
    parts, cursor = [], 0
    for at, length in inserts:
        parts += [muted[cursor:at], np.zeros(length, dtype=pcm.dtype)]
        cursor = at
    parts.append(muted[cursor:])

    def mapping(t: float) -> float:
        x = t * RATE
        return (x + sum(length for at, length in inserts if x >= at)) / RATE

    return np.concatenate(parts), mapping


def _faint_tail(pcm: np.ndarray, sound: np.ndarray) -> int | None:
    last = len(sound) - 1 - int(np.argmax(sound[::-1]))
    i = last
    while i > 0 and sound[i - 1]:
        i -= 1
    start = i
    while i > 0 and not sound[i - 1]:
        i -= 1
    if i == 0 or start - i < round(FAINT_GAP * RATE / FRAME) or last + 1 - start > round(FRAGMENT_MAX * RATE / FRAME):
        return None
    if max(_frame_db(pcm, k * FRAME) for k in range(start, last + 1)) >= THRESHOLD_DB:
        return None
    return start


def drop_tail_fragment(pcm: np.ndarray, last_word_start: float | None = None) -> np.ndarray:
    sound = _loud(pcm, FRAGMENT_DB)
    if not sound.any():
        return pcm
    faint = _faint_tail(pcm, sound)
    if faint is not None:
        out = pcm.copy()
        out[faint * FRAME:] = 0
        return out
    last = len(sound) - 1 - int(np.argmax(sound[::-1]))
    longest = round(FRAGMENT_MAX * RATE / FRAME)
    needed = round(FRAGMENT_GAP * RATE / FRAME)
    i = last
    while True:
        while i > 0 and sound[i - 1]:
            i -= 1
        gap_end = i
        while i > 0 and not sound[i - 1]:
            i -= 1
        if i == 0 or last + 1 - gap_end > longest:
            return pcm
        if gap_end - i >= needed:
            break
    if last_word_start is not None and i * FRAME / RATE <= last_word_start + WORD_ONSET:
        return pcm
    out = pcm.copy()
    out[gap_end * FRAME:] = 0
    return out


def quietest(pcm: np.ndarray, lo: int, hi: int) -> int:
    lo, hi = max(0, lo), min(len(pcm), hi)
    if hi - lo < FRAME:
        return lo
    starts = range(lo, hi - FRAME + 1, FRAME // 2)
    return min(starts, key=lambda k: float(np.mean(pcm[k:k + FRAME].astype(np.float64) ** 2)))


def fade_cut_end(pcm: np.ndarray) -> np.ndarray:
    n = min(round(CUT_FADE * RATE), len(pcm))
    if not n or _frame_db(pcm, max(0, len(pcm) - FRAME)) < SOFT_END_DB:
        return pcm
    out = pcm.copy()
    out[-n:] = (pcm[-n:].astype(np.float64) * np.linspace(1.0, 0.0, n) ** 2).astype(pcm.dtype)
    return out


def soften_end(pcm: np.ndarray) -> np.ndarray:
    n = min(round(SOFT_END * RATE), len(pcm))
    if not n:
        return pcm
    if _frame_db(pcm, max(0, len(pcm) - FRAME)) < SOFT_END_DB:
        return pcm
    out = pcm.copy()
    out[-n:] = (pcm[-n:].astype(np.float64) * np.linspace(1.0, 0.0, n) ** 2).astype(pcm.dtype)
    return out


def drop_head_fragment(pcm: np.ndarray) -> np.ndarray:
    sound = _loud(pcm, QUIET_DB)
    if not sound.any():
        return pcm
    start = int(np.argmax(sound))
    end = start
    while end < len(sound) and sound[end]:
        end += 1
    if end - start > round(HEAD_MAX * RATE / FRAME):
        return pcm
    gap = end
    while gap < len(sound) and not sound[gap]:
        gap += 1
    if gap >= len(sound) or gap - end < round(HEAD_GAP * RATE / FRAME):
        return pcm
    out = pcm.copy()
    out[:end * FRAME] = 0
    return out


def _quiet_span(pcm: np.ndarray, a: int, b: int) -> tuple[int, int] | None:
    start = _first_frame(pcm, a, b, lambda db: db < THRESHOLD_DB)
    if start is None:
        return None
    onset = _first_frame(pcm, start, b, lambda db: db > THRESHOLD_DB)
    stop = b if onset is None else onset
    return (start, stop) if stop - start >= round(BREATH_MIN_MUTE * RATE) else None


def _breath_gap(word: dict, after: dict) -> bool:
    gap = after["s"] - word["e"]
    after_mark = word["w"].rstrip(CLOSERS).endswith(PHRASE_MARKS)
    return gap >= (BREATH_MARK_GAP if after_mark else BREATH_WORD_GAP)


def _trailing_breath(pcm: np.ndarray, start: int) -> tuple[int, int, int] | None:
    start = max(0, start)
    levels = [_frame_db(pcm, at) for at in range(start, len(pcm) - FRAME + 1, FRAME)]

    def back(i: int, test: Callable[[float], bool]) -> int:
        while i > 0 and test(levels[i - 1]):
            i -= 1
        return i

    end = back(len(levels), lambda db: db <= BREATH_FLOOR_DB)
    onset = back(end, lambda db: db >= FRAGMENT_ONSET_DB)
    dip = back(onset, lambda db: db <= BREATH_FLOOR_DB)
    if 0 < end - onset <= round(FRAGMENT_MAX * RATE / FRAME) and dip < onset:
        end = dip
    first = back(end, lambda db: BREATH_FLOOR_DB < db < THRESHOLD_DB)
    silent = back(first, lambda db: db <= BREATH_FLOOR_DB)
    if first - silent >= round(FRAGMENT_GAP * RATE / FRAME):
        first = silent
    elif end - first < round(TRAIL_MIN * RATE / FRAME):
        return None
    if sum(db >= THRESHOLD_DB for db in levels[:first]) < round(TRAIL_SPEECH * RATE / FRAME):
        return None
    return start + first * FRAME, start + end * FRAME, len(pcm)


def _voiced(pcm: np.ndarray, at: int) -> bool:
    part = pcm[at:at + 2 * FRAME].astype(np.float64)
    if len(part) < 2 * FRAME or _frame_db(pcm, at) <= BREATH_FLOOR_DB:
        return False
    part -= part.mean()
    power = np.fft.rfft(part, 4 * FRAME)
    auto = np.fft.irfft(power * np.conj(power))
    if auto[0] <= 0:
        return False
    low, high = RATE // PITCH_MAX, RATE // PITCH_MIN
    overlap = (len(part) - np.arange(low, high)) / len(part)
    return float((auto[low:high] / overlap).max() / auto[0]) >= VOICED


def _after_last_voiced(pcm: np.ndarray, a: int, b: int) -> int:
    for at in range(b - FRAME, a - 1, -FRAME):
        if _voiced(pcm, at):
            return at + FRAME
    return a


def _after_speech(pcm: np.ndarray, a: int, b: int, loud: bool, voiced: bool = False) -> int:
    if loud:
        for at in range(b - FRAME, a - 1, -FRAME):
            if _frame_db(pcm, at) >= THRESHOLD_DB and (not voiced or _voiced(pcm, max(0, at - FRAME))):
                a = at + FRAME
                break
    while a + FRAME <= b and _voiced(pcm, a):
        a += FRAME
    return a


def _onset_run(pcm: np.ndarray, b: int) -> int:
    floor = max(0, b - round(ONSET_MAX * RATE))
    while b - FRAME >= floor and _frame_db(pcm, b - FRAME) >= QUIET_DB:
        b -= FRAME
    return b


def hissing_end(word: str) -> bool:
    letters = re.sub(r"[^a-zà-ÿœ]", "", word.lower())
    return len(letters) >= HISS_MIN_LETTERS and bool(HISS.search(letters))


def _hidden_breaths(pcm: np.ndarray, words: list[dict]) -> list[tuple[int, int]]:
    spans = []
    joined = _joined(words)
    for word, after in zip(joined, joined[1:] + [None]):
        if not word["w"].rstrip(CLOSERS).endswith(PHRASE_MARKS):
            continue
        a = round((word["s"] + WORD_ONSET) * RATE)
        b = len(pcm) if after is None else round(after["s"] * RATE) - round(BREATH_LEAD * RATE)
        levels = [_frame_db(pcm, at) for at in range(a, b - FRAME + 1, FRAME)]
        i = len(levels)
        while i and levels[i - 1] <= BREATH_FLOOR_DB:
            i -= 1
        end = i
        while i and BREATH_FLOOR_DB < levels[i - 1] < HIDDEN_MAX_DB:
            i -= 1
        start = dip = i
        while dip and levels[dip - 1] <= BREATH_FLOOR_DB:
            dip -= 1
        if (dip and start - dip >= round(HIDDEN_DIP * RATE / FRAME) and end - start >= round(HIDDEN_MIN * RATE / FRAME)
                and sum(_voiced(pcm, a + k * FRAME) for k in range(start, end)) <= HIDDEN_VOICED * (end - start)):
            spans.append((a + start * FRAME, a + end * FRAME))
    return spans


def gate_breaths(pcm: np.ndarray, words: list[dict]) -> np.ndarray:
    if not words or not len(pcm):
        return pcm
    tail, lead, keep = round(BREATH_TAIL * RATE), round(BREATH_LEAD * RATE), round(BREATH_KEEP * RATE)
    first, last = round(words[0]["s"] * RATE), round(words[-1]["e"] * RATE)
    spans = [(0, first - lead)]
    hush = _first_frame(pcm, last, last + tail, lambda db: db < QUIET_DB)
    spans.append((hush if hush is not None else _after_speech(pcm, last + tail, len(pcm), True, True), len(pcm)))
    trailing = _trailing_breath(pcm, round(words[-1]["s"] * RATE))
    if trailing:
        a, sound_end, b = trailing
        cut = _after_last_voiced(pcm, a, sound_end)
        if hissing_end(words[-1]["w"]) and cut >= FRAME and _frame_db(pcm, cut - FRAME) >= THRESHOLD_DB:
            cut = min(sound_end, cut + round(HISS_KEEP * RATE))
        spans.append((cut, b))
    quiet = _quiet_span(pcm, 0, first - keep)
    if quiet:
        spans.append(quiet)
    joined = _joined(words)
    for word, after in zip(joined, joined[1:]):
        end, start = round(word["e"] * RATE), round(after["s"] * RATE)
        if start - end >= round(BREATH_MIN_GAP * RATE):
            spans.append((_after_speech(pcm, end + tail, start - lead, True, True), _onset_run(pcm, start - lead)))
        if _breath_gap(word, after):
            quiet = _quiet_span(pcm, end + keep, start - keep)
            if quiet:
                spans.append((_after_speech(pcm, _after_last_voiced(pcm, quiet[0], min(quiet[1], quiet[0] + round(DECAY_MAX * RATE))), quiet[1], False), quiet[1]))
    merged: list[list[int]] = []
    for a, b in sorted(span for span in spans if span[1] > span[0]):
        if merged and a <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b])
    out = pcm.copy()
    for a, b in merged:
        _mute(pcm, out, a, b)
    source = out.copy()
    for a, b in _hidden_breaths(source, words):
        _mute(source, out, a, b)
    return out
