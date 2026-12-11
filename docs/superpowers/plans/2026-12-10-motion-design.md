# Motion design Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** cinq effets animés (portrait, objet hors cadre, titre derrière, document, carte avec nuages) qui alternent avec l'effet photo actuel.

**Architecture:** détourage Vision local en Python au moment de la timeline, props `cutout` et `motion` posées par la timeline, variantes animées dans les scènes Remotion existantes et une nouvelle scène `document`.

**Tech Stack:** Python (pyobjc Vision, AppKit), Remotion 4, vitest, pytest.

**Spec:** `docs/superpowers/specs/2026-12-10-motion-design-design.md`

## Global Constraints

- Pas de commentaires dans le code, pas de tiret cadratin, aucun nom de chaîne ou de créateur.
- Détourage refusé sous 4 % ou au-dessus de 80 % d'opacité ; tout échec revient à l'effet photo actuel sans erreur.
- Jamais deux scènes `motion` de suite ; une sur deux par type (`person-card`, `image`, `map`), la première du type animée.
- Couleurs : `DOCU` seulement (fond sombre, accent rouge pour désigner).

## Review Focus

- Photo sans sujet net (façade de face) : pas de `cutout`, scène classique.
- Vision indisponible (import qui échoue) : pas de `cutout`, aucune exception.
- Deux `person-card` de suite : la seconde reste classique même si c'est son tour.
- `document` sans `stamp` : pas de tampon, pas de case vide.
- `headline` sans `cutout` : l'image reste classique, le titre ne s'affiche pas en double.

---

### Task 1: Détourage local

**Files:** Create `ideo/cutout.py`, `tests/test_cutout.py`.

**Interfaces:** Produces `cutout.cut(src: Path, dst: Path) -> bool`, `cutout.cached(job: Path, image: Path) -> Path | None` (cache `job/cutouts/<digest>.png`, marqueur `<digest>.none`), `cutout.MIN_SHARE = 0.04`, `cutout.MAX_SHARE = 0.80`.

- [ ] Tests : `cut` renvoie False quand `_mask` lève une exception ou renvoie None ; False quand `_share` vaut 0.02 ou 0.95 (et `dst` supprimé) ; True à 0.3. `cached` n'appelle `cut` qu'une fois pour la même photo (marqueur `.none` compris).
- [ ] Implémenter : `_mask(src, dst) -> bool` (VNGenerateForegroundInstanceMaskRequest, generateMaskedImageOfInstances, écriture PNG par CGImageDestination), `_share(png) -> float` (NSBitmapImageRep, part des pixels d'alpha > 128, échantillonnage par numpy).
- [ ] `pytest tests/test_cutout.py` passe. Commit.

### Task 2: Timeline

**Files:** Modify `ideo/timeline.py`, `ideo/scene_schema.py` (`TIMELINE_PROPS` + `cutout`, `motion`), `tests/test_timeline.py`, `tests/conftest.py` (cutout désactivé par défaut).

**Interfaces:** Consumes Task 1. Produces props `cutout: str` (nom `cut-<image>.png` copié dans le dossier de la partie) et `motion: true` ; `timeline.assign_motion(segments: list[dict]) -> None`.

- [ ] Tests : `_stage_photo` ajoute `cutout` quand `cutout.cached` renvoie un chemin ; `_with_photo` le recopie pour `person-card` et `image` ; `assign_motion` sur [carte, carte, image, carte, map, map] donne [True, False, True, False, True, False] avec la règle « pas deux de suite » ; scène sans `cutout` jamais animée sauf `map`.
- [ ] Implémenter puis appeler `assign_motion` après `assign_drift`. Commit.

### Task 3: Plan

**Files:** Modify `ideo/scene_schema.py` (`person-card.year` texte 9 caractères, `image.headline` texte 28, scène `document` : `title`* 40, `line`* 60, `stamp` 16, el `title`, `line`, `stamp`), `ideo/plan_check.py` si une liste de types doit connaître `document`, `skills/ideo/references/plan-guide.md`, `tests/test_scene_schema.py`.

- [ ] Tests : un plan avec `document` valide passe, sans `line` refusé, `headline` de 40 caractères refusé.
- [ ] Guide : quand utiliser `document` (rapport, jugement, contrat cité sans voix), `headline` (bâtiment ou monument au ciel dégagé, chiffre ou fait choc en 3 mots), `year` (année clé de la personne). Commit.

### Task 4: Remotion

**Files:** Create `render/src/motion/PortraitMotion.tsx`, `ObjectMotion.tsx`, `HeadlineMotion.tsx`, `Clouds.tsx`, `render/src/scenes/DocumentScene.tsx`, `render/src/motion/motion.test.ts` ; Modify `PersonCard.tsx`, `ImageScene.tsx`, `MapScene.tsx`, `registry.ts`, `render/fixtures/all-scenes.json`.

**Interfaces:** Consumes props de la Task 2 et 3. Produces helpers testés : `ringLength(rx, ry): number`, `headlineWords(text: string): string[]` (3 mots max), `cloudPart(frame, from): number` (0 à 1 en 46 images), `docKeyTop(row: number): number`.

- [ ] Tests vitest des helpers.
- [ ] Composants repris des essais, temps relatifs à `from`, entrées sur `items`. `pnpm typecheck` et `pnpm test` passent. Commit.

### Task 5: Essai réel

- [ ] Rendre une partie d'un job existant avec `IDEO_HOME=~/Desktop/ideo`, planche de toute la vidéo, relue avant d'annoncer.
- [ ] PR vers main, sans mention de Claude.
