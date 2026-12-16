import copy

import pytest

from ideo import common, review
from ideo.scene_schema import JOBS, PICTOS


def scene(kind="stamp", say="Une phrase de huit mots exactement, ni plus ni moins.", props=None, **extra):
    return {"type": kind, "say": say, "props": props or {"text": "T"}, "src": "0:10", **extra}


def plan_of(*scenes, kicker=True):
    scenes = list(scenes)
    if kicker:
        scenes[0] = copy.deepcopy(scenes[0])
        scenes[0]["props"] = {**scenes[0]["props"], "kicker": "1991"}
    return {"version": 1, "lang": "fr", "parts": [{"n": 1, "title": "T", "hook": "H", "scenes": scenes}]}


@pytest.fixture
def job(tmp_path):
    common.save_json(tmp_path / "info.json", {"duration": 600})
    return tmp_path


def texts(plan, job, seconds=120):
    return review.findings(plan, job, seconds)


def only(plan, job, fragment, seconds=120):
    return [t for t in texts(plan, job, seconds) if fragment in t]


def varied(n):
    kinds = ["stamp", "key-title", "quote", "counter", "person-card", "mascot", "stamp"]
    return [scene(kinds[i % 2 * 0 + i % 7] if False else ("stamp" if i % 2 == 0 else "person-card"),
                  props={"text": "x"} if i % 2 == 0 else {"name": f"x{i}", "job": JOBS[i % len(JOBS)], "picto": PICTOS[i % len(PICTOS)]})
            for i in range(n)]


def test_every_line_has_the_relire_format(job):
    plan = plan_of(scene(say="court"))
    assert all(t.startswith("RELIRE : ") and t.count(" : ") >= 2 for t in texts(plan, job))


def test_year_in_say_without_date_on_screen(job):
    plan = plan_of(scene(say="En 1991 le bloc de l'Est s'est effondré et tout a changé pour les peuples."), kicker=False)
    assert only(plan, job, "année")
    assert not only(plan_of(scene(say="En 1991 le bloc de l'Est s'est effondré et tout a changé pour les peuples.")), job, "année")
    with_text = plan_of(scene(say="En 1991 le bloc de l'Est s'est effondré et tout a changé pour les peuples.",
                              props={"text": "1991"}), kicker=False)
    assert not only(with_text, job, "année")


def test_year_regex_bounds(job):
    for say, expected in [("En 999 c'est loin pour nous tous ici présents", False), ("En 2100 on verra bien ce qui arrive", True),
                          ("En 2101 on ne sait pas non plus ce qui arrive", False), ("Il en a 12345 en tout dans la boite", False)]:
        assert bool(only(plan_of(scene(say=say), kicker=False), job, "année")) is expected, say


def test_bare_name_lists(job):
    bare = plan_of(scene(kind="fact-chips", props={"chips": ["Chine", "Inde", "Brésil"]}))
    assert only(bare, job, "noms nus")
    figures = plan_of(scene(kind="fact-chips", props={"chips": ["Chine 18 %", "Inde", "Brésil"]}))
    assert not only(figures, job, "noms nus")
    long = plan_of(scene(kind="stack-list", props={"items": ["Les trois grands pays", "Un autre long libellé"]}))
    assert not only(long, job, "noms nus")
    grid = plan_of(scene(kind="icon-grid", props={"cells": [{"label": "Chine"}, {"label": "Inde"}]}))
    assert only(grid, job, "noms nus")


def test_bar_diagram_without_unit(job):
    bar = plan_of(scene(kind="shape-diagram", props={"values": [1, 2], "shape": "bar"}))
    assert only(bar, job, "unité")
    with_unit = plan_of(scene(kind="shape-diagram", props={"values": [1, 2], "shape": "bar", "unit": "%"}))
    assert not only(with_unit, job, "unité")
    shapeless = plan_of(scene(kind="shape-diagram", props={"values": [1, 2]}))
    assert only(shapeless, job, "unité")
    assert not only(plan_of(scene(kind="shape-diagram", props={"values": [1, 2], "unit": "Md$"})), job, "unité")


