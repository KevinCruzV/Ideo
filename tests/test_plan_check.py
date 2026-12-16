import json

import pytest

from ideo import illustration, plan_check, speed

EM = chr(0x2014)


def load(job):
    return json.loads((job / "plan.json").read_text(encoding="utf-8"))


def write(job, plan):
    (job / "plan.json").write_text(json.dumps(plan, ensure_ascii=False), encoding="utf-8")


def test_valid_plan_has_no_errors(job_with_fixtures):
    assert plan_check.check_plan(job_with_fixtures) == []
    assert (job_with_fixtures / "plan.md").exists()


def test_plan_md_lists_scenes_and_source_clips(job_with_fixtures):
    plan_check.check_plan(job_with_fixtures)
    md = (job_with_fixtures / "plan.md").read_text(encoding="utf-8")
    assert "L'oubli" in md
    assert "- [shape-diagram] Le lundi tout est clair" in md
    assert "0:26" in md and "1:10" in md


def test_invalid_plan_writes_no_plan_md(job_with_fixtures):
    plan = load(job_with_fixtures)
    plan["lang"] = "de"
    write(job_with_fixtures, plan)
    plan_check.check_plan(job_with_fixtures)
    assert not (job_with_fixtures / "plan.md").exists()


@pytest.mark.parametrize("mutate,fragment", [
    (lambda p: p["parts"][0]["scenes"][1]["items"].append({"el": "x", "on": "absent"}), "« absent » n'est pas dans le texte"),
    (lambda p: p["parts"].extend([dict(p["parts"][0], n=i) for i in range(2, 10)]), "8 parties au maximum"),
    (lambda p: p["parts"][0].update(hook="Pourquoi " + EM + " vraiment ?"), "tiret cadratin"),
    (lambda p: p["parts"][0]["scenes"][0].update(type="carousel"), "type inconnu"),
    (lambda p: p.update(lang="de"), "langue"),
    (lambda p: p.update(version=2), "version"),
    (lambda p: p["parts"][0].update(n=3), "numéro"),
    (lambda p: p["parts"][0].update(hook=" "), "accroche"),
    (lambda p: p["parts"][0].update(question="Et toi, tu relis tes cours ?"), "plus de question de fin : retire « question » et finis sur la dernière scène"),
    (lambda p: p["parts"][0].update(jeu_question="excited"), "plus de question de fin : retire « question » et finis sur la dernière scène"),
    (lambda p: p["parts"][0]["scenes"][1].update(src="99:00"), "durée de la vidéo"),
    (lambda p: p["parts"][0]["scenes"][1].update(src="abc"), "minutage invalide"),
    (lambda p: p["parts"][0]["scenes"][2].update(sfx="5:55"), "sfx.json"),
    (lambda p: p["parts"][0]["scenes"][0]["props"].update(title="a " + EM + " b"), "tiret cadratin"),
    (lambda p: p["parts"][0]["scenes"][0].pop("say"), "say"),
    (lambda p: p.update(parts=[]), "au moins 1 partie"),
    (lambda p: p.update(parts="x"), "liste"),
    (lambda p: p["parts"][0].update(scenes=[]), "scène"),
])
def test_plan_errors(job_with_fixtures, mutate, fragment):
    plan = load(job_with_fixtures)
    mutate(plan)
    write(job_with_fixtures, plan)
    errors = plan_check.check_plan(job_with_fixtures)
    assert any(fragment in e for e in errors), errors


def test_errors_start_with_a_location(job_with_fixtures):
    plan = load(job_with_fixtures)
    plan["parts"][0]["scenes"][0]["type"] = "carousel"
    plan["lang"] = "de"
    write(job_with_fixtures, plan)
    errors = plan_check.check_plan(job_with_fixtures)
    assert len(errors) >= 2
    assert any(e.startswith("Partie 1, scène 1 : ") for e in errors)
    assert any(e.startswith("Plan : ") for e in errors)


def test_quote_not_found_points_to_closest_passage(job_with_fixtures):
    plan = load(job_with_fixtures)
    quote = plan["parts"][0]["scenes"][4]
    quote["props"]["text"] = "Nous oublions la plupart de ce que nous retenons en moins d'une semaine"
    write(job_with_fixtures, plan)
    errors = plan_check.check_plan(job_with_fixtures)
    hit = [e for e in errors if "citation" in e]
    assert hit and hit[0].startswith("Partie 1, scène 5 : ")
    assert "[0:26]" in hit[0]


def test_quote_far_from_src_is_not_found(job_with_fixtures):
    plan = load(job_with_fixtures)
    plan["parts"][0]["scenes"][4]["src"] = "1:59"
    write(job_with_fixtures, plan)
    errors = plan_check.check_plan(job_with_fixtures)
    assert any("citation" in e and "[0:26]" in e for e in errors), errors


@pytest.mark.parametrize("index", [0, 1, 2, 4])
def test_src_is_required_on_every_scene(job_with_fixtures, index):
    plan = load(job_with_fixtures)
    del plan["parts"][0]["scenes"][index]["src"]
    write(job_with_fixtures, plan)
    errors = plan_check.check_plan(job_with_fixtures)
    assert any(e.startswith(f"Partie 1, sc\u00e8ne {index + 1} : ") and "src" in e and "mm:ss" in e for e in errors), errors


def expected_estimate(job, says, exact=False):
    plan = load(job)
    words = json.loads((job / "words.json").read_text(encoding="utf-8"))
    quote = plan["parts"][0]["scenes"][4]["props"]["text"].split()
    first = next(i for i, w in enumerate(words) if w["w"] == "Nous" and words[i + 1]["w"] == "oublions")
    clip = words[first + len(quote) - 1]["e"] - words[first]["s"]
    hook = len(plan["parts"][0]["hook"].split())
    seconds = (hook + sum(len(s.split()) for s in says)) / speed.rate('fr') + 0.66 + 0.36 * len(says) + clip + 2.5 + plan_check.OUTRO_SECONDS
    return seconds if exact else round(seconds)


