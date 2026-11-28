# Illustrations, visages et John Doe : plan d'implémentation

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Remplir les écrans sans photo d'Ideo avec des illustrations générées sur le Mac (reconstitutions en argile et dessins au trait), marquer les visages d'un cadre rouge, remplacer les portraits manquants par une fiche John Doe et retravailler les photos de lieux.

**Architecture:** Un module Python `ideo/illustration.py` vérifie la capacité de la machine et appelle `mflux-generate` dans un environnement séparé `.venv-images` (comme `.venv-voix2` pour la voix). `produce` génère les images des scènes `illustration` avant la timeline ; la timeline les copie à côté de l'audio. Le rendu Remotion ajoute la scène `illustration`, le cadre de visage et la fiche John Doe. La détection de visage passe par Vision d'Apple (pyobjc) au moment de `ideo photo`.

**Tech Stack:** Python 3.12 (pytest), mflux 0.24.0 (Python 3.11, environnement à part), pyobjc-framework-Vision, Remotion 4 + React + TypeScript (vitest, tsc, pnpm).

**Spec:** `docs/superpowers/specs/2026-11-28-style-docu-design.md`, section « Retours du 28/11 après l'essai Guéant ».

## Global Constraints

- Pas de commentaires dans le code, pas de tiret cadratin, textes et messages en français, chaque commande affiche `OK ...` ou `ERREUR ...`.
- Aucun nom de chaîne ni de créateur dans le dépôt (pas « Micode », « Le Monde », etc.).
- Ne jamais lire `.env`.
- Rendu : `pnpm` avec `pnpm_config_verify_deps_before_run=false` dans ce worktree ; tests du rendu `pnpm exec vitest run` et `pnpm exec tsc --noEmit` depuis `render/`.
- Python : `~/Desktop/ideo/.venv/bin/python -m pytest -q` depuis la racine du worktree.
- Jetons docu : fond `#0d0f12`, texte `#ece8e1`, gris `#9a9ea6`, accent `#c9533f`, panneau `#1a1d22` (`DOCU` dans `render/src/docu/tokens.ts`).
- Les environnements et fichiers partagés (`.venv-images`, `config.json`, jobs) vivent sous `common._root()` (variable `IDEO_HOME`), pas sous `common.REPO_ROOT`.
- Modèle : `dhairyashil/FLUX.1-schnell-mflux-4bit`, `--base-model schnell --steps 4 --width 768 --height 1344`.
- Une illustration au plus pour 3 scènes du plan (arrondi au-dessus), jamais deux scènes `illustration` de suite.

## Review Focus

- Machine sans capacité (Mac 8 Go, Intel, mflux absent) : `prepare`, `check` et `produce` ne cassent jamais ; un plan sans illustration passe partout.
- Génération ratée ou interrompue : la scène s'affiche quand même (étiquette en grand sur fond noir), la vidéo sort.
- Consigne d'illustration qui nomme une personne connue du plan ou contient un chiffre : refusée par `check`.
- Photo sans visage détecté, ou plusieurs visages : pas de cadre, rien ne casse.
- Relance de `produce` : les images déjà générées sont réutilisées (cache par empreinte de la consigne et du style), pas recalculées.

---

### Task 1: Moteur d'illustrations (capacité, installation, génération)

**Files:**
- Create: `ideo/illustration.py`, `tests/test_illustration.py`
- Modify: `ideo/cli.py` (commande `setup-images`), `ideo/pipeline.py` (`prepare` écrit `illustrations.json` dans le job)

