import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from ideo import common, plan_check, scene_schema

REPO = Path(__file__).resolve().parent.parent
GUIDE = REPO / "skills" / "ideo" / "references" / "plan-guide.md"
FIXTURE = Path(__file__).resolve().parent / "fixtures" / "guide"
EM_DASH = chr(0x2014)
OWN_FILES = [
    "skills/ideo/SKILL.md",
    "skills/ideo/references/plan-guide.md",
    "skills/setup/SKILL.md",
    "README.md",
    "ideo/cli.py",
    "ideo/pipeline.py",
    "ideo/__main__.py",
    "tests/test_cli.py",
    "tests/test_guide.py",
    "tests/fixtures/guide/plan.json",
    "tests/fixtures/guide/transcript_compact.md",
]


def guide_example() -> dict:
    text = GUIDE.read_text(encoding="utf-8")
    section = text.split("## 9. Exemple complet", 1)[1]
    block = re.search(r"```json\n(.*?)\n```", section, re.S).group(1)
    return json.loads(block)


@pytest.fixture
def guide_job(tmp_path):
    job = tmp_path / "job"
    job.mkdir()
    for name in ("words.json", "sfx.json", "info.json", "lang.txt", "transcript_compact.md", "illustrations.json"):
        shutil.copy(FIXTURE / name, job / name)
    (job / "plan.json").write_text(json.dumps(guide_example(), ensure_ascii=False), encoding="utf-8")
    return job


def test_guide_example_validates_with_zero_errors(guide_job):
    assert plan_check.check_plan(guide_job) == []


def test_guide_example_is_the_committed_fixture_plan():
    assert guide_example() == json.loads((FIXTURE / "plan.json").read_text(encoding="utf-8"))


def test_guide_example_src_are_paragraph_markers():
    transcript = (FIXTURE / "transcript_compact.md").read_text(encoding="utf-8")
    markers = set(re.findall(r"^\[(\d+:\d\d)\]", transcript, re.M))
    sounds = set(re.findall(r"^\[son (\d+:\d\d) ", transcript, re.M))
    for scene in guide_example()["parts"][0]["scenes"]:
        assert scene["src"] in markers
        if "sfx" in scene:
            assert scene["sfx"] in sounds


def test_guide_example_follows_its_own_variety_rules():
    part = guide_example()["parts"][0]
    types = [s["type"] for s in part["scenes"]]
    assert 8 <= len(types) <= 25
    assert all(a != b for a, b in zip(types, types[1:]))
    assert types.count("key-title") <= 2 and types.count("mascot") <= 3
    anchors = [i for i, t in enumerate(types) if t in ("quote", "object-state")]
    assert anchors and anchors[0] < 6
    assert all(b - a <= 6 for a, b in zip(anchors, anchors[1:]))
    assert 6 <= len(part["hook"].split()) <= 10


def test_guide_per_type_examples_cover_the_twelve_types():
    text = GUIDE.read_text(encoding="utf-8")
    section = text.split("Un exemple par type :", 1)[1].split("## 6.", 1)[0]
    block = re.search(r"```json\n(.*?)\n```", section, re.S).group(1)
    scenes = [json.loads(line) for line in block.splitlines()]
    assert sorted(s["type"] for s in scenes) == sorted(plan_check.SCENE_TYPES)
    for scene in scenes:
        assert scene_schema.check_props(scene["type"], scene["props"], "x") == []
        for item in scene.get("items", []):
            assert scene_schema.check_el(scene["type"], scene["props"], item["el"], "x") == []
        words = scene["say"].split()
        for item in scene.get("items", []):
            assert plan_check.find_span(words, item["on"]) is not None, item


SENTENCE_END = re.compile(r"(?<=[.!?…])\s+")


def per_type_examples() -> list[dict]:
    text = GUIDE.read_text(encoding="utf-8")
    section = text.split("Un exemple par type :", 1)[1].split("## 6.", 1)[0]
    block = re.search(r"```json\n(.*?)\n```", section, re.S).group(1)
    return [json.loads(line) for line in block.splitlines()]


def all_example_scenes() -> list[dict]:
    return guide_example()["parts"][0]["scenes"] + per_type_examples()