def test_part_too_short_reports_estimate(job_with_fixtures):
    plan = load(job_with_fixtures)
    says = ["Court lundi jeudi."] * 5
    for scene, say in zip(plan["parts"][0]["scenes"], says):
        scene["say"] = say
    write(job_with_fixtures, plan)
    errors = plan_check.check_plan(job_with_fixtures)
    short = [e for e in errors if "trop courte" in e]
    n = expected_estimate(job_with_fixtures, says)
    assert short and short[0].startswith("Partie 1 : ")
    assert f"dur\u00e9e estim\u00e9e {n} s" in short[0]
    assert f"Ajoute environ {65 - n} s" in short[0]


def test_part_too_long_reports_estimate(job_with_fixtures):
    plan = load(job_with_fixtures)
    scenes = plan["parts"][0]["scenes"]
    says = [s["say"] for s in scenes]
    says[0] = "mot " * 1100
    scenes[0]["say"] = says[0]
    write(job_with_fixtures, plan)
    errors = plan_check.check_plan(job_with_fixtures)
    long = [e for e in errors if "trop longue" in e]
    n = expected_estimate(job_with_fixtures, says)
    assert long and f"dur\u00e9e estim\u00e9e {n} s" in long[0]
    assert f"Coupe environ {n - 300} s" in long[0]


def test_duration_is_reported_in_the_same_pass_as_other_errors(job_with_fixtures):
    plan = load(job_with_fixtures)
    plan["parts"][0]["scenes"][0]["type"] = "carousel"
    for scene in plan["parts"][0]["scenes"]:
        scene["say"] = "Court lundi jeudi."
    write(job_with_fixtures, plan)
    errors = plan_check.check_plan(job_with_fixtures)
    assert any("type inconnu" in e for e in errors)
    assert any("trop courte" in e for e in errors)


def test_duration_notes_unresolved_clips(job_with_fixtures):
    plan = load(job_with_fixtures)
    plan["parts"][0]["scenes"][4]["props"]["text"] = "phrase inventee sans rapport"
    for scene in plan["parts"][0]["scenes"]:
        scene["say"] = "Court lundi jeudi."
    write(job_with_fixtures, plan)
    errors = plan_check.check_plan(job_with_fixtures)
    short = [e for e in errors if "trop courte" in e]
    assert short and "sans la dur\u00e9e de 1 extrait(s) source" in short[0]
    assert any("citation introuvable" in e for e in errors)


def test_em_dash_in_say_is_rejected(job_with_fixtures):
    plan = load(job_with_fixtures)
    plan["parts"][0]["scenes"][0]["say"] += " Et alors " + EM + " voil\u00e0."
    write(job_with_fixtures, plan)
    errors = plan_check.check_plan(job_with_fixtures)
    assert any(e.startswith("Partie 1, sc\u00e8ne 1 : ") and "tiret cadratin" in e for e in errors), errors


def test_hyphenated_item_matches_say(job_with_fixtures):
    plan = load(job_with_fixtures)
    scene = plan["parts"][0]["scenes"][1]
    scene["say"] += " Dis-moi si tu vois."
    scene["items"].append({"el": "labels.1", "on": "moi"})
    write(job_with_fixtures, plan)
    assert plan_check.check_plan(job_with_fixtures) == []


def test_plan_md_shows_real_clip_start_not_src(job_with_fixtures):
    plan = load(job_with_fixtures)
    plan["parts"][0]["scenes"][4]["src"] = "0:40"
    write(job_with_fixtures, plan)
    assert plan_check.check_plan(job_with_fixtures) == []
    md = (job_with_fixtures / "plan.md").read_text(encoding="utf-8")
    assert "citation \u00e0 0:26" in md and "0:40" not in md


def test_stale_plan_md_is_removed_when_check_fails(job_with_fixtures):
    assert plan_check.check_plan(job_with_fixtures) == []
    assert (job_with_fixtures / "plan.md").exists()
    plan = load(job_with_fixtures)
    plan["lang"] = "de"
    write(job_with_fixtures, plan)
    assert plan_check.check_plan(job_with_fixtures)
    assert not (job_with_fixtures / "plan.md").exists()


def test_unreadable_plan_json_is_an_error(job_with_fixtures):
    (job_with_fixtures / "plan.json").write_bytes(b"\xff\xfe\x00")
    errors = plan_check.check_plan(job_with_fixtures)
    assert errors and errors[0].startswith("Plan : ")
    (job_with_fixtures / "plan.json").unlink()
    (job_with_fixtures / "plan.json").mkdir()
    errors = plan_check.check_plan(job_with_fixtures)
    assert errors and errors[0].startswith("Plan : ") and "illisible" in errors[0]


def test_estimate_seconds():
    assert plan_check.estimate_seconds("un deux trois quatre cinq", "fr") == pytest.approx(5 / speed.rate('fr'))
    assert plan_check.estimate_seconds("un deux trois quatre cinq", "en") == pytest.approx(5 / speed.rate('en'))
    assert plan_check.estimate_seconds("un deux", "es") == pytest.approx(2 / speed.rate('es'))


def test_missing_plan_json_is_an_error_not_a_traceback(job_with_fixtures):
    (job_with_fixtures / "plan.json").unlink()
    errors = plan_check.check_plan(job_with_fixtures)
    assert errors and errors[0].startswith("Plan : ") and "plan.json" in errors[0]


def test_invalid_json_is_an_error(job_with_fixtures):
    (job_with_fixtures / "plan.json").write_text("{pas du json", encoding="utf-8")
    errors = plan_check.check_plan(job_with_fixtures)
    assert errors and "JSON" in errors[0]


def test_wrong_types_never_raise(job_with_fixtures):
    for bad in ([], 3, {"version": 1, "lang": "fr", "parts": [5]},
                {"version": 1, "lang": "fr", "parts": [{"n": 1, "hook": "x", "scenes": [7, {"type": 3, "say": None, "props": [], "items": "z"}]}]}):
        write(job_with_fixtures, bad)
        errors = plan_check.check_plan(job_with_fixtures)
        assert errors and all(isinstance(e, str) for e in errors)