@pytest.mark.parametrize("word", ["morts", "victimes", "attentat", "décès"])
def test_counter_on_grave_subject(job, word):
    plan = plan_of(scene(kind="counter", say=f"On compte des milliers de {word} dans cette terrible guerre civile.",
                         props={"to": 5000}))
    assert only(plan, job, "sujet grave")


def test_counter_on_neutral_subject_is_fine(job):
    plan = plan_of(scene(kind="counter", say="La population atteint cinq millions d'habitants dans cette région.",
                         props={"to": 5}))
    assert not only(plan, job, "sujet grave")


def test_same_type_twice_in_a_row(job):
    assert only(plan_of(scene(), scene()), job, "du même type")
    assert not only(plan_of(scene(), scene(kind="person-card", props={"name": "n"})), job, "du même type")


def test_two_photos_in_a_row_are_fine(job):
    photos = plan_of(scene(kind="image", props={"query": "oil rig"}), scene(kind="image", props={"query": "tanker ship"}))
    assert not only(photos, job, "du même type")


def test_more_than_four_mascots(job):
    many = plan_of(*[scene(kind="mascot" if i % 2 else "stamp", props={"bubble": "b"} if i % 2 else {"text": "t"}) for i in range(12)])
    assert only(many, job, "mascot")
    few = plan_of(*[scene(kind="mascot" if i % 4 == 1 else "stamp", props={"bubble": "b"} if i % 4 == 1 else {"text": "t"}) for i in range(8)])
    assert not only(few, job, "« mascot »")


def test_key_title_frequency(job):
    plan = plan_of(*[scene(kind="key-title" if i < 3 else "stamp") for i in range(6)])
    assert only(plan, job, "key-title")
    ok = plan_of(scene(kind="key-title"), *[scene() for _ in range(5)])
    assert not only(ok, job, "« key-title » pour")


def test_scene_too_long_or_too_short(job):
    plan = plan_of(scene(say=" ".join(["mot"] * 15)), scene(say="Trop court"))
    assert only(plan, job, "plus de 14 mots") and only(plan, job, "moins de 4 mots")
    ok = plan_of(scene(say=" ".join(["mot"] * 14)), scene(say=" ".join(["mot"] * 4)))
    assert not only(ok, job, "plus de 14") and not only(ok, job, "moins de 4")


def test_last_scene_is_a_question(job):
    plan = plan_of(scene(), scene(say="Alors, qui va dominer le monde dans les prochaines décennies ?"))
    assert only(plan, job, "question")
    assert not only(plan_of(scene(say="Voilà la réponse à toutes les questions que nous nous posions ici.")), job, "question")


def test_no_kicker_in_the_plan(job):
    assert only(plan_of(scene(), kicker=False), job, "kicker")
    assert not only(plan_of(scene()), job, "aucun « kicker »")


def test_three_says_starting_with_the_same_word(job):
    same = [scene(say="Le monde change vite autour de nous aujourd'hui."), scene(say="Le bloc de l'Est s'est effondré net."),
            scene(say="Le dernier chef a démissionné ce soir là.")]
    assert only(plan_of(*same), job, "commencent par")
    assert not only(plan_of(*same[:2]), job, "commencent par")


def test_chopped_rhythm(job):
    plan = plan_of(*[scene() for _ in range(31)])
    assert only(plan, job, "par minute", seconds=60)
    assert not only(plan, job, "par minute", seconds=120)
    assert not only(plan_of(*[scene() for _ in range(30)]), job, "par minute", seconds=60)


def test_skimming_the_whole_source_in_little_time(job):
    plan = plan_of(scene(src="0:10"), scene(src="9:30"))
    assert only(plan, job, "survoles toute la source", seconds=40)
    assert not only(plan, job, "survoles toute la source", seconds=72)
    assert not only(plan, job, "survoles toute la source", seconds=150)
    near = plan_of(scene(src="0:10"), scene(src="1:30"))
    assert not only(near, job, "survoles toute la source", seconds=40)


