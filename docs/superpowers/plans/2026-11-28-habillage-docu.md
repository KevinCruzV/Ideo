# Habillage docu : plan d'implémentation (plan 1 sur 3)

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** chaque vidéo sort dans le style documentaire sobre (fond noir, photos plein cadre, texte réduit, rouge seulement pour désigner, sous-titres en phrases) ; le papier, la mascotte et les dessins disparaissent.

**Architecture:** un dossier `render/src/docu/` porte les jetons et quatre briques (grain, surlignage, photo plein cadre, libellé gris). Le chrome (`Short`, `SceneFrame`, sous-titres, progression, carton de chapitre) et chaque scène passent sur ces briques, scène par scène. Côté Python, seuls le regroupement des sous-titres, le champ `accent` de la couverture et le guide changent. Le code papier est supprimé en dernier, quand plus rien ne l'importe.

**Tech Stack:** Python 3 (pytest), Remotion 4 + React + TypeScript (vitest, tsc), pnpm.

**Spec:** `docs/superpowers/specs/2026-11-28-style-docu-design.md`

## Global Constraints

- Travailler dans la copie `~/Desktop/ideo-docu` (branche `feat/style-docu`). Relier `render/node_modules` du dossier principal par un lien symbolique, le supprimer avant chaque commit. Python : `~/Desktop/ideo/.venv/bin/python -m pytest`.
- Jetons exacts : fond `#0d0f12`, texte `#ece8e1`, secondaire `#9a9ea6`, accent `#c9533f`, panneau `#1a1d22`. Texte posé sur l'accent : 28 px au moins.
- Au plus un élément en accent par scène. Pas de grille, de lueur, de point coloré, d'ombre portée, de rotation, de transition décorative.
- Polices : Unbounded et Bricolage Grotesque uniquement.
- Les champs `picto`, `left_picto`, `right_picto`, `pose`, `paper`, `mood` restent acceptés par `check` et sont ignorés au rendu.
- Aucun commentaire dans le code, aucun tiret cadratin, aucun nom de chaîne ou de créateur dans le dépôt. Commits et PR sans mention de Claude.
- pnpm pour le rendu (`command pnpm`). Ne lancer que les tests touchés par la tâche ; la suite complète une seule fois à la fin.

## Review Focus

- Plan ancien avec `picto`, `pose`, `paper: "kraft"` et `mood: "dark"` : `check` passe, la vidéo sort en docu sans erreur.
- Phrase de sous-titre de 25 mots sans ponctuation : découpée en groupes de 64 caractères au plus, jamais trois lignes.
- `person-card` avec `photo: true` mais fichier absent : rendu sans photo (nom et rôle), pas d'image cassée.
- `key-title` dont `accent` n'apparaît pas dans `text` : titre affiché sans surlignage, sans erreur.
- Vidéo en plusieurs parties : le libellé « Partie 2/3 » reste lisible et ne touche pas « ideo ».

---

### Task 1: Jetons et briques docu

**Files:**
- Create: `render/src/docu/tokens.ts`, `render/src/docu/Grain.tsx`, `render/src/docu/Mark.tsx`, `render/src/docu/Photo.tsx`
- Test: `render/src/docu/tokens.test.ts`
- Modify: `render/src/chrome/Background.tsx` (fond plein `DOCU.bg`)

**Interfaces:**
- Produces: `DOCU = { bg, ink, mute, accent, panel }` ; `contrast(fg: string, bg: string): number` (ratio WCAG) ; `markParts(text: string, accent?: string): { before: string; mark: string; after: string } | null` (insensible à la casse, `null` si absent) ; `<Grain />` ; `<Mark>` (fond accent, texte `DOCU.ink`, `padding: 0 .14em`) ; `<Photo src zoom from to fit?: "cover" | "contain" />` qui désature (`saturate(.45) contrast(1.06) brightness(.86)`), avance de 8 % sur la scène et pose un dégradé vers `DOCU.bg` en bas.

- [ ] **Step 1: tests qui échouent** dans `tokens.test.ts` :
  - `contrast(DOCU.ink, DOCU.bg) >= 15`, `contrast(DOCU.mute, DOCU.bg) >= 4.5`, `contrast(DOCU.ink, DOCU.accent) >= 3`, `contrast(DOCU.ink, DOCU.panel) >= 4.5`.
  - `markParts("Pourquoi l'État a peur des influenceurs", "peur")` donne `{ before: "Pourquoi l'État a ", mark: "peur", after: " des influenceurs" }` ; `markParts("Titre", "absent")` donne `null` ; `markParts("Titre")` donne `null`.
