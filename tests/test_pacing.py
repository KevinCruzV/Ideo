import numpy as np
import pytest

from ideo import pacing

RATE = 48000


def tone(seconds, amp=8000):
    t = np.arange(int(seconds * RATE))
    return (amp * np.sin(2 * np.pi * 440 * t / RATE)).astype(np.int16)


def quiet(seconds):
    return np.zeros(int(seconds * RATE), dtype=np.int16)


def faint(seconds, amp):
    return np.full(int(seconds * RATE), amp, dtype=np.int16)


def test_leading_and_trailing_silence_are_trimmed_keeping_30_ms():
    pcm = np.concatenate([quiet(0.5), tone(1.0), quiet(0.8)])
    out, mapping = pacing.tighten(pcm)
    assert len(out) / RATE == pytest.approx(1.06, abs=0.015)
    assert mapping(0.5) == pytest.approx(0.03, abs=0.015)
    assert mapping(1.5) == pytest.approx(1.03, abs=0.015)


def test_an_inner_cut_fades_out_and_in_instead_of_jumping_to_silence():
    pcm = np.concatenate([tone(0.5), faint(1.0, 700), tone(0.5)])
    out, _ = pacing.tighten(pcm)
    cut = round(0.5 * RATE) + round(pacing.PAUSE * RATE / 2)
    assert out[cut - 1] == 0
    assert out[cut - 2] != 0
    assert out[cut] == 0
    assert out[cut + 1] != 0


def test_long_inner_silence_becomes_500_ms():
    pcm = np.concatenate([tone(0.5), quiet(1.0), tone(0.5)])
    out, mapping = pacing.tighten(pcm)
    assert len(out) / RATE == pytest.approx(1.5, abs=0.03)
    assert mapping(1.5) == pytest.approx(0.5 + 0.50, abs=0.02)
    assert mapping(0.25) == pytest.approx(0.25, abs=0.01)


def test_short_inner_silence_is_kept():
    pcm = np.concatenate([tone(0.5), quiet(0.55), tone(0.5)])
    out, _ = pacing.tighten(pcm)
    assert len(out) == len(pcm)


def test_mapping_is_non_decreasing():
    pcm = np.concatenate([quiet(0.4), tone(0.5), quiet(1.2), tone(0.5), quiet(0.9)])
    _, mapping = pacing.tighten(pcm)
    values = [mapping(t / 100) for t in range(0, 360)]
    assert all(a <= b + 1e-9 for a, b in zip(values, values[1:]))


def test_all_silent_input_is_returned_unchanged():
    pcm = quiet(1.0)
    out, mapping = pacing.tighten(pcm)
    assert len(out) == len(pcm) and mapping(0.7) == pytest.approx(0.7)


def test_apply_maps_word_times():
    pcm = np.concatenate([quiet(0.5), tone(0.5), quiet(1.0), tone(0.5)])
    _, mapping = pacing.tighten(pcm)
    words = pacing.remap([{"w": "a", "s": 0.6, "e": 0.9}, {"w": "b", "s": 2.1, "e": 2.4}], mapping)
    assert words[0]["s"] == pytest.approx(0.13, abs=0.02)
    assert words[1]["s"] == pytest.approx(1.13, abs=0.05)


def words_of(*spans):
    return [{"w": w, "s": s, "e": e} for w, s, e in spans]


def test_a_sentence_end_followed_too_quickly_gets_a_pause():
    pcm = np.concatenate([tone(1.0), quiet(0.18), tone(1.0)])
    heard = words_of(("grippe.", 0.1, 1.0), ("Entre", 1.18, 1.6))
    out, mapping = pacing.pause_sentences(pcm, heard)
    assert len(out) / RATE == pytest.approx(len(pcm) / RATE + (pacing.SENTENCE_GAP - 0.18), abs=0.01)
    assert mapping(1.0) == pytest.approx(1.0, abs=0.01)
    assert mapping(1.18) == pytest.approx(1.18 + (pacing.SENTENCE_GAP - 0.18), abs=0.01)
    inserted = out[int(1.0 * RATE) + 4800:int((1.18 + 0.1) * RATE)]
    assert np.max(np.abs(inserted)) == 0


