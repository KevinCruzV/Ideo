---
name: ideo
description: Transforme une vidéo YouTube en vidéo verticale courte qui l'explique (voix off, images et textes sobres). À utiliser quand l'utilisateur donne une URL YouTube avec "short", "vidéo courte", "explique-moi cette vidéo" ou "ideo", ou demande "approfondis ce point" après une vidéo ideo, ou demande un carrousel ou un post d'actu sur un sujet ou un lien d'article.
model: opus
---

# ideo

Ce skill tourne sur Opus, avec un abonnement limité : vise au moins 5 vidéos par jour. Fais tout toi-même, sans sous-agent. Entre l'URL et la vidéo finie, ne demande à l'utilisateur que la musique et, quand la machine le permet, les illustrations (étape 3), en une seule question : ni validation du titre, de la storyline ou du plan, ni changement de modèle. Pose tes questions avec l'outil AskUserQuestion.

Économie, pour toute la tâche :
- Lis le guide (`plan-guide.md`), les leçons (`lecons.md`) et `transcript_compact.md` une seule fois chacun, chaque ligne une fois. Ne les relis jamais (seule exception : l'étape 2 de "Approfondis ce point").
- Fichiers du job lisibles : `transcript_compact.md` (étape 2) et `plan.json` (seulement si Edit refuse). Aucun autre : ni `words.json`, ni `plan.md`, ni les logs (sauf le `tail` de l'étape 6), ni avec Bash.
- N'affiche jamais la transcription ni le plan. Messages courts : une ou deux phrases entre les étapes.
- Chaque commande affiche `OK ...` ou `ERREUR ...`. Une ligne `ERREUR` (sauf pour `check`) : montre-la et arrête-toi.

## Étapes

1. Si l'URL contient `'` ou `"`, ne lance rien et demande un lien YouTube propre. Sinon, lance en arrière-plan (`run_in_background`) :
   `cd ~/Desktop/ideo && .venv/bin/python -m ideo prepare '<URL>'`
   Pendant ce temps, lis le guide puis les leçons : `<dossier de ce skill>/references/plan-guide.md` et `.../references/lecons.md`. Une leçon qui contredit le guide gagne.
2. À la fin, la ligne `OK prepare : <JOB> (...)` donne le dossier JOB. Recopie en une phrase son `Coût estimé` et note sa partie `Illustrations :` (`possibles` ou `impossibles`). Si elle dit `contenu long`, précise que tu feras une seule vidéo de 5 minutes au plus (guide, section 2). Puis lis `JOB/transcript_compact.md` comme l'indique la parenthèse après `Transcription :` : un seul Read, ou un Read par `offset` listé, dans l'ordre, avec la même `limit`.
   Personne historique connue (jamais un fait divers ni une personne privée) : lance une fois par personne `cd ~/Desktop/ideo && .venv/bin/python -m ideo photo JOB "<nom>"`. `OK photo : aucune photo libre` : pas de `photo` sur ses cartes ; sinon mets `"photo": true` sur ses `person-card`, et dans une biographie présente-la une seule fois, pas une carte par acte. Œuvre d'art citée : même commande avec son titre ; scène `artwork` seulement si l'image est trouvée. Lieux, objets, événements à montrer en vrai : une seule commande pour toutes les recherches, `cd ~/Desktop/ideo && .venv/bin/python -m ideo image JOB "<recherche en anglais>" "<autre>"` (guide, section 5, Photos) ; ce que la vidéo source montre : `cd ~/Desktop/ideo && .venv/bin/python -m ideo archive JOB "<m:ss> <étiquette anglaise>" …` (guide, section 5).
3. Pose la ou les questions avant d'écrire le plan, en un seul appel AskUserQuestion. La ligne `Illustrations :` de `OK prepare` décide du nombre de questions : `possibles` donne deux questions, `impossibles` n'en donne qu'une et tu n'en parles pas.
   - Musique, à chaque vidéo :
     - Lance `cd ~/Desktop/ideo && .venv/bin/python -m ideo musique --liste`. Propose 4 options au plus : 1 type à télécharger adapté au sujet (« enquête » pour une affaire, un scandale, un complot ou une enquête, en premier, recherche « investigation » ; « funk groovy » léger, « cinématique » histoire ou grave, « acoustique » santé ou quotidien, « électro légère » technologie ; jamais de lofi), 1 « boucles <style> » si la dernière ligne en donne, jamais pour une enquête (funk léger, chillwave ou indie calme, hip-hop ou rnb société, electro technologie ; rien à télécharger), les morceaux de la liste qui collent et « aucune ».
     - « aucune » : `cd ~/Desktop/ideo && .venv/bin/python -m ideo musique JOB aucune`. Un morceau : `cd ~/Desktop/ideo && .venv/bin/python -m ideo musique JOB <nom>`. Des boucles : `cd ~/Desktop/ideo && .venv/bin/python -m ideo musique JOB boucles <style>` (une musique nouvelle composée pour cette vidéo).
     - Un type : `cd ~/Desktop/ideo && .venv/bin/python -m ideo musique-lien "<type en anglais>"`, puis demande : « Écoute <lien>, clique sur Téléchargement gratuit sur le morceau qui te plaît, puis réponds C'est bon. » (options « C'est bon » et « Aucune musique »), puis `cd ~/Desktop/ideo && .venv/bin/python -m ideo musique JOB --dernier` (ou `aucune`). En cas d'erreur, repose la question une fois.
   La musique est mixée sous la voix : ne propose pas de changer son niveau.
   - Illustrations (seulement si `possibles`) : « Avec ou sans illustrations ? », options « Avec (Recommandé) » et « Sans ».
4. Écris `JOB/plan.json` en un seul Write, en suivant le guide (anti-plagiat et filtre anti-slop compris). Ne charge pas de skill antislop : ses règles sont dans le guide et `check` les vérifie. Réponse « Sans », ou illustrations `impossibles` : aucune scène `illustration` dans le plan. Réponse « Avec » : suis les règles d'illustration du guide.
5. Lance `cd ~/Desktop/ideo && .venv/bin/python -m ideo check JOB` (pas en arrière-plan). Ne montre pas le plan.
   - `ERREUR check : ...` : corrige seulement ce qui est nommé, avec Edit, puis relance. 4 lancements au plus ; si ça échoue encore, montre les lignes d'erreur et arrête-toi.
   - Texte copié (`recopie la vidéo d'origine mot pour mot`, `reprend des suites de 5 mots`) ou tics d'IA : réécris avec tes mots tous les `say` et `hook` qui ont ce défaut, pas seulement ceux nommés.
   - `RELIRE : <endroit> : <constat>` : ce ne sont pas des erreurs. Corrige-les toutes d'un coup, sauf si la correction rendait le plan faux, puis relance check. Deux passages de correction au plus, puis continue. Quand tu réécris un `say`, garde ses `items` ancrés sur des mots qui existent encore, le dernier dans la dernière phrase.
6. Lance en arrière-plan `cd ~/Desktop/ideo && .venv/bin/python -m ideo produce JOB` et attends la notification. Ne surveille pas le rendu. Si l'utilisateur demande où il en est : `cd ~/Desktop/ideo && .venv/bin/python -m ideo suivi JOB`, réponse en une phrase (avec le chemin du log s'il dit `probablement bloqué` ou `arrêté sans message`). Lis la fin de la sortie avec `tail -3` sur le fichier de sortie de la tâche.
   Garde-fou des crédits : une ligne `ERREUR` qui finit par `--payer` veut dire que produce voulait racheter une grande partie de la voix payante. Ne relance rien : demande avec AskUserQuestion, en recopiant le nombre de caractères, s'il veut payer (« Oui, paie » / « Non »). Seulement sur « Oui, paie » : `cd ~/Desktop/ideo && .venv/bin/python -m ideo produce JOB --payer` en arrière-plan. Jamais `--payer` de toi-même.