@pytest.mark.parametrize("scene", all_example_scenes(), ids=lambda s: s["type"] + ":" + s["src"])
def test_first_item_is_in_the_first_sentence(scene):
    if not scene["items"]:
        return
    first = SENTENCE_END.split(scene["say"])[0]
    assert plan_check.find_span(first.split(), scene["items"][0]["on"]) is not None, (first, scene["items"][0])


@pytest.mark.parametrize("scene", all_example_scenes(), ids=lambda s: s["type"] + ":" + s["src"])
def test_items_are_in_spoken_order(scene):
    words = scene["say"].split()
    starts = [plan_check.find_span(words, item["on"])[0] for item in scene["items"]]
    assert starts == sorted(starts), scene["items"]


def test_guide_and_skill_say_the_title_is_free():
    text = GUIDE.read_text(encoding="utf-8")
    assert "ni le titre de la vidéo (lignes" not in text
    assert "Le sujet et les mots de la ligne `Titre :` sont libres" in text


def test_no_em_dash_in_task_files():
    for name in OWN_FILES:
        assert EM_DASH not in (REPO / name).read_text(encoding="utf-8"), name


def tracked_text_files():
    names = subprocess.run(["git", "ls-files", "-z"], cwd=REPO, capture_output=True, check=True).stdout.split(b"\0")
    for name in filter(None, names):
        path = REPO / name.decode("utf-8")
        if not path.is_file():
            continue
        try:
            yield path, path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue


def test_no_em_dash_in_any_tracked_file():
    hits = [str(path.relative_to(REPO)) for path, text in tracked_text_files() if EM_DASH in text]
    assert hits == []


def test_guide_and_skill_document_photo_and_no_paper_look():
    guide = (common.REPO_ROOT / "skills" / "ideo" / "references" / "plan-guide.md").read_text(encoding="utf-8")
    skill = (common.REPO_ROOT / "skills" / "ideo" / "SKILL.md").read_text(encoding="utf-8")
    for text in (guide, skill):
        for word in ("picto", "papier", "paper", "mood", "buste"):
            assert word not in text.lower(), word
    assert 'ideo photo JOB' in guide and "ideo photo JOB" in skill and "aucune photo libre" in guide and "aucune photo libre" in skill
    assert "par acte" in guide and "par acte" in skill


def test_skill_runs_on_opus_without_sub_agents():
    skill = (common.REPO_ROOT / "skills" / "ideo" / "SKILL.md").read_text(encoding="utf-8")
    assert "\nmodel: opus\n" in skill
    assert "sans sous-agent" in skill
    assert "Sonnet" not in skill and "modèle `opus`" not in skill


def test_skill_never_launches_the_entretien_by_itself():
    skill = (common.REPO_ROOT / "skills" / "ideo" / "SKILL.md").read_text(encoding="utf-8")
    step = skill.split("8. Entretien", 1)[1].split("## Retours de l'utilisateur", 1)[0]
    assert "ne se lance jamais tout seul" in step and "Ne lance rien" in step
    feedback = skill.split("## Retours de l'utilisateur", 1)[1].split("## \"Version finale\"", 1)[0]
    assert "Ne lance pas l'entretien toi-même" in feedback


def test_skill_names_the_copy_signs_that_check_really_prints():
    skill = (common.REPO_ROOT / "skills" / "ideo" / "SKILL.md").read_text(encoding="utf-8")
    plan_check_source = (REPO / "ideo" / "plan_check.py").read_text(encoding="utf-8")
    for sign in ("recopie la vidéo d'origine mot pour mot", "reprend des suites de {COPY_GRAM} mots"):
        assert sign in plan_check_source
    assert "recopie la vidéo d'origine mot pour mot" in skill and "reprend des suites de 5 mots" in skill


def test_collages_respectent_l_interdiction_des_faits_divers():
    guide = (Path(__file__).resolve().parent.parent / "skills" / "ideo" / "references" / "plan-guide.md").read_text(encoding="utf-8")
    line = next(l for l in guide.splitlines() if l.startswith("Collages"))
    assert "fait divers" in line and "personne privée" in line