def test_commas_long_gaps_and_the_last_word_are_left_alone():
    pcm = np.concatenate([tone(1.0), quiet(0.18), tone(1.0), quiet(0.5), tone(0.5)])
    heard = words_of(("Le", 0.0, 0.1), ("nord", 0.1, 0.2), ("de", 0.2, 0.3), ("Chine,", 0.3, 1.0), ("alors", 1.18, 2.1),
                     ("nord.", 2.1, 2.2), ("Europe", 2.7, 3.2))
    out, mapping = pacing.pause_sentences(pcm, heard)
    assert len(out) == len(pcm) and mapping(2.0) == 2.0
    out, _ = pacing.pause_sentences(pcm, words_of(("fin.", 0.1, 1.0)))
    assert len(out) == len(pcm)


def test_a_colon_already_followed_by_a_real_pause_is_not_split_again():
    pcm = np.concatenate([tone(0.3), quiet(0.38), tone(0.08, 500), tone(0.5)])
    heard = words_of(("Dedans :", 0.0, 0.72), ("cinq", 0.80, 1.2))
    out, mapping = pacing.pause_sentences(pcm, heard)
    assert len(out) == len(pcm) and mapping(0.9) == pytest.approx(0.9)

def test_an_abbreviation_is_not_a_sentence_end():
    pcm = np.concatenate([tone(1.0), quiet(0.05), tone(1.0)])
    out, _ = pacing.pause_sentences(pcm, words_of(("M.", 0.1, 1.0), ("Dupont", 1.05, 1.6)))
    assert len(out) == len(pcm)


def test_the_soft_tail_of_the_last_word_is_kept():
    pcm = np.concatenate([quiet(0.3), tone(1.0), tone(0.3, 400), quiet(0.8)])
    out, mapping = pacing.tighten(pcm)
    assert len(out) / RATE >= 1.0 + 0.3 * 0.9
    assert mapping(1.6) == pytest.approx(1.33, abs=0.02)


def test_the_fading_end_of_the_last_word_is_not_cut():
    pcm = np.concatenate([quiet(0.3), tone(1.0), tone(0.15, 400), tone(0.12, 80), quiet(0.8)])
    out, _ = pacing.tighten(pcm)
    assert len(out) / RATE >= 1.0 + 0.27
    tail = np.abs(out[-round(0.01 * RATE):].astype(float))
    assert tail.max() < 40


def test_a_voice_that_stops_on_sound_fades_out():
    pcm = np.concatenate([quiet(0.3), tone(1.0)])
    out, _ = pacing.tighten(pcm)
    assert np.abs(out[-round(0.005 * RATE):].astype(float)).max() < 1500


def test_the_soft_start_of_the_first_word_is_kept():
    pcm = np.concatenate([quiet(0.5), tone(0.2, 400), tone(1.0), quiet(0.5)])
    out, _ = pacing.tighten(pcm)
    assert len(out) / RATE >= 1.2 * 0.9


def breath(seconds):
    rng = np.random.default_rng(1)
    return (rng.standard_normal(int(seconds * RATE)) * 600).astype(np.int16)


def test_a_breath_between_two_sentences_is_muted_but_the_word_tails_stay():
    pcm = np.concatenate([tone(1.1), breath(0.5), tone(1.0)])
    words = words_of(("fin.", 0.0, 1.0), ("Suite", 1.6, 2.6))
    out = pacing.gate_breaths(pcm, words)
    assert len(out) == len(pcm)
    assert np.max(np.abs(out[int(1.13 * RATE):int((1.6 - pacing.BREATH_KEEP - 0.01) * RATE)])) == 0
    assert np.array_equal(out[:int(1.1 * RATE)], pcm[:int(1.1 * RATE)])
    assert np.array_equal(out[int(1.6 * RATE):], pcm[int(1.6 * RATE):])


def test_a_breath_after_a_comma_is_muted_even_in_a_short_gap():
    pcm = np.concatenate([tone(1.0), breath(0.2), tone(1.0)])
    words = words_of(("suivi,", 0.0, 1.0), ("dénonce", 1.2, 2.2))
    out = pacing.gate_breaths(pcm, words)
    assert np.max(np.abs(out[int(1.05 * RATE):int(1.16 * RATE)])) == 0
    assert np.array_equal(out[int(1.2 * RATE):], pcm[int(1.2 * RATE):])