def test_several_parts_that_fit_one_video_are_rejected(job_with_fixtures):
    plan = load(job_with_fixtures)
    plan["parts"].append(dict(plan["parts"][0], n=2))
    write(job_with_fixtures, plan)
    errors = plan_check.check_plan(job_with_fixtures)
    merge = [e for e in errors if "tient en une seule vid\u00e9o" in e]
    assert merge and merge[0].startswith("Plan : ")
    assert "Fusionne les parties en une seule." in merge[0]
    total = round(2 * expected_estimate(job_with_fixtures, [s["say"] for s in plan["parts"][0]["scenes"]], exact=True))
    assert f"dur\u00e9e estim\u00e9e totale {total} s" in merge[0]
    assert not (job_with_fixtures / "plan.md").exists()


def test_several_long_parts_are_valid(job_with_fixtures):
    plan = load(job_with_fixtures)
    plan["parts"] = [dict(plan["parts"][0], n=i) for i in range(1, 9)]
    write(job_with_fixtures, plan)
    assert plan_check.check_plan(job_with_fixtures) == []


def test_single_part_is_never_a_merge_error(job_with_fixtures):
    assert not any("tient en une seule" in e for e in plan_check.check_plan(job_with_fixtures))


@pytest.mark.parametrize("speaker", ["Chaîne Test", "chaine  test", "Mémoire et oubli !", "Ici Chaîne Test"])
def test_quote_speaker_cannot_be_the_channel_or_title(job_with_fixtures, speaker):
    (job_with_fixtures / "info.json").write_text(json.dumps(
        {"duration": 120, "channel": "Chaîne Test", "title": "Mémoire et oubli"}), encoding="utf-8")
    plan = load(job_with_fixtures)
    plan["parts"][0]["scenes"][4]["props"]["speaker"] = speaker
    write(job_with_fixtures, plan)
    errors = plan_check.check_plan(job_with_fixtures)
    assert errors == ["Partie 1, scène 5 : « speaker » doit nommer la personne ou le média qu'on entend, pas la "
                      "chaîne YouTube. Laisse-le vide si la transcription ne le dit pas."]


def test_empty_speaker_is_valid_and_flagged_in_plan_md(job_with_fixtures):
    plan = load(job_with_fixtures)
    plan["parts"][0]["scenes"][4]["props"]["speaker"] = ""
    write(job_with_fixtures, plan)
    assert plan_check.check_plan(job_with_fixtures) == []
    md = (job_with_fixtures / "plan.md").read_text(encoding="utf-8")
    assert "voix non identifiée" in md


def test_plan_md_shows_quote_speaker(job_with_fixtures):
    assert plan_check.check_plan(job_with_fixtures) == []
    md = (job_with_fixtures / "plan.md").read_text(encoding="utf-8")
    assert "citation à 0:26 (Ebbinghaus) :" in md


def set_info(job, **info):
    (job / "info.json").write_text(json.dumps({"duration": 120, **info}), encoding="utf-8")


@pytest.mark.parametrize("mutate,where,field", [
    (lambda p: p.update(series_title="Le meilleur de Chaîne Test"), "Plan", "series_title"),
    (lambda p: p["parts"][0].update(title="Chaîne Test explique"), "Partie 1", "title"),
    (lambda p: p["parts"][0].update(hook="Dis-moi pourquoi Chaîne Test oublie tout ?"), "Partie 1", "hook"),
    (lambda p: p["parts"][0]["scenes"][0].update(say=p["parts"][0]["scenes"][0]["say"] + " Merci chaine test."), "Partie 1, scène 1", "say"),
    (lambda p: p["parts"][0]["scenes"][2]["props"]["chips"].append("CHAÎNE-TEST"), "Partie 1, scène 3", "props.chips"),
])
def test_channel_blocked_in_every_string(job_with_fixtures, mutate, where, field):
    set_info(job_with_fixtures, channel="Chaîne Test", title="Mémoire et oubli")
    plan = load(job_with_fixtures)
    mutate(plan)
    write(job_with_fixtures, plan)
    errors = plan_check.check_plan(job_with_fixtures)
    assert any(e.startswith(f"{where} : « {field} » contient le nom de la chaîne YouTube") and "Reformule" in e
               for e in errors), errors


def test_video_title_words_are_free_to_use(job_with_fixtures):
    set_info(job_with_fixtures, channel="Chaîne Test", title="La Lune")
    plan = load(job_with_fixtures)
    plan["series_title"] = "La Lune"
    plan["parts"][0]["title"] = "La Lune"
    plan["parts"][0]["hook"] = "Dis-moi pourquoi la lune nous fait oublier ?"
    plan["parts"][0]["scenes"][0]["say"] += " Comme la lune."
    write(job_with_fixtures, plan)
    assert plan_check.check_plan(job_with_fixtures) == []


def test_long_video_title_is_not_blocked(job_with_fixtures):
    set_info(job_with_fixtures, channel="Chaîne Test", title="Pourquoi on oublie")
    assert load(job_with_fixtures)["series_title"] == "Pourquoi on oublie"
    assert plan_check.check_plan(job_with_fixtures) == []


def test_channel_inside_quote_text_is_refused(job_with_fixtures):
    set_info(job_with_fixtures, channel="moins d'une journée")
    errors = plan_check.check_plan(job_with_fixtures)
    hits = [e for e in errors if "« props.text » contient le nom de la chaîne YouTube" in e]
    assert len(hits) == 1, errors
    assert "choisis un autre extrait qui ne nomme pas la chaîne" in hits[0]


def add_words(job, word, count):
    words = json.loads((job / "words.json").read_text(encoding="utf-8"))
    words += [{"w": word, "s": 112.0 + i, "e": 112.5 + i} for i in range(count)]
    (job / "words.json").write_text(json.dumps(words, ensure_ascii=False), encoding="utf-8")


def say_word(job, word):
    plan = load(job)
    plan["parts"][0]["scenes"][0]["say"] += f" La {word} avance."
    write(job, plan)