DOCU_RULES = {
    "R1": "Récit d'histoire, de complot, d'horreur ou d'enquête",
    "R2": "Ou ouverture sur une scène",
    "R3": "Le sujet (qui ou quoi) est nommé au plus tard dans la scène 3",
    "R4": "en annonce le nombre et l'ordre",
    "R5": "finit sur une phrase qui pousse vers la suite",
    "R6": "peut dire d'où il vient dans le `say`",
    "R7": "Particulier mis en cause : son rôle, jamais son nom ni son prénom",
    "R8": "Évite les adjectifs de jugement",
    "R9": "Dans un récit, la voix raconte sans s'adresser au spectateur",
    "E1": "une dans les scènes 2 à 5 (la preuve d'entrée)",
    "E2": "dis qui parle et à quel titre, ou quel document et sa date",
    "E3": "Une `quote` peut être un document que la source lit",
}


@pytest.mark.parametrize("rule", sorted(DOCU_RULES))
def test_guide_carries_each_documentary_writing_rule(rule):
    assert DOCU_RULES[rule] in GUIDE.read_text(encoding="utf-8")


def test_guide_dropped_the_replaced_lines():
    text = GUIDE.read_text(encoding="utf-8")
    assert "Récit d'histoire, de complot ou d'horreur seulement" not in text
    assert "Une `quote` toutes les 8 à 10 scènes" not in text
    assert "présente la citation sans la répéter" not in text
    assert "Une `quote` n'est jamais le présentateur" not in text


ENDING_RULES = {
    "fin1": "une seule phrase dit ce que l'histoire change ou ce qu'on en retient",
    "fin2": "reprend en miroir la promesse ou l'image de l'accroche",
    "fin3": "une phrase en pointe tirée de la source, jamais une formule vague ni une question",
    "fin4": "pas de point d'exclamation, pas de formule enthousiaste de clôture",
    "fin5": "Ouvre la suivante par un rappel de 5 à 10 secondes",
    "fin6": "une même courte phrase de clôture peut revenir à la fin de toutes les vidéos d'une série",
}


@pytest.mark.parametrize("rule", sorted(ENDING_RULES))
def test_guide_carries_each_ending_advice(rule):
    assert ENDING_RULES[rule] in GUIDE.read_text(encoding="utf-8")


def test_guide_duration_advice_and_no_subscribe_call():
    text = GUIDE.read_text(encoding="utf-8")
    assert "Vise 140 à 160 s, 210 s au plus en général" in text
    assert "ne rémunère" not in text
    assert "+ 2,7 s de fin" in text and "+ 3 s de fin" not in text
    assert "avant l'appel à s'abonner du code" not in text
    assert plan_check.OUTRO_SECONDS == 2.7


def test_guide_says_the_illustration_tag_only_points_at_an_object():
    text = GUIDE.read_text(encoding="utf-8")
    row = next(l for l in text.splitlines() if l.startswith("| `illustration` |"))
    assert "`tag` [28 caractères]" in row
    assert "jamais pour un groupe" in row


def test_guide_says_place_photos_alternate_frame_and_full_screen():
    line = next(l for l in GUIDE.read_text(encoding="utf-8").splitlines() if l.startswith("Photos de lieux et d'objets"))
    assert "jamais en plein écran" not in line
    assert "une sur deux en plein écran" in line


def test_guide_says_how_to_credit_an_extract_a_witness_and_a_recording():
    line = next(l for l in GUIDE.read_text(encoding="utf-8").splitlines() if l.startswith("- Personne nommée"))
    assert "speaker vide pour un journal ou un reportage (étiquette « Extrait »)" in line
    assert "témoin anonyme : « Témoin anonyme »" in line
    assert "enregistrement à l'insu : « Enregistrement téléphonique »" in line


def test_skill_explains_the_news_carousel():
    skill = (common.REPO_ROOT / "skills" / "ideo" / "SKILL.md").read_text(encoding="utf-8")
    section = skill.split("## Carrousel d'actu", 1)[1]
    assert "python -m ideo carrousel" in section
    assert "planche.png" in section
    assert "deux sources" in section
    assert "condamné" in section