- [ ] **Step 2:** `cd render && command pnpm vitest run src/docu` → FAIL.
- [ ] **Step 3:** écrire les quatre fichiers et le fond plein dans `Background`.
- [ ] **Step 4:** même commande → PASS ; `command pnpm typecheck` → aucune erreur.
- [ ] **Step 5:** commit `Style docu : jetons et briques de base`.

### Task 2: Sous-titres en phrases

**Files:**
- Modify: `ideo/timeline.py:17` et `_split_run` (regroupement)
- Modify: `render/src/chrome/Captions.tsx`
- Test: `tests/test_timeline.py`, `render/src/chrome/chrome.test.ts`

**Interfaces:**
- Produces: `timeline.MAX_GROUP_CHARS = 64` remplace `MAX_GROUP` ; `_split_run` coupe une suite de mots en `ceil(caractères / 64)` groupes équilibrés en caractères, sans couper un mot. Côté rendu : `CAPTION_FONT = 46`, `CAPTION_LINE_CHARS = 32`, `captionLines(text: string): string[]` (2 lignes au plus, coupure au mot le plus proche du milieu).

- [ ] **Step 1: tests qui échouent**
  - `test_sous_titre_garde_une_phrase_courte_entiere` : « Le 19 novembre, l'Arcom secoue les influenceurs. » donne un seul groupe.
  - `test_sous_titre_coupe_une_longue_phrase_sans_depasser_64` : 25 mots sans ponctuation donnent des groupes de 64 caractères au plus, chacun non vide, mots dans l'ordre.
  - vitest `captionLines` : texte de 60 caractères donne 2 lignes de 32 caractères au plus ; texte de 20 caractères donne 1 ligne. Retirer les tests de `CAPTION_MAX` et `CAPTION_ROW` devenus faux.
- [ ] **Step 2:** `pytest -q tests/test_timeline.py -k sous_titre` et `command pnpm vitest run src/chrome` → FAIL.
- [ ] **Step 3:** regroupement Python ; `Captions` affiche le groupe en Bricolage 600, 46 px, `DOCU.ink`, centré entre `layout.captionTop` et `layout.captionBottom`, ombre de texte `0 2px 14px rgba(0,0,0,.85)`, sans étiquette noire ni mot coloré.
- [ ] **Step 4:** mêmes commandes → PASS.
- [ ] **Step 5:** commit `Style docu : sous-titres en phrases`.

### Task 3: Chrome sobre

**Files:**
- Modify: `render/src/Short.tsx`, `render/src/scenes/SceneFrame.tsx`, `render/src/scenes/Kicker.tsx`, `render/src/chrome/Progress.tsx`, `render/src/chrome/Watermark.tsx`, `render/src/chrome/ChapterLabel.tsx`, `render/src/chrome/ChapterCard.tsx`, `render/src/chrome/AudioWave.tsx`
- Test: `render/src/chrome/chrome.test.ts`, `render/src/scenes/punch.test.ts`, `render/src/scenes/frame.test.ts` (nouveau)

**Interfaces:**
- Consumes: `DOCU`, `<Grain />` (Task 1).
- Produces: `Short` sans `PaperContext`, sans `Wipe`, sans fond coloré par scène ; `SceneFrame` sans `Sheet`, recadrages de `framingAt` gardés mais `r` toujours 0 ; `BLEED_TYPES = new Set(["image", "artwork", "person-card"])` et `frameScale(type?: string): number` dans `SceneFrame.tsx` (1 pour ces types, `layout.safeScale` sinon) : ces scènes remplissent l'écran et placent elles-mêmes leur texte entre `layout.safeLeft` et `layout.width - layout.safeRight` ; `ChapterCard` : fond `DOCU.bg`, libellé gris puis `kicker` en Unbounded 104 px, aucune couleur d'accent.