def test_skimming_advice_never_says_to_lengthen(job):
    plan = plan_of(scene(src="0:10"), scene(src="9:30"))
    line = only(plan, job, "survoles toute la source", seconds=40)[0]
    assert "moins de sujets" in line
    low = line.lower()
    assert "allonge" not in low and "rallonge" not in low and "développe" not in low and "ajoute" not in low


def test_skimming_threshold_is_sixty_percent_of_the_advised_minimum(job):
    plan = plan_of(scene(src="0:10"), scene(src="9:30"))
    assert only(plan, job, "survoles toute la source", seconds=71)
    assert not only(plan, job, "survoles toute la source", seconds=72)


def test_findings_are_sorted_by_importance_and_capped(job):
    scenes = [scene(say="court") for _ in range(30)]
    plan = plan_of(*scenes, scene(say="Une question ?"), kicker=False)
    lines = review.relire(job, plan, 40)
    assert 1 < len(lines) <= review.LIMIT
    assert "par minute" in lines[0] or "question" in lines[0]
    assert "kicker" in lines[-1] or "même type" in lines[-1] or "moins de" in lines[-1] or "commencent" in lines[-1]


def test_findings_are_capped(job, monkeypatch):
    monkeypatch.setattr(review, "LIMIT", 2)
    plan = plan_of(*[scene(say="court") for _ in range(5)], kicker=False)
    assert len(review.relire(job, plan, 120)) == 2


def test_review_stops_after_three_emissions_and_is_recorded(job):
    plan = plan_of(scene(say="court"), kicker=False)
    assert review.MAX_PASSES == 3
    assert review.relire(job, plan, 120)
    assert review.passes(job) == 1
    assert review.relire(job, plan, 120)
    assert review.relire(job, plan, 120)
    assert review.relire(job, plan, 120) == []
    assert review.passes(job) == 3


def test_clean_plan_has_no_findings_and_records_nothing(job):
    ok = plan_of(*[scene(props={"text": "T", "picto": ["globe", "sun", "moon", "leaf"][i]}, kind="stamp" if i % 2 else ("image" if i == 0 else "quote"),
                         say="En 1991 le bloc de l'Est s'est effondré proprement." if i == 0 else
                         ["Alors le monde a changé de visage pour tous.", "Voici la suite de cette longue histoire commune."][i % 2])
                  for i in range(4)])
    assert review.relire(job, ok, 120) == []
    assert review.passes(job) == 0


def test_reset_clears_the_pass_counter(job):
    plan = plan_of(scene(say="court"), kicker=False)
    review.relire(job, plan, 120)
    for _ in range(3):
        review.relire(job, plan, 120)
    assert review.relire(job, plan, 120) == []
    review.reset(job)
    assert review.passes(job) == 0 and review.relire(job, plan, 120)


def test_codes_are_stable_and_messages_unchanged(job):
    plan = plan_of(scene(kind="shape-diagram", props={"values": [1, 2], "shape": "bar"}, say="court"), kicker=False)
    pairs = review.coded(plan, job, 120)
    codes = [c for c, _ in pairs]
    assert "barres-sans-unite" in codes and "say-trop-court" in codes and "sans-kicker" in codes
    assert all(t.startswith("RELIRE : ") for _, t in pairs)
    assert [t for _, t in pairs] == review.findings(plan, job, 120)
    assert all(c == c.lower() and " " not in c for c in codes)


def test_three_word_names_are_bare_too(job):
    grid = plan_of(scene(kind="icon-grid", props={"cells": [{"label": l, "shape": "circle"} for l in
                                                           ["Russie", "Inde", "Chine", "Afrique du Sud"]]}))
    assert only(grid, job, "noms nus")
    assert only(plan_of(scene(kind="stack-list", props={"items": ["Afrique du Sud", "Corée du Nord"]})), job, "noms nus")
    assert not only(plan_of(scene(kind="stack-list", props={"items": ["Les États Unis d'Amérique", "Un long nom"]})), job, "noms nus")


