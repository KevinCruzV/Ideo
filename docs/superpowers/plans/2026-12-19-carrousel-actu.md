# Carrousels d'actualité Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** `python -m ideo carrousel <dossier>` transforme `carrousel.json` en PNG 1080×1350 au style docu d'ide, et le skill sait produire ce fichier à partir d'un sujet d'actualité.

**Architecture:** un module Python `ideo/carrousel.py` valide le JSON, prépare les props de chaque page et pilote un script Node `render/scripts/carrousel.mjs` qui ouvre un seul bundle Remotion et rend chaque page de la composition `Carrousel`. La planche est assemblée avec ffmpeg, puis tout est copié dans `sorties-video/<Titre>-carrousel/`.

**Tech Stack:** Python 3 (pytest), Remotion 4.0.545 + React 19 (vitest), ffmpeg.

**Spec:** `docs/superpowers/specs/2026-12-18-carrousel-actu-design.md`

## Global Constraints

- Image 1080×1350, PNG.
- Aucun texte ni « ide » à moins de 60 px des bords gauche et droit (grille Instagram en 3:4).
- 2 à 10 pages ; la première est `couverture` ou `bandeau`, la dernière est `fin` avec au moins 2 sources.
- Types : `couverture`, `bandeau`, `texte`, `chronologie`, `portrait`, `citation`, `document`, `chiffre`, `fin`.
- Couleurs : `DOCU` de `render/src/docu/tokens.ts` (fond `#0d0f12`, encre `#ece8e1`, gris `#9a9ea6`, rouge `#c9533f`). Photos avec `PHOTO_FILTER` et `Grain` existants.
- Police serif libre ajoutée : Newsreader (OFL), fichier variable dans `render/public/fonts/` avec sa licence.
- Dossier de sortie : `sorties-video/<Titre-avec-tirets>-carrousel/`, sans espaces, accents, virgules ni apostrophes.
- Règles du dépôt : pas de commentaires dans le code, aucun nom de média de référence dans le dépôt, branche + PR, tests ciblés en local.

## Review Focus

- Un titre trop long pour 3 lignes : il doit rétrécir (taille mini) puis être refusé par le validateur, jamais coupé en silence. → test dans Task 1 (`titre_trop_long`) et Task 2 (`fits the cover title in three lines`).
- Une photo absente du dossier : erreur claire qui nomme le fichier, avant tout rendu. → Task 1 (`photo_manquante`).
- Un carrousel relancé avec moins de pages : les anciens `page-NN.png` en trop disparaissent de la sortie. → Task 3 (`pages_en_trop_supprimees`).
- Un titre avec accents et apostrophes : nom de dossier propre (`L-affaire-de-l-Etat-carrousel`). → Task 1 (`nom_de_sortie`).
- Un `**mot**` non fermé dans un texte : rendu sans astérisques visibles. → Task 2 (`ignores an unclosed mark`).

---

### Task 1: Validation et préparation (`ideo/carrousel.py`)

**Files:**
- Create: `ideo/carrousel.py`
- Test: `tests/test_carrousel.py`

**Interfaces:**
- Produces:
  - `TYPES: tuple[str, ...]` (les 9 types)
  - `load(folder: Path) -> dict` : lit `carrousel.json`, valide, lève `common.IdeoError` en français avec le numéro de page fautif.
  - `output_name(titre: str) -> str` : `"Bolloré giflé au tribunal"` → `"Bollore-gifle-au-tribunal-carrousel"`.
  - `legende(data: dict) -> str` : texte de `legende`, ligne vide, `Sources :` puis une ligne `- <media> (<date JJ/MM/AAAA>)` par source, ligne vide, hashtags préfixés de `#` séparés par des espaces.
  - `page_props(data: dict, folder: Path) -> list[dict]` : une entrée par page, avec `index` (1-based), `total`, et les chemins photo transformés en noms relatifs au dossier public (le dossier du carrousel).

