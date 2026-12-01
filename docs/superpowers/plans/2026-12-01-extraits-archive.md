# Extraits d'archive — plan de mise en œuvre

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Une scène `archive` qui montre en plein écran 4 à 6 s muettes de la vidéo YouTube source, choisies sans visage par une commande `ideo archive`.

**Architecture:** Un module `ideo/archive.py` télécharge une fenêtre de ±15 s avec yt-dlp, teste des images de la bande verticale centrale avec Vision, coupe et recadre l'extrait en 1080×1920 avec ffmpeg. `check` valide les scènes `archive`, la timeline copie les extraits dans le dossier de la partie, et une scène Remotion les lit avec `<OffthreadVideo>`.

**Tech Stack:** Python 3 (pytest), yt-dlp, ffmpeg, Vision via `ideo/face.py`, Remotion 4.0.545 + vitest.

**Spec:** `docs/superpowers/specs/2026-12-01-extraits-archive-design.md`

## Global Constraints

- Pas de commentaires dans le code. Ne jamais lire `.env`. Aucune mention de Claude dans les commits ni la PR.
- Messages et sorties en français, au format des autres commandes : `OK archive : « <étiquette> » : …`.
- Fenêtre téléchargée : `[t-15 s, t+15 s]`, bornée à `[0, durée]`. Jamais la vidéo entière.
- Format : `-f "bv*[height<=1080][vcodec^=avc1]/bv*[height<=1080]"`.
- Image testée toutes les 0,5 s, sur la bande 9:16 centrée. Mauvaise si un visage > 4 % de la bande, ou écart-type de luminance < seuil (12 sur 0–255 au départ).
- Extrait : 4 s au moins, 6 s au plus, muet (`-an`), H.264, 1080×1920.
- `playbackRate` = `clip_seconds / durée de la scène`, jamais sous 0,6, jamais au-dessus de 1 ; au-delà, image figée.
- Zoom lent ≤ 1,04 (le tiers du zoom de `Photo`).
- `check` : extrait existant, pas deux `archive` de suite, 2 au plus par acte (acte = de `"break": true` au suivant), pas deux fois la même étiquette.
- Un extrait ne sert ni de couverture, ni de carte de chapitre, ni de scène d'ouverture.

## Review Focus

- Horodatage au-delà de la fin de la vidéo, ou mal écrit (`35`, `0:75`, `fridge` seul) : message d'usage clair, pas de trace Python. → Task 1.
- Fenêtre qui chevauche un segment SponsorBlock : les images du segment comptent comme mauvaises. → Task 1.
- Même étiquette relancée avec un autre horodatage : l'ancien extrait est remplacé, pas réutilisé. → Task 2.
- Scène plus longue que l'extrait divisé par 0,6 : la dernière image reste figée, pas d'écran noir. → Task 5.
- Vidéo source sans piste 1080p ou en VP9 seulement : ffmpeg réencode, la commande réussit. → Task 2 (essai réel).

---

### Task 1: Logique pure de `ideo/archive.py`

**Files:**
- Create: `ideo/archive.py`
- Test: `tests/test_archive.py`

**Interfaces:**
- Produces:
  - `FACE_SHARE = 0.04`, `FLAT_STD = 12.0`, `STEP = 0.5`, `HALF_WINDOW = 15.0`, `MIN_CLIP = 4.0`, `MAX_CLIP = 6.0`, `PREFIX = "archive-"`
  - `parse_moment(arg: str, duration: float | None) -> tuple[float, str]` — `"0:35 fridge"` → `(35.0, "fridge")` ; accepte `m:ss` et `h:mm:ss` ; lève `common.IdeoError` si l'heure est mal écrite, sans étiquette, ou au-delà de `duration`.
  - `window(at: float, duration: float | None) -> tuple[float, float]`
  - `bad_frame(boxes: list[tuple[float, float, float, float]], spread: float) -> bool` — boîtes Vision normalisées sur la bande.
  - `in_skip(t: float, skip: list[dict]) -> bool` — `skip` au format de `info.json` (`{"s","e","kind"}`).
  - `pick(good: list[bool], start: float, at: float) -> tuple[float, float] | None` — `good[i]` vaut pour l'instant `start + i*STEP` ; plus longue suite de bonnes images, à égalité la plus proche de `at` ; `None` si elle dure moins de `MIN_CLIP` ; sinon `MAX_CLIP` au plus, centré dans la suite.
  - `slug(label: str) -> str` — même règle que `openverse.slug`.