def test_counter_without_unit_when_say_talks_percent(job):
    for say in ["La part atteint vingt pour cent de la richesse mondiale totale.", "La part atteint 20 % de la richesse mondiale totale."]:
        assert only(plan_of(scene(kind="counter", say=say, props={"to": 20})), job, "compteur sans unité"), say
    assert not only(plan_of(scene(kind="counter", say="La part atteint 20 % de la richesse mondiale totale.",
                                  props={"to": 20, "unit": "%"})), job, "compteur sans unité")
    assert not only(plan_of(scene(kind="counter", say="La population atteint cinq millions d'habitants.", props={"to": 5})),
                    job, "compteur sans unité")


LONG_SAY_TEXT = "Le premier pays signe un accord puis le second pays refuse de signer et ensuite les marchés réagissent très fort partout dans le monde entier"


def test_items_grouped_in_the_first_half(job):
    early = scene(say=LONG_SAY_TEXT, props={"text": "T"}, items=[{"el": "text", "on": "premier"}, {"el": "text", "on": "accord"}])
    assert only(plan_of(early), job, "groupés au début")
    spread = scene(say=LONG_SAY_TEXT, props={"text": "T"}, items=[{"el": "text", "on": "premier"}, {"el": "text", "on": "monde"}])
    assert not only(plan_of(spread), job, "groupés au début")
    short = scene(say="Un accord est signé.", items=[{"el": "text", "on": "accord"}])
    assert not only(plan_of(short), job, "groupés au début")
    assert not only(plan_of(scene(say=LONG_SAY_TEXT)), job, "groupés au début")


SPREAD_SAY_TEXT = "Le premier pays signe un accord puis le second pays refuse de signer et ensuite les marchés réagissent très fort partout dans le monde entier"


def test_items_too_far_apart(job):
    far = scene(say=SPREAD_SAY_TEXT, props={"text": "T"}, items=[{"el": "text", "on": "premier"}, {"el": "text", "on": "entier"}])
    line = only(plan_of(far), job, "séparent deux")
    assert line and "milieu" in line[0]
    near = scene(say=SPREAD_SAY_TEXT, props={"text": "T"},
                 items=[{"el": "text", "on": "premier"}, {"el": "text", "on": "refuse"}, {"el": "text", "on": "monde"}])
    assert not only(plan_of(near), job, "séparent deux")
    assert not only(plan_of(scene(say=SPREAD_SAY_TEXT, items=[{"el": "text", "on": "premier"}])), job, "séparent deux")


def test_grouped_items_advice_names_the_last_sentence(job):
    early = scene(say=LONG_SAY_TEXT, items=[{"el": "text", "on": "premier"}])
    line = only(plan_of(early), job, "groupés au début")[0]
    assert "dernière phrase" in line


def test_long_video_without_any_act_pause(job):
    plan = plan_of(*[scene() for _ in range(11)])
    found = [c for c, _ in review.coded(plan, job, 200) if c == "sans-pause-d-acte"]
    assert found
    line = only(plan, job, "pause d'acte", seconds=200)[0]
    assert '"break": true' in line
    marked = plan_of(*[scene() for _ in range(11)])
    marked["parts"][0]["scenes"][5]["break"] = True
    assert "sans-pause-d-acte" not in [c for c, _ in review.coded(marked, job, 200)]
    assert "sans-pause-d-acte" not in [c for c, _ in review.coded(plan_of(*[scene() for _ in range(10)]), job, 200)]


def codes_of(plan, job, seconds=120):
    return [c for c, _ in review.coded(plan, job, seconds)]