**Interfaces:**
- Produces:
  - `STYLES: dict[str, str]` avec les clés `"argile"` et `"trait"` (textes ci-dessous, en anglais, recopiés tels quels).
  - `capability() -> dict` : `{"possible": bool, "raison": str}`. Possible si `platform.machine() == "arm64"`, mémoire (`sysctl -n hw.memsize`) ≥ 24 Go, `python_path()` existe, le dossier du modèle existe dans le cache Hugging Face (`~/.cache/huggingface/hub/models--dhairyashil--FLUX.1-schnell-mflux-4bit`), et `config.load().get("illustrations") is not False`. `raison` dit en français ce qui manque (« mémoire de 8 Go, il en faut 24 »).
  - `python_path() -> Path` : `common._root() / ".venv-images" / "bin" / "mflux-generate"`.
  - `key(prompt: str, style: str) -> str` : 16 premiers caractères du sha256 de `f"{style}|{prompt}"`.
  - `generate(job: Path, prompt: str, style: str, seed: int) -> Path | None` : écrit `job / "illustrations" / f"{key}.png"` ; si le fichier existe, le renvoie sans recalculer ; deux essais (seed puis seed + 1) ; `None` si les deux échouent ; log dans `job / "logs" / "illustrations.log"`.
  - `setup() -> str` : crée `.venv-images` sous `common._root()` avec `uv venv --python 3.11` (même outil `.venv-tools` que `setup_voix`), installe `mflux==0.24.0`, puis lance `huggingface-cli download` du modèle si absent ; renvoie une phrase de bilan.
  - `prepare` écrit `job / "illustrations.json"` = `capability()` et ajoute à sa ligne `OK prepare` : `Illustrations : possibles` ou `Illustrations : impossibles (<raison>)`.

Textes de style (exacts) :
- `argile` : `3D render documentary reconstruction, all people are smooth matte grey clay mannequins with completely blank featureless faces, no eyes, no nose, no mouth, monochrome dark blue-grey palette, a single warm orange lamp as the only light source, soft volumetric haze, shallow depth of field, cinematic low key lighting, quiet and sober mood, no text`
- `trait` : `minimalist explanatory line drawing, thin clean white strokes on a pure near-black background, flat 2D editorial illustration, simple geometric shapes, generous empty space, no shading, no gradients, no text, no letters, no numbers`

- [ ] **Step 1: Tests qui échouent** dans `tests/test_illustration.py` : `capability()` renvoie `possible False` avec une raison qui contient « mémoire » quand la mémoire simulée vaut 8 Go (monkeypatch de la lecture `sysctl`), « Apple » quand la machine n'est pas `arm64`, « réglage » quand `config.json` a `"illustrations": false` ; `key()` est stable et diffère entre styles ; `generate()` renvoie le fichier existant sans lancer de sous-processus (monkeypatch de `subprocess.run` qui lève) ; `generate()` renvoie `None` après deux échecs et a appelé deux fois la commande avec les seeds `s` et `s + 1` ; la commande contient `--prompt` suivi de `f"{prompt}. {STYLES[style]}"`.
- [ ] **Step 2:** Lancer `pytest tests/test_illustration.py` : échec attendu (module absent).
- [ ] **Step 3:** Écrire `ideo/illustration.py`, la commande `setup-images` (`OK setup-images : ...`) et l'écriture de `illustrations.json` dans `prepare` (avec un test dans `tests/test_pipeline.py` ou le fichier de tests de `prepare` existant qui vérifie le fichier écrit, capacité simulée).
- [ ] **Step 4:** Toute la suite Python passe.
- [ ] **Step 5:** Commit `Moteur d'illustrations : capacité de la machine, installation et génération en cache`.

### Task 2: Scène `illustration` (plan, contrôle, génération, timeline)

**Files:**
- Modify: `ideo/plan_check.py` (`SCENE_TYPES`, règles), `ideo/scene_schema.py`, `ideo/timeline.py`, `ideo/pipeline.py` (étape de génération avant la timeline), `skills/ideo/references/plan-guide.md` (ligne du tableau, exemple, règles), `render/fixtures/all-scenes.json`
- Test: `tests/test_plan_check.py`, `tests/test_scene_schema.py`, `tests/test_timeline.py`, `tests/test_pipeline.py`