- [ ] **Step 1: Write the failing tests**

```python
def test_parse_moment_reads_minutes_and_hours():
    assert archive.parse_moment("0:35 fridge", 600) == (35.0, "fridge")
    assert archive.parse_moment("1:02:03  lidar  sensor ", None) == (3723.0, "lidar sensor")

@pytest.mark.parametrize("arg", ["35 fridge", "0:75 fridge", "0:35", "fridge", "9:00 fridge"])
def test_parse_moment_refuses_bad_input(arg):
    with pytest.raises(common.IdeoError):
        archive.parse_moment(arg, 500)

def test_window_is_clamped():
    assert archive.window(5, 600) == (0.0, 20.0)
    assert archive.window(595, 600) == (580.0, 600.0)
    assert archive.window(100, None) == (85.0, 115.0)

def test_bad_frame_rejects_big_face_and_flat_picture():
    assert archive.bad_frame([(0.3, 0.3, 0.25, 0.2)], 40) is True
    assert archive.bad_frame([(0.1, 0.1, 0.1, 0.1)], 40) is False
    assert archive.bad_frame([], 5) is True
    assert archive.bad_frame([], 40) is False

def test_in_skip():
    skip = [{"s": 10.0, "e": 20.0, "kind": "sponsor"}]
    assert archive.in_skip(15, skip) and not archive.in_skip(25, skip)

def test_pick_takes_longest_run_centred_and_capped():
    good = [False] * 4 + [True] * 20 + [False] * 6
    assert archive.pick(good, 100.0, 105.0) == (104.0, 110.0)

def test_pick_breaks_ties_by_distance_to_moment():
    good = [True] * 10 + [False] + [True] * 10
    assert archive.pick(good, 0.0, 9.0) == (5.5, 10.5)

def test_pick_refuses_short_runs():
    assert archive.pick([True] * 7 + [False] * 10, 0.0, 1.0) is None
```

(Les valeurs de `test_pick_*` sont à recaler si la convention de centrage diffère ; elles doivent rester : durée ≤ 6 s, ≥ 4 s, dans la suite choisie.)

- [ ] **Step 2: Run to verify they fail**

Run: `.venv/bin/pytest tests/test_archive.py -v`
Expected: FAIL, `ModuleNotFoundError: ideo.archive`.

- [ ] **Step 3: Implement the functions in `ideo/archive.py`**

Pour `bad_frame`, la part d'un visage est `w*h` de la boîte. `spread` est l'écart-type de luminance de la bande.

- [ ] **Step 4: Run to verify they pass**