def test_overloaded_scenes(job):
    long = "Un texte assez long pour dépasser"
    marks = [{"at": "1991", "label": "Une très longue étiquette de repère ici"}] * 5
    assert "scene-trop-chargee" in codes_of(plan_of(scene(kind="timeline", props={"marks": marks})), job)
    assert "scene-trop-chargee" not in codes_of(plan_of(scene(kind="timeline", props={"marks": marks[:4]})), job)
    short = [{"at": "1991", "label": "Court"}] * 5
    assert "scene-trop-chargee" not in codes_of(plan_of(scene(kind="timeline", props={"marks": short})), job)
    items = ["Un élément de liste vraiment très long pour tester la charge"] * 5
    assert "scene-trop-chargee" in codes_of(plan_of(scene(kind="stack-list", props={"items": items})), job)
    assert "scene-trop-chargee" not in codes_of(plan_of(scene(kind="stack-list", props={"items": items[:4]})), job)
    cells = [{"label": "Un libellé long"}] * 7
    assert "scene-trop-chargee" in codes_of(plan_of(scene(kind="icon-grid", props={"cells": cells})), job)
    assert "scene-trop-chargee" not in codes_of(plan_of(scene(kind="icon-grid", props={"cells": cells[:6]})), job)
    assert "scene-trop-chargee" not in codes_of(plan_of(scene(kind="icon-grid", props={"cells": [{"label": "Court"}] * 8})), job)
    values = {"values": [1, 2, 3, 4, 5, 6], "labels": ["Un libellé long"] * 6}
    assert "scene-trop-chargee" in codes_of(plan_of(scene(kind="shape-diagram", props=values)), job)
    assert "scene-trop-chargee" not in codes_of(plan_of(scene(kind="shape-diagram", props={**values, "values": [1, 2, 3, 4, 5], "labels": values["labels"][:5]})), job)
    assert long


def test_overloaded_advice_says_to_split(job):
    items = ["Un élément de liste vraiment très long pour tester la charge"] * 5
    line = [t for c, t in review.coded(plan_of(scene(kind="stack-list", props={"items": items})), job, 120)
            if c == "scene-trop-chargee"][0]
    assert line.startswith("RELIRE : Partie 1, scène 1 :") and "deux scènes" in line and "téléphone" in line


def test_new_lessons_exist():
    from ideo import codes

    assert "scene-trop-chargee" in codes.LESSONS
    assert codes.error_code("S : « props.picto » : « flag:xx » n'est pas un drapeau connu. Écris") == "drapeau-inconnu"


BRICS = "La Russie, l'Inde, la Chine et l'Afrique du Sud forment les BRICS en deux mille neuf pour peser ensemble."


ROUTE_SAY = "La route de la soie reliait la Chine et l'Inde en traversant de nombreuses montagnes très hautes."


def test_route_between_countries_without_a_map(job):
    plan = plan_of(scene(say=ROUTE_SAY), scene(say="Le canal relie le Japon et le Brésil par la mer pour les bateaux."))
    found = [t for c, t in review.coded(plan, job, 120) if c == "route-sans-carte"]
    assert len(found) == 1
    line = found[0]
    assert line.startswith("RELIRE : Partie 1, scènes 1, 2 : ") and "(Chine, Inde)" in line
    assert "« map »" in line and '"route": ["cn", "in"]' in line and '{"code": "cn"}' in line


@pytest.mark.parametrize("word", ["route", "trajet", "chemin", "traverse", "frontière", "canal"])
def test_every_route_word_counts(job, word):
    plan = plan_of(scene(say=f"Le {word} entre la Russie et la Chine compte beaucoup pour toute la région."))
    assert "route-sans-carte" in codes_of(plan, job)


def test_route_needs_two_countries_and_no_map(job):
    assert "route-sans-carte" not in codes_of(plan_of(scene(say="La route de la Chine est longue et pleine de montagnes hautes.")), job)
    assert "route-sans-carte" not in codes_of(plan_of(scene(say="Les Chinois aiment la Russie et l'Inde, sans aucune idée précise.")), job)
    with_map = plan_of(scene(say=ROUTE_SAY), scene(kind="map", say="Voici la carte de tout cela pour bien suivre.",
                                                  props={"focus": "asia", "places": [{"code": "cn"}]}))
    assert "route-sans-carte" not in codes_of(with_map, job)


def body_scene(word, extra=""):
    return scene(say=f"Quand tu es {word} pendant la nuit, ton corps change {extra} beaucoup plus que prévu.")


