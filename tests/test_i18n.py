from ideo import i18n

SUBSCRIBE = ("abonn", "follow", "subscri", "suscr", "iscriv", "inscreva", "volg", "obserwuj", "takip")


def test_fr_and_en_strings():
    assert i18n.t("part_label", "fr") == "Partie"
    assert i18n.t("part_label", "en") == "Part"


def test_no_language_carries_a_subscribe_call_or_an_outro_string():
    for lang, table in i18n.STRINGS.items():
        assert not [k for k in table if k.startswith("outro")], lang
        for key, text in table.items():
            if not key.startswith("end_card"):
                assert not any(word in text.lower() for word in SUBSCRIBE), (lang, text)


def test_every_voiced_language_has_its_fixed_strings_or_english():
    from ideo import voice

    for lang in voice.EDGE_VOICES:
        for key in i18n.STRINGS["en"]:
            assert i18n.t(key, lang, names="A")


def test_missing_key_falls_back_to_english_per_key(monkeypatch):
    monkeypatch.setitem(i18n.STRINGS, "zz", {"part_label": "Zz"})
    assert i18n.t("part_label", "zz") == "Zz"
    assert i18n.t("voices_line", "zz", names="A") == i18n.t("voices_line", "en", names="A")


def test_translated_languages_differ_from_english():
    for lang in ("es", "de", "it", "pt", "nl", "pl", "tr"):
        assert i18n.t("part_label", lang) != i18n.t("part_label", "en")


def test_voices_line_in_every_voiced_language():
    from ideo import voice

    assert i18n.t("voices_line", "fr", names="A, B") == "Voix citées : A, B"
    assert i18n.t("voices_line", "xx", names="A") == "Quoted voices: A"
    for lang in voice.EDGE_VOICES:
        assert i18n.t("voices_line", lang, names="Zed").count("Zed") == 1
        assert lang == "en" or i18n.t("voices_line", lang, names="Zed") != i18n.t("voices_line", "en", names="Zed")


def test_end_card_announces_the_next_part_then_asks_to_subscribe():
    assert i18n.end_card("fr") == {"text": "Abonnez-vous", "accent": "vous"}
    assert i18n.end_card("fr", 1, 3)["next"] == {"text": "Suite partie 2", "accent": "partie 2"}
    assert i18n.end_card("fr", 2, 3)["next"]["text"] == "Suite partie 3"
    assert "next" not in i18n.end_card("fr", 3, 3)
    assert i18n.end_card("en", 1, 2)["next"]["text"] == "Next: part 2"