def test_single_word_channel_is_blocked_when_rare_in_transcript(job_with_fixtures):
    set_info(job_with_fixtures, channel="Science")
    add_words(job_with_fixtures, "science", 3)
    say_word(job_with_fixtures, "science")
    errors = plan_check.check_plan(job_with_fixtures)
    assert any("« say » contient le nom de la chaîne YouTube (« Science »)" in e for e in errors), errors


def test_single_word_channel_is_free_when_common_in_transcript(job_with_fixtures):
    set_info(job_with_fixtures, channel="Science")
    add_words(job_with_fixtures, "Science,", 4)
    say_word(job_with_fixtures, "science")
    assert plan_check.check_plan(job_with_fixtures) == []


def test_short_single_word_channel_is_not_blocked(job_with_fixtures):
    set_info(job_with_fixtures, channel="Lunes", title="Lune")
    say_word(job_with_fixtures, "lunes")
    assert plan_check.check_plan(job_with_fixtures) == []


def set_skip(job, hidden=(), segments=()):
    (job / "skip.json").write_text(json.dumps({
        "hidden": [{"s": s, "e": e, "probable": False} for s, e in hidden],
        "segments": [{"s": s, "e": e, "kind": "sponsor"} for s, e in segments],
    }), encoding="utf-8")


def test_src_in_hidden_sponsor_passage_is_an_error(job_with_fixtures):
    set_skip(job_with_fixtures, hidden=[(14.0, 20.0)])
    errors = plan_check.check_plan(job_with_fixtures)
    assert errors == ["Partie 1, scène 2 : « src » 0:15 est dans un passage sponsorisé (0:14 à 0:20), choisis un autre passage."]


def test_src_of_paragraph_right_after_hidden_passage_is_valid(job_with_fixtures):
    set_skip(job_with_fixtures, hidden=[(10.0, 15.4)])
    assert plan_check.check_plan(job_with_fixtures) == []


def test_sfx_and_quote_in_sponsor_segment_are_errors(job_with_fixtures):
    set_skip(job_with_fixtures, segments=[(69.0, 71.0), (20.0, 40.0)])
    errors = plan_check.check_plan(job_with_fixtures)
    assert any(e.startswith("Partie 1, scène 3 : le son 1:10 est dans un passage sponsorisé") for e in errors)
    assert any(e.startswith("Partie 1, scène 5 : la citation est dans un passage sponsorisé") for e in errors)
    assert not any("« src »" in e for e in errors)


def test_sponsor_segments_from_info_when_no_skip_json(job_with_fixtures):
    set_info(job_with_fixtures, skip=[{"s": 69.0, "e": 71.0, "kind": "sponsor"}])
    assert any("le son 1:10" in e and "sponsorisé" in e for e in plan_check.check_plan(job_with_fixtures))


def test_items_out_of_spoken_order_name_the_two_items(job_with_fixtures):
    plan = load(job_with_fixtures)
    plan["parts"][0]["scenes"][1]["items"].reverse()
    write(job_with_fixtures, plan)
    errors = plan_check.check_plan(job_with_fixtures)
    assert errors == ["Partie 1, scène 2 : l'item « values.0 » (« lundi ») est dit avant l'item « values.3 » (« jeudi »). "
                      "Échange ces deux items : les items suivent l'ordre des mots dans « say ». "
                      "Ordre attendu : values.0, values.3."]


def test_items_on_the_same_word_keep_their_order(job_with_fixtures):
    plan = load(job_with_fixtures)
    plan["parts"][0]["scenes"][1]["items"] = [
        {"el": "values.0", "on": "lundi"}, {"el": "labels.0", "on": "lundi"},
        {"el": "values.3", "on": "jeudi"}, {"el": "labels.3", "on": "jeudi"},
    ]
    write(job_with_fixtures, plan)
    assert plan_check.check_plan(job_with_fixtures) == []


LONG_QUOTE = ("Les résultats montraient une chute très rapide dès les premières heures. "
              "Nous oublions la plupart de ce que nous apprenons en moins d'une journée")


def test_a_quote_that_runs_to_the_end_of_its_sentence_may_last_fifteen_seconds(job_with_fixtures):
    plan = load(job_with_fixtures)
    plan["parts"][0]["scenes"][4]["props"]["text"] = LONG_QUOTE
    write(job_with_fixtures, plan)
    assert plan_check.QUOTE_MAX_SECONDS == 15.0
    assert not [e for e in plan_check.check_plan(job_with_fixtures) if "la citation dure" in e]


def test_quote_longer_than_the_limit_is_an_error(job_with_fixtures, monkeypatch):
    monkeypatch.setattr(plan_check, "QUOTE_MAX_SECONDS", 8.0)
    plan = load(job_with_fixtures)
    plan["parts"][0]["scenes"][4]["props"]["text"] = (
        "Les résultats montraient une chute très rapide dès les premières heures. "
        "Nous oublions la plupart de ce que nous apprenons en moins d'une journée")
    write(job_with_fixtures, plan)
    errors = plan_check.check_plan(job_with_fixtures)
    assert len(errors) == 1
    assert errors[0].startswith("Partie 1, scène 5 : la citation dure ")
    assert errors[0].endswith(" s, 8 s au plus. Choisis une suite de mots plus courte dans le même passage.")


def test_language_without_voice_is_refused_by_check(job_with_fixtures):
    (job_with_fixtures / "lang.txt").write_text("sw", encoding="utf-8")
    plan = json.loads((job_with_fixtures / "plan.json").read_text(encoding="utf-8"))
    plan["lang"] = "sw"
    (job_with_fixtures / "plan.json").write_text(json.dumps(plan, ensure_ascii=False), encoding="utf-8")
    errors = plan_check.check_plan(job_with_fixtures)
    assert any("« sw »" in e and "Langues possibles" in e for e in errors)