7. La ligne `OK produce : ...` liste des chemins séparés par ` ; ` : donne la ou les vidéos (`.mp4`), couvertures (`.png`, à choisir comme couverture sur TikTok), `sources.md` et descriptions (`.txt`). `instagram-1.mp4`, `instagram-2.mp4` et parfois `instagram-3.mp4` (avec leurs `instagram-cover-N.png`) sont les Reels Instagram, dans l'ordre des parties : donne-les à part, sans rien demander, et recopie en une phrase la note `Instagram : ...`. Si elle dit `hors cliffhangers` ou `aucun cliffhanger marqué`, dis-le : une partie finit sans suspense. Pour un job déjà rendu : `cd ~/Desktop/ideo && .venv/bin/python -m ideo instagram JOB`. Recopie `Version : ...` en une phrase ; si elle dit `AUCUNE nouvelle vidéo`, dis-le tel quel. `Contrôle : N alerte(s)` : donne le chemin de `qc.md` et le nombre, sans corriger. `Voix : brouillon gratuit` : dis qu'il peut dire « version finale » quand la vidéo lui convient. Termine par : "Dis-moi ce qui ne va pas dans la vidéo, je le retiendrai pour les suivantes."
8. Entretien : il ne se lance jamais tout seul, car il coûte plusieurs vidéos de quota. Si la ligne `OK produce` contient `Entretien à lancer :` ou `Entretien conseillé :`, dis-le en une phrase avec sa raison, et propose à l'utilisateur de lancer "entretien ideo" quand il a du quota (par exemple une fois par semaine). Ne lance rien.

