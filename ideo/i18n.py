STRINGS = {
    "fr": {
        "part_label": "Partie",
        "voices_line": "Voix citées : {names}",
        "end_card": "Abonnez-vous",
        "end_card_accent": "vous",
        "next_part": "Suite",
        "next_cover": "Suite dans la",
        "final_tag": "Partie finale",
    },
    "en": {
        "part_label": "Part",
        "voices_line": "Quoted voices: {names}",
        "end_card": "Follow for more",
        "end_card_accent": "more",
        "next_part": "Next:",
        "next_cover": "Next:",
        "final_tag": "Final part",
    },
    "es": {
        "part_label": "Parte",
        "voices_line": "Voces citadas: {names}",
    },
    "de": {
        "part_label": "Teil",
        "voices_line": "Zitierte Stimmen: {names}",
    },
    "it": {
        "part_label": "Parte",
        "voices_line": "Voci citate: {names}",
    },
    "pt": {
        "part_label": "Parte",
        "voices_line": "Vozes citadas: {names}",
    },
    "nl": {
        "part_label": "Deel",
        "voices_line": "Geciteerde stemmen: {names}",
    },
    "pl": {
        "part_label": "Część",
        "voices_line": "Cytowane głosy: {names}",
    },
    "tr": {
        "part_label": "Bölüm",
        "voices_line": "Alıntılanan sesler: {names}",
    },
}


def t(key: str, lang: str, **kw) -> str:
    table = STRINGS.get(lang, {})
    return table.get(key, STRINGS["en"][key]).format(**kw)


def end_card(lang: str, part: int = 1, total: int = 1) -> dict:
    card = {"text": t("end_card", lang), "accent": t("end_card_accent", lang)}
    if part < total:
        accent = f"{t('part_label', lang).lower()} {part + 1}"
        card["next"] = {"text": f"{t('next_part', lang)} {accent}", "accent": accent}
    return card