Run: `.venv/bin/pytest tests/test_archive.py -v`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add ideo/archive.py tests/test_archive.py
git commit -m "feat: choix automatique d'un passage sans visage"
```

### Task 2: Téléchargement, coupe et commande `ideo archive`

**Files:**
- Modify: `ideo/archive.py`, `ideo/cli.py` (`COMMANDS`, analyse des arguments à côté de `image` l. 93, exécution à côté de l. 176, texte `USAGE`)
- Test: `tests/test_archive.py`, `tests/test_cli.py`

**Interfaces:**
- Consumes: Task 1.
- Produces:
  - `stored(job: Path, label: str) -> dict | None` — lit `archive-<slug>.json` ; `{"label", "at", "start", "end", "video": "archive-<slug>.mp4", "kind": "archive"}`.
  - `all_stored(job: Path) -> list[dict]`
  - `find(job: Path, arg: str) -> str` — une ligne `OK archive : …`.
  - `run(job: Path, args: list[str]) -> list[str]`
  - CLI : `ideo archive JOB "0:35 fridge" "16:39 lidar sensor"` → `("archive", JOB, None, {"moments": [...]})`.

Déroulé de `find` : lire `info.json` (`webpage_url`, `duration`, `skip`) ; si `stored` existe avec le même `at`, répondre sans rien refaire, sinon effacer l'ancien couple mp4/json ; `yt-dlp --download-sections "*<début>-<fin>" -f <format> --force-keyframes-at-cuts` dans `job/.archive-tmp` ; ffmpeg extrait une image par `STEP` sur la bande (`crop=ih*9/16:ih`), une par fichier ; chaque image passe dans `face._boxes`, `spread` calculé avec ffmpeg `signalstats` ou Pillow si déjà installé ; `in_skip` force à mauvais ; `pick` ; ffmpeg coupe `[a, b]` avec `-an -vf "crop=ih*9/16:ih,scale=1080:1920" -c:v libx264 -pix_fmt yuv420p` ; écrit le json ; nettoie le dossier temporaire dans un `finally`. Logs dans `job/logs/archive.log` via `common.run`. Réponses :
- `OK archive : « fridge » : 5,2 s trouvées à 0:41`
- `OK archive : « fridge » : aucun plan sans visage`

- [ ] **Step 1: Write the failing tests**

```python
def test_find_reuses_existing_clip(tmp_path, monkeypatch):
    job = make_job(tmp_path, duration=600)
    write_stored(job, "fridge", at=35.0, start=40.0, end=45.0)
    monkeypatch.setattr(archive, "_download", lambda *a: pytest.fail("ne doit pas télécharger"))
    assert archive.find(job, "0:35 fridge") == "OK archive : « fridge » : 5,0 s trouvées à 0:40"

def test_find_replaces_clip_when_moment_changes(tmp_path, monkeypatch):
    job = make_job(tmp_path, duration=600)
    write_stored(job, "fridge", at=35.0, start=40.0, end=45.0)
    monkeypatch.setattr(archive, "_download", fake_download)
    monkeypatch.setattr(archive, "_frames", lambda *a: [([], 40.0)] * 60)
    monkeypatch.setattr(archive, "_cut", fake_cut)
    archive.find(job, "2:00 fridge")
    assert archive.stored(job, "fridge")["at"] == 120.0

def test_find_says_none_when_all_faces(tmp_path, monkeypatch):
    ...
    monkeypatch.setattr(archive, "_frames", lambda *a: [([(0.2, 0.2, 0.4, 0.4)], 40.0)] * 60)
    assert archive.find(job, "0:35 fridge") == "OK archive : « fridge » : aucun plan sans visage"

def test_cli_parses_archive():
    assert cli.parse(["archive", "abc", "0:35 fridge", "1:00 oil rig"]) == ("archive", "abc", None, {"moments": ["0:35 fridge", "1:00 oil rig"]})