@pytest.mark.parametrize("lang", ["ja", "zh", "ru", "ar", "ko", "hi"])
def test_non_latin_language_is_refused_by_check(job_with_fixtures, lang):
    (job_with_fixtures / "lang.txt").write_text(lang, encoding="utf-8")
    plan = load(job_with_fixtures)
    plan["lang"] = lang
    write(job_with_fixtures, plan)
    errors = plan_check.check_plan(job_with_fixtures)
    assert any(f"« {lang} »" in e and "alphabet latin" in e for e in errors), errors


@pytest.mark.parametrize("field,cap", [("hook", 60), ("title", 40)])
def test_hook_and_title_caps(job_with_fixtures, field, cap):
    plan = load(job_with_fixtures)
    plan["parts"][0][field] = "Dis-moi pourquoi " + "x" * (cap + 1 - 17)
    write(job_with_fixtures, plan)
    errors = plan_check.check_plan(job_with_fixtures)
    hits = [e for e in errors if e.startswith(f"Partie 1 : « {field} » fait ")]
    assert len(hits) == 1, errors
    assert f"caractères, {cap} au plus" in hits[0] and "raccourcis" in hits[0]


@pytest.mark.parametrize("value", ["nan", "inf", "-0:10"])
def test_non_finite_or_negative_src_is_a_plan_error(job_with_fixtures, value):
    plan = load(job_with_fixtures)
    plan["parts"][0]["scenes"][1]["src"] = value
    write(job_with_fixtures, plan)
    errors = plan_check.check_plan(job_with_fixtures)
    assert any("minutage invalide" in e and value in e for e in errors), errors


def test_sfx_on_a_quote_scene_is_refused(job_with_fixtures):
    plan = load(job_with_fixtures)
    quote = next(s for s in plan["parts"][0]["scenes"] if s["type"] == "quote")
    quote["sfx"] = "1:10"
    write(job_with_fixtures, plan)
    errors = plan_check.check_plan(job_with_fixtures)
    assert any("« sfx »" in e and "quote" in e and "Retire" in e for e in errors), errors


def set_end_skip(job, s, e):
    (job / "skip.json").write_text(json.dumps({
        "hidden": [{"s": s, "e": e, "probable": False, "end": True}], "segments": [],
    }), encoding="utf-8")


def test_src_in_the_end_of_the_video_is_an_error(job_with_fixtures):
    set_end_skip(job_with_fixtures, 14.0, 20.0)
    errors = plan_check.check_plan(job_with_fixtures)
    assert errors == ["Partie 1, scène 2 : « src » 0:15 est dans la fin de la vidéo (remerciements, appel à s'abonner), "
                      "ignorée (0:14 à 0:20), choisis un autre passage."]


def test_quote_in_the_end_of_the_video_is_an_error(job_with_fixtures):
    set_end_skip(job_with_fixtures, 20.0, 40.0)
    errors = plan_check.check_plan(job_with_fixtures)
    assert any(e.startswith("Partie 1, scène 5 : la citation est dans la fin de la vidéo") for e in errors)


def test_pause_seconds_follow_the_position_of_each_gap():
    assert plan_check.pause_seconds([{}]) == pytest.approx(0.66 + 0.36)
    assert plan_check.pause_seconds([{}, {}, {}]) == pytest.approx(0.66 + 2 * 0.36 + 0.36)
    assert plan_check.pause_seconds([{}, {"break": True}, {}]) == pytest.approx(0.66 + 0.96 + 0.36 + 0.36)
    assert plan_check.pause_seconds([{"break": True}, {}]) == pytest.approx(0.96 + 0.36 + 0.36)
    assert plan_check.pause_seconds([{"break": "oui"}, {}]) == pytest.approx(0.66 + 0.36 + 0.36)


def test_say_copied_from_source_is_an_error(job_with_fixtures):
    plan = load(job_with_fixtures)
    plan["parts"][0]["scenes"][3]["say"] = ("Heureusement il existe des moyens simples de ralentir cette perte de mémoire. "
                                            "Revoir juste avant d'oublier change tout.")
    write(job_with_fixtures, plan)
    errors = plan_check.check_plan(job_with_fixtures)
    hits = [e for e in errors if "mot pour mot" in e]
    assert len(hits) == 1, errors
    assert hits[0].startswith("Partie 1, scène 4 : « say »")
    assert "Heureusement il existe des moyens" in hits[0] and "gardant les chiffres" in hits[0]


def test_reworded_fact_with_same_numbers_passes(job_with_fixtures):
    plan = load(job_with_fixtures)
    plan["parts"][0]["scenes"][3]["say"] = ("Bonne nouvelle, tu peux freiner cet oubli. "
                                            "Revoir une information juste avant de l'oublier suffit souvent.")
    write(job_with_fixtures, plan)
    errors = plan_check.check_plan(job_with_fixtures)
    assert not [e for e in errors if "origine" in e], errors


def test_verbatim_quote_text_is_not_plagiarism(job_with_fixtures):
    plan = load(job_with_fixtures)
    assert plan["parts"][0]["scenes"][4]["type"] == "quote"
    assert len(plan["parts"][0]["scenes"][4]["props"]["text"].split()) >= plan_check.COPY_RUN
    assert plan_check.check_plan(job_with_fixtures) == []


def test_part_following_source_too_closely_is_an_error(job_with_fixtures, monkeypatch):
    monkeypatch.setattr(plan_check, "COPY_SHARE", 0.0)
    errors = plan_check.check_plan(job_with_fixtures)
    hits = [e for e in errors if "reprend des suites" in e]
    assert len(hits) == 1, errors
    assert hits[0].startswith("Partie 1 : ") and "change l'ordre des idées" in hits[0]


def test_suspense_adds_a_two_second_silence_to_the_estimate():
    assert plan_check.pause_seconds([{}, {"suspense": True}, {}]) == pytest.approx(0.66 + 2.06 + 0.36 + 0.36)


def test_suspense_is_limited_and_never_on_the_first_scene(job_with_fixtures):
    plan = load(job_with_fixtures)
    scenes = plan["parts"][0]["scenes"]
    for scene in scenes[:4]:
        scene["suspense"] = True
    write(job_with_fixtures, plan)
    errors = plan_check.check_plan(job_with_fixtures)
    assert any("pas de « suspense » sur la première scène" in e for e in errors)
    assert any("4 scènes avec « suspense », 2 au plus" in e for e in errors)


