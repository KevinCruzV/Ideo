STRINGS = {
    "fr": {
        "part_label": "Partie",
        "voices_line": "Voix citées : {names}",
        "end_card": "Abonnez-vous",
        "end_card_accent": "vous",
        "next_part": "Suite dans la partie",
        "next_part_accent": "partie",
    },
    "en": {
        "part_label": "Part",
        "voices_line": "Quoted voices: {names}",
        "end_card": "Follow for more",
        "end_card_accent": "more",
        "next_part": "Next: part",
        "next_part_accent": "part",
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