def test_body_talk_without_a_body_scene(job):
    sayings = ["ton dos fait mal chaque matin quand tu te lèves", "la douleur dans le ventre augmente",
               "tu dors allongé sur le côté droit", "le cou reste raide", "tes genoux plient trop"]
    plan = plan_of(*[scene(say=s + " pendant la nuit entière") for s in sayings])
    found = [t for c, t in review.coded(plan, job, 120) if c == "corps-sans-dessin"]
    assert len(found) == 1
    line = found[0]
    assert line.startswith("RELIRE : Partie 1 : 5 scènes parlent du corps ou d'une posture")
    assert "« body »" in line and '"pose": "lying-side-left"' in line and '{"part": "back"}' in line


def test_four_body_scenes_are_not_enough(job):
    sayings = ["ton dos fait mal", "la douleur dans le ventre", "tu dors allongé", "le cou reste raide"]
    plan = plan_of(*[scene(say=s + " pendant la nuit entière") for s in sayings], scene(say="Une phrase sans rien de spécial ici présent."))
    assert "corps-sans-dessin" not in codes_of(plan, job)


def test_a_body_scene_silences_it(job):
    sayings = ["ton dos fait mal", "la douleur dans le ventre", "tu dors allongé", "le cou reste raide", "tes genoux plient"]
    scenes = [scene(say=s + " pendant la nuit entière") for s in sayings]
    scenes.append(scene(kind="body", say="Voici la posture idéale pour dormir toute la nuit.", props={"pose": "lying-back"}))
    assert "corps-sans-dessin" not in codes_of(plan_of(*scenes), job)


def test_english_words_and_postures(job):
    sayings = ["your back hurts every single morning", "the belly gets heavy", "sitting all day is bad", "your neck stays stiff",
               "your knees bend too much"]
    plan = plan_of(*[scene(say=s + " during the whole long night") for s in sayings])
    line = [t for c, t in review.coded(plan, job, 120) if c == "corps-sans-dessin"][0]
    assert '"pose": "sitting"' in line


def test_posture_defaults_and_zones_are_the_most_cited(job):
    sayings = ["le dos le dos et encore le dos", "ton dos aussi dans la nuit", "tes hanches et ton dos ici", "ton cou et tes hanches", "ton cœur bat vite ici"]
    plan = plan_of(*[scene(say=s + " pendant la nuit entière") for s in sayings])
    line = [t for c, t in review.coded(plan, job, 120) if c == "corps-sans-dessin"][0]
    assert '"pose": "standing"' in line
    assert line.index('"back"') < line.index('"hips"')
    assert line.count('{"part"') <= 4


PHYSICS_SAYINGS = [
    "The only fix is to drop the second clock. A mirror at the end sends the light back to a single clock.",
    "He sped up the gear until the light came back through the next gap. His result was 313,000 kilometers per second.",
    "But his light went out and came back. Nobody has ever timed it going in just one direction.",
    "A camera shooting a trillion frames a second sees light bounce back. A fiber loop averages the trip.",
    "Now suppose light needs all 20 minutes to reach Mars, then comes back instantly. The main point is the same delays.",
]


def test_back_as_an_adverb_is_not_a_body_part(job):
    plan = plan_of(*[scene(say=s) for s in PHYSICS_SAYINGS])
    plan["lang"] = "en"
    assert "corps-sans-dessin" not in codes_of(plan, job)


def test_ambiguous_words_count_only_after_a_determiner():
    assert review._body_hits("He turned his back to the wall.")[0] == ["back"]
    assert review._body_hits("The back hurts in the morning.")[0] == ["back"]
    assert review._body_hits("The light came back at once.")[0] == []
    assert review._body_hits("She raised her head slowly.")[0] == ["head"]
    assert review._body_hits("Heads of state head to Paris.")[0] == []
    assert review._body_hits("The main reason is simple.")[0] == []
    assert review._body_hits("Elle serre sa main très fort.")[0] == ["hands"]
    assert review._body_hits("Le plan principal est une main courante.")[0] == ["hands"]
    assert review._body_hits("The wall is ten feet high.")[0] == []
    assert review._body_hits("He stood on his feet.")[0] == ["feet"]