def test_suspense_must_be_a_boolean(job_with_fixtures):
    plan = load(job_with_fixtures)
    plan["parts"][0]["scenes"][2]["suspense"] = "oui"
    write(job_with_fixtures, plan)
    assert any("« suspense » doit être true ou false" in e for e in plan_check.check_plan(job_with_fixtures))


def test_tension_shortens_the_pause_in_the_estimate():
    assert plan_check.pause_seconds([{}, {"tension": True}, {}]) == pytest.approx(0.66 + 0.16 + 0.36 + 0.36)


def test_tension_must_be_a_boolean(job_with_fixtures):
    plan = load(job_with_fixtures)
    plan["parts"][0]["scenes"][2]["tension"] = "oui"
    write(job_with_fixtures, plan)
    assert any("« tension » doit être true ou false" in e for e in plan_check.check_plan(job_with_fixtures))


def test_suite_must_be_a_boolean(job_with_fixtures):
    plan = load(job_with_fixtures)
    plan["parts"][0]["scenes"][2]["suite"] = "oui"
    write(job_with_fixtures, plan)
    assert any("« suite » doit être true ou false" in e for e in plan_check.check_plan(job_with_fixtures))
    plan["parts"][0]["scenes"][2]["suite"] = True
    write(job_with_fixtures, plan)
    assert not any("« suite »" in e for e in plan_check.check_plan(job_with_fixtures))


def test_fondu_fin_must_be_a_boolean(job_with_fixtures):
    plan = load(job_with_fixtures)
    plan["parts"][0]["scenes"][2]["fondu_fin"] = "oui"
    write(job_with_fixtures, plan)
    assert any("« fondu_fin » doit être true ou false" in e for e in plan_check.check_plan(job_with_fixtures))


def test_coupe_debut_must_be_a_boolean(job_with_fixtures):
    plan = load(job_with_fixtures)
    plan["parts"][0]["scenes"][2]["coupe_debut"] = 1
    write(job_with_fixtures, plan)
    assert any("« coupe_debut » doit être true ou false" in e for e in plan_check.check_plan(job_with_fixtures))


def test_fond_must_name_a_downloaded_photo(job_with_fixtures):
    plan = load(job_with_fixtures)
    plan["parts"][0]["scenes"][2]["fond"] = "inconnue.jpg"
    write(job_with_fixtures, plan)
    assert any("« fond » doit être le nom d'une photo" in e for e in plan_check.check_plan(job_with_fixtures))


def test_soixante_dix_scenes_courtes_sont_permises():
    assert plan_check.MAX_SCENES >= 70


def test_paper_inconnu_est_refuse(job_with_fixtures):
    from ideo import common
    plan = common.load_json(job_with_fixtures / "plan.json")
    plan["paper"] = "carton"
    common.save_json(job_with_fixtures / "plan.json", plan)
    errors = [e for e in plan_check.check_plan(job_with_fixtures) if "« paper »" in e]
    assert errors and "kraft" in errors[0]


def test_paper_valide_est_accepte(job_with_fixtures):
    from ideo import common
    plan = common.load_json(job_with_fixtures / "plan.json")
    for paper in plan_check.PAPERS:
        plan["paper"] = paper
        common.save_json(job_with_fixtures / "plan.json", plan)
        assert plan_check.check_plan(job_with_fixtures) == []


def test_ton_inconnu_est_refuse(job_with_fixtures):
    from ideo import common
    plan = common.load_json(job_with_fixtures / "plan.json")
    plan["ton"] = "pose"
    common.save_json(job_with_fixtures / "plan.json", plan)
    assert plan_check.check_plan(job_with_fixtures) == []
    plan["ton"] = "calme"
    common.save_json(job_with_fixtures / "plan.json", plan)
    assert any("« ton »" in e for e in plan_check.check_plan(job_with_fixtures))


def test_jeu_accepte_une_balise_connue_et_refuse_le_reste(job_with_fixtures):
    plan = load(job_with_fixtures)
    plan["parts"][0]["jeu_hook"] = "curious"
    plan["parts"][0]["scenes"][1]["jeu"] = "whispers"
    write(job_with_fixtures, plan)
    assert not any("jeu" in e for e in plan_check.check_plan(job_with_fixtures))
    plan["parts"][0]["scenes"][1]["jeu"] = "[whispers]"
    plan["parts"][0]["jeu_hook"] = "crie"
    write(job_with_fixtures, plan)
    errors = [e for e in plan_check.check_plan(job_with_fixtures) if "jeu" in e]
    assert len(errors) == 2


def test_accent_de_couverture_absent_du_titre_est_refuse(job_with_fixtures):
    plan = load(job_with_fixtures)
    plan["parts"][0]["title"] = "Pourquoi l'État a peur des influenceurs"
    plan["parts"][0]["accent"] = "crainte"
    write(job_with_fixtures, plan)
    errors = plan_check.check_plan(job_with_fixtures)
    assert any("accent" in e for e in errors), errors
    plan["parts"][0]["accent"] = "peur"
    write(job_with_fixtures, plan)
    assert not any("accent" in e for e in plan_check.check_plan(job_with_fixtures))


def test_ancien_plan_papier_passe_toujours(job_with_fixtures):
    plan = load(job_with_fixtures)
    scenes = plan["parts"][0]["scenes"]
    scenes[0]["props"]["picto"] = "brain"
    scenes.append({"type": "mascot", "say": "x", "props": {"bubble": "Et alors ?", "pose": "surprise"}})
    plan["paper"] = "kraft"
    plan["mood"] = "dark"
    write(job_with_fixtures, plan)
    errors = plan_check.check_plan(job_with_fixtures)
    assert not any(w in e for e in errors for w in ("picto", "pose", "paper", "mood")), errors