Limites de validation : `titre` de couverture ≤ 90 caractères, `texte` ≤ 60 mots, `chronologie` 2 à 5 entrées `{date, texte}` (texte ≤ 25 mots), `citation.texte` ≤ 40 mots, `chiffre.valeur` ≤ 12 caractères, `rubrique` ≤ 16 caractères, photo requise pour `couverture`, `bandeau`, `portrait`, `document`.

- [ ] **Step 1: Write the failing tests**

```python
def test_carrousel_valide(tmp_path): ...  # 3 pages couverture/texte/fin, photo présente → load renvoie le dict
def test_trop_peu_de_pages(tmp_path): ...  # 1 page → IdeoError contenant "2 à 10 pages"
def test_premiere_page_doit_etre_couverture(tmp_path): ...  # texte en premier → IdeoError "page 1"
def test_fin_exige_deux_sources(tmp_path): ...  # 1 source → IdeoError "deux sources"
def test_type_inconnu(tmp_path): ...  # type "video" → IdeoError "page 2" et "video"
def test_titre_trop_long(tmp_path): ...  # 91 caractères → IdeoError "90"
def test_photo_manquante(tmp_path): ...  # photo "photos/x.jpg" absente → IdeoError contenant "photos/x.jpg"
def test_nom_de_sortie():
    assert carrousel.output_name("Bolloré giflé au tribunal") == "Bollore-gifle-au-tribunal-carrousel"
    assert carrousel.output_name("L'affaire de l'État, enfin") == "L-affaire-de-l-Etat-enfin-carrousel"
def test_legende(): ...  # 2 sources dates 2026-12-17 → "- franceinfo (17/12/2026)", hashtags "#bollore #justice"
def test_page_props_numerote(tmp_path): ...  # index 1..3, total 3
```

- [ ] **Step 2: Run** `pytest tests/test_carrousel.py -v` → FAIL (module absent)
- [ ] **Step 3: Implement** `ideo/carrousel.py` (normalisation des noms avec `unicodedata`, comme les dossiers existants de `sorties-video`).
- [ ] **Step 4: Run** `pytest tests/test_carrousel.py -v` → PASS
- [ ] **Step 5: Commit** `feat: validation des carrousels d'actualité`

### Task 2: Composition Remotion `Carrousel`

**Files:**
- Create: `render/src/carrousel/Carrousel.tsx` (aiguillage par type), `render/src/carrousel/pages.tsx` (un composant par type), `render/src/carrousel/layout.ts` (constantes et fonctions pures), `render/src/carrousel/carrousel.test.ts`
- Create: `render/public/fonts/Newsreader-Variable.ttf`, `render/public/fonts/Newsreader-OFL.txt`
- Modify: `render/src/fonts.ts` (ajout de la face `Newsreader`, poids `200 800`), `render/src/theme.ts` (`fonts.serif`), `render/src/Root.tsx` (composition `Carrousel`, 1080×1350, 1 frame, fps 30)

**Interfaces:**
- Consumes: les props d'une page produites par `page_props` (Task 1).
- Produces: composition `Carrousel` ; `layout.ts` exporte `CAR_W = 1080`, `CAR_H = 1350`, `SAFE_X = 60`, `MARGIN_X = 96`, `coverTitleFit(titre: string)` (serif, 3 lignes max, 88 → 48 px), `markedRuns(text: string): {text: string; mark: boolean}[]`.

