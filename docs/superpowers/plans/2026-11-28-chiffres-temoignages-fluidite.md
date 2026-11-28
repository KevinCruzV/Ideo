# Chiffres, témoignages, fluidité et dessins : plan d'implémentation

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Plus d'écran vide : chiffres et citations posés sur l'image de l'acte, mouvement continu et doux à la manière des vidéos d'enquête en 3D, clic d'appareil photo réservé aux moments clés, dessins au trait dans la direction artistique de la vidéo.

**Architecture:** La timeline ajoute à chaque scène texte une image de fond, `backdrop` (la photo ou l'illustration de l'acte). Le rendu l'affiche assombrie et floutée derrière les chiffres et les citations. Les clics ne sont plus posés que sur la première carte de la personne principale et sur les scènes d'ouverture d'acte avec photo ; toutes les photos et illustrations glissent lentement. Le style `trait` change de consigne, et une image claire est inversée après génération.

**Tech Stack:** Python (pytest), Remotion 4 + React + TypeScript (vitest, tsc, pnpm), ffmpeg (déjà requis).

**Spec:** `docs/superpowers/specs/2026-11-28-style-docu-design.md`, section « Retours du 28/11 après l'essai Guéant », complétée par les choix de Kevin du 28/11 au soir : chiffres A (seul) et B (comparaison) selon le cas, témoignages C (citation sur image) et D (enregistrement ou anonyme, fiche John Doe) selon le cas, « fluide partout, clics rares », dessins dans la même direction artistique sobre. Maquette : `docs/maquette-chiffres-temoignages.png`.

## Global Constraints

- Pas de commentaires dans le code, pas de tiret cadratin, messages en français, `OK ...` / `ERREUR ...`, aucun nom de chaîne ni de créateur, ne jamais lire `.env`.
- `pnpm` avec `pnpm_config_verify_deps_before_run=false` dans ce worktree.
- Jetons : fond `#0d0f12`, texte `#ece8e1`, gris `#9a9ea6`, accent `#c9533f`, panneau `#1a1d22`.
- Fond d'une scène texte : `filter: grayscale(.6) brightness(.32) blur(2px)` + grain ; sans `backdrop`, fond `#0d0f12` uni.
- Jamais d'écran où un chiffre ou une citation reste seul au milieu du noir : la légende d'un compteur est visible dès la première image.

## Review Focus

- Acte sans aucune photo ni illustration : les scènes texte restent lisibles sur fond uni.
- Citation sans `speaker`, ou `speaker` qui commence par « Lettre », « Mail », « Message », « Document » : choix C ou D correct.
- Vidéo sans personne principale (aucune `person-card` avec photo) : aucun clic, rien ne casse.
- Dessin généré sur fond clair : inversé avant le rendu ; dessin déjà sombre : inchangé.
- Relance de `produce` après changement de consigne `trait` : les anciens dessins ne sont pas réutilisés.

---

### Task 8: Fond d'acte et chiffres A et B

**Files:**
- Modify: `ideo/timeline.py`, `ideo/scene_schema.py` (`TIMELINE_PROPS` += `backdrop`), `render/src/scenes/Counter.tsx`, `render/src/scenes/ShapeDiagram.tsx`
- Create: `render/src/docu/Backdrop.tsx`
- Test: `tests/test_timeline.py`, `render/src/scenes/counter.test.ts`, `render/src/docu/backdrop.test.ts`