def test_accent_avec_espaces_autour_est_accepte(job_with_fixtures):
    plan = load(job_with_fixtures)
    plan["parts"][0]["title"] = "Pourquoi l'État a peur des influenceurs"
    plan["parts"][0]["accent"] = "  peur " + " " * 40
    write(job_with_fixtures, plan)
    assert not any("accent" in e for e in plan_check.check_plan(job_with_fixtures))


def illus(prompt="a quiet study room lit by a single lamp", style="argile", **extra):
    props = {"prompt": prompt, "style": style, "tag": "Le bureau", **extra}
    return {"type": "illustration", "say": "Une pièce silencieuse, une lampe, un cahier ouvert.",
            "props": {k: v for k, v in props.items() if v is not None}, "items": [], "src": "0:02"}


def put_illustrations(job, slots, **kwargs):
    (job / "illustrations.json").write_text(json.dumps({"possible": True, "raison": ""}), encoding="utf-8")
    plan = load(job)
    for slot in slots:
        say = plan["parts"][0]["scenes"][slot]["say"]
        plan["parts"][0]["scenes"][slot] = {**illus(**kwargs), "say": say}
    write(job, plan)
    return plan


def test_a_valid_illustration_plan_passes(job_with_fixtures):
    put_illustrations(job_with_fixtures, [1], tag="Le créateur")
    assert plan_check.check_plan(job_with_fixtures) == []


def test_too_many_illustrations_in_a_part(job_with_fixtures):
    put_illustrations(job_with_fixtures, [0, 2])
    errors = plan_check.check_plan(job_with_fixtures)
    assert any("2 illustrations" in e and "1 au plus (une pour six scènes" in e for e in errors), errors


def test_two_illustrations_in_a_row(job_with_fixtures):
    put_illustrations(job_with_fixtures, [1, 2])
    errors = plan_check.check_plan(job_with_fixtures)
    assert any("deux illustrations de suite" in e for e in errors), errors


def test_a_prompt_with_a_digit_is_refused(job_with_fixtures):
    put_illustrations(job_with_fixtures, [1], prompt="a clock showing 3 in the morning")
    errors = plan_check.check_plan(job_with_fixtures)
    assert any("chiffre" in e and e.startswith("Partie 1, scène 2 : ") for e in errors), errors


def test_a_prompt_longer_than_300_characters_is_refused(job_with_fixtures):
    put_illustrations(job_with_fixtures, [1], prompt="a room " * 50)
    errors = plan_check.check_plan(job_with_fixtures)
    assert any("300" in e and "prompt" in e for e in errors), errors


def test_a_prompt_naming_a_person_card_family_name_is_refused(job_with_fixtures):
    plan = put_illustrations(job_with_fixtures, [3], prompt="Portrait of Ebbinghaus in his lab")
    plan["parts"][0]["scenes"][1] = {"type": "person-card", "say": "Voici un chercheur.",
                                     "props": {"name": "Hermann Ébbinghaus", "role": "Psychologue"}, "items": [], "src": "0:02"}
    write(job_with_fixtures, plan)
    errors = plan_check.check_plan(job_with_fixtures)
    assert any("Ébbinghaus" in e and "nom" in e and e.startswith("Partie 1, scène 4 : ") for e in errors), errors


def test_a_prompt_naming_a_board_label_is_refused(job_with_fixtures):
    plan = put_illustrations(job_with_fixtures, [3], prompt="A villa in Panama at dusk")
    plan["parts"][0]["scenes"][1] = {"type": "board", "say": "Le circuit de l'argent.",
                                     "props": {"nodes": [{"label": "Un compte"}, {"label": "Panama"}]}, "items": [], "src": "0:02"}
    write(job_with_fixtures, plan)
    errors = plan_check.check_plan(job_with_fixtures)
    assert any("Panama" in e and "nom" in e for e in errors), errors


def test_illustrations_are_refused_on_a_machine_that_cannot_generate(job_with_fixtures):
    put_illustrations(job_with_fixtures, [1])
    (job_with_fixtures / "illustrations.json").write_text(json.dumps({"possible": False, "raison": "Mac 8 Go"}), encoding="utf-8")
    errors = plan_check.check_plan(job_with_fixtures)
    assert any("cette machine ne peut pas générer d'illustrations : retire les scènes illustration" in e for e in errors), errors


def test_a_capable_machine_accepts_illustrations(job_with_fixtures):
    put_illustrations(job_with_fixtures, [1])
    (job_with_fixtures / "illustrations.json").write_text(json.dumps({"possible": True, "raison": ""}), encoding="utf-8")
    assert plan_check.check_plan(job_with_fixtures) == []


def test_an_unknown_style_is_refused(job_with_fixtures):
    put_illustrations(job_with_fixtures, [1], style="aquarelle")
    errors = plan_check.check_plan(job_with_fixtures)
    assert any("style" in e and "argile, trait" in e for e in errors), errors


def test_an_illustration_without_tag_is_accepted(job_with_fixtures):
    put_illustrations(job_with_fixtures, [1], tag=None)
    errors = plan_check.check_plan(job_with_fixtures)
    assert not any("tag" in e for e in errors), errors


def test_an_illustration_with_an_empty_tag_is_refused(job_with_fixtures):
    put_illustrations(job_with_fixtures, [1], tag="  ")
    errors = plan_check.check_plan(job_with_fixtures)
    assert any("« props.tag »" in e for e in errors), errors


@pytest.mark.parametrize("content", [None, "[]", "\"oui\"", "pas du json"])
@pytest.mark.parametrize("possible", [True, False])
def test_without_a_usable_illustrations_json_the_machine_is_asked(job_with_fixtures, monkeypatch, content, possible):
    put_illustrations(job_with_fixtures, [1])
    target = job_with_fixtures / "illustrations.json"
    if content is None:
        target.unlink()
    else:
        target.write_text(content, encoding="utf-8")
    monkeypatch.setattr(illustration, "capability", lambda: {"possible": possible, "raison": "Mac 8 Go"})
    errors = plan_check.check_plan(job_with_fixtures)
    refused = any("cette machine ne peut pas générer d'illustrations" in e for e in errors)
    assert refused is not possible, errors


