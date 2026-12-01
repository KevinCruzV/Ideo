# Extraits vidéo de la source (scène `archive`)

## Pourquoi

Les TikTok d'ideo montrent des photos, des écrans texte et quelques illustrations générées. Depuis le 1er décembre, une illustration pour six scènes au plus, à cause de l'étiquette IA de TikTok. De vraies images animées tirées de la vidéo YouTube source donnent plus de vrai à l'écran, sans IA et sans crédit ElevenLabs en plus. Les vidéos sont privées : pas de contrainte de licence.

## Objectifs

- Une nouvelle scène `archive` : 3 à 6 s d'un extrait de la vidéo source, muet, sous la voix off.
- Opus choisit le moment d'après les horodatages de `transcript_compact.md`, sans voir la vidéo.
- L'outil écarte tout seul les plans où un visage prend beaucoup de place (présentateur face caméra) et répond « trouvé » ou « aucun », comme `ideo photo` et `ideo image`.

## Hors champ

- Archives prises ailleurs que dans la vidéo source (YouTube, Internet Archive) : plus tard.
- Planche d'images qu'Opus regarde pour confirmer (option C écartée).
- Son de l'extrait : toujours coupé.

## Ce qui serait un échec

- Un youtubeur qui parle face caméra à l'écran.
- Télécharger toute la vidéo source en haute définition à chaque job.
- Une lecture de fichier en plus pour Opus, ou une question de plus à Kevin.
- Un rendu Remotion nettement plus lent ou qui saccade.

## Façons envisagées

- **A. Tri automatique (choisie).** Fenêtre de ±15 s téléchargée autour du moment, images testées par la détection de visages déjà présente, meilleur passage de 4 à 6 s gardé. Aucun coût pour Opus.
- B. Coupe à l'aveugle sur l'horodatage : trop souvent le présentateur à l'écran.
- C. A, plus une planche de 6 images relue par Opus : plus sûr, mais ~1 500 tokens et une lecture par extrait, contre la règle « lis peu » du skill.

## Conception

### Commande `ideo archive`

`ideo archive JOB "0:35 fridge" "16:39 lidar sensor" …` : une seule commande pour tous les moments, comme `ideo image`. Chaque argument est un horodatage `m:ss` ou `h:mm:ss` suivi d'une étiquette courte (2 à 4 mots, sert de clé, comme `query` pour `image`).

Pour chaque moment :

1. Télécharge la fenêtre `[t-15 s, t+15 s]` (bornée au début et à la fin de la vidéo) avec `yt-dlp --download-sections "*début-fin"`, vidéo seule, 1080p au plus (`-f "bv*[height<=1080][vcodec^=avc1]/bv*[height<=1080]"`, réencodage ffmpeg en H.264 si besoin). Les segments SponsorBlock de `info.json` (`skip`) sont exclus de la fenêtre.
2. Extrait une image toutes les 0,5 s avec ffmpeg, **recadrée sur la bande visible** : la bande verticale 9:16 centrée de l'image (environ 32 % de la largeur d'une source 16:9), puisque l'extrait s'affiche en plein écran. Chaque bande passe dans Vision via `face._boxes` (pas `face.detect`, qui renvoie `None` quand deux visages ont une taille proche). Une image est « mauvaise » si un visage couvre plus de 4 % de la bande (seuil à régler sur les vrais jobs) ; elle est aussi mauvaise si la bande est presque unie (écran noir, fondu, carton titre) : écart-type de luminance faible. Un présentateur assis sur le côté, hors de la bande, ne compte donc pas.
3. Cherche la plus longue suite de bonnes images, la plus proche de `t`. Si elle dure 4 s ou plus, coupe 4 à 6 s au milieu ; sinon répond `OK archive : « <étiquette> » : aucun plan sans visage`.
4. Écrit `archive-<slug>.mp4` (muet, déjà recadré en 1080×1920 sur la bande centrale, H.264, `-an`) et `archive-<slug>.json` (`{label, at, start, end, kind: "archive"}`) dans le dossier du job, et répond `OK archive : « <étiquette> » : 5,2 s trouvées à 0:41`. Le recadrage est fait une fois par ffmpeg : Remotion lit une vidéo déjà verticale, plus légère à rendre.

La clé du cache est l'étiquette et l'horodatage : rien n'est retéléchargé si l'extrait existe déjà pour ce couple. La vidéo source complète n'est jamais téléchargée.

### Plan et `check`

- Nouveau type de scène dans `scene_schema.py` : `"archive": {"required": {"label": TEXT}, "optional": {"caption": TEXT}, "el": ("caption",)}`. `label` reprend exactement l'étiquette passée à `ideo archive`.
- `check` refuse une scène `archive` dont l'extrait n'existe pas dans le job, deux scènes `archive` de suite, plus de deux par acte, et deux fois la même étiquette. Un acte va d'une scène `"break": true` à la suivante, comme pour la règle « 1 ou 2 photos par acte » du guide.
- Un extrait ne sert ni d'image de couverture, ni de carte de chapitre, ni de scène d'ouverture (`_bookend_photos`, `_opening_picture`, `actPhoto` ne le prennent pas). La scène 1 reste une vraie photo.
- Le guide (section 5) gagne une ligne pour le type `archive` et un paragraphe à côté de « Photos de lieux et d'objets » : quand l'utiliser (montrer la chose dont la source parle, un objet, un lieu, une démonstration), la commande à lancer avant d'écrire le plan, et la règle « aucun plan sans visage = pas de scène ».
- `SKILL.md` étape 2 : ajouter `ideo archive` à côté de `ideo image`, dans la même phrase, sans nouvelle étape.

### Timeline

À côté de `_stage_photo`, `timeline.py` copie les `archive-*.mp4` utilisés dans le dossier de la partie et remplace `label` par `video: "archive-<slug>.mp4"` et `clip_seconds` (durée réelle de l'extrait), comme `_with_photo` le fait pour `image`.

### Rendu Remotion

Nouvelle scène `Archive` dans `render/src/docu`, en plein écran, calquée sur `Photo.tsx` : même `PHOTO_FILTER`, mêmes dégradés, avec `<OffthreadVideo muted>` au lieu de `<Img>`. Le zoom lent est plus faible que pour les photos (au plus 1,04), car l'image est déjà agrandie environ 1,5 fois par le recadrage. Une étiquette rouge en haut à gauche : `caption` si elle existe, sinon « ARCHIVE ».

Si la scène dure plus longtemps que l'extrait, la vidéo ralentit (`playbackRate = clip_seconds / durée de la scène`, jamais sous 0,6) ; au-delà, elle se fige sur sa dernière image.

### Coût

Aucun crédit ElevenLabs. Pour Opus : une commande et une ligne de réponse par moment, comme `ideo image`. Pour la machine : ~30 s de vidéo 1080p par moment (une dizaine de Mo) et quelques secondes de Vision.

## Décisions prises en route

- Affichage en plein écran vertical, choisi par Kevin le 01/12 plutôt qu'un cadre horizontal ou un fond flou. D'où le 1080p et le tri des visages sur la bande visible seulement.
- Définition d'un acte et exclusion de la couverture : choix de Claude, à corriger si besoin.

## Laissé au constructeur

- Le seuil exact de taille de visage et de luminance, réglé sur deux ou trois jobs existants (`zWL45OceZcY`, `tiB3XBScn90`).
- Le nom du slug (même logique que `photo-*`).
- Les tests : `scene_schema`, `check`, choix de la plus longue suite de bonnes images (sur une liste de booléens, sans vraie vidéo), et un test Remotion du calcul de `playbackRate`.