**Interfaces:**
- Produces:
  - Timeline : pour les scènes `counter`, `shape-diagram`, `quote`, `stamp`, `key-title`, `fact-chips`, `stack-list`, `timeline`, `object-state`, `mascot`, `versus`, `props["backdrop"]` = la première image (photo de `person-card`, `image` d'une scène `image`, `artwork` ou `illustration`) de l'acte de la scène (un acte commence à une scène `break: true` ou au début), sinon la dernière image vue avant la scène dans la partie ; absent s'il n'y en a aucune.
  - `Backdrop: React.FC<{ src: string | null }>` : image plein cadre, filtre exact `grayscale(.6) brightness(.32) blur(2px)`, `transform: scale(1.04)` pour cacher les bords du flou, grain ; `null` → rien.
  - Compteur (A) : `Backdrop` derrière ; bloc centré horizontalement sur toute la largeur utile (`layout.safeLeft` à `layout.width - layout.safeRight`) : surtitre gris en haut s'il existe (géré par SceneFrame), nombre en Unbounded 700 le plus grand possible jusqu'à 200 px sans retour à la ligne, filet rouge 160 × 6 px centré 46 px sous le nombre, `label` en Bricolage 600 52 px centré 40 px sous le filet, visible dès la première image (plus d'item tardif : l'item `label` n'agit plus). Le bloc commence à `stageTop + 240`.
  - Comparaison (B) : `shape-diagram` avec exactement 2 `values` : deux lignes l'une sous l'autre, alignées à gauche à `layout.safeLeft`, chacune `label` (gris clair 42 px) puis valeur + `unit` en Unbounded 700 jusqu'à 170 px ; filet fin `rgba(236,232,225,.22)` entre les deux ; la plus grande valeur encadrée d'un cadre rouge 5 px (padding `12px 34px 16px 22px`) ; `Backdrop` derrière. Plus de 2 valeurs : les barres actuelles, avec `Backdrop`.
- [ ] **Step 1: Tests qui échouent** : timeline (backdrop pris dans l'acte, repli sur l'image précédente, absent sans image, non posé sur les scènes photo) ; `counterLayout` (fonction pure) : taille du nombre ≤ 200 et largeur du nombre ≤ largeur utile pour « 717 500 € » et « 10 140 000 € » ; `compareView(values)` renvoie `"compare"` pour 2 valeurs, `"bars"` sinon, et l'index de la plus grande.
- [ ] **Step 2:** Échecs attendus.
- [ ] **Step 3:** Implémenter.
- [ ] **Step 4:** Suites Python et rendu vertes.
- [ ] **Step 5:** Commit `Chiffres sur l'image de l'acte, comparaison de deux valeurs`.

### Task 9: Témoignages C et D

**Files:**
- Modify: `render/src/scenes/Quote.tsx`
- Test: `render/src/scenes/quote.test.ts`

**Interfaces:**
- Consumes: `Backdrop` (Task 8), `JohnDoe` (`render/src/docu/JohnDoe.tsx`), `AudioWave` / `useSegmentAudio` (existant).
- Produces: `quoteView(speaker: string): "temoin" | "enregistrement"` : `"enregistrement"` si `speaker` est vide ou commence (sans tenir compte de la casse) par « lettre », « mail », « message », « document », « enregistrement » ; sinon `"temoin"`.
  - C (`temoin`) : `Backdrop` derrière ; guillemet ouvrant « en Unbounded 700 220 px rouge centré ; citation centrée en Bricolage 500, 64 px, interligne 1.25, sur la largeur utile ; onde sonore 760 px de large centrée sous la citation, la partie déjà jouée en rouge, le reste en `#ece8e1` ; étiquette rouge du `speaker` centrée dessous.
  - D (`enregistrement`) : sans fond d'image ; en haut, ligne grise « Enregistrement » (speaker vide) ou le `speaker` (document), précédée d'un point rouge de 18 px seulement pour « Enregistrement » ; fiche `JohnDoe` 300 × 300 encadrée de rouge centrée (plaque « INCONNU ») quand le speaker est vide, sinon pas de fiche ; citation entre « » centrée 60 px ; onde ; étiquette rouge (`speaker`, ou « Témoin anonyme » si vide).
  - Plus de panneau gris étroit collé à gauche.
- [ ] **Step 1: Tests qui échouent** : `quoteView` pour les cas ci-dessus ; la largeur de la citation = largeur utile.
- [ ] **Step 2:** Échecs attendus.
- [ ] **Step 3:** Implémenter.
- [ ] **Step 4:** Suites vertes.
- [ ] **Step 5:** Commit `Témoignages : citation sur l'image de l'acte, enregistrement avec fiche`.

### Task 10: Mouvement continu, clics rares

**Files:**
- Modify: `ideo/timeline.py` (règle des clics), `render/src/docu/Photo.tsx`, `render/src/scenes/Illustration.tsx`
- Test: `tests/test_timeline.py`, `render/src/docu/photo.test.ts`, `render/src/scenes/illustration.test.ts`

**Interfaces:**
- Produces:
  - Clics seulement sur : la première `person-card` de chaque personne avec photo (pas les suivantes de la même personne), les scènes photo qui ouvrent un acte (`break: true`, après le carton comme aujourd'hui), le segment d'accroche. Toutes les autres scènes photo : aucun clic. Plafond : 5 rafales par partie (les premières dans l'ordre).
  - `drift(frame, span, seed)` (fonction pure, `Photo.tsx`) : mouvement continu et lent, échelle de 1.06 à 1.12 et translation horizontale de -2 % à +2 % de la largeur selon `seed` (sens alterné d'une scène à l'autre), avec un easing doux (`easeInOutSine`) ; remplace l'avancée linéaire de 4 %. Le mouvement démarre dès la première image (jamais d'image fixe au début d'un plan).
  - Illustrations : même `drift`, amplitude réduite de moitié ; toujours sans clic ni flash.
  - Le cadre rouge du visage (FaceFrame) suit la même transformation (vérifier et adapter `usePhotoScale`).
- [ ] **Step 1: Tests qui échouent** : timeline (clics seulement sur les cas listés, plafond 5, aucune rafale sans personne principale ni acte en photo) ; `drift` (valeurs au début et à la fin, continuité, sens alterné) ; FaceFrame suit `drift`.
- [ ] **Step 2:** Échecs attendus.
- [ ] **Step 3:** Implémenter.
- [ ] **Step 4:** Suites vertes.
- [ ] **Step 5:** Commit `Mouvement continu et doux, clic réservé aux moments clés`.

### Task 11: Dessins dans la direction artistique

**Files:**
- Modify: `ideo/illustration.py`, `render/src/scenes/Illustration.tsx`
- Test: `tests/test_illustration.py`, `render/src/scenes/illustration.test.ts`

**Interfaces:**
- Produces:
  - `STYLES["trait"]` (exact) : `sober documentary storyboard sketch, thin warm off-white chalk lines on a deep navy black background, minimal, editorial, muted, a single small warm orange light as the only color accent, generous dark empty space, no shading, no gradients, no text, no letters, no numbers`.
  - `key(prompt, style)` inclut le texte du style : sha256 de `f"{style}|{STYLES[style]}|{prompt}"` (un changement de consigne régénère).
  - Après une génération `trait` réussie : luminance moyenne mesurée avec ffmpeg (`signalstats`, YAVG) ; si elle dépasse 0,45 (sur 1), l'image est inversée (`negate`) à la place du fichier. Échec de mesure : image gardée telle quelle.
  - Rendu `trait` : `filter: grayscale(1) contrast(1.1)` puis `mix-blend-mode: screen` sur fond `#0d0f12`, pour que le fond se fonde dans celui de la vidéo et que le trait reste blanc cassé.
- [ ] **Step 1: Tests qui échouent** : `key` change quand `STYLES` change (monkeypatch) ; inversion appelée si YAVG > 0,45, pas sinon, image gardée si ffmpeg échoue (sous-processus simulé) ; rendu `trait` porte le filtre et le mode de fusion.
- [ ] **Step 2:** Échecs attendus.
- [ ] **Step 3:** Implémenter.
- [ ] **Step 4:** Suites vertes.
- [ ] **Step 5:** Commit `Dessins au trait dans la direction artistique de la vidéo`.