- [ ] **Step 1: tests qui échouent** : `framingAt` ne renvoie jamais de rotation non nulle (`punch.test.ts`) ; `frameScale("image") === 1`, `frameScale("counter") === layout.safeScale`, `frameScale(undefined) === layout.safeScale` ; les tests de placement existants de `ChapterLabel` et `Watermark` restent verts avec les nouvelles tailles (titre et marque à 40 px d'écart au moins).
- [ ] **Step 2:** `command pnpm vitest run src/chrome src/scenes/punch.test.ts src/scenes/frame.test.ts` → FAIL sur la rotation et `frameScale`.
- [ ] **Step 3:** barre de progression de 3 px (`DOCU.ink` sur piste `rgba(236,232,225,.18)`) ; marque « ideo » en Unbounded 600, 26 px, `DOCU.mute` ; libellé de partie en Bricolage 30 px gris ; `Kicker` en Bricolage 36 px gris sans bandeau ; onde sonore en trait fin gris ; `<Grain />` posé une fois au-dessus de tout dans `Short`.
- [ ] **Step 4:** même commande → PASS ; `command pnpm typecheck`.
- [ ] **Step 5:** commit `Style docu : chrome sobre, coupes franches`.

### Task 4: Scènes de texte

**Files:**
- Modify: `render/src/scenes/KeyTitle.tsx`, `Stamp.tsx`, `Quote.tsx`, `FactChips.tsx`, `StackList.tsx`, `IconGrid.tsx`, `Mascot.tsx`, `ObjectState.tsx`, `Hook.tsx`, `Outro.tsx`
- Test: `render/src/scenes/helpers.test.ts`

**Interfaces:**
- Consumes: `markParts`, `<Mark>`, `DOCU` (Task 1).
- Produces: `listRows(items: unknown[]): string[]` dans `scenes/coerce.ts` (textes non vides, coupés à 6), utilisé par `FactChips`, `StackList`, `IconGrid` (libellé des cellules) et `ObjectState` (états).

- [ ] **Step 1: tests qui échouent** : `listRows(["A", "", " B ", 3, "C"])` donne `["A", "B", "C"]` ; `listRows` de 8 textes en garde 6 ; `listRows([{ label: "X" }])` donne `["X"]`.
- [ ] **Step 2:** `command pnpm vitest run src/scenes/helpers.test.ts` → FAIL.
- [ ] **Step 3:** rendus, alignés à gauche sur la marge de 96 px, apparition au moment de chaque `item` comme aujourd'hui :
  - `KeyTitle` : Unbounded 700, 88 px, `markParts(text, accent)` en `<Mark>` ;
  - `Stamp` : phrase en Bricolage 600, 64 px, entièrement en `<Mark>` ;
  - `Quote` : bulle `DOCU.panel` de 840 px de large, texte Bricolage 46 px, `speaker` en gris dessous ;
  - listes : une ligne Bricolage 52 px par entrée, filet `rgba(236,232,225,.22)` entre deux lignes ;
  - `ObjectState` : états empilés en liste, le dernier atteint en `DOCU.ink`, les précédents en gris ;
  - `Mascot` : `bubble` seule en Unbounded 700, 80 px, au centre vertical ; plus aucun personnage ;
  - `Hook` et `Outro` : même traitement que `KeyTitle` et `Quote`, sans mascotte.
- [ ] **Step 4:** test → PASS ; `command pnpm typecheck`.
- [ ] **Step 5:** commit `Style docu : scènes de texte`.

### Task 5: Scènes de données

**Files:**
- Modify: `render/src/scenes/Counter.tsx`, `Versus.tsx`, `Timeline.tsx`, `ShapeDiagram.tsx`, `MapScene.tsx`
- Test: `render/src/scenes/counter.test.ts`, `render/src/scenes/helpers.test.ts`

**Interfaces:**
- Produces: `biggestIndex(values: unknown[]): number` dans `coerce.ts` (indice de la plus grande valeur numérique, `-1` si aucune) ; `MapScene` garde `world.ts` et ses codes.

- [ ] **Step 1: tests qui échouent** : `biggestIndex([1, 2])` donne `1` ; `biggestIndex([3, "x", 3])` donne `0` ; `biggestIndex([])` donne `-1`. Les tests existants de `counter.test.ts` sur le décompte restent verts.
- [ ] **Step 2:** `command pnpm vitest run src/scenes/helpers.test.ts src/scenes/counter.test.ts` → FAIL.
- [ ] **Step 3:** rendus :
  - `Counter` : chiffre en Unbounded 700, 190 px, `DOCU.ink`, libellé Bricolage 42 px dessous ;
  - `Versus` : deux blocs empilés (libellé gris 36 px, valeur Unbounded 150 px) séparés d'un filet ; aucun accent ;
  - `Timeline` : ligne verticale de 3 px `rgba(236,232,225,.35)`, points creux de 26 px, date grise et libellé Bricolage 52 px à droite ;
  - `ShapeDiagram` : barres de `DOCU.ink`, la barre `biggestIndex` entourée d'un cadre accent de 4 px ;
  - `MapScene` : terres `#1a1e24`, frontières `DOCU.mute`, lieux cités cadrés en accent avec libellé Bricolage, sans papier ni drapeau.
- [ ] **Step 4:** tests → PASS ; `command pnpm typecheck`.
- [ ] **Step 5:** commit `Style docu : scènes de données`.

### Task 6: Scènes d'image et de personne

**Files:**
- Modify: `render/src/scenes/ImageScene.tsx`, `Artwork.tsx`, `PersonCard.tsx`, `BodyScene.tsx`
- Test: `render/src/scenes/body.test.ts`

**Interfaces:**
- Consumes: `<Photo>` (Task 1), `photoSource` (existant).
- Produces: `postureLabel(pose: string): string` dans `BodyScene.tsx` (`lying-fetal` → « Sur le côté, en chien de fusil », `lying-back` → « Sur le dos », `lying-stomach` → « Sur le ventre », `lying-starfish` → « En étoile de mer », `lying-side-left` / `lying-side-right` → « Sur le côté », `sitting` → « Assis », `standing` → « Debout », `walking` → « En marche », `running` → « En course »).

- [ ] **Step 1: tests qui échouent** : `postureLabel("lying-fetal")` et `postureLabel("lying-back")` donnent les libellés ci-dessus ; `postureLabel("inconnu")` donne `""`. Retirer les tests de `body.test.ts` qui portent sur la silhouette.
- [ ] **Step 2:** `command pnpm vitest run src/scenes/body.test.ts` → FAIL.
- [ ] **Step 3:** rendus :
  - tout texte de ces scènes reste entre `layout.safeLeft` et `layout.width - layout.safeRight` (boutons TikTok à droite) ;
  - `ImageScene`, `Artwork` : `<Photo fit="cover">` plein cadre ; légende ou titre et artiste en Bricolage 30 px gris, en bas à gauche au-dessus des sous-titres ;
  - `PersonCard` avec photo : `<Photo>` sur les 1 280 px du haut, dégradé vers le fond, nom en Unbounded 800 capitales 88 px à 1 150 px du haut, rôle Bricolage 38 px gris ; sans photo ou fichier absent : nom et rôle seuls au centre ;
  - `BodyScene` : `postureLabel` en Unbounded 64 px, repères (`marks`) en liste comme la Task 4, la partie du corps en gris devant chaque repère.
- [ ] **Step 4:** test → PASS ; `command pnpm typecheck`.
- [ ] **Step 5:** commit `Style docu : photos plein cadre et personnes`.

### Task 7: Couverture et mot clé surligné

**Files:**
- Modify: `render/src/Cover.tsx`, `ideo/render.py` (`cover_props`), `ideo/plan_check.py`, `skills/ideo/references/plan-guide.md`
- Test: `render/src/cover.test.ts`, `tests/test_plan_check.py`, `tests/test_render.py`

**Interfaces:**
- Produces: champ de partie facultatif `"accent"` (texte, 40 caractères au plus) ; `check` le refuse s'il n'apparaît pas dans `title` ; `CoverProps.accent?: string` ; `cover_props` le recopie.

- [ ] **Step 1: tests qui échouent**
  - `test_accent_de_couverture_absent_du_titre_est_refuse` : `title` « Pourquoi l'État a peur des influenceurs », `accent` « crainte » donne une erreur qui cite « accent » ; `accent` « peur » passe.
  - `test_cover_props_recopie_accent` : la partie avec `accent` donne `props["accent"] == "peur"`.
  - vitest : la zone du titre reste dans le recadrage 3:4 (`top >= 240` et `bottom <= 1680`) pour un titre de 60 caractères.
- [ ] **Step 2:** `pytest -q tests/test_plan_check.py tests/test_render.py -k accent` et `command pnpm vitest run src/cover.test.ts` → FAIL.
- [ ] **Step 3:** couverture : `<Photo>` de la personne si `photo`, sinon fond `DOCU.bg` ; titre Unbounded 700, 96 px, aligné à gauche, bas du titre à 1 590 px ; `markParts(title, accent)` en `<Mark>` ; « ideo » en haut à droite dans la zone 3:4. Plus de picto, de mascotte ni de portrait dessiné. Guide, section de la partie : `"accent"` : le mot du titre à surligner sur la couverture.
- [ ] **Step 4:** mêmes commandes → PASS ; `pytest -q tests/test_guide.py`.
- [ ] **Step 5:** commit `Style docu : couverture`.

### Task 8: Retrait du papier, de la mascotte et des dessins

**Files:**
- Delete: `render/src/paper/`, `render/src/mascot/`, `render/src/pictos/`, `render/src/chrome/Wipe.tsx`, `render/src/chrome/wipe.test.ts`, `render/src/scenes/PersonBust.tsx`, `BodyFigure.tsx`, `PhotoFrame.tsx`, `Strips.tsx`, `personLook.ts` et leurs tests, `render/fixtures/mascot-poses.json`
- Modify: `render/src/theme.ts` (ne garde que `fonts`, `layout`, `safeWindow`, `content`, `visibleStageTop`), `render/scripts/stills.mjs`, `ideo/render.py` (retire `cover_picto`, `cover_look`), `skills/ideo/references/plan-guide.md`, `skills/ideo/SKILL.md`
- Test: `tests/test_render.py`, `tests/test_guide.py`, `tests/test_plan_check.py`

- [ ] **Step 1:** `grep -rn "paper/\|mascot/\|pictos/\|Wipe\|PersonBust\|BodyFigure\|colors\.\|onPaper\|groundOf" render/src` ne renvoie plus rien hors des fichiers supprimés ; sinon, porter ces usages sur `DOCU` d'abord.
- [ ] **Step 2: test qui échoue** `test_ancien_plan_papier_passe_toujours` (`test_plan_check.py`) : un plan avec `picto`, `left_picto`, `pose: "surprise"`, `paper: "kraft"`, `mood: "dark"` ne donne aucune erreur. Lancer, constater qu'il passe déjà ou corriger `check`.
- [ ] **Step 3:** suppressions et nettoyage de `theme.ts` et `render.py`. Guide : retirer les colonnes et règles `picto`, `pose`, `paper`, `mood`, la règle « au moins une scène sur deux montre un dessin » ; la remplacer par : `Montre une vraie photo dès qu'une personne, un lieu ou un objet cité en a une (ideo photo, ideo image). Sinon un chiffre, une date ou une citation à l'écran. Le texte seul à l'écran reste court.` `mascot` devient « une question du spectateur, affichée seule ». `SKILL.md` : plus de mention de portrait papier ni de matière.
- [ ] **Step 4:** `command pnpm typecheck`, `command pnpm vitest run`, `pytest -q tests/test_render.py tests/test_guide.py tests/test_plan_check.py` → PASS.
- [ ] **Step 5:** commit `Style docu : fin du papier, de la mascotte et des dessins`.

### Task 9: Vérification de bout en bout

- [ ] **Step 1:** `cd render && command pnpm stills` (dans `~/Desktop/ideo-docu`, avec le lien `node_modules`) ; regarder chaque image de `out/stills` : fond noir, au plus un rouge par scène, aucun texte qui déborde, sous-titres sur deux lignes au plus.
- [ ] **Step 2:** suite complète : `command pnpm typecheck && command pnpm vitest run` puis `~/Desktop/ideo/.venv/bin/python -m pytest -q`.
- [ ] **Step 3:** rendu réel d'un ancien plan (`pmtWyMGtxvE`, papier `journal`) depuis `~/Desktop/ideo` une fois la branche récupérée ; vérifier la couverture recadrée en 3:4 et trois scènes au hasard.
- [ ] **Step 4:** grille de contrôle antislop sur les images de l'étape 1 (contraste, un seul accent, aucun procédé décoratif), consignée dans la description de la PR.
- [ ] **Step 5:** retirer le lien `node_modules`, pousser `feat/style-docu`, ouvrir la PR vers `main` avec le compte `KevinCruzV`.