```

`_download(url, start, end, tmp, log) -> Path`, `_frames(video, start, log) -> list[tuple[boxes, spread]]` et `_cut(video, a, b, start, dest, log) -> None` sont les trois fonctions qui appellent des outils externes, remplacées dans les tests. Recopier le nom exact de la fonction d'analyse de `cli.py` s'il diffère de `parse`.

- [ ] **Step 2: Run to verify they fail**

Run: `.venv/bin/pytest tests/test_archive.py tests/test_cli.py -v`
Expected: FAIL sur les nouveaux tests.

- [ ] **Step 3: Implement `stored`, `all_stored`, `_download`, `_frames`, `_cut`, `find`, `run`, and the CLI wiring**

- [ ] **Step 4: Run to verify they pass**

Run: `.venv/bin/pytest -q`
Expected: tout passe.

- [ ] **Step 5: Essai réel sur un job existant**

Run: `.venv/bin/python -m ideo archive zWL45OceZcY "0:35 fridge"`
Expected: une ligne `OK archive`, un `archive-fridge.mp4` de 4 à 6 s en 1080×1920 sans piste audio (`ffprobe` le confirme). Regarder 3 images extraites de l'extrait : pas de présentateur au centre. Si oui, ajuster `FACE_SHARE` et le noter dans le commit.

- [ ] **Step 6: Commit**

```bash
git add ideo/archive.py ideo/cli.py tests/test_archive.py tests/test_cli.py
git commit -m "feat: commande ideo archive"
```

### Task 3: Type de scène et règles de `check`

**Files:**
- Modify: `ideo/scene_schema.py` (`SCHEMA`, `TEXT_CAPS`, `TIMELINE_PROPS`), `ideo/plan_check.py` (`SCENE_TYPES` l. 11, `_check_scene`, `_check_part` près de l. 582, `ctx` près de l. 732)
- Test: `tests/test_scene_schema.py`, `tests/test_plan_check.py`

**Interfaces:**
- Consumes: `archive.all_stored`, `archive.slug` (Task 2).
- Produces: type `"archive"` : `required {"label": TEXT}`, `optional {"caption": TEXT}`, `el ("caption",)`, plafond `caption` 40. `TIMELINE_PROPS` gagne `"video"` et `"clip_seconds"`. `ctx["archives"] = archive.all_stored(job)`. `_archive_errors(scenes: list, where: str, ctx: dict) -> list[str]`.

- [ ] **Step 1: Write the failing tests**

```python
def test_archive_scene_needs_stored_clip(...):  # message cite « ideo archive <job> "m:ss <label>" »
def test_two_archive_scenes_in_a_row_refused(...):
def test_three_archive_scenes_in_one_act_refused(...):  # un "break": true au milieu remet le compte à zéro : 2 + 2 passe
def test_same_archive_label_twice_refused(...):
def test_archive_props_schema(): assert scene_schema.check_props("archive", {"label": "fridge"}, "x") == []
```

Les messages d'erreur suivent le ton des messages `image` : ce qui ne va pas, puis quoi faire.

- [ ] **Step 2: Run to verify they fail**

Run: `.venv/bin/pytest tests/test_plan_check.py tests/test_scene_schema.py -v`
Expected: FAIL sur les nouveaux tests.

- [ ] **Step 3: Implement**

Une scène `archive` compte comme une image (pas comme un écran de texte seul) dans `_flow_errors` : vérifier la liste qui distingue texte seul et image, et y ajouter `archive` à côté de `image`.

- [ ] **Step 4: Run to verify they pass**

Run: `.venv/bin/pytest -q`
Expected: tout passe sauf `test_guide_per_type_examples_cover_the_twelve_types` (corrigé en Task 4).

- [ ] **Step 5: Commit**

```bash
git add ideo/scene_schema.py ideo/plan_check.py tests/test_scene_schema.py tests/test_plan_check.py
git commit -m "feat: scène archive dans le plan"
```

### Task 4: Guide et skill

**Files:**
- Modify: `skills/ideo/references/plan-guide.md` (titre « Les 18 types » → 19, ligne du tableau, exemple sous « Un exemple par type : », paragraphe à côté de « Photos de lieux et d'objets »), `skills/ideo/SKILL.md` (étape 2, même phrase que `ideo image`)
- Test: `tests/test_guide.py`

Paragraphe du guide, à placer après celui des photos de lieux :

> Extraits de la source (`archive`) : quand la vidéo source montre la chose dont on parle (un objet, un lieu, une démonstration), 1 ou 2 par acte au plus, jamais deux de suite. Avant d'écrire, une seule commande pour tous les moments : `ideo archive JOB "0:35 fridge" "16:39 lidar sensor"` (l'horodatage de la ligne de transcription, puis 2 à 4 mots anglais). `OK archive : « … » : aucun plan sans visage` : pas de scène pour ce moment. Sinon, scène `archive` avec cette étiquette exacte dans `label`. Jamais pour la scène 1, jamais pour montrer une personne.

Étape 2 de `SKILL.md` : ajouter, dans la phrase sur les lieux et objets, « ; ce que la vidéo source montre : `cd ~/Desktop/ideo && .venv/bin/python -m ideo archive JOB "<m:ss> <étiquette anglaise>" …` (guide, section 5) ». Aucune nouvelle étape, aucune nouvelle lecture.

- [ ] **Step 1: Edit the guide and the skill**
- [ ] **Step 2: Run**

Run: `.venv/bin/pytest -q`
Expected: tout passe.

- [ ] **Step 3: Commit**

```bash
git add skills/ideo/references/plan-guide.md skills/ideo/SKILL.md
git commit -m "docs: le guide propose les extraits d'archive"
```

### Task 5: Timeline et rendu Remotion

**Files:**
- Modify: `ideo/timeline.py` (à côté de `_stage_photo` l. 214 et `_with_photo` l. 226, appel près de l. 449)
- Create: `render/src/scenes/ArchiveScene.tsx`, `render/src/scenes/archive.test.ts`
- Modify: `render/src/scenes/registry.ts`, `render/fixtures/all-scenes.json`
- Test: `tests/test_timeline.py`

**Interfaces:**
- Consumes: `archive.all_stored`, `archive.stored` (Task 2) ; `drift`, `PHOTO_FILTER`, `topGradient`, `bottomGradient` de `render/src/docu/Photo.tsx`.
- Produces:
  - `_stage_archive(job: Path, out_dir: Path) -> list[dict]` — efface les `archive-*.mp4` de `out_dir`, copie ceux du job.
  - `_with_archive(scene: dict, staged: list[dict]) -> dict` — `props` gagne `video` et `clip_seconds` (`end - start`).
  - TS : `export const archiveRate = (clipSeconds: number, sceneSeconds: number): number` et `export const ArchiveScene: React.FC<SceneProps>`.

- [ ] **Step 1: Write the failing tests**

```python
def test_archive_scene_gets_video_and_length(tmp_path):
    # un job avec archive-fridge.mp4/json (start 40, end 45,2) et une scène {"type": "archive", "props": {"label": "fridge"}}
    # → segment.props["video"] == "archive-fridge.mp4", props["clip_seconds"] == 5.2, fichier copié dans parts/01