def test_a_failing_capability_never_breaks_check(job_with_fixtures, monkeypatch):
    put_illustrations(job_with_fixtures, [1])
    (job_with_fixtures / "illustrations.json").unlink()

    def boom():
        raise RuntimeError("sysctl")

    monkeypatch.setattr(illustration, "capability", boom)
    errors = plan_check.check_plan(job_with_fixtures)
    assert any("cette machine ne peut pas générer d'illustrations" in e for e in errors), errors


def test_a_plan_without_illustration_never_asks_the_machine(job_with_fixtures, monkeypatch):
    monkeypatch.setattr(illustration, "capability", lambda: (_ for _ in ()).throw(AssertionError("appelé")))
    assert plan_check.check_plan(job_with_fixtures) == []


def test_number_screen_limit_grows_with_the_video():
    assert plan_check.number_screen_limit(100) == 6
    assert plan_check.number_screen_limit(180) == 6
    assert plan_check.number_screen_limit(240) == 8
    assert plan_check.number_screen_limit(300) == 10


def test_too_many_number_screens_are_refused():
    scenes = [{"type": "counter" if i % 2 else "image"} for i in range(16)]
    errors = plan_check._number_errors(scenes, "Partie 1", 180)
    assert len(errors) == 1 and "8 écrans de chiffres" in errors[0] and "6 au plus" in errors[0]
    assert plan_check._number_errors(scenes, "Partie 1", 240) == []


def test_versus_est_refuse_avec_une_alternative(job_with_fixtures):
    plan = load(job_with_fixtures)
    plan["parts"][0]["scenes"].append({"type": "versus", "say": "x", "props": {"left": "A", "right": "B"}})
    write(job_with_fixtures, plan)
    errors = plan_check.check_plan(job_with_fixtures)
    assert any("versus n'existe plus" in e and "shape-diagram" in e for e in errors), errors
    assert "versus" not in plan_check.SCENE_TYPES


def arch(label, **extra):
    return {"type": "archive", "say": "Un extrait.", "props": {"label": label}, **extra}


def other():
    return {"type": "counter", "say": "x", "props": {"to": 3}}


def store_archive(job, label):
    from ideo import archive
    (job / f"archive-{archive.slug(label)}.mp4").write_bytes(b"x")
    (job / f"archive-{archive.slug(label)}.json").write_text(
        json.dumps({"label": label, "at": 5.0, "start": 0.0, "end": 5.0, "video": f"archive-{archive.slug(label)}.mp4", "kind": "archive"}),
        encoding="utf-8")


def archive_ctx(*labels):
    from ideo import archive
    return {"archives": [{"label": label, "video": f"archive-{archive.slug(label)}.mp4"} for label in labels]}


def test_archive_scene_needs_stored_clip(job_with_fixtures):
    plan = load(job_with_fixtures)
    plan["parts"][0]["scenes"].insert(1, arch("fridge"))
    write(job_with_fixtures, plan)
    errors = plan_check.check_plan(job_with_fixtures)
    assert any("archive" in e and 'ideo archive <job> "m:ss <label>"' in e and "fridge" in e for e in errors), errors
    store_archive(job_with_fixtures, "fridge")
    errors = plan_check.check_plan(job_with_fixtures)
    assert not any("« archive »" in e for e in errors), errors


def test_archive_scene_refused_when_its_video_is_missing(job_with_fixtures):
    from ideo import archive
    plan = load(job_with_fixtures)
    plan["parts"][0]["scenes"].insert(1, arch("fridge"))
    write(job_with_fixtures, plan)
    store_archive(job_with_fixtures, "fridge")
    (job_with_fixtures / f"archive-{archive.slug('fridge')}.mp4").unlink()
    errors = plan_check.check_plan(job_with_fixtures)
    assert any("« archive »" in e and "fridge" in e for e in errors), errors


def test_archive_scene_refused_when_only_none_was_found(job_with_fixtures):
    plan = load(job_with_fixtures)
    plan["parts"][0]["scenes"].insert(1, arch("fridge"))
    write(job_with_fixtures, plan)
    (job_with_fixtures / "archive-fridge.json").write_text(
        json.dumps({"label": "fridge", "at": 5.0, "video": None, "kind": "archive"}), encoding="utf-8")
    errors = plan_check.check_plan(job_with_fixtures)
    assert any("« archive »" in e and "fridge" in e for e in errors), errors


def test_two_archive_scenes_in_a_row_refused():
    scenes = [other(), arch("a"), arch("b"), other()]
    errors = plan_check._archive_errors(scenes, "Partie 1", archive_ctx("a", "b"))
    assert any("deux scènes archive de suite" in e for e in errors), errors


def test_three_archive_scenes_in_one_act_refused():
    scenes = [arch("a"), other(), arch("b"), other(), arch("c")]
    errors = plan_check._archive_errors(scenes, "Partie 1", archive_ctx("a", "b", "c"))
    assert any("3 scènes archive" in e and "2 au plus" in e for e in errors), errors


def test_a_break_resets_the_archive_count_per_act():
    scenes = [arch("a"), other(), arch("b"), {**other(), "break": True}, arch("c"), other(), arch("d")]
    assert plan_check._archive_errors(scenes, "Partie 1", archive_ctx("a", "b", "c", "d")) == []


def test_same_archive_label_twice_refused():
    scenes = [arch("Fridge"), other(), {**other(), "break": True}, arch("fridge")]
    errors = plan_check._archive_errors(scenes, "Partie 1", archive_ctx("fridge"))
    assert any("deux fois" in e and "fridge" in e.lower() for e in errors), errors


def test_an_archive_label_that_carries_an_option_says_to_remove_it():
    errors = plan_check._archive_clip_errors({"label": "protest crowd +visages"}, "Partie 1, scène 3", {"archives": [{"label": "protest crowd"}]})
    assert len(errors) == 1 and "sans l'option" in errors[0] and "protest crowd" in errors[0]
    assert plan_check._archive_clip_errors({"label": "protest crowd"}, "Partie 1, scène 3", {"archives": [{"label": "protest crowd"}]}) == []