Mise en page (décidée ici, ajustable sur maquette) :
- Toutes les pages : petit « ide » en `fonts.brand` 24 px gris en haut à gauche (x = 96, y = 72) ; `n/total` en bas à droite, gris 22 px ; crédit photo en bas à gauche 18 px gris.
- `couverture` : photo plein cadre avec `PHOTO_FILTER` et `Grain`, dégradé `bottomGradient(40)` ; rubrique en capitales 26 px rouge, lettres espacées, au-dessus du titre ; titre serif 700 blanc, bas du titre à y = 1190.
- `bandeau` : même photo ; titre en capitales serif 700 sur des bandes rouges (une par ligne), fond rouge, texte blanc.
- `texte` : fond uni, serif 400 46 px, interligne 1.35, `**x**` → surligné rouge (fond rouge, texte blanc).
- `chronologie` : date serif 700 rouge, texte serif 400 40 px, filet gris vertical à gauche.
- `portrait` : photo en haut (70 % de la hauteur), étiquette nom (serif 700 blanc sur rouge) + rôle (gris) en bas.
- `citation` : guillemets français, serif italique 52 px, auteur en rouge, contexte en gris ; photo floutée et assombrie en fond si fournie.
- `document` : image `contain` sur fond panneau, encadré rouge optionnel `{x, y, w, h}` en fractions de l'image, légende dessous.
- `chiffre` : valeur serif 700 180 px blanche, explication serif 40 px.
- `fin` : « Sources » en rubrique rouge, une ligne par source, puis « Abonnez-vous » serif 700 et « ide » en `fonts.brand`.

- [ ] **Step 1: Write the failing tests** (`carrousel.test.ts`)

```ts
it("fits the cover title in three lines", () => {
  const fit = coverTitleFit("Vincent Bolloré giflé au tribunal, le parquet requiert la prison avec sursis contre lui");
  expect(fit.lines.length).toBeLessThanOrEqual(3);
  expect(fit.size).toBeGreaterThanOrEqual(48);
});
it("keeps every text inside the 3:4 crop", () => { expect(MARGIN_X).toBeGreaterThanOrEqual(SAFE_X); });
it("splits marked words", () => {
  expect(markedRuns("Le parquet a **requis** du sursis")).toEqual([
    { text: "Le parquet a ", mark: false }, { text: "requis", mark: true }, { text: " du sursis", mark: false }]);
});
it("ignores an unclosed mark", () => { expect(markedRuns("un **mot")).toEqual([{ text: "un mot", mark: false }]); });
```

- [ ] **Step 2: Run** `pnpm --dir render exec vitest run src/carrousel` → FAIL
- [ ] **Step 3: Implement** layout, pages, composition, police. Télécharger Newsreader depuis le dépôt GitHub google/fonts (`ofl/newsreader`), avec `OFL.txt`.
- [ ] **Step 4: Run** `pnpm --dir render exec vitest run src/carrousel` et `pnpm --dir render typecheck` → PASS
- [ ] **Step 5: Commit** `feat: composition Remotion des carrousels`

### Task 3: Rendu, planche, sortie et commande

**Files:**
- Create: `render/scripts/carrousel.mjs`
- Modify: `ideo/carrousel.py` (ajout de `render` et `run`), `ideo/cli.py` (commande `carrousel`, `USAGE`, `_log_for`)
- Test: `tests/test_carrousel.py`, `tests/test_cli.py`

**Interfaces:**
- Consumes: `load`, `page_props`, `output_name`, `legende` (Task 1) ; composition `Carrousel` (Task 2) ; `render._pnpm`, `render._render_src_version`, `common.run`.
- Produces:
  - `carrousel.mjs <pages.json> <outDir> --public <dir>` : un bundle, un navigateur, rend `page-NN.png` pour chaque entrée de `pages.json`, frame 0.
  - `render(folder: Path) -> list[Path]` : écrit `rendu/pages.json`, ne rend que les pages dont les props ont changé ou dont le PNG est plus ancien que `_render_src_version()` (props précédentes gardées dans `rendu/page-NN.json`), supprime les `page-NN.png` au-delà du nombre de pages, assemble `rendu/planche.png` (ffmpeg `tile`, 5 colonnes, pages réduites à 432×540).
  - `run(folder: Path) -> tuple[Path, str]` : `load` → `render` → écrit `legende.txt` → copie `page-*.png`, `planche.png`, `legende.txt` dans `common.ROOT / "sorties-video" / output_name(titre)` (après avoir vidé les anciens `page-*.png` de ce dossier) → renvoie le dossier et une note « N pages ».
  - CLI : `python -m ideo carrousel <dossier>` → `OK carrousel : <dossier de sortie> (N pages)` ; journal dans `<dossier>/logs/cli.log`.