def test_a_breath_the_transcript_glues_to_the_word_before_is_muted():
    pcm = np.concatenate([tone(1.0), quiet(0.05), breath(0.2), quiet(0.3), tone(1.0)])
    words = words_of(("Justice :", 0.0, 1.3), ("Boulin", 1.55, 2.55))
    out = pacing.gate_breaths(pcm, words)
    assert len(out) == len(pcm)
    assert np.max(np.abs(out[int(1.06 * RATE):int(1.24 * RATE)])) == 0
    assert np.array_equal(out[:int(1.0 * RATE)], pcm[:int(1.0 * RATE)])
    assert np.array_equal(out[int(1.55 * RATE):], pcm[int(1.55 * RATE):])


def test_a_soft_voiced_ending_after_a_dip_is_kept():
    pcm = np.concatenate([tone(1.0), quiet(0.05), tone(0.2, amp=500), quiet(0.3), tone(1.0)])
    words = words_of(("Justice :", 0.0, 1.3), ("Boulin", 1.55, 2.55))
    out = pacing.gate_breaths(pcm, words)
    assert np.array_equal(out[int(1.06 * RATE):int(1.24 * RATE)], pcm[int(1.06 * RATE):int(1.24 * RATE)])


def test_a_short_noise_after_a_dip_is_kept():
    pcm = np.concatenate([tone(1.0), quiet(0.05), breath(0.08), quiet(0.3), tone(1.0)])
    words = words_of(("ministre.", 0.0, 1.2), ("Boulin", 1.43, 2.43))
    out = pacing.gate_breaths(pcm, words)
    assert np.array_equal(out[int(1.06 * RATE):int(1.12 * RATE)], pcm[int(1.06 * RATE):int(1.12 * RATE)])


def test_speech_the_transcript_puts_in_a_gap_is_never_muted():
    pcm = tone(1.6)
    words = words_of(("trois", 0.0, 0.5), ("heures", 0.7, 1.6))
    assert np.array_equal(pacing.gate_breaths(pcm, words), pcm)


def test_a_breath_before_the_first_word_and_after_the_last_is_muted():
    pcm = np.concatenate([breath(0.4), tone(1.0), breath(0.5)])
    words = words_of(("Salut", 0.4, 1.4))
    out = pacing.gate_breaths(pcm, words)
    assert len(out) == len(pcm)
    assert np.max(np.abs(out[:int((0.4 - pacing.BREATH_LEAD - 0.03) * RATE)])) == 0
    assert np.max(np.abs(out[int((1.4 + pacing.BREATH_TAIL + 0.03) * RATE):])) == 0


def test_short_gaps_between_words_are_untouched():
    pcm = np.concatenate([tone(0.5), breath(0.1), tone(0.5)])
    words = words_of(("a", 0.0, 0.5), ("b", 0.6, 1.1))
    assert np.array_equal(pacing.gate_breaths(pcm, words), pcm)


def test_the_start_of_the_next_sentence_left_after_a_silence_is_muted():
    pcm = np.concatenate([tone(1.0), quiet(0.32), tone(0.08)])
    out = pacing.drop_tail_fragment(pcm)
    assert len(out) == len(pcm)
    assert np.array_equal(out[:int(1.0 * RATE)], pcm[:int(1.0 * RATE)])
    assert np.max(np.abs(out[int(1.3 * RATE):])) == 0


def test_a_fragment_with_a_tiny_dip_inside_is_muted_too():
    pcm = np.concatenate([tone(1.0), quiet(0.3), tone(0.06), quiet(0.01), tone(0.03)])
    out = pacing.drop_tail_fragment(pcm)
    assert np.max(np.abs(out[int(1.3 * RATE):])) == 0


def test_a_real_last_word_after_a_pause_is_kept():
    pcm = np.concatenate([tone(1.0), quiet(0.32), tone(0.5)])
    assert np.array_equal(pacing.drop_tail_fragment(pcm), pcm)


def test_a_short_last_word_after_a_pause_is_kept_when_the_words_place_it_there():
    pcm = np.concatenate([tone(1.0), quiet(0.32), tone(0.08)])
    assert np.array_equal(pacing.drop_tail_fragment(pcm, last_word_start=0.95), pcm)


def test_a_fragment_after_the_last_word_is_still_muted_with_word_times():
    pcm = np.concatenate([tone(1.0), quiet(0.32), tone(0.08)])
    out = pacing.drop_tail_fragment(pcm, last_word_start=0.6)
    assert np.max(np.abs(out[int(1.3 * RATE):])) == 0