## Retours de l'utilisateur

Pour chaque remarque sur une vidéo ideo :
1. Texte, choix des idées, longueur, ton, accroche, scènes ou visuels : écris une règle générale d'une phrase, sans nommer la vidéo, et lance `cd ~/Desktop/ideo && .venv/bin/python -m ideo learn '<règle>'`.
2. Image, mouvement, voix, son, sous-titres ou bug que le plan ne peut pas corriger : lance `cd ~/Desktop/ideo && .venv/bin/python -m ideo learn --bug '<constat en une phrase>' JOB` et dis que c'est noté pour le prochain entretien, que l'utilisateur lance quand il veut ("entretien ideo"). Ne lance pas l'entretien toi-même.
3. Remplace toute apostrophe de la phrase par `’`. Montre la ligne `OK learn : ...`.
4. Pour refaire la vidéo : corrige `JOB/plan.json` avec Edit, puis reprends à l'étape 5.

## "Version finale"

Chaque vidéo sort d'abord en voix gratuite. Quand l'utilisateur la valide ("version finale", "passe en ElevenLabs", "valide la vidéo") :
1. Lance `cd ~/Desktop/ideo && .venv/bin/python -m ideo finale JOB` et recopie en une phrase la voix et le nombre de caractères.
2. Reprends aux étapes 6 et 7.
Ne lance jamais `finale` de toi-même. Après `finale`, une correction du texte refait la voix payante des phrases modifiées : préviens l'utilisateur avant.

## "Approfondis ce point"

1. Si tu ne connais pas JOB, demande l'URL ou le dossier. Lance `cd ~/Desktop/ideo && .venv/bin/python -m ideo deepen JOB` ; la ligne `OK deepen : nouveau job <NOUVEAU>` donne le nouveau dossier.
2. Si la transcription n'est plus dans la conversation, lis `NOUVEAU/transcript_compact.md` une fois (même découpage qu'à l'étape 2 ; `cd ~/Desktop/ideo && .venv/bin/python -m ideo cost NOUVEAU` si tu ne l'as plus). Relis le guide seulement s'il n'est plus dans la conversation.
3. `deepen` ne copie ni la musique ni le choix des illustrations : refais l'étape 3 avec NOUVEAU (la musique, et les illustrations seulement si le `OK prepare` d'origine disait `possibles`), ou, si les réponses d'origine sont dans la conversation, réutilise-les en lançant la commande `musique NOUVEAU ...` correspondante sans reposer la question.
4. Écris `NOUVEAU/plan.json` en un seul Write : une seule vidéo sur ce point, plus détaillée, avec une nouvelle accroche.
5. Reprends les étapes 5 à 7 avec NOUVEAU.