- [ ] **Step 1: Write the failing tests** (avec `common.run` remplacé par un faux qui écrit des PNG vides)

```python
def test_rendu_seulement_pages_changees(tmp_path, monkeypatch): ...  # 2e appel sans changement → aucun appel Node ; une page modifiée → pages.json ne contient qu'elle
def test_pages_en_trop_supprimees(tmp_path, monkeypatch): ...  # 4 pages puis 3 → page-04.png absent du rendu et de la sortie
def test_run_copie_dans_sorties(tmp_path, monkeypatch): ...  # IDEO_HOME=tmp_path → sorties-video/<nom>-carrousel/ contient page-01.png, planche.png, legende.txt
def test_cli_carrousel(tmp_path, monkeypatch): ...  # main(["carrousel", str(dossier)]) → code 0, sortie commence par "OK carrousel"
def test_cli_carrousel_sans_dossier(): ...  # parse(["carrousel"]) → UsageError
```

- [ ] **Step 2: Run** `pytest tests/test_carrousel.py tests/test_cli.py -k carrousel -v` → FAIL
- [ ] **Step 3: Implement** le script Node (calqué sur `scripts/stills.mjs`), `render`, `run`, la commande.
- [ ] **Step 4: Run** les mêmes tests → PASS
- [ ] **Step 5: Smoke** : un carrousel d'exemple dans `render/fixtures/carrousel/` (une page de chaque type, photo de test existante) ; `python -m ideo carrousel render/fixtures/carrousel` produit 9 PNG 1080×1350 (`sips -g pixelWidth -g pixelHeight`).
- [ ] **Step 6: Commit** `feat: commande carrousel`

### Task 4: Section du skill

**Files:**
- Modify: `skills/ideo/SKILL.md` (nouvelle section « Carrousel d'actu » et déclencheurs dans la description : « carrousel », « post d'actu »)
- Test: `tests/test_guide.py` (si ce fichier vérifie la structure du skill, ajouter que la section existe)

Contenu de la section, dans cet ordre :
1. Dossier `jobs/carrousel-<slug>/`, sous-dossier `photos/`.
2. Recherche : faits datés et au moins deux sources récentes ; vérifier chaque terme judiciaire (mis en examen, requis, condamné, relaxé, appel) contre les sources.
3. Écrire 5 à 8 pages dans `carrousel.json` (format de la conception) : couverture, puis contexte, faits, chronologie ou chiffre, une citation si elle existe, fin.
4. Photos : `python -m ideo photo` pour une personne connue (crédit repris) ; sinon photo de presse d'un article, rangée dans `photos/`, crédit écrit.
5. `python -m ideo carrousel <dossier>`, puis regarder `rendu/planche.png` avant d'annoncer ; corriger et relancer si besoin.
6. Annoncer le dossier de sortie, la légende et le coût en tokens. Ne compte pas dans le quota TikTok ni dans l'historique.

- [ ] **Step 1:** écrire la section ; **Step 2:** `pytest tests/test_guide.py -v` → PASS ; **Step 3: Commit** `feat: le skill sait faire un carrousel d'actu`

### Task 5: Premier carrousel réel (Bolloré)

- [ ] Suivre la section du skill sur l'affaire Bolloré (gifle du 7/12, réquisitions du 16/12, délibéré le 25/03/2027), écrire « requis », jamais « condamné ».
- [ ] Rendre, regarder la planche, montrer la planche à Kevin pour choisir/ajuster la police serif et les mises en page.
- [ ] Le dossier de travail reste dans `jobs/` (non commité).
