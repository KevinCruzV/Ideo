# Ideo

Plugin Claude Code qui transforme une vidéo YouTube en vidéo verticale courte (1080x1920) qui l'explique : voix off, photos et textes sur fond sombre dans un style documentaire sobre, sous-titres karaoké, et les vraies voix de la source sur les citations.

Une seule vidéo par défaut (1 min 05 à 5 min : TikTok ne rémunère que les vidéos de plus d'une minute). Plusieurs parties seulement si le contenu dépasse 5 minutes.

## Installation

Sur un Mac Apple Silicon, clone le dépôt dans `~/Desktop/ideo`, puis :

```sh
claude --plugin-dir ~/Desktop/ideo
```

Dans la session, lance `/ideo:setup`. Il vérifie et installe ffmpeg, Python, les dépendances, Remotion et le modèle de transcription, puis lance les tests.

Pour les illustrations générées en local, lance `ideo setup-images` (environ 12 Go de modèle ; Mac Apple Silicon avec 24 Go de mémoire). Sans cela, le skill ne propose pas d'illustrations.

## Utilisation

Donne une URL YouTube ("fais un short de https://youtu.be/...") ou lance `/ideo:ideo <url>`. Claude prépare la transcription, écrit le plan, te donne le chemin de `plan.md` à relire, puis rend la vidéo après ton accord. Pour aller plus loin sur un point : "approfondis ce point".

Conseil : lance la session avec le modèle le moins cher (`/model haiku`), Sonnet si le résultat ne suffit pas.

## La voix

Chaque vidéo sort d'abord en brouillon, avec une voix gratuite : la voix locale, ou la voix en ligne si elle manque. Quand la vidéo te convient, dis « version finale » : ideo lance `finale`, puis refait seulement la voix et le rendu avec la voix choisie dans `config.json` (`engine`), ElevenLabs par défaut quand une clé existe. Seule la version finale consomme des caractères ElevenLabs.

ElevenLabs utilise la voix « Jessica » (réglages : stabilité 0,45, style 0,30, vitesse 1,0). Les caractères d'une version finale sont affichés par `prepare`, `cost`, `check`, `finale` et `produce` : le compte gratuit en donne environ 10 000 par mois, soit 3 à 4 vidéos finales de 2 à 3 minutes, sans droit d'usage commercial. Si ElevenLabs échoue (quota, réseau), ideo passe sur la voix locale.

Sans clé, sur un Mac Apple Silicon, ideo utilise une voix locale, gratuite et sans internet une fois installée (environ 4,5 Go). Si elle manque, le skill le dit et l'installe tout seul pendant qu'il écrit le plan ; en cas d'échec ou sur un autre Mac, il utilise une voix en ligne. Chaque phrase produite est réécoutée automatiquement et refaite si elle ne correspond pas au texte.

Clé ElevenLabs : lance `.venv/bin/python -m ideo.cle`, colle la clé (elle ne s'affiche pas). Elle va dans `.env` (variable `ELEVENLABS_API_KEY`), ignoré par git, donc à refaire une fois sur chaque Mac après `git pull`. `.env.example` et `config.example.json` montrent les champs attendus.

Réglages facultatifs dans `config.json` à la racine (fichier ignoré par git) : `engine` (`elevenlabs`, `kyutai` ou `edge`), `elevenlabs_voice_id`, `elevenlabs_stability`, `elevenlabs_style`, `elevenlabs_speed`, `kyutai_voice`, `voices`, `rate`, `entretien_auto`, `entretien_seuil`.

## Instagram

Quand une vidéo finie dure plus que `instagram_max_seconds` (dans `config.json`, durée maximale d'un Reel, en secondes), le `produce` de la version finale sort aussi des Reels : `out/instagram-1.mp4`, `out/instagram-2.mp4` et, si deux parties dépasseraient la limite, `out/instagram-3.mp4`, avec leurs couvertures `instagram-cover-N.png`. ideo prend le plus petit nombre de parties qui tiennent toutes sous la limite (jusqu'à 4). Les coupes tombent entre deux scènes, après une fin de phrase, et donnent des parties aussi égales que possible. La voix, la musique et les images viennent du rendu TikTok : aucun crédit ElevenLabs en plus. Chaque Reel qui a une suite finit sur une couverture « Suite dans la partie N » posée sur la première photo de la partie suivante (sinon son premier dessin, sinon fond noir), la dernière sur « Abonnez-vous » seul, sans titre tapé à la machine. Une série TikTok en plusieurs parties finit sur un écran noir « Suite partie N » avec « Abonnez-vous » en dessous. Chaque partie à partir de la 2 ouvre sur un court rappel fait des images et de la voix déjà rendues (l'accroche, ou sa première phrase si elle est longue, puis la dernière scène de la partie d'avant), puis la suite, sans couverture au milieu. Dès la partie 2, le titre de l'accroche porte le numéro de la partie (« Partie 2 », « Partie 3 »). Les coupes comptent ce rappel dans la durée de chaque partie. Toutes portent la signature `@ide_videos`. Pour un job déjà rendu : `python -m ideo instagram <job>`. Une vidéo plus courte que la limite sort en un seul Reel `out/instagram-1.mp4`, identique à la vidéo TikTok mais signé `@ide_videos`. Sans `instagram_max_seconds`, rien n'est coupé.

## Le skill se relit, se contrôle et apprend

- Avant le rendu, `check` refuse les erreurs et signale des points à relire (année sans date à l'écran, rythme haché, scène trop chargée) que le modèle corrige en un passage.
- Juste après chaque rendu (TikTok et Instagram), ideo cherche les images isolées qui ne ressemblent à aucune de leurs voisines : Chrome en rate parfois une au hasard (rectangle noir, page vide). Il refait ces images une à une et remplace celles qui sortent cette fois comme leurs voisines. Un flash voulu ressort identique et reste. Compter environ une minute de plus par rendu.
- Après le rendu, un contrôle automatique écrit `out/qc.md` (silences, scènes figées, sous-titres, volume, durée).
- Tes remarques sur une vidéo deviennent des leçons dans `skills/ideo/references/lecons.md`, relues à chaque vidéo. Une faute qui revient sur deux vidéos devient une leçon toute seule.
- Les défauts que seul du code peut corriger s'accumulent dans `retours.md`.
- Toutes les 5 vidéos environ, le skill lance lui-même `/ideo:entretien` en arrière-plan, sur un modèle plus capable : il corrige les défauts accumulés, range les leçons. Il ne garde ses changements que si tous les tests passent, et ne pousse jamais sur GitHub.

Pour récupérer les améliorations sur un autre Mac : `git pull`. Pour partager celles faites sur ce Mac : `git push` (leçons, retours et entretiens sont des fichiers du dépôt).

## Où sont les fichiers

Tout est dans `jobs/<id de la vidéo>/` :

- `plan.json` : le plan (tu peux modifier `hook` et `say` à la main, puis redemander le rendu)
- `plan.md` : le plan lisible, à relire avant le rendu
- `out/video.mp4` (ou `out/partie-01.mp4`, ...) : la vidéo
- `out/cover.png` (ou `out/cover-01.png`, ...) : la couverture (titre sur la photo de la personne principale, ou sur fond noir), à choisir comme couverture au moment de publier
- `out/sources.md` : les liens minutés vers les passages de la source
- `out/description.txt` : la description à publier
- `logs/progress.log` : le début, la fin et la durée de chaque étape. `python -m ideo suivi <job>` dit l'étape en cours, son avancement (images rendues pour le rendu) et signale un blocage. Une commande muette pendant 10 minutes est arrêtée et l'étape échoue avec un message clair.

## Coût

Claude lit le guide, les leçons et la transcription compacte une fois, écrit le plan une fois, puis corrige les points à relire. Le téléchargement, la transcription, la voix, le montage, le rendu et le contrôle tournent en local et ne consomment aucun crédit. L'entretien automatique, lui, consomme des crédits sur un modèle plus capable, environ une fois toutes les 5 vidéos.