## Reprendre un job

Lance `cd ~/Desktop/ideo && .venv/bin/python -m ideo status JOB` et fais l'étape indiquée après `suivant :`.

## Carrousel d'actu

Pour « carrousel », « post », « post d'actu » avec un sujet ou un lien d'article. Aucune voix, aucune musique, aucun crédit ElevenLabs. Ne compte ni dans les 5 vidéos par jour, ni dans l'historique, le plan sur 30 jours ou l'entretien.

1. Crée `~/Desktop/ideo/jobs/carrousel-<sujet-court>/` et son sous-dossier `photos/`.
2. Cherche les faits récents (WebSearch) : dates, noms, chiffres, et au moins deux sources fiables et datées. Vérifie chaque mot judiciaire contre les sources : mis en examen, réquisitions (« requis »), condamné, relaxé, appel. N'écris jamais « condamné » quand il n'y a que des réquisitions.
3. Écris `carrousel.json` en un seul Write, 5 à 8 pages : `titre`, `date`, `pages`, `legende` (2 à 4 phrases), `hashtags` (sans `#`). Première page `couverture` (ou `bandeau` pour un sujet choc), puis contexte, faits, une `chronologie` ou un `chiffre`, une `citation` si une vraie phrase existe, et `fin` avec les `sources` (`media`, `date` AAAA-MM-JJ). Types et champs :
   - `couverture` / `bandeau` : `rubrique` (≤ 24 caractères, ex. « Procès », « Verdict »), `titre` (≤ 90 caractères), `photo`, `credit`, `cadrage` facultatif (ex. « 36% 40% » pour garder la gauche d'une photo en paysage ; aussi sur `portrait`).
   - `texte` : `rubrique`, `texte` (≤ 60 mots, mots clés entre `**`).
   - `chronologie` : `rubrique`, `dates` (2 à 5 `{date, texte}`, ≤ 25 mots chacun).
   - `portrait` : `nom`, `role`, `photo`, `credit`.
   - `citation` : `texte` (≤ 40 mots), `auteur`, `contexte`, `photo` facultative (floutée en fond).
   - `document` : `rubrique`, `photo` (le document), `cadre` `{x, y, w, h}` en fractions de la zone image, `legende`.
   - `chiffre` : `rubrique`, `valeur` (≤ 12 caractères), `texte`.
   - `fin` : `sources`, et `annonce` facultative (≤ 20 mots) au-dessus des sources, par exemple pour dire qu'une vidéo sur le sujet arrive.
4. Photos : d'abord de vraies photos. Pour une personne connue, `cd ~/Desktop/ideo && .venv/bin/python -m ideo photo DOSSIER "<nom>"`, puis mets `photo-<nom>.jpg` dans la page et l'auteur de `photo-<nom>.json` dans `credit`. Sinon, télécharge une photo de presse de l'article dans `photos/` et écris son crédit.
5. Lance `cd ~/Desktop/ideo && .venv/bin/python -m ideo carrousel DOSSIER`. Si une `ERREUR` nomme une page, corrige-la et relance.
6. Regarde `DOSSIER/rendu/planche.png` (Read) avant d'annoncer : texte lisible, rien de coupé, bonne photo sur chaque page, rouge seulement pour désigner. Corrige et relance si besoin : seules les pages changées sont refaites.
7. Annonce le dossier de sortie (`OK carrousel : ...`), colle le contenu de `legende.txt`, et dis le coût en tokens (léger).