def test_quietest_finds_the_silent_frame():
    pcm = np.concatenate([tone(0.1), quiet(0.02), tone(0.1)])
    k = pacing.quietest(pcm, 0, len(pcm))
    assert int(0.1 * RATE) <= k <= int(0.11 * RATE)


def test_a_short_end_without_silence_before_is_kept():
    pcm = np.concatenate([tone(1.0), quiet(0.1), tone(0.08)])
    assert np.array_equal(pacing.drop_tail_fragment(pcm), pcm)


def test_a_faint_breath_after_a_short_silence_at_the_end_is_muted():
    pcm = np.concatenate([tone(1.0), quiet(0.16), faint(0.14, 500)])
    out = pacing.drop_tail_fragment(pcm)
    assert np.array_equal(out[:int(1.0 * RATE)], pcm[:int(1.0 * RATE)])
    assert np.max(np.abs(out[int(1.16 * RATE):])) == 0


def test_a_loud_end_after_a_short_silence_is_kept():
    pcm = np.concatenate([tone(1.0), quiet(0.16), tone(0.14)])
    assert np.array_equal(pacing.drop_tail_fragment(pcm), pcm)

def test_a_voice_cut_while_still_loud_gets_a_short_fade():
    pcm = tone(1.0)
    out = pacing.fade_cut_end(pcm)
    assert len(out) == len(pcm)
    assert abs(int(out[-1])) < 50
    assert np.array_equal(out[:int(0.9 * RATE)], pcm[:int(0.9 * RATE)])


def test_a_voice_that_already_ends_in_silence_is_untouched():
    pcm = np.concatenate([tone(1.0), quiet(0.2)])
    assert np.array_equal(pacing.fade_cut_end(pcm), pcm)

def test_without_words_the_audio_is_untouched():
    pcm = np.concatenate([breath(0.4), tone(1.0)])
    assert np.array_equal(pacing.gate_breaths(pcm, []), pcm)


def test_the_pause_between_sentences_is_a_real_one():
    assert pacing.SENTENCE_GAP >= 0.45


def test_a_question_mark_alone_still_ends_the_sentence():
    pcm = np.concatenate([tone(1.0), quiet(0.05), tone(1.0)])
    heard = words_of(("achat", 0.1, 0.9), ("?", 0.9, 1.0), ("Abonne-toi", 1.05, 1.6))
    out, mapping = pacing.pause_sentences(pcm, heard)
    assert len(out) / RATE == pytest.approx(len(pcm) / RATE + (pacing.SENTENCE_GAP - 0.05), abs=0.01)
    assert mapping(1.05) > 1.05 + 0.3


def test_a_short_word_before_a_lone_mark_is_still_not_a_sentence_end():
    pcm = np.concatenate([tone(1.0), quiet(0.05), tone(1.0)])
    heard = words_of(("là", 0.1, 0.9), ("!", 0.9, 1.0), ("Alors", 1.05, 1.6))
    out, _ = pacing.pause_sentences(pcm, heard)
    assert len(out) == len(pcm)


def test_et_toi_virgule_ne_recoit_pas_de_pause_en_plus():
    pcm = np.concatenate([tone(0.6), quiet(0.02), tone(1.0)])
    heard = words_of(("Et", 0.0, 0.2), ("toi,", 0.2, 0.6), ("qui", 0.62, 1.0), ("veux", 1.0, 1.4), ("voir", 1.4, 1.62))
    out, _ = pacing.pause_sentences(pcm, heard)
    assert len(out) == len(pcm)

def test_a_comma_deep_in_a_sentence_gets_no_extra_pause():
    pcm = np.concatenate([tone(2.0), quiet(0.02), tone(1.0)])
    heard = words_of(("Il", 0.0, 0.4), ("voit", 0.4, 0.8), ("les", 0.8, 1.2), ("gens,", 1.2, 2.0), ("puis", 2.02, 2.6))
    out, _ = pacing.pause_sentences(pcm, heard)
    assert len(out) == len(pcm)


def test_a_stall_in_the_middle_of_a_phrase_is_cut_short():
    pcm = np.concatenate([tone(0.8), quiet(0.45), tone(0.8)])
    heard = words_of(("soit", 0.0, 0.4), ("les", 0.4, 0.8), ("chiffres", 1.25, 1.6), ("ne", 1.6, 2.05))
    out, mapping = pacing.tighten(pcm, heard)
    assert len(out) / RATE == pytest.approx(0.8 + pacing.MID_KEEP + 0.8, abs=0.04)
    assert mapping(1.25) == pytest.approx(0.8 + pacing.MID_KEEP, abs=0.04)