def test_archive_never_used_for_cover(tmp_path):
    # première scène archive : le hook n'a pas de "photo" venant de l'extrait
```

```ts
it("ralentit sans descendre sous 0,6", () => {
  expect(archiveRate(6, 5)).toBe(1);
  expect(archiveRate(5, 6.25)).toBeCloseTo(0.8);
  expect(archiveRate(4, 10)).toBe(0.6);
});
```

- [ ] **Step 2: Run to verify they fail**

Run: `.venv/bin/pytest tests/test_timeline.py -v` puis `cd render && pnpm vitest run src/scenes/archive.test.ts`
Expected: FAIL.

- [ ] **Step 3: Implement**

`ArchiveScene` : fond `DOCU.bg`, `<OffthreadVideo src={staticFile(video)} muted playbackRate={rate} />` en `cover`, `filter: PHOTO_FILTER`, transformation `drift(frame - from, to - from, seed, 1 / 3)`, mêmes dégradés que `Photo`. Quand `frame - from` dépasse `clip_seconds * fps / rate`, envelopper la vidéo dans `<Freeze frame={dernière image}>`. Étiquette rouge en haut à gauche comme `ImageScene` en mode `plein` : `caption` sinon « ARCHIVE ». Sans `video` (extrait perdu) : fond seul avec la `caption`, comme `ImageScene` sans image. Ajouter `"archive"` à `SceneType` et `SCENES`, et une scène `archive` dans `render/fixtures/all-scenes.json`.

- [ ] **Step 4: Run to verify they pass**

Run: `.venv/bin/pytest -q && cd render && pnpm test && pnpm tsc --noEmit`
Expected: tout passe.

- [ ] **Step 5: Rendu réel**

Sur `zWL45OceZcY`, ajouter une scène `archive` au plan (copie de travail), `ideo check` puis `ideo produce`. Regarder la scène dans la vidéo : plein écran net, muet, image grisée comme les photos, pas d'écran noir en fin de scène. Remettre le plan d'origine.

- [ ] **Step 6: Commit**

```bash
git add ideo/timeline.py tests/test_timeline.py render/src/scenes/ArchiveScene.tsx render/src/scenes/archive.test.ts render/src/scenes/registry.ts render/fixtures/all-scenes.json
git commit -m "feat: rendu des extraits d'archive en plein écran"
```