**Interfaces:**
- Consumes: `illustration.generate`, `illustration.capability`, `illustration.key` (Task 1).
- Produces:
  - Schéma `illustration` : requis `prompt` (TEXT, 300 caractères au plus, en anglais) et `style` (`"argile"` ou `"trait"`) ; facultatifs `tag` (TEXT, 28 caractères), `kicker`, `source` ; `el` : `("tag",)`. `TEXT_CAPS["illustration"] = {"tag": 28}` (le `prompt` n'est pas affiché, donc pas de plafond d'écran ; plafond de 300 vérifié par `check`).
  - `check` refuse : plus de `ceil(scènes / 3)` illustrations dans une partie ; deux `illustration` de suite ; un `prompt` qui contient un chiffre ; un `prompt` qui contient le nom (ou le nom de famille) d'une `person-card` ou d'un nœud `board` du plan ; des illustrations quand `job / "illustrations.json"` dit `possible: false` (message : « cette machine ne peut pas générer d'illustrations : retire les scènes illustration »).
  - Génération : nouvelle étape de `produce`, avant les étapes de partie, qui appelle `generate(job, prompt, style, seed)` pour chaque scène `illustration` (seed = entier tiré de `key`) ; ligne de bilan ajoutée à `OK produce` : `Illustrations : N générées, M en cache, K ratées`.
  - Timeline : pour une scène `illustration`, si `job / "illustrations" / f"{key}.png"` existe, il est copié dans le dossier de la partie sous `illus-{key}.png` et `props["image"]` vaut ce nom ; sinon `props` sans `image`.
  - Guide : ligne du tableau, un exemple JSON par style, et la règle « environ une illustration pour trois écrans texte, sur un moment raconté sans photo (`argile`) ou une explication d'objet, de mécanisme ou de document (`trait`) ; jamais une personne connue, jamais un chiffre, consigne en anglais concrète (qui, où, quel objet, quelle lumière) ; `tag` = qui ou quoi désigner (« Le créateur ») ». Si `illustrations.json` dit impossible, le guide demande de n'en mettre aucune.
- [ ] **Step 1: Tests qui échouent** pour chaque règle de `check` ci-dessus (un test par règle, messages en français vérifiés par fragment), pour la copie dans la timeline (fichier présent / absent), et pour l'étape de génération (`generate` simulé : cache, échec).
- [ ] **Step 2:** Les lancer : échecs attendus.
- [ ] **Step 3:** Implémenter ; ajouter une scène `illustration` (style `argile`, `tag` « Le créateur », sans `image`) au fixture `render/fixtures/all-scenes.json` en décalant la dernière scène comme pour `board`.
- [ ] **Step 4:** Suite Python complète verte.
- [ ] **Step 5:** Commit `Scène illustration : contrôle, génération avant le rendu et timeline`.

### Task 3: Rendu de la scène `illustration`

**Files:**
- Create: `render/src/scenes/Illustration.tsx`, `render/src/scenes/illustration.test.ts`
- Modify: `render/src/scenes/registry.ts`, `render/src/scenes/SceneFrame.tsx` (`BLEED_TYPES` inclut `illustration`), `render/src/text/caps.test.ts` (`"illustration.tag": { cap: 28, ... }`), `tests/test_scene_schema.py` (`COMPONENTS["illustration"] = "Illustration"`)

**Interfaces:**
- Consumes: props `image` (nom de fichier ou absent), `style`, `tag`, `kicker`, `source` (Task 2).
- Produces: `Illustration: React.FC<SceneProps>` ; `RECON_LABEL = "Reconstitution"`.
  - Image plein cadre `objectFit: cover`, fixe : ni zoom lent, ni clic, ni flash.
  - Style `argile` : mention `Reconstitution` verticale (rotation -90°) le long du bord droit, gris `DOCU.mute`, 26 px, à `right: layout.safeRight - 40`, centrée verticalement sur la moitié haute.
  - `tag` : étiquette rouge (fond `DOCU.accent`, texte `DOCU.ink`, 40 px gras, padding `12px 22px 14px`) en bas à gauche à `left: layout.safeLeft`, `top: layout.captionTop - 140`, apparaît sur l'item `tag`.
  - Dégradé du bas vers le fond comme `Photo` (pour les sous-titres) ; grain.
  - Sans `image` : fond noir, `tag` écrit en Unbounded 96 px en haut de la scène (comme un `key-title`), rien d'autre.
- [ ] **Step 1: Tests qui échouent** (`illustration.test.ts`) : une fonction pure `illustrationView(props)` renvoie `"image"` avec `image`, `"text"` sans ; `reconLabel("argile") === "Reconstitution"`, `reconLabel("trait") === null` ; la zone de l'étiquette reste au-dessus de `layout.captionTop`.
- [ ] **Step 2:** `pnpm exec vitest run src/scenes/illustration.test.ts` : échec attendu.
- [ ] **Step 3:** Implémenter, enregistrer, plafond prouvé dans `caps.test.ts`.
- [ ] **Step 4:** `tsc`, `vitest` complets verts ; `pytest tests/test_scene_schema.py tests/test_render.py` verts (avec la variable pnpm).
- [ ] **Step 5:** Commit `Rendu de la scène illustration`.

### Task 4: Visages encadrés de rouge

**Files:**
- Create: `ideo/face.py`, `tests/test_face.py`, `render/src/docu/FaceFrame.tsx`, `render/src/docu/face.test.ts`
- Modify: `ideo/photo.py` (après enregistrement d'un portrait, détecte et stocke `face`), `ideo/timeline.py` (`_with_photo` copie `face` dans les props de `person-card`), `requirements.txt` (`pyobjc-framework-Vision`), `render/src/scenes/PersonCard.tsx`, `render/src/docu/Photo.tsx` (prop `focus` calculée depuis le visage)

**Interfaces:**
- Produces:
  - `face.detect(path: Path) -> list[float] | None` : boîte du visage le plus grand `[x, y, w, h]` normalisée de 0 à 1, origine en haut à gauche (Vision donne une origine en bas à gauche : convertir) ; `None` si aucun visage, si Vision est absent ou en cas d'erreur.
  - Le JSON d'un portrait (`photo-<nom>.json`) gagne la clé `face` quand un visage est trouvé ; `_with_photo` pour `person-card` ajoute `props["face"]` (liste de 4 nombres) quand elle existe. `face` est ajouté à `scene_schema.TIMELINE_PROPS`.
  - Rendu : `faceBox(face, frame: {width, height}, fit: "cover", imageSize?)` renvoie la boîte en pixels dans le cadre de la photo de `PersonCard` (1080 × 1280, `objectFit: cover`, image centrée) en tenant compte du rognage ; marge de 18 % autour du visage. `PersonCard` dessine un cadre rouge de 5 px et, juste sous le cadre, l'étiquette rouge avec le nom (Bricolage 700, 44 px) et le rôle (30 px) ; le grand nom en bas de l'écran est retiré quand le cadre est affiché, gardé sinon. Le cadre et l'étiquette apparaissent sur l'item `name`. La `focus` de la photo vaut le centre du visage.
  - La taille de l'image est nécessaire pour le rognage : la timeline ajoute `props["photo_size"] = [w, h]` (lue avec PIL ou `sips`) ; ajouter `photo_size` à `TIMELINE_PROPS`.
- [ ] **Step 1: Tests qui échouent** : `test_face.py` avec Vision simulé (la fonction interne qui appelle Vision est remplacée) pour la conversion de repère et le choix du plus grand visage, `None` sur exception ; test de `_with_photo` qui recopie `face` et `photo_size` ; `face.test.ts` pour `faceBox` (image plus large que le cadre, image plus haute, marge, boîte toujours dans le cadre).
- [ ] **Step 2:** Les lancer : échecs attendus.
- [ ] **Step 3:** Implémenter ; lancer une fois `face.detect` sur `~/Desktop/ideo/jobs/Twcp3pXVQqM/photo-claude-gueant.jpg` et noter le résultat dans le rapport.
- [ ] **Step 4:** Suites Python et rendu vertes.
- [ ] **Step 5:** Commit `Visages encadrés de rouge avec étiquette du nom`.

### Task 5: Fiche John Doe

**Files:**
- Create: `render/src/docu/JohnDoe.tsx`, `render/src/docu/johnDoe.test.ts`
- Modify: `render/src/scenes/PersonCard.tsx` (sans photo), `render/src/scenes/Board.tsx` (nœud `photo: true` sans photo trouvée), `ideo/timeline.py` (un nœud dont la photo n'est pas trouvée garde `person: true`), `skills/ideo/references/plan-guide.md`

**Interfaces:**
- Produces: `JohnDoe: React.FC<{ width: number; height: number; plate: string }>` : fond `DOCU.panel`, toise (lignes horizontales gris clair tous les 10 % de la hauteur, graduations chiffrées 150 à 200 sur le bord gauche en 22 px), silhouette tête et épaules en SVG pleine `#2a2e35` avec contour `DOCU.mute` 3 px, plaque noire en bas avec `plate` en blanc (Bricolage 700) et un numéro de dossier factice `N° 00` + 3 chiffres tirés de la plaque (déterministe). `plateText(name)` renvoie le nom en majuscules ou `"INCONNU"` si vide.
  - `PersonCard` sans photo : la fiche occupe le haut (1080 × 1280) à la place de la photo, le nom et le rôle restent en bas comme pour une photo.
  - `Board` : un nœud avec `person: true` et sans `photo` affiche une petite fiche John Doe (210 × 210) à la place du carré photo.
  - Timeline : dans `_with_photo` pour `board`, un nœud qui avait `photo: true` sans portrait trouvé reçoit `person: true` (au lieu de perdre l'information).
  - Guide : « Personne anonyme ou sans photo (le gérant, un témoin, un avocat) : `person-card` sans `photo`, ou nœud de `board` avec `"photo": true` : une fiche de police façon John Doe s'affiche. »
- [ ] **Step 1: Tests qui échouent** : `plateText("")` vaut `"INCONNU"`, `plateText("Un avocat malaisien")` en majuscules ; le numéro de dossier est stable pour une même plaque ; test Python sur le nœud `person: true`.
- [ ] **Step 2:** Les lancer : échecs attendus.
- [ ] **Step 3:** Implémenter.
- [ ] **Step 4:** Suites vertes (`tsc`, `vitest`, `pytest`).
- [ ] **Step 5:** Commit `Fiche John Doe pour les personnes sans photo`.

### Task 6: Photos retravaillées et lieux en alternance

**Files:**
- Modify: `render/src/docu/Photo.tsx`, `render/src/scenes/ImageScene.tsx`, `ideo/timeline.py`
- Test: `render/src/docu/photo.test.ts`, `tests/test_timeline.py`

**Interfaces:**
- Produces:
  - `PHOTO_FILTER = "grayscale(.65) contrast(1.08) brightness(.82)"` exporté et utilisé par `Photo` (remplace `saturate(.45) contrast(1.06) brightness(.86)`).
  - Timeline : les scènes `image` reçoivent `props["frame"] = "cadre"` ou `"plein"` en alternance dans l'ordre de la partie, la première en `"cadre"` ; `frame` ajouté à `TIMELINE_PROPS`.
  - `ImageScene` : `frame === "plein"` affiche la photo plein cadre (comme avant le cadre horizontal) avec la légende en étiquette rouge en bas à gauche (même style que le cadre, à `top: layout.captionTop - 140`) ; sinon le cadre horizontal actuel.
- [ ] **Step 1: Tests qui échouent** : `PHOTO_FILTER` exact ; alternance `cadre`, `plein`, `cadre` sur trois scènes `image` séparées par d'autres scènes.
- [ ] **Step 2:** Échecs attendus.
- [ ] **Step 3:** Implémenter.
- [ ] **Step 4:** Suites vertes.
- [ ] **Step 5:** Commit `Photos plus contrastées, lieux en cadre et en grand en alternance`.

### Task 7: Skill et question « avec ou sans illustrations ? »

**Files:**
- Modify: `skills/ideo/SKILL.md`, `README.md`

**Interfaces:**
- Consumes: `illustrations.json` (Task 1), commande `setup-images`.
- Produces: à l'étape 2 du skill, lire la ligne `Illustrations :` de `OK prepare`. Si `possibles`, à l'étape 5 la question de musique devient une question AskUserQuestion à deux questions : la musique et « Avec ou sans illustrations ? » (« Avec (Recommandé) », « Sans »). « Sans » ou machine incapable : le plan ne contient aucune scène `illustration`. Le plan s'écrit après la réponse ; l'ordre des étapes 3 à 5 est adapté (question avant d'écrire le plan, `check` ensuite). Si `impossibles`, le skill n'en parle pas. README : une ligne sur `setup-images` (environ 12 Go de modèle, Mac Apple Silicon 24 Go).
- [ ] **Step 1:** Modifier `SKILL.md` et `README.md`.
- [ ] **Step 2:** `pytest tests/test_guide.py tests/test_skill*.py` (s'ils existent) verts.
- [ ] **Step 3:** Commit `Skill : question avec ou sans illustrations quand le Mac le permet`.