def test_the_same_gap_after_a_comma_or_a_full_stop_is_left_alone():
    pcm = np.concatenate([tone(0.8), quiet(0.45), tone(0.8)])
    for last in ("les,", "les.", "les ?"):
        heard = words_of(("soit", 0.0, 0.4), (last, 0.4, 0.8), ("chiffres", 1.25, 1.6))
        out, _ = pacing.tighten(pcm, heard)
        assert len(out) == len(pcm)


def test_a_long_stall_in_a_phrase_keeps_only_the_short_pause():
    pcm = np.concatenate([tone(0.8), quiet(1.2), tone(0.8)])
    heard = words_of(("soit", 0.0, 0.4), ("les", 0.4, 0.8), ("chiffres", 2.0, 2.4))
    out, _ = pacing.tighten(pcm, heard)
    assert len(out) / RATE == pytest.approx(0.8 + pacing.MID_KEEP + 0.8, abs=0.04)


def test_un_terme_suivi_de_deux_points_marque_une_pause():
    pcm = np.concatenate([tone(2.0), tone(1.0)])
    heard = words_of(("Première", 0.0, 0.4), ("technique", 0.4, 0.9), ("la", 0.9, 1.1), ("réduflation :", 1.1, 2.0), ("le", 2.0, 2.3))
    out, mapping = pacing.pause_sentences(pcm, heard)
    assert len(out) / RATE == pytest.approx(len(pcm) / RATE + pacing.COLON_GAP, abs=0.01)
    assert mapping(2.0) == pytest.approx(2.0 + pacing.COLON_GAP, abs=0.01)


def test_un_deux_points_deja_suivi_d_une_pause_ne_bouge_pas():
    pcm = np.concatenate([tone(2.0), quiet(0.5), tone(1.0)])
    heard = words_of(("Le", 0.0, 1.0), ("but :", 1.0, 2.0), ("échapper", 2.5, 3.5))
    out, _ = pacing.pause_sentences(pcm, heard)
    assert len(out) == len(pcm)


def test_a_breath_before_the_next_sentence_is_muted_instead_of_split_by_the_pause():
    pcm = np.concatenate([tone(1.0), quiet(0.04), breath(0.2), faint(0.04, 30), tone(1.0)])
    heard = words_of(("réseaux.", 0.1, 1.0), ("Même", 1.28, 1.8))
    out, mapping = pacing.pause_sentences(pcm, heard)
    next_start = mapping(1.28)
    assert next_start == pytest.approx(1.28 + pacing.SENTENCE_GAP - 0.28, abs=0.01)
    between = out[int(1.01 * RATE):int((next_start - pacing.BREATH_LEAD - 0.01) * RATE)]
    assert np.max(np.abs(between)) == 0


