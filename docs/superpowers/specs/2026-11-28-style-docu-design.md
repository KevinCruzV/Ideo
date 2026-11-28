# Style documentaire : conception

Date : 28/11/2026. Décidé avec Kevin après étude de trois documentaires YouTube (enquête de presse, enquête tech, vulgarisation politique) et quatre séries de maquettes.

## But

Remplacer le papier découpé par un style de vrai documentaire, sobre et épuré, qui ne fait pas « TikTok IA ». Le papier, la mascotte et les dessins disparaissent.

## Principes

1. **Images réelles d'abord.** Photo de la personne, du lieu ou de l'objet dès qu'elle existe, en plein cadre.
2. **Texte réduit.** Pas de gros titres sur chaque scène : bandeau de nom, date, source, chiffre clé.
3. **Une seule couleur d'accent, et seulement pour désigner.** Cadre autour d'un visage, étiquette du nom, surlignage d'un mot, d'une ligne ou d'un chiffre. Au plus un élément rouge par scène.
4. **Sources visibles.** Quand un chiffre vient de quelqu'un, la scène l'écrit (« Selon … »).
5. **Reconstitution seulement quand le contexte le demande.** Un moment sans photo, au plus 4 par vidéo, jamais deux de suite, et seulement si la machine le permet.

## Jetons

| Rôle | Valeur | Raison |
|---|---|---|
| Fond | `#0d0f12` | Noir neutre, laisse les photos porter l'écran |
| Texte | `#ece8e1` | Blanc cassé, plus doux qu'un blanc pur (15,7:1 sur le fond) |
| Secondaire | `#9a9ea6` | Dates, rôles, sources (7,1:1) |
| Accent | `#c9533f` | Rouge brique atténué ; texte posé dessus : 28 px au moins (3,6:1) |
| Panneau | `#1a1d22` | Bulles de message, citations |

Polices : Unbounded (titres, noms, chiffres), Bricolage Grotesque (tout le reste). Déjà dans le projet. Pas de monospace, pas de capitales espacées hors noms propres.

Photos : désaturées (`saturate(.45)`), légère hausse de contraste, grain par-dessus, dégradé vers le fond en bas pour les sous-titres. Avancée lente pendant la scène (8 %).

Pas de grille, pas de lueur, pas de point coloré, pas de transition décorative : coupes franches.

## Sous-titres

Phrases discrètes : deux lignes au plus, Bricolage 600, 46 px, centrées, sans étiquette ni mot surligné. Un groupe = une phrase ou un morceau de phrase de 64 caractères au plus.

## Scènes

| Type | Rendu docu |
|---|---|
| `image`, `artwork` | Photo plein cadre, légende grise en bas à gauche |
| `person-card` avec photo | Photo sur les deux tiers hauts, nom en Unbounded capitales, rôle en gris ; cadre et étiquette rouges sur le visage (plan 2) |
| `person-card` sans photo | Nom et rôle seuls, sans portrait dessiné |
| `key-title` | Titre sobre, mot `accent` surligné en rouge |
| `stamp` | Phrase clé, surlignée en rouge |
| `quote` | Bulle de message sur panneau, auteur en gris dessous |
| `fact-chips`, `stack-list`, `icon-grid` | Liste sobre séparée de filets, sans icône |
| `counter` | Grand chiffre, libellé dessous |
| `versus` | Deux blocs empilés séparés d'un filet |
| `timeline` | Ligne verticale fine, points creux, libellés à droite |
| `shape-diagram` | Barres fines blanches, la plus grande cadrée en rouge |
| `object-state` | États empilés, du premier au dernier |
| `map` | Terres gris foncé, frontières grises, lieux cités cadrés en rouge |
| `mascot` | La question seule, en grand, sur fond noir |
| `body` | Reconstitution de la posture (plan 3), sinon posture et repères en texte |
| `reconstitution` (nouveau, plan 3) | Image générée en argile grise, mention « Reconstitution » sur le bord |

Les champs `picto`, `left_picto`, `right_picto`, `pose` (mascotte), `paper` et `mood` restent acceptés par `check` pour que les anciens plans passent, mais ne changent plus le rendu. Le guide ne les propose plus.

## Couverture

Photo de la personne citée si elle existe, sinon reconstitution (plan 3), sinon fond noir. Titre en Unbounded dans la zone 3:4 de la grille du profil, mot clé surligné en rouge. Marque « ideo » petite et grise.

## Reconstitutions (plan 3)

- Capacité vérifiée par `prepare` : Mac Apple Silicon, 24 Go de mémoire au moins, modèle présent, `config.json` ne les coupe pas. Le résultat est écrit dans le dossier de la vidéo et lu par le skill avant le plan.
- Si la machine le permet, le skill demande « avec ou sans reconstitutions ? » au moment du choix de la musique ; sinon il n'en parle pas. Sans reconstitution, le plan n'en contient aucune.
- Génération locale (mflux, FLUX.1 schnell 4 bits), une image à la fois, avant le rendu, environ 30 s chacune.
- `check` refuse : plus de 4, deux d'affilée, une personne connue, un chiffre.
- Image ratée deux fois : la scène passe en écran texte.

## Découpage

1. **Habillage docu** : jetons, chrome, sous-titres, toutes les scènes existantes, couverture, guide. Fin du papier, de la mascotte et des dessins.
2. **Visages et cadre rouge** : détection du visage à `ideo photo`, cadre et étiquette sur `person-card` et `image`.
3. **Reconstitutions** : capacité, génération, nouvelle scène, `body`, couverture, règles du plan.

## Retours du 28/11 après l'essai Guéant (plans 2 et 3 élargis)

Déjà fait sur la branche : clic façon appareil photo (rafale de 3 zooms, flash blanc, bruit d'obturateur), apparitions sans fondu, pauses de 0,3 s, passages `tension`, lieux en cadre horizontal à liseré rouge, écrans texte en haut et plus gros, `source`, date en gros sur les photos, carton d'acte sur photo, schéma d'enquête `board`, pas de sous-titres pendant une citation.

Reste à faire :

1. **Illustrations générées** (remplace la section Reconstitutions) : deux styles produits sur le Mac par FLUX schnell 4 bits (mflux), une image fixe, non animée, plein cadre :
   - `argile` : reconstitution (personnages en argile grise sans visage, pièce sombre, lampe orange), mention « Reconstitution » sur le bord ;
   - `trait` : dessin explicatif au trait blanc sur fond noir, façon vulgarisation tech.
   Environ une illustration pour trois écrans texte (8 à 12 par vidéo), jamais deux de suite, aucune personne connue ni aucun chiffre dans la consigne. Étiquette rouge facultative (« Le créateur »). Capacité : Apple Silicon, 24 Go de mémoire au moins, mflux et le modèle présents, réglage `illustrations` du `config.json` pas à `false`. Le skill pose la question « avec ou sans illustrations ? » seulement si la machine le permet. Image ratée deux fois : l'étiquette s'affiche en grand sur fond noir.
2. **Visages** : détection du visage sur les portraits (Vision d'Apple), cadre rouge autour du visage, étiquette rouge sous le cadre avec le nom en gras et le rôle ; les clics zooment vers le visage.
3. **Portrait John Doe** : personne anonyme ou sans photo (`person-card` sans photo, nœud de `board` marqué personne sans photo trouvée) : silhouette grise sur toise de fiche de police, plaque avec le nom ou « Inconnu ».
4. **Photos** : traitement commun plus contrasté (gris à 65 %, contraste 1,08, luminosité 0,82, grain) ; les scènes `image` alternent cadre horizontal et plein cadre.