def test_new_findings_have_automatic_lessons():
    from ideo import codes

    assert "map" in codes.LESSONS["route-sans-carte"] and "body" in codes.LESSONS["corps-sans-dessin"]


def card(name, **look):
    return scene(kind="person-card", props={"name": name, **look})


def test_photo_card_needs_no_appearance(job):
    plan = plan_of(scene(kind="person-card", props={"name": "A", "photo": True}))
    assert "personnage-sans-apparence" not in codes_of(plan, job)


def test_same_person_keeps_the_same_look_without_warning(job):
    plan = plan_of(card("A", job="police"), scene(), card("a", job="police"))
    assert "personnages-identiques" not in codes_of(plan, job)


def test_different_looks_are_fine(job):
    plan = plan_of(card("A", job="police", gender="man"), scene(), card("B", job="police", gender="woman"))
    codes = codes_of(plan, job)
    assert "personnages-identiques" not in codes and "personnage-sans-apparence" not in codes


def test_person_card_introduced_late(job):
    late = scene(kind="person-card", say="Dans une bibliothèque de Londres, Karl Marx étudie des rapports sur le travail.",
                 props={"name": "Karl Marx"}, items=[{"el": "avatar", "on": "Karl"}, {"el": "name", "on": "Marx"}])
    found = [c for c, _ in review.coded(plan_of(late), job, 120) if c == "carte-nom-tardif"]
    assert found
    assert "Commence le « say » par le nom" in only(plan_of(late), job, "Commence le « say » par le nom")[0]
    early = scene(kind="person-card", say="Karl Marx étudie des rapports dans une bibliothèque de Londres.",
                  props={"name": "Karl Marx"}, items=[{"el": "avatar", "on": "Karl"}, {"el": "name", "on": "Marx"}])
    assert "carte-nom-tardif" not in [c for c, _ in review.coded(plan_of(early), job, 120)]
    no_items = scene(kind="person-card", say="Dans une bibliothèque de Londres, Karl Marx étudie des rapports.", props={"name": "Karl Marx"})
    assert "carte-nom-tardif" not in [c for c, _ in review.coded(plan_of(no_items), job, 120)]


def test_counter_number_anchored_late(job):
    late = scene(kind="counter", say=LONG_SAY_TEXT, props={"to": 20}, items=[{"el": "to", "on": "monde"}])
    assert "compteur-tardif" in [c for c, _ in review.coded(plan_of(late), job, 120)]
    assert only(plan_of(late), job, "Ancre « to » sur un des premiers mots")
    early = scene(kind="counter", say=LONG_SAY_TEXT, props={"to": 20}, items=[{"el": "to", "on": "premier"}, {"el": "label", "on": "monde"}])
    assert "compteur-tardif" not in [c for c, _ in review.coded(plan_of(early), job, 120)]
    no_anchor = scene(kind="counter", say=LONG_SAY_TEXT, props={"to": 20})
    assert "compteur-tardif" not in [c for c, _ in review.coded(plan_of(no_anchor), job, 120)]
    other = scene(kind="stamp", say=LONG_SAY_TEXT, items=[{"el": "text", "on": "monde"}])
    assert "compteur-tardif" not in [c for c, _ in review.coded(plan_of(other), job, 120)]


def test_scene_courte_de_dix_a_quinze_mots_sans_remarque(job):
    say = "Leclerc vend le caddie le moins cher des cinq enseignes testées."
    assert not only(plan_of(scene(say=say)), job, "mots de « say »")


def test_say_de_plus_de_quatorze_mots_a_couper(job):
    say = " ".join(["mot"] * 15)
    assert only(plan_of(scene(say=say)), job, f"de plus de {review.LONG_SAY} mots")
    assert review.LONG_SAY == 14


