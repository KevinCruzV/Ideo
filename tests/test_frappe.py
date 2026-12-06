import wave

from ideo import frappe


def _plan(parts: int) -> dict:
    return {"lang": "fr", "series_title": "L'affaire des Panama Papers",
            "parts": [{"n": n, "title": "L'affaire des Panama Papers", "accent": "Panama Papers"} for n in range(1, parts + 1)]}


def test_a_single_video_keeps_the_usual_end_card():
    plan = _plan(1)
    assert frappe.series_card(plan, plan["parts"][0]) is None
    assert frappe.tail_seconds(plan, plan["parts"][0], 4.5) == 4.5


def test_each_part_of_a_series_types_the_title_then_its_own_part_without_dash():
    plan = _plan(2)
    card = frappe.series_card(plan, plan["parts"][0])
    assert card["text"] == "L'affaire des Panama Papers"
    assert card["part"] == "Partie 1"
    assert "\u2014" not in card["text"] + card["part"]
    assert len(card["keys"]) == len(card["text"]) + len(card["part"])
    assert card["keys"] == sorted(card["keys"])
    assert card["keys"][len(card["text"])] - card["keys"][len(card["text"]) - 1] > frappe.KEY_GAP
    assert card["length"] > card["keys"][-1]


def test_the_voice_ends_before_the_fade_to_black():
    plan = _plan(2)
    card = frappe.series_card(plan, plan["parts"][1])
    tail = frappe.tail_seconds(plan, plan["parts"][1], 4.5)
    assert tail * frappe.FPS >= card["length"] + frappe.END_FADE


def test_the_typing_sound_lasts_the_whole_card(tmp_path):
    plan = _plan(2)
    card = frappe.series_card(plan, plan["parts"][0])
    path = frappe.write_typing(tmp_path / "frappe.wav", card)
    with wave.open(str(path)) as w:
        seconds = w.getnframes() / w.getframerate()
    assert abs(seconds - card["length"] / frappe.FPS) < 0.05


def test_only_the_last_part_fades_to_the_subscribe_card_after_its_title():
    plan = _plan(2)
    first = frappe.series_card(plan, plan["parts"][0])
    last = frappe.series_card(plan, plan["parts"][1])
    assert "outro" not in first
    assert last["outro"]["text"] == "Abonnez-vous"
    assert last["outro"]["at"] > last["keys"][-1]
    assert last["length"] == last["outro"]["at"] + frappe.OUTRO
    tail = frappe.tail_seconds(plan, plan["parts"][1], 4.5)
    assert tail * frappe.FPS >= last["length"] + frappe.END_FADE