def test_the_next_word_is_never_muted_even_when_the_transcript_places_it_late():
    pcm = np.concatenate([tone(1.0), quiet(0.15), tone(1.0)])
    heard = words_of(("fin.", 0.1, 1.0), ("Suite", 1.3, 1.9))
    out, mapping = pacing.pause_sentences(pcm, heard)
    start, real = round(mapping(1.16) * RATE), round(1.16 * RATE)
    assert np.array_equal(out[start:start + RATE // 2], pcm[real:real + RATE // 2])


def test_a_breath_and_a_cut_sound_hidden_in_the_last_word_are_muted():
    pcm = np.concatenate([tone(0.5), breath(0.4), quiet(0.03), tone(0.04)])
    words = words_of(("podcasts.", 0.0, 0.97))
    out = pacing.gate_breaths(pcm, words)
    assert np.array_equal(out[:int(0.5 * RATE)], pcm[:int(0.5 * RATE)])
    assert np.max(np.abs(out[int(0.53 * RATE):])) == 0


def test_a_short_breath_left_alone_after_a_silence_at_the_end_is_muted():
    pcm = np.concatenate([tone(0.5), quiet(0.3), (breath(0.15) * 0.5).astype(np.int16), quiet(0.1)])
    words = words_of(("Gupta.", 0.0, 1.0))
    out = pacing.gate_breaths(pcm, words)
    assert np.array_equal(out[:int(0.5 * RATE)], pcm[:int(0.5 * RATE)])
    assert np.max(np.abs(out[int(0.8 * RATE):])) == 0


def test_a_last_word_said_after_a_breath_is_kept():
    pcm = np.concatenate([breath(0.4), quiet(0.03), tone(0.2)])
    words = words_of(("là.", 0.0, 0.63))
    out = pacing.gate_breaths(pcm, words)
    assert np.array_equal(out[int(0.43 * RATE):], pcm[int(0.43 * RATE):])


def test_the_final_question_gets_time_to_sink_in_before_the_next_sentence():
    pcm = np.concatenate([tone(1.0), quiet(0.2), tone(1.0)])
    words = words_of(("règles ?", 0.0, 1.0), ("Si", 1.2, 2.2))
    out, mapping = pacing.pause_sentences(pcm, words, pacing.QUESTION_GAP)
    assert len(out) / RATE == pytest.approx(2.2 + pacing.QUESTION_GAP - 0.2, abs=0.02)
    assert mapping(1.2) - mapping(1.0) == pytest.approx(pacing.QUESTION_GAP, abs=0.02)


def test_a_question_inside_the_video_keeps_the_normal_sentence_pause():
    pcm = np.concatenate([tone(1.0), quiet(0.2), tone(1.0)])
    words = words_of(("pourquoi ?", 0.0, 1.0), ("Parce", 1.2, 2.2))
    out, _ = pacing.pause_sentences(pcm, words)
    assert len(out) / RATE == pytest.approx(2.2 + pacing.SENTENCE_GAP - 0.2, abs=0.02)


def test_the_question_pause_lasts_long_enough_to_think():
    assert pacing.QUESTION_GAP >= 0.8


def test_the_soft_voiced_end_of_the_last_word_is_not_taken_for_a_breath():
    pcm = np.concatenate([tone(1.0), tone(0.3, 300), quiet(0.5)])
    words = words_of(("douze.", 0.0, 1.6))
    out = pacing.gate_breaths(pcm, words)
    assert np.array_equal(out[:int(1.28 * RATE)], pcm[:int(1.28 * RATE)])


def test_loud_speech_the_transcript_places_in_a_gap_is_kept_and_only_the_breath_after_it_goes():
    hiss = (breath(0.3) * 5).astype(np.int16)
    pcm = np.concatenate([tone(0.5), hiss, tone(0.2), breath(0.3), tone(0.5)])
    words = words_of(("pour", 0.0, 0.5), ("cent", 1.3, 1.8))
    out = pacing.gate_breaths(pcm, words)
    assert np.array_equal(out[:int(1.0 * RATE)], pcm[:int(1.0 * RATE)])
    assert np.max(np.abs(out[int(1.02 * RATE):int(1.2 * RATE)])) == 0


def test_a_soft_voiced_word_end_in_a_gap_is_kept():
    pcm = np.concatenate([tone(0.5), tone(0.3, 300), quiet(0.2), tone(0.5)])
    words = words_of(("douze", 0.0, 0.5), ("fois", 1.0, 1.5))
    out = pacing.gate_breaths(pcm, words)
    assert np.array_equal(out[:int(0.77 * RATE)], pcm[:int(0.77 * RATE)])


def test_speech_after_the_end_the_transcript_gives_the_last_word_is_kept():
    pcm = np.concatenate([tone(1.0), tone(0.6)])
    words = words_of(("prochaine !", 0.0, 0.7))
    assert np.array_equal(pacing.gate_breaths(pcm, words), pcm)


def test_a_soft_syllable_after_an_unvoiced_consonant_in_the_last_word_is_kept():
    pcm = np.concatenate([tone(1.0), breath(0.08), tone(0.25, 300), quiet(0.5)])
    words = words_of(("Mélenchon.", 0.0, 1.33))
    out = pacing.gate_breaths(pcm, words)
    assert np.array_equal(out[:int(1.31 * RATE)], pcm[:int(1.31 * RATE)])


def test_a_word_fading_out_before_a_pause_keeps_its_tail():
    fade = (tone(0.12).astype(np.float64) * np.linspace(0.6, 0.02, int(0.12 * RATE))).astype(np.int16)
    pcm = np.concatenate([tone(1.0), fade, np.zeros(int(0.6 * RATE), dtype=np.int16), tone(1.0)])
    words = words_of(("trahit :", 0.0, 1.0), ("il", 1.72, 2.72))
    out = pacing.gate_breaths(pcm, words)
    assert np.array_equal(out[:int(1.09 * RATE)], pcm[:int(1.09 * RATE)])


def test_loud_unvoiced_consonants_the_transcript_places_in_a_gap_are_kept():
    hiss = (breath(0.25) * 5).astype(np.int16)
    pcm = np.concatenate([tone(0.12), tone(0.3), hiss, tone(1.0), quiet(0.3)])
    words = words_of(("En", 0.0, 0.12), ("1985,", 0.72, 1.67))
    out = pacing.gate_breaths(pcm, words)
    assert np.array_equal(out[:int(0.68 * RATE)], pcm[:int(0.68 * RATE)])


def test_a_click_before_the_first_word_is_dropped():
    pcm = np.concatenate([tone(0.02, 2000), quiet(0.12), tone(0.5)])
    out = pacing.drop_head_fragment(pcm)
    assert np.max(np.abs(out[:int(0.03 * RATE)])) == 0
    assert np.array_equal(out[int(0.14 * RATE):], pcm[int(0.14 * RATE):])


def test_a_short_first_word_is_not_taken_for_a_click():
    pcm = np.concatenate([tone(0.15), quiet(0.12), tone(0.5)])
    assert np.array_equal(pacing.drop_head_fragment(pcm), pcm)


def test_a_voice_cut_off_mid_word_fades_out_instead_of_stopping_dead():
    pcm = tone(0.6)
    out = pacing.soften_end(pcm)
    assert len(out) == len(pcm)
    assert abs(int(out[-1])) < 50
    assert np.array_equal(out[:int(0.5 * RATE)], pcm[:int(0.5 * RATE)])


def test_a_voice_that_already_fades_out_is_left_alone():
    pcm = np.concatenate([tone(0.6), quiet(0.2)])
    assert np.array_equal(pacing.soften_end(pcm), pcm)


def test_a_loud_breath_inside_a_pause_is_muted():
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


def test_a_steady_noise_touching_the_next_word_is_kept_only_briefly():
    rate = pacing.RATE
    t = np.arange(int(2.0 * rate)) / rate
    pcm = np.zeros_like(t)
    word = (t < 0.5) | ((t >= 1.3) & (t < 1.8))
    pcm[word] = 8000 * np.sin(2 * np.pi * 150 * t[word])
    hum = (t >= 0.55) & (t < 1.3)
    pcm[hum] = np.random.default_rng(2).normal(0, 2000, hum.sum())
    words = [{"w": "fin,", "s": 0.0, "e": 0.5}, {"w": "suite", "s": 1.3, "e": 1.8}]
    out = pacing.gate_breaths(pcm.astype(np.int16), words).astype(np.float64)
    assert np.sqrt((out[int(0.7 * rate):int(0.9 * rate)] ** 2).mean()) < 30


def test_the_hissing_end_of_a_last_word_is_kept_and_the_breath_after_it_goes():
    pcm = np.concatenate([tone(0.5), breath(0.15), breath(0.4), quiet(0.1)])
    out = pacing.gate_breaths(pcm, words_of(("fasse.", 0.0, 1.15)))
    assert np.array_equal(out[:int(0.65 * RATE)], pcm[:int(0.65 * RATE)])
    assert np.max(np.abs(out[int(0.72 * RATE):])) == 0
    plain = pacing.gate_breaths(pcm, words_of(("podcasts.", 0.0, 1.15)))
    assert np.max(np.abs(plain[int(0.53 * RATE):])) == 0


@pytest.mark.parametrize("word, hissing", [
    ("fasse.", True), ("fassent", True), ("Justice !", True), ("chose", True), ("poches.", True), ("France", True),
    ("podcasts.", False), ("Paris", False), ("là.", False), ("meurtrier.", False), ("après", False),
    ("innocent.", False), ("récent", False), ("ces", False), ("ses", False), ("ce", False), ("cachent.", True),
])
def test_only_a_written_ending_that_is_said_with_a_hiss_counts(word, hissing):
    assert pacing.hissing_end(word) is hissing


def test_the_soft_tail_of_the_last_word_is_kept():
    pcm = np.concatenate([tone(1.0), quiet(0.05), breath(0.15)])
    words = words_of(("santé.", 0.0, 1.2))
    out = pacing.gate_breaths(pcm, words)
    assert np.array_equal(out[int(1.06 * RATE):int(1.18 * RATE)], pcm[int(1.06 * RATE):int(1.18 * RATE)])