def test_vingt_cinq_scenes_par_minute_ne_sont_pas_hachees(job):
    plan = plan_of(*[scene() for _ in range(50)])
    assert not only(plan, job, "rythme haché", seconds=120)
    assert only(plan_of(*[scene() for _ in range(70)]), job, "rythme haché", seconds=120)




def test_too_many_people_are_flagged_but_scale_with_length(job):
    cards = [scene(kind="person-card", props={"name": f"Personne {i}"}, say="Une personne de plus dans cette histoire.") for i in range(5)]
    fillers = [scene(kind="image", props={"query": "x"}, say="Une autre scène qui raconte la suite des faits.") for _ in range(5)]
    lines = review.relire(job, plan_of(*cards, *fillers), 120)
    assert any("5 personnes" in line for line in lines)
    many = [scene(kind="image", props={"query": "x"}, say="Une autre scène qui raconte la suite des faits.") for _ in range(45)]
    review.reset(job)
    assert not any("personnes présentées" in line for line in review.relire(job, plan_of(*cards, *many), 300))


def test_fact_chips_are_flagged_as_off_style(job):
    plan = plan_of(scene(kind="fact-chips", props={"chips": ["Un", "Deux"]}), scene(kind="stamp"))
    assert only(plan, job, "fact-chips")
    assert not only(plan_of(scene(kind="stamp"), scene(kind="quote", props={"text": "t"})), job, "fact-chips")


def test_a_kicker_and_a_caption_on_the_same_scene_are_flagged(job):
    both = scene(kind="image", props={"query": "pont", "kicker": "1991", "caption": "Le pont"})
    assert "deux-etiquettes" in codes_of(plan_of(both, scene(kind="stamp")), job)
    alone = scene(kind="image", props={"query": "pont", "caption": "Le pont"})
    assert "deux-etiquettes" not in codes_of(plan_of(scene(kind="stamp"), alone), job)


def test_more_than_two_boards_are_flagged(job):
    board = scene(kind="board", props={"nodes": []})
    photo = scene(kind="image", props={"query": "pont"})
    assert "trop-de-board" in codes_of(plan_of(board, photo, board, photo, board), job)
    assert "trop-de-board" not in codes_of(plan_of(board, photo, board, photo), job)


def test_a_last_scene_in_reconstruction_is_flagged(job):
    drawn = scene(kind="illustration", props={"prompt": "un homme devant sa porte"})
    photo = scene(kind="image", props={"query": "pont"})
    assert "fin-en-reconstitution" in codes_of(plan_of(photo, drawn), job)
    assert "fin-en-reconstitution" not in codes_of(plan_of(drawn, photo), job)


@pytest.mark.parametrize("field, text, flagged", [
    ("title", "Un président acheté par trois frères", True),
    ("hook", "Deux juges enterrent le dossier.", True),
    ("title", "Un président acheté par 3 frères", False),
    ("hook", "Un mort dans une décharge a sali un président.", False),
    ("title", "Le scandale du stade neuf", False),
    ("hook", "Il gagne dix pour cent de la vente.", True),
    ("hook", "Il garde 10 pour cent de la vente.", False),
    ("hook", "Au départ, ils étaient trois.", True),
    ("title", "Un stade neuf à Paris", False),
    ("title", "Les neuf juges du dossier", True),
    ("hook", "Neuf morts et aucun coupable.", True),
])
def test_numbers_spelled_out_in_the_title_or_the_hook_are_flagged(job, field, text, flagged):
    plan = plan_of(scene(kind="image", props={"query": "pont"}))
    plan["parts"][0][field] = text
    assert ("nombre-en-lettres" in codes_of(plan, job)) is flagged


def test_a_year_on_a_scene_with_a_caption_is_asked_in_the_caption_not_in_a_second_label(job):
    captioned = scene(kind="image", say="En 2018, le pont est fermé pour de bon.", props={"query": "pont", "caption": "Le pont"})
    found = only(plan_of(scene(kind="stamp"), captioned), job, "année")
    assert found and "caption" in found[0] and "Ajoute un « kicker »" not in found[0]

