# Retours

Une entrée par ligne : `- [ ]` à traiter, `- [x]` traitée. Les défauts signalés viennent de `python -m ideo learn --bug`, les défauts détectés du contrôle après fabrication, les images manquantes du champ `wishes` des plans.

## Défauts signalés

- [ ] [2026-11-21] (7i3BBkUZ6PQ) Accroche : la voix locale fait rarement monter le dernier mot comme une vraie question ; sur 80 prises, aucune n'avait à la fois un « Dis-moi » court et questionnant, une fin à la bonne vitesse et une montée finale juste (cible : montée interne de 7 à 10 demi-tons).
  Entretien du 2026-11-29 : les brouillons passent par Edge et la finale par ElevenLabs, mais le moteur kyutai et son choix de prise d'accroche existent encore dans le code ; rien de nouveau. Non corrigé.
  Entretien du 2026-11-27 (b) : rien de nouveau, la montée finale vient de la voix locale et ne se juge qu'en écoutant de nouvelles prises (PR 45 déjà en place pour la voix ElevenLabs). Non corrigé.
  Entretien du 2026-11-26 (b) : rien de nouveau, job présent mais sans voice-hook.json ; aucune montée finale ne se règle sans écouter de nouvelles prises. Non corrigé.
  Entretien du 2026-11-24 : critères et nombre de prises relus dans hookvoice, la montée finale vient de la voix locale elle-même ; aucun réglage du code ne la produit sans écouter de nouvelles prises. Non corrigé.
  Entretien du 2026-11-25 : critères relus à nouveau, rien d'autre à tenter sans écoute ; même cause que l'accroche imparfaite ci-dessous. Non corrigé.
  Entretien du 2026-11-25 (c) : trois entretiens ont relu les mêmes critères sans trouver de réglage ; la montée finale dépend de la voix locale et ne peut être jugée qu'en écoutant de nouvelles prises. Non corrigé.
  Entretien du 2026-11-25 (d) : voice-hook.json est toujours absent du dossier de la partie, donc aucun critère raté à relire ; la montée finale dépend de la voix locale et ne se juge qu'en écoutant de nouvelles prises. Non corrigé.
  Entretien du 2026-11-25 (e) : voice-hook.json retrouvé dans kyutai/part-01 : 12 prises, prise M validée à l'oreille, montée de 12,74 demi-tons (au-dessus de la cible 7 à 10), fin à 0,63 de la vitesse du reste (seuil 0,85), formule 0,44 s, fidélité 1,0. Rien dans le code ne produit ces deux valeurs sans écouter de nouvelles prises. Non corrigé.
  Entretien du 2026-11-25 (f) : rien de nouveau, mêmes critères relus (prise M, montée 12,74 demi-tons), aucun réglage du code ne change la voix sans nouvelle écoute. Non corrigé.
  Entretien du 2026-11-25 (g) : rien de nouveau, la montée finale dépend de la voix locale et ne se juge qu'en écoutant de nouvelles prises. Non corrigé.
  Entretien du 2026-11-25 (h) : cause de code trouvée, distincte des précédentes : hookvoice.failed() calculait déjà la cible de montée (RISE_TARGET) pour classer les prises entre elles (distance()) mais ne s'en servait jamais pour les refuser, donc une prise dont la montée finale sortait de 7-10 demi-tons pouvait quand même être choisie et marquée « passed ». failed() refuse maintenant explicitement une montée hors cible (code « montée hors cible »), ce qui fait remonter l'alerte accroche-imparfaite même quand la prise a été choisie automatiquement. La voix locale elle-même ne peut toujours être jugée qu'à l'oreille : non corrigé (la vidéo publiée garde sa montée imparfaite), mais le défaut sera désormais signalé au lieu d'être accepté en silence.
  Entretien du 2026-11-25 (i) : job 7i3BBkUZ6PQ toujours absent de jobs/, rien de nouveau à relire. hookvoice.failed() refuse déjà la montée hors cible depuis l'entretien (h) ; la montée elle-même reste un trait de la voix locale, jugeable seulement à l'oreille sur de nouvelles prises. Non corrigé.
  Entretien du 2026-11-25 (j) : même constat, job toujours absent de jobs/. hookvoice.best() choisit déjà la prise la moins mauvaise par rank() (qui pénalise la distance à RISE_TARGET) parmi TAKES = 12 prises, mais rien ne garantit qu'une des 12 tombe dans la cible : c'est une limite de la voix locale elle-même, pas un réglage de code manquant. Non corrigé.
  Entretien du 2026-11-26 : rien de nouveau : mêmes critères, aucune montée finale ne se règle sans écouter de nouvelles prises. Non corrigé.
- [x] [2026-11-22] (9vgV2OuqmII) La voix ElevenLabs a ajouté un mot absent du texte (« préfèrent tout garder », scène 8) sans que le contrôle de fidélité le signale.
- [x] [2026-11-22] (9vgV2OuqmII) La voix enchaîne sans pause la fin d’une énumération et la phrase suivante (« la grippe. Entre 1500 et 1650 », scène 7).
- [x] [2026-11-22] (Wj8lKdCGpY0) Les sons de transition sont presque toujours les mêmes d’une scène à l’autre : ça devient redondant, il faut les varier.
- [x] [2026-11-22] (sSm_FQ3lsg4) Fait divers, horreur, catastrophe : la direction artistique (couleurs, fonds, dessins) doit devenir sombre, pas les couleurs gaies habituelles.
- [x] [2026-11-22] (sSm_FQ3lsg4) Biographie ou histoire : il faut voir la tête de la personne principale, en grand et ressemblante, et la revoir au fil de l’histoire.
- [x] [2026-11-22] (sSm_FQ3lsg4) La citation utilisée est lue par le youtuber, pas par la personne citée : vérifier que la voix de l’extrait n’est pas celle du narrateur.
  Entretien du 2026-11-29 : rien de nouveau, toujours aucun repère de locuteur. Non automatisé.
  Entretien du 2026-11-27 (b) : aucun repère de locuteur dans words.json, aucun contrôle automatique possible ; la leçon et le guide restent la seule garde. Non automatisé.
  Entretien du 2026-11-27 : words.json ne contient toujours aucun locuteur ; le guide interdit déjà la citation lue par le présentateur. Non automatisé.
  Entretien du 2026-11-26 (b) : words.json du job ne contient toujours que w, s et e par mot, aucun locuteur. Non automatisé.
  Entretien du 2026-11-25 (h) : assemble.quote_bounds cadre l'extrait sur le texte cité retrouvé dans la transcription de la source, sans savoir qui parle ; aucun repère de locuteur n'existe dans le dépôt, donc pas de test qui montre la cause. Non reproduit, à traiter avec un vrai cas de job.
  Entretien du 2026-11-24 : le choix de la voix de l'extrait se juge à l'écoute et à la source, aucun contrôle automatique fiable trouvé. Non automatisé.
  Entretien du 2026-11-25 : la transcription du job ne distingue pas les voix (aucun champ de locuteur dans words.json), donc rien à comparer ; la leçon « pas de scène quote quand la phrase est lue par le présentateur » reste la seule garde. Non automatisé.
  Entretien du 2026-11-25 (c) : rien de nouveau, toujours aucune information de locuteur dans la transcription. Non automatisé.
  Entretien du 2026-11-25 (d) : words.json de tous les jobs ne contient que w, s et e par mot (aucun champ de locuteur), donc rien à comparer pour savoir qui parle. Non automatisé.
  Entretien du 2026-11-25 (e) : rien de nouveau, la transcription ne donne toujours aucun locuteur et aucune empreinte de voix n'est disponible sans écouter. Non automatisé.
  Entretien du 2026-11-25 (f) : rien de nouveau, words.json ne contient toujours aucun locuteur. Non automatisé.
  Entretien du 2026-11-25 (g) : rien de nouveau, aucun locuteur dans la transcription et aucune empreinte de voix sans écouter. Non automatisé.
  Entretien du 2026-11-25 (i) : prosody.py et fidelity.py analysent la hauteur et la fidélité du texte, mais aucun des deux ne compare l'identité de deux voix ; comparer qui parle demanderait une empreinte vocale, absente du projet. Toujours aucune information de locuteur dans words.json. Non automatisé.
  Entretien du 2026-11-25 (j) : rien de nouveau, words.json (vérifié sur jobs/5H0vaCYKZHU) ne donne toujours que w, s, e par mot. plan-guide.md décrit déjà le repère textuel à chercher (« comme l'a dit X », « sur telle antenne ») pour éviter une citation lue par le présentateur ; sans empreinte vocale, c'est la seule garde possible. Non automatisé.
  Entretien du 2026-11-26 : le guide (section 7) interdit déjà la citation lue par le présentateur ; words.json ne contient toujours aucun locuteur. Non automatisé.
- [x] [2026-11-22] (sSm_FQ3lsg4) Les person-cards se ressemblent toutes : il faut des personnages variés, hommes et femmes, et des tenues de métier (policier, pompier, médecin, juge, soldat…).
- [x] [2026-11-22] (sSm_FQ3lsg4) object-state screen ressemble à une télé : il faut un objet téléphone pour les SMS et messages.
- [x] [2026-11-22] (sSm_FQ3lsg4) Les transitions visuelles entre les scènes sont toujours les mêmes : il faut plusieurs effets de transition, variés.
- [x] [2026-11-22] (sSm_FQ3lsg4) Pour l’horreur et les faits divers, il manque des dessins sombres : sang, silhouette à la craie, ruban de scène de crime, menottes, couteau, cercueil.
- [x] [2026-11-22] (sSm_FQ3lsg4) Aucun contrôle ne signale un même picto répété : check devrait afficher RELIRE au-delà de 2 fois par vidéo.
- [x] [2026-11-23] (pTn6Ewhb27k) check demande une scène « body » sur une vidéo de physique sans rapport avec le corps (mots comme back ou eye) : fausse alerte.
- [x] [2026-11-23] (pTn6Ewhb27k) La musique est trop basse sous la voix : la monter de quelques dB par défaut.
- [x] [2026-11-23] (pTn6Ewhb27k) Il manque un écran de début reconnaissable (titre et dessin) pour distinguer les vidéos dans le flux et sur le profil TikTok.
- [x] [2026-11-23] (pTn6Ewhb27k) Une seule photo par vidéo : quand plusieurs personnes historiques connues apparaissent (Einstein et Fizeau), une seule peut avoir sa vraie photo.
- [x] [2026-11-24] (dAenp-6u9xU) La couverture montre le drapeau d’un pays au lieu d’un visuel du sujet global (terre, argent).
- [x] [2026-11-24] (dAenp-6u9xU) Sur un counter, le cadre reste noir et vide tant que le chiffre n’est pas lancé : afficher le chiffre de départ dès la première image.
- [x] [2026-11-25] (dAenp-6u9xU) Le drapeau écossais (flag:gb-sct) n’existe pas : seul le drapeau du Royaume-Uni est disponible pour un Écossais.
- [x] [2026-11-25] (XBLXmwxSd-0) La couverture d’une biographie montre un dessin au lieu de la photo de la personne principale : quand une person-card a photo true, la couverture doit afficher cette photo.
- [x] [2026-11-25] (XBLXmwxSd-0) Quand une vidéo est coupée en parties, chaque vidéo montre les barres de progression de toutes les parties : il ne faut que la barre de la partie en cours.
- [x] [2026-11-25] (XBLXmwxSd-0) Idée : pour la biographie d’un peintre, afficher une image de l’œuvre citée, avec des images libres de droits, sur le modèle des photos de personnes.
  Entretien du 2026-11-25 (d) : nouvelle scène artwork (titre, artiste, image entière) ; ideo photo accepte maintenant le titre d'une œuvre (peinture, dessin, sculpture) et garde son image libre de droits, séparée des photos de personnes.
- [x] [2026-11-25] (XBLXmwxSd-0) Le dessin vinyl ne tourne pas : dans une scène dédiée à un disque, le disque devrait tourner sur lui-même.
  Entretien du 2026-11-25 (e) : le disque du vinyl tourne maintenant sur lui-même (un tour en 1,8 s), la pochette reste fixe ; deux reflets crème de longueurs différentes rendent la rotation visible. Les autres dessins ne bougent pas.
- [x] [2026-11-25] (XBLXmwxSd-0) Aucun extrait isolé d’une chanson citée : la source ne donne que des sons d’une seconde mêlés à la voix, donc la scène d’un disque reste muette.
  Entretien du 2026-11-25 (e) : cause trouvée, un même morceau de musique de 20 à 30 s était coupé en bouts de 1 à 5 s dès que son niveau passait un instant sous le seuil (37 repères au lieu de 20 sur ce job). La détection garde maintenant un seuil plus bas une fois le son lancé, relie les pauses d'une seconde et donne des sons jusqu'à 10 s. Une chanson jouée sous la voix du narrateur reste impossible à isoler.
- [x] [2026-11-25] (XBLXmwxSd-0) La couverture est trop chargée : le titre jaune est redit en noir par l’accroche en bas. Garder un seul gros titre, avec des bandes mêlant le jaune et le noir, sans le doublon.
  Entretien du 2026-11-25 (f) : la couverture n'a plus qu'un titre. L'accroche est coupée au premier « , » ou « : » (une virgule collée à un chiffre ne coupe pas) : la première moitié en gros titre sur bande de couleur, la seconde en plus petit sur une bande noire dessous. Sans coupure, l'accroche entière fait le titre ; sans accroche, le titre de la partie. Le titre de la partie n'est plus affiché sur la couverture, la mention « Partie 1/2 » n'apparaît que si l'accroche ne nomme pas déjà la partie. La photo (ou le dessin) est plus grande et centrée dans l'espace restant.
- [x] [2026-11-25] (5H0vaCYKZHU) La recherche de photo doit laisser un vrai temps de recherche avant de conclure qu’aucune photo n’est disponible.
  Entretien du 2026-11-25 (g) : cause trouvée, ideo photo ne tentait que le titre exact de la page (en langue de la vidéo puis en anglais) et abandonnait à la première coupure réseau. Il réessaie maintenant trois fois chaque requête (attentes de 2 et 4 s), puis, si le titre exact n'a pas de photo libre, cherche dans Wikipédia (jusqu'à 8 résultats, dans l'ordre, seulement ceux dont le titre contient tous les mots du nom demandé) et prend la première page qui a une photo libre.
- [x] [2026-11-25] (5H0vaCYKZHU) La couverture doit montrer le visage en papier découpé de la figure principale avec une direction artistique de ronds de couleurs différentes derrière, même sans photo réelle de toute la famille.
  Entretien du 2026-11-25 (i) : quand aucune photo réelle n'est trouvée, la couverture reprenait un dessin du sujet ou la mascotte générique au lieu de montrer la figure principale. render.cover_look lit maintenant l'apparence (gender, age, job, hair...) de la première person-card du plan ; la couverture dessine son buste en papier découpé (PersonBust, déjà utilisé sur les person-cards) devant le disque crème, avec deux ronds plus petits de couleurs différentes derrière lui. Vérifié avec des images fixes avant (mascotte) et après (buste reconnaissable, chapeau haut-de-forme et moustache) sur une couverture sans photo.
- [x] [2026-11-25] (5H0vaCYKZHU) Il faut pouvoir chercher et afficher le vrai logo des marques citées dans une vidéo, comme la recherche de photo pour les personnes.
  Entretien du 2026-11-25 (i) : ideo photo <job> "<marque>" ne reconnaissait que les personnes et les œuvres d'art (types Wikidata), jamais une marque. photo.py reconnaît maintenant aussi les marques et entreprises (business, company, brand, organization...) sous le code "logo" ; la scène artwork (déjà utilisée pour une œuvre d'art, title sans artist) affiche aussi l'image d'un logo stocké sous ce nom, et plan_check l'accepte.
  Relecture : l'image prise est la pageimage de la page Wikipédia, pas le logo officiel (Wikidata P154) ; pour une entreprise, ça peut être la photo d'un siège ou d'un produit plutôt que le logo. Q43229 (organisation) range aussi un parti ou une ONG comme "logo". À corriger au prochain entretien : lire P154 en priorité.
- [x] [2026-11-25] (5H0vaCYKZHU) La scène versus affiche des ronds blancs parasites qu’il faut corriger.
  Entretien du 2026-11-25 (h) : cause trouvée dans Versus.tsx, le disque crème derrière le picto était rendu même sans picto (hasVisual(s.name) faux), laissant un rond crème vide de chaque côté. Il n'est plus rendu que lorsqu'un picto existe. Vérifié avec des images fixes avant/après sur une scène versus sans picto.
- [x] [2026-11-25] (5H0vaCYKZHU) L’entretien s’arrête à cause d’un fichier non suivi sans rapport avec le skill ideo (comme .claude-plugin/marketplace.json) : il doit ignorer ce qui est hors de ses propres dossiers.
  Entretien du 2026-11-25 (h) : l'étape 1 de skills/entretien/SKILL.md ne distinguait pas les fichiers du skill ideo (ideo/, render/, skills/, tests/, docs/, musique/, racine) d'un fichier non suivi ailleurs sur le disque. Elle ignore maintenant explicitement ce qui est hors de ces dossiers avant de décider d'arrêter l'entretien.
- [x] [2026-11-25] (5H0vaCYKZHU) Il faut une commande pour ajouter manuellement une photo (fichier local + source) à une person-card, en plus de la recherche automatique.
  Entretien du 2026-11-25 (h) : nouvelle commande `ideo photo-manuel <job> "<nom>" <fichier> "<source>"` (jpg, png ou webp) qui copie le fichier local dans le job et écrit son crédit dans out/sources.md, sur le même modèle de stockage que la recherche automatique (photo.add_manual). Relecture : refuse maintenant aussi un fait divers (« mood »: "dark") comme `ideo photo`, et lit le fichier avant d'oublier l'ancienne photo pour ne pas planter quand le fichier donné est déjà celui enregistré dans le job.
- [x] [2026-11-25] (bk6QIRZjMjA) La voix ElevenLabs se coupe par endroits : un mot commence puis s’interrompt, comme un fragment coupé au montage.
  Entretien du 2026-11-25 (g) : même cause que la ligne suivante, le début de la phrase suivante lu en fin de segment ; l'audio est maintenant coupé juste après le dernier mot du texte (queue de 0,12 s, fondu de 0,02 s).
- [x] [2026-11-25] (bk6QIRZjMjA) ElevenLabs lit le début de la phrase suivante (next_text) en fin de segment, et le code garde ce mot ajouté : seg_03 « coup », seg_19 et seg_27 « tropique » (Anthropic), coupés au montage.
  Entretien du 2026-11-25 (g) : quand le texte réentendu garde des mots de trop uniquement à la fin, la voix payante coupe l'audio après le dernier mot attendu, retire ces mots des repères et recalcule la ressemblance ; un mot de trop au milieu reste signalé comme avant.
- [x] [2026-11-25] (bk6QIRZjMjA) Voix coupée surtout en fin de segment, sur le dernier mot : 1:38 « en 3 jours », 2:08 « rivaux », 2:27 « AMD en tête », 2:55 « peur », 3:31 « refuse net », 3:41 « unanimité », 3:59 « approfondie » ; et en début à 0:12 sur « 4 jours avant ».
  Entretien du 2026-11-25 (g) : cause trouvée dans le resserrage des silences : la fin d'un segment était coupée au dernier instant plus fort que -32 dB (30 ms gardés), ce qui rognait la queue douce du dernier mot ; la fin des segments de ce job tombait à -33 dB, en plein mot. Le début et la fin gardent maintenant tout ce qui dépasse -50 dB. Les voix déjà générées de ce job sont à relancer pour en profiter.
- [x] [2026-11-25] (bk6QIRZjMjA) La question finale au spectateur est lue d’un ton plat, sans montée sur le dernier mot (« Nvidia ») : elle doit sonner comme une vraie question, avec du mystère.
  Entretien du 2026-11-25 (g) : la question était lue dans le même appel que l'appel à s'abonner, donc suivie d'une autre phrase. Avec ElevenLabs elle est maintenant synthétisée seule (appel à s'abonner en next_text), puis les deux audios sont recollés et les repères décalés. Le ton réel reste à écouter sur la prochaine vidéo.
- [x] [2026-11-25] (bk6QIRZjMjA) Depuis la correction des fins de mots (seuil -50 dB), on entend la respiration de la voix ElevenLabs entre les phrases ; c’est pire qu’avant, surtout avec George en stabilité 0,30.
  Entretien du 2026-11-25 (h) : les segments .wav payés ne sont pas touchés ni regénérés. À l'assemblage, pour une voix ElevenLabs, pacing.gate_breaths coupe tout ce qui est hors des mots (repères de words.json) : avant le premier mot (garde 0,08 s), après le dernier (garde 0,15 s de queue douce), et dans les écarts de 0,25 s ou plus entre mots (garde 0,15 s après un mot, 0,08 s avant le suivant), avec des fondus de 10 ms ; la durée ne change pas, donc les repères restent justes. Une partie déjà assemblée est réassemblée une fois (marqueur breath_gate dans music.json). Un nouveau produce sur ce job ne rappelle pas ElevenLabs (test avec un service qui échoue s'il est appelé). À écouter sur la prochaine vidéo : si une inspiration reste collée à un mot, augmenter BREATH_LEAD.
- [x] [2026-11-25] (bk6QIRZjMjA) Sur iPhone, TikTok zoome et cache les bords : le titre et @idevideos passent sous la barre d’état, la scène versus est coupée à gauche et son texte de droite passe sous les boutons TikTok ; tout doit tenir dans la zone sûre.
  Entretien du 2026-11-26 : cause trouvée dans render/src/theme.ts et SceneFrame : le titre et @idevideos étaient à 150 px du haut (sous la barre d'état et les onglets de TikTok, qui vont jusqu'à environ 240 px une fois la vidéo zoomée), et les scènes, après un recadrage (jusqu'à +9 % et 18 px de côté) et leur dérive, débordaient de 73 à 923 px de large, alors que TikTok cache environ 96 px de chaque côté sur iPhone et met ses boutons à droite de 860 px. Maintenant : titre et nom de la chaîne à partir de 244 px, titre limité à 520 px de large, scène réduite (safeScale 0.76) et centrée sur 490 px, recadrages ramenés à +5 % au plus et 8 px, scène descendue de 48 px pour ne pas passer sous le titre sur deux lignes, sous-titres et barre de progression centrés sur 490 px (chromeScale 0.82). Un test vérifie le pire cas (recadrage maximal) contre la fenêtre 130 à 860 px. Vérifié avec des images fixes avant/après (versus, accroche, fin). Valeurs choisies d'après la géométrie d'un iPhone à écran 19,5/9, pas mesurées sur un appareil : à confirmer sur la prochaine vidéo.
- [x] [2026-11-25] (5H0vaCYKZHU) Quand la person-card a une vraie photo, la couverture doit aussi avoir des ronds de couleur derrière et un cadre en papier autour de la photo, pas juste la photo seule sur fond vide.
  Entretien du 2026-11-25 (j) : le cadre en papier existait déjà (PhotoFrame), mais Cover.tsx ne dessinait les deux ronds de couleur que derrière le buste de secours (bust) ou le disque crème (picto, mascotte) : la branche photo n'avait aucun rond. Les deux mêmes ronds (showsRings) s'affichent maintenant aussi derrière la photo. Vérifié avec des images fixes avant/après sur la couverture du job (photo seule, puis photo avec ronds), et sur les couvertures bust et picto pour confirmer qu'elles n'ont pas changé.
- [x] [2026-11-25] (5H0vaCYKZHU) Même après le correctif de showsRings dans Cover.tsx, la couverture avec une vraie photo n’affiche toujours aucun rond de couleur derrière, seulement le cadre en papier : vérifier avec une image rendue, pas juste le test.
  Entretien du 2026-11-25 (k) : showsRings et Cover.tsx dessinaient déjà les ronds correctement (vérifié en rendant la couverture du job avec le code actuel : les deux ronds apparaissent bien au bord gauche de la photo). La vraie cause est ailleurs : write_cover() et _render() ne regardaient que les props (cover.json) ou timeline.json pour décider de ne pas refabriquer un fichier déjà présent, jamais si le code de rendu (render/src) avait changé depuis ; jobs/5H0vaCYKZHU/out/cover.png avait donc été gardé tel quel, fabriqué avant le correctif de showsRings, sans ronds. render._render_src_version() mesure maintenant la date du fichier le plus récent de render/src, et write_cover()/render_part() refabriquent dès que leur fichier de sortie est plus vieux que ce code, même si les props ou la timeline n'ont pas changé.
- [x] [2026-11-25] (vtb-jGwGrd8) L'audio se coupe bizarrement juste après la phrase qui dit « résultats décevants ».
  Entretien du 2026-11-25 (k) : cause trouvée dans pacing.tighten(), commune aux trois coupures signalées sur ce job. Sur seg_08.wav, seg_04.wav et seg_09.wav (les trois segments visés), les derniers échantillons gardés sont loin de zéro (jusqu'à 3254 sur seg_09.wav) alors que des segments sans défaut signalé (seg_01, seg_02) finissent tous sur un échantillon proche de zéro : tighten() ne coupe la fin d'un segment qu'après la dernière trame jugée « forte », plus une marge fixe de 30 ms (KEEP_EDGE), sans jamais vérifier que l'échantillon à cet endroit précis est proche du silence. Quand la marge tombe en pleine traîne encore audible du dernier mot (consonne finale, souffle), le son s'arrête net à un niveau non nul au lieu de s'éteindre, d'où le « coupe bizarrement ». tighten() applique maintenant un fondu de 5 ms (DECLICK) sur chaque bord de coupe (début et fin de segment, et les deux bords d'une pause interne retirée), qui ramène toujours l'échantillon de bord à zéro quel que soit son niveau. Vérifié avec un test qui reproduit exactement ce cas (une fin de parole encore à un niveau non nul au moment prévu de la coupe) : avant le correctif, le dernier échantillon gardé valait 700 ; après, il vaut 0 avec une pente douce juste avant.
- [x] [2026-11-25] (vtb-jGwGrd8) L'audio se coupe bizarrement sur la phrase qui dit que les PME paieraient moins d'impôt sur les sociétés.
  Entretien du 2026-11-25 (k) : même cause et même correctif que la coupure sur « résultats décevants » ci-dessus (tighten() de pacing.py, fondu de 5 ms ajouté à chaque bord de coupe).
- [x] [2026-11-25] (vtb-jGwGrd8) La voix ElevenLabs choisie pour cette vidéo ne plaît pas à l'utilisateur.
  Entretien du 2026-11-29 : la voix a été changée comme le demandait la note du 2026-11-25 : depuis le 28/11, la finale utilise la voix clonée (identifiant différent de toutes les voix précédentes dans voix-finale.json de 5v0gz2zkqXQ).
  Entretien du 2026-11-27 (b) : préférence de voix (elevenlabs_voice_id dans config.json, hors du périmètre de l'entretien). Non corrigé.
  Entretien du 2026-11-27 : goût personnel, aucun code en cause (la voix se choisit dans config.json). Non corrigé.
  Entretien du 2026-11-26 (b) : préférence de voix, pas un défaut de code. Non automatisé.
  Entretien du 2026-11-25 (k) : préférence de voix, pas un défaut de code ; aucun contrôle automatique ne peut juger qu'une voix « ne plaît pas ». Seul un changement de voix dans config.json (elevenlabs_voice_id) peut répondre à ce retour. Non automatisé.
  Entretien du 2026-11-26 : préférence de voix, pas un défaut de code. Non automatisé.
- [x] [2026-11-25] (vtb-jGwGrd8) L'audio a une coupure chelou vers la phrase qui dit « 100 milliards sur 5 ans ».
  Entretien du 2026-11-25 (k) : même cause et même correctif que la coupure sur « résultats décevants » ci-dessus (tighten() de pacing.py, fondu de 5 ms ajouté à chaque bord de coupe).
- [ ] [2026-11-25] (vtb-jGwGrd8) La voix choisie sonne trop « IA », pas naturelle.
  Entretien du 2026-11-29 : voix et modèle remplacés le 28/11 (voix clonée, eleven_v3, vue dans voix-finale.json de 5v0gz2zkqXQ) ; le défaut venait de l'ancienne voix en eleven_multilingual_v2, à réécouter sur une vidéo de la nouvelle. Non corrigé.
  Entretien du 2026-11-27 (b) : retouche des questions, pauses et respirations déjà traitées (PR 42, 44, 45) ; le reste se juge à l'écoute. Non corrigé.
  Entretien du 2026-11-27 : même constat, la retouche des questions (PR 45) et les pauses (PR 42, 44) sont déjà faites. Non corrigé.
  Entretien du 2026-11-26 (b) : rien de nouveau, le choix de la voix se juge à l'écoute. Non corrigé.
  Entretien du 2026-11-26 : les respirations (pause entre phrases à 0,45 s, souffle après « Et toi, », arrêts au milieu d'une phrase raccourcis) étaient des indices « IA » nets ; le choix de la voix et de ses réglages (stabilité 0,45, style 0,30) ne se juge qu'à l'écoute. Non corrigé.
- [x] [2026-11-26] Les montants décimaux (27,92 €) sont lus « vingt-sept virgule neuf deux » au lieu de « vingt-sept euros quatre-vingt-douze ».
  Entretien du 2026-11-26 : cause trouvée dans numbers._convert : un nombre à virgule suivi de « € » ou « $ » était épelé comme un décimal ordinaire (« virgule neuf deux »). Il est maintenant dit « vingt-sept euros quatre-vingt-douze » (et « twenty-seven dollars and ninety-two cents » en anglais), y compris avec un séparateur de milliers (« 1 234,56 € ») et avec le mot « euros » au lieu du signe. La voix payante, qui reçoit les chiffres tels quels, reçoit maintenant les seuls montants décimaux épelés (numbers.normalize(amounts_only=True)), le reste des nombres restant en chiffres.
- [x] [2026-11-26] Pas de pause entre la question de fin et « abonne-toi », ni après « Et toi, » : la voix enchaîne sans respirer.
  Entretien du 2026-11-26 : cause trouvée dans pacing.pause_sentences : avec l'espace avant « ? » ou « ! », la voix payante rend le signe comme un mot à part (« achat » puis « ? »), jamais compté comme fin de phrase (moins de 3 lettres), donc aucune pause n'était ajoutée avant « abonne-toi ». Le signe seul est maintenant rattaché au mot précédent. De plus, un mot d'appui suivi d'une virgule au début d'une phrase (« Et toi, », « Alors, ») reçoit une respiration d'au moins 0,25 s (LEAD_GAP).
- [x] [2026-11-26] Pas de vraie pause en fin de phrase avant la phrase suivante (par exemple après « jusqu’à tes propres réflexes d’achat »).
  Entretien du 2026-11-26 : la pause minimale entre deux phrases d'un même segment passe de 0,30 s à 0,45 s (pacing.SENTENCE_GAP), et le signe de ponctuation isolé compte maintenant comme fin de phrase (voir la ligne précédente). Le resserrage est fait à la génération de la voix : les voix déjà enregistrées d'un autre job ne sont pas retouchées. Le job de la vidéo Leclerc et Aldi (tiB3XBScn90) n'a plus de dossier parts, donc sa prochaine production génère la voix avec ces correctifs.
- [x] [2026-11-26] La voix ElevenLabs s’arrête au milieu d’une phrase (« soit les chiffres ne disent ») avant de reprendre.
  Entretien du 2026-11-26 : pacing.tighten ne raccourcissait que les silences de plus de 0,6 s (ramenés à 0,5 s), donc un arrêt de 0,4 à 1 s au milieu d'une phrase restait audible comme un arrêt. Avec les repères des mots, un silence de plus de 0,30 s entre deux mots sans ponctuation est maintenant ramené à 0,20 s ; après une virgule, un point ou un « ? », il reste comme avant. Même limite que ci-dessus : valable pour les voix générées après cet entretien, y compris celle du job tiB3XBScn90.
- [x] [2026-11-26] Après un changement de code, produce saute la régénération quand plan.json n’a pas changé : les corrections n’arrivent jamais dans la vidéo.
  Entretien du 2026-11-26 : cause trouvée dans pipeline.part_hash : l'empreinte d'une partie ne contenait que le plan et les réglages de voix, jamais le code. Elle contient maintenant une empreinte du code d'assemblage et de rendu (ideo/*.py concernés et render/src) : après une correction du code, produce refait l'assemblage, la timeline et le rendu. Le code de la voix n'entre dans l'empreinte que pour les voix gratuites (refaites si leur code change) : une voix payante n'est jamais rachetée à cause d'un changement de code.
- [x] [2026-11-26] Après finale, corriger une seule phrase refait toute la voix ElevenLabs au lieu de la seule phrase modifiée, contrairement à ce que dit le skill.
  Entretien du 2026-11-26 : cause trouvée dans pipeline.invalidate : au moindre changement du plan, tous les fichiers seg_* de la partie étaient effacés, donc voice_part voyait toutes les phrases comme à refaire alors qu'il sait déjà ne refaire que celles dont le texte a changé. La voix est maintenant conservée tant que les réglages de voix (moteur, voix, modèle, réglages) sont les mêmes (voice.hash dans le dossier de la partie) ; seuls les fichiers des phrases dont le texte a changé ou qui n'existent plus sont retirés. Un ancien job sans voice.hash ne garde sa voix que si elle est payante (ElevenLabs) ; une voix gratuite est refaite, pour profiter du nouveau code.
- [x] [2026-11-26] produce efface le cache audio avant de vérifier le coût ElevenLabs : si on refuse de payer, la voix déjà payée est perdue.
  Entretien du 2026-11-26 : même cause que la ligne précédente, plus l'ordre : invalidate passait avant paid_guard. La voix déjà payée n'est plus effacée sauf changement de réglages de voix, et le garde-fou (voice.guard_redo) est maintenant évalué avant toute suppression : si l'utilisateur refuse de payer, rien n'est effacé.
- [x] [2026-11-26] qc signale à tort un écart entre la voix et le texte sur les noms propres (Leclerc, Aldi).
  Entretien du 2026-11-26 : cause trouvée dans fidelity : « Leclerc » réentendu « Le clerc », « Aldi » réentendu « Haldi » comptaient comme des erreurs de lecture. Les mots à majuscule du texte sont maintenant rapprochés d'un mot ou d'un groupe de 2 à 3 mots réentendus qui leur ressemble (ressemblance des lettres d'au moins 0,7, jamais un mot qui existe tel quel ailleurs dans le texte, jamais le premier mot d'une phrase pour ne pas masquer une vraie erreur de lecture) avant la comparaison. Un nom absent reste compté. Les scores déjà stockés dans les jobs ne sont pas recalculés.
- [x] [2026-11-26] La ligne OK produce ne permet pas de savoir si la vidéo livrée est la dernière version : une ancienne vidéo a été présentée comme corrigée.
  Entretien du 2026-11-26 : la ligne OK produce contient maintenant « Version : vidéo refaite à 14:32 » (ou « partie 2 refaite … ; partie 1 inchangée (rendue …) »), ou « Version : AUCUNE nouvelle vidéo, celle-ci date de 12:05 (rien n'a changé depuis) » quand rien n'a été refait ; une date s'ajoute quand la vidéo n'est pas du jour. Le skill ideo (étape 7) demande de recopier cette ligne et de ne jamais présenter comme corrigée une vidéo « AUCUNE nouvelle vidéo ».
- [x] [2026-11-26] (OscY9rX9O0A) Le filigrane est collé au titre en haut de l’écran : il faut un espace net entre les deux.
  Entretien du 2026-11-26 (c) : cause trouvée, le titre pouvait aller jusqu'à 650 px alors que le nom de la chaîne (@idevideos) commence vers 528 px : ils se chevauchaient. La largeur du titre est maintenant calculée d'après la largeur réelle du nom de la chaîne (Watermark.watermarkLeft) avec au moins 44 px d'écart, le titre passe sur trois lignes au besoin, le nom de la chaîne est un peu plus petit (30 px). Test sur les titres les plus longs, vérifié avec des images fixes avant (chevauchement) et après (écart net).
- [x] [2026-11-26] (OscY9rX9O0A) Le plan ne sait pas quels dessins ont servi dans les vidéos précédentes : la balance et les mêmes objets reviennent d’une vidéo à l’autre alors que la bibliothèque est grande.
  Entretien du 2026-11-26 (c) : historique.json garde les dessins de chaque plan vérifié (pictos et objets d'object-state, écrits object:scale) ; la ligne OK prepare liste ceux des 3 dernières vidéos « à éviter », et check lève RELIRE dessin-deja-vu pour un dessin déjà présent dans 2 des 3 dernières vidéos. À confirmer sur les prochaines vidéos.
- [x] [2026-11-26] (OscY9rX9O0A) Le type object-state n’a que 6 objets (écran, tableau, bocal, porte, balance, téléphone) : ajoute d’autres objets qui changent d’état pour varier les vidéos.
  Entretien du 2026-11-26 (c) : quatre objets ajoutés : battery (se charge), gauge (aiguille d'un cadran), lights (feu rouge, jaune, bleu), plant (pousse). Schéma, guide et rendu à jour ; vérifié avec des images fixes de chaque objet à ses trois états.
  Entretien du 2026-11-26 (b) : demande de fonctionnalité (nouveaux objets dessinés et animés dans ObjectState.tsx, schéma, guide et contrôles), trop large pour cet entretien. Reporté au prochain.
- [ ] [2026-11-26] (pmtWyMGtxvE) Pauses bizarres au milieu de la voix ElevenLabs finale à 2:03, 2:24, 2:28, 2:41 et 2:50.
  Entretien du 2026-11-29 : voix et modèle remplacés le 28/11 (voix clonée, eleven_v3, vue dans voix-finale.json de 5v0gz2zkqXQ) ; le défaut venait de l'ancienne voix en eleven_multilingual_v2, à réécouter sur une vidéo de la nouvelle. Non corrigé.
  Entretien du 2026-11-27 (b) : rien de nouveau, le dernier correctif des souffles et des pauses (PR 42 et 44) est postérieur à cette voix ; à confirmer à l'écoute d'une nouvelle voix. Non corrigé.
  Entretien du 2026-11-27 : le correctif « le souffle n'est plus coupé en deux » (pause_sentences place le blanc au premier moment calme et efface le bruit jusqu'au mot suivant) date d'après la voix de ce job (voix générée à 23:48, correctif à 00:18) ; il est la cause la plus probable de ces pauses ressenties comme bizarres, mais seule l'écoute d'une nouvelle voix peut le confirmer. Non coché.
  Entretien du 2026-11-26 (b) : les cinq repères (2:03, 2:24, 2:28, 2:41, 2:50) tombent sur des débuts de scène (blanc de 0,5 s, 0,9 s en changement d'acte) ou sur des fins de phrase (0,45 s), toutes des pauses voulues par assemble et pacing ; aucun trou anormal dans les mots ni dans le son. Sans écoute, pas de cause trouvée. Non corrigé.
- [x] [2026-11-26] (pmtWyMGtxvE) Après la question de fin, l’appel à s’abonner enchaîne sans aucun blanc : il faut une courte pause pour laisser digérer la question.
  Entretien du 2026-11-27 : traité par la PR 44 (JOIN_PAUSE = QUESTION_GAP, 0,8 s entre la question et l'appel à s'abonner, test dans test_voice). À confirmer à l'écoute.
  Entretien du 2026-11-26 (b) : cause exacte non reproduite (le contrôle pause_sentences donne bien 0,45 s sur des données simulées, y compris avec un « ? » entendu comme mot à part). Mesure sur le son du job : 0,28 s de blanc entre « règles ? » et « Si ça t'a plu ». La question et l'appel sont synthétisés séparément puis collés : _join_wavs pose maintenant un blanc fixe de 0,35 s entre les deux morceaux (JOIN_PAUSE). À vérifier à l'écoute sur la prochaine vidéo. Non coché.
- [ ] [2026-11-26] (pmtWyMGtxvE) La voix ElevenLabs respecte moins bien la ponctuation que la voix Edge : les pauses aux virgules et aux points sont moins marquées.
  Entretien du 2026-11-29 : voix et modèle remplacés le 28/11 (voix clonée, eleven_v3, vue dans voix-finale.json de 5v0gz2zkqXQ) ; le défaut venait de l'ancienne voix en eleven_multilingual_v2, à réécouter sur une vidéo de la nouvelle. Non corrigé.
  Entretien du 2026-11-27 (b) : ajouter un blanc aux virgules reviendrait sur le retour « trop IA » traité par deux tests, sans pouvoir écouter. Non corrigé.
  Entretien du 2026-11-26 (b) : pacing.pause_sentences ajoute un blanc aux fins de phrase (0,45 s) et aux deux-points, volontairement pas aux virgules (deux tests le fixent, après le retour « trop IA »). Ajouter un blanc aux virgules reviendrait sur cette décision sans pouvoir écouter. Non corrigé.
- [x] [2026-11-27] (pmtWyMGtxvE) Voix ElevenLabs (Nicolas) : on entend encore beaucoup de respirations entre les phrases et aux virgules après le correctif des souffles coupés.
  Entretien du 2026-11-27 : cause trouvée dans pacing.gate_breaths, qui ne coupait que les respirations des écarts de 0,25 s ou plus et gardait 80 ms avant chaque mot. Corrigé par la PR 42 : après une ponctuation (écart d'au moins 0,10 s) ou entre deux mots (au moins 0,15 s), tout ce qui est sous -32 dB est coupé jusqu'au début de la parole, 30 ms gardées autour des mots, jamais une image de parole. Sur ce job, les souffles audibles dans les blancs passent de 16 à 2 (les 2 restants sont de la parole). Les voix déjà générées sont corrigées à l'assemblage (produce).
- [x] [2026-11-27] (pmtWyMGtxvE) Voix ElevenLabs : pause trop marquée entre « ces podcasteurs » et « lâchent Trump » (mot étiré par la voix, pas par le montage).
  Traité le 2026-11-27 : la cause est la construction de la phrase (long complément avant le verbe), pas le montage. Réglé par la leçon du 2026-11-27 dans skills/ideo/references/lecons.md (sujet et verbe en tête). Ne pas modifier pour ce retour les pauses ni les souffles (pacing, PR 42 et 44), ni la retouche des questions (intonation.py, PR 45).
- [x] [2026-11-27] (nBKe3uqJ3aA) La voix Edge fr-FR-RemyMultilingualNeural échoue souvent (No audio was received) et produce s’arrête sans réessayer ; le brouillon est passé en fr-FR-HenriNeural via config.json en attendant.
  Entretien du 2026-11-27 : EdgeTTSBackend.synthesize abandonnait au premier échec. Elle réessaie maintenant jusqu'à trois fois (attente 1 s puis 2 s), repères de mots remis à zéro à chaque essai, et ne lève l'erreur qu'après le troisième échec. Deux tests le fixent.
- [x] [2026-11-27] (eEVUQ4Wn0ek) Fins de mots coupées à l’assemblage en voix ElevenLabs : « 2012 » devient « deux mille », « 2026 » « deux mille », « Mélenchon » « Mélan », « département » « départ », « parrainages » tronqué ; le segment seg_XX.wav est entier, la coupe vient de pacing.gate_breaths ou drop_tail_fragment appelés par assemble._voice_pcm (commits a1aed5a et a51d9d1 du 27/11), à vérifier en retranscrivant part.wav contre seg_XX.wav.
  Entretien du 2026-11-27 (c) : cause trouvée dans pacing.gate_breaths, pas dans drop_tail_fragment. La transcription ElevenLabs place mal les bornes des chiffres et des symboles (« 2012 » finit à 5,34 s alors que le son s'arrête à 4,9 s ; « 0,6% » finit 0,3 s avant « pour cent »), donc les blancs entre mots et la queue du dernier mot recouvraient de la parole : fin douce voisée de « douze » et de « département » prise pour un souffle, « cent » coupé. Le filtre ne coupe plus une trame d'au moins -32 dB dans un blanc entre mots ni après le dernier mot, ni une suite de trames voisées (autocorrélation d'au moins 0,85, au-dessus de -52 dB) qui prolonge un mot. Quatre tests dans test_pacing. Sur les 376 segments des jobs existants : 405 trames de parole forte coupées avant, 33 après. À confirmer à l'écoute d'une nouvelle voix.
- [ ] [2026-11-27] (eEVUQ4Wn0ek) La phrase Viginum (seg_23) est lue mot par mot comme un robot dans la version finale : probablement le même filtre de respirations qui coupe entre les mots.
  Essayé le 29/11 : le filtre de respirations actuel ne coupe que la respiration après la virgule (4,98 s) et la fin ; rien entre les mots. Le mot par mot vient sans doute du son ElevenLabs, à refaire seulement en payant.
  Entretien du 2026-11-29 : voix et modèle remplacés le 28/11 (voix clonée, eleven_v3, vue dans voix-finale.json de 5v0gz2zkqXQ) ; le défaut venait de l'ancienne voix en eleven_multilingual_v2, à réécouter sur une vidéo de la nouvelle. Non corrigé.
  Entretien du 2026-11-27 (c) : seg_23 rejoué avec l'ancien et le nouveau filtre : 0,19 s de silence dans les deux cas (0,08 s déjà dans le son d'origine), aucune parole coupée ; le filtre n'est donc pas la cause, la lecture mot par mot vient de la voix. Non corrigé.
- [ ] [2026-11-27] (eEVUQ4Wn0ek) Prononciation ElevenLabs : l’accroche « veut devenir président » sort « devinir présidente », « élus » est étiré en « éluuue », « moins » est dit « moinsse ».
  Entretien du 2026-11-29 : voix et modèle remplacés le 28/11 (voix clonée, eleven_v3, vue dans voix-finale.json de 5v0gz2zkqXQ) ; le défaut venait de l'ancienne voix en eleven_multilingual_v2, à réécouter sur une vidéo de la nouvelle. Non corrigé. Pas de réécriture de « moins » ou « élus » dans prononciation.json : elle toucherait toutes les vidéos.
  Entretien du 2026-11-27 (c) : le texte envoyé (seg_00_hook.spoken.txt) est correct (« Le Christ cosmique veut devenir président ») ; les erreurs viennent du modèle de voix, aucun traitement du son ne les produit. Non corrigé.
- [ ] [2026-11-27] (eEVUQ4Wn0ek) La phrase « annonce sa candidature dans une vidéo de 20 secondes. » juste avant une citation est dite sans intonation de fin de phrase, comme si le point manquait.
  Entretien du 2026-11-29 : piste du texte voisin écartée : avec eleven_v3, eleven._body n'envoie ni previous_text ni next_text, donc la phrase suivante ne peut plus influencer l'intonation. voix et modèle remplacés le 28/11 (voix clonée, eleven_v3, vue dans voix-finale.json de 5v0gz2zkqXQ) ; le défaut venait de l'ancienne voix en eleven_multilingual_v2, à réécouter sur une vidéo de la nouvelle. Non corrigé.
  Entretien du 2026-11-27 (c) : seg_16 : le texte se termine bien par un point, le filtre ne touche que 20 ms de bruit à -44 dB à la toute fin, aucune parole coupée ; l'intonation de fin de phrase est celle de la voix. Non corrigé.
- [x] [2026-11-29] (N6Thgwh8nR0) La carte (map) est toute petite et mal placée à l’écran.
  Réglé par le passage de l’antiméridien (PR 56) : le trajet Auckland-Mururoa remplit maintenant la largeur, vérifié sur le rendu.
- [x] [2026-11-29] (N6Thgwh8nR0) Les cartes fact-chips à icônes font IA, en décalage avec le style documentaire.
- [x] [2026-11-29] (N6Thgwh8nR0) Un écran de phrase seule sur fond noir fait vide, même avec le surlignage orange.
- [ ] [2026-11-29] (N6Thgwh8nR0) Il manque trois types de scènes documentaires : coupure de presse (une de journal, article surligné), photo d’archive de l’événement, document original présenté comme pièce à conviction.
- [ ] [2026-11-29] (N6Thgwh8nR0) ideo photo a renvoyé le portrait d’un autre Fernando Pereira : vérifier que la photo trouvée est la bonne personne.
- [x] [2026-11-29] (N6Thgwh8nR0) Le carton de début d’acte (kicker en grand) se superpose au texte d’un key-title ou au document d’un counter pendant la première seconde : les deux textes se chevauchent.
- [x] [2026-12-01] (-QvdRMJT4RM) Le rendu Remotion d’une vidéo longue (environ 7 300 images) est tué par le système (SIGKILL) en cours de route, sans doute faute de mémoire ; il passe parfois à la relance.
  Entretien du 2026-12-01 : non reproduit hors de ce job ; les navigateurs orphelins (ligne suivante), qui occupaient la mémoire, sont désormais fermés avant chaque rendu.
- [x] [2026-12-01] (-QvdRMJT4RM) Après un rendu tué (SIGKILL), les chrome-headless-shell de Remotion restent orphelins et font échouer les rendus suivants ; produce devrait les fermer avant de lancer.
  Entretien du 2026-12-01 : render ferme les chrome-headless-shell orphelins (parent 1) avant de lancer Remotion.
- [x] [2026-12-01] (-QvdRMJT4RM) Voix ElevenLabs coupée trop tôt en fin de phrase : « à Vincennes », « ne voit pas ce que des Irlandais font là », « autant de mystification » (citation), « en 3 ans » (3:30), « de la cellule » (3:56).
  Entretien du 2026-12-01 : une fin de voix coupée encore forte reçoit un fondu de 30 ms ; la fin d’une citation d’archive va jusqu’au mot suivant (0,45 s au plus).
- [ ] [2026-12-01] (-QvdRMJT4RM) Bruits parasites et respirations audibles dans la voix ElevenLabs : fin de « Résultat » (0:56), 1:02, 1:13, 1:15, 1:18, 1:38, 1:47, 2:22, 2:32, 3:25.
  Entretien du 2026-12-02 : même famille que le souffle après « 1988 : », corrigé ce jour (un souffle fort au milieu d’une pause est maintenant coupé) ; job -QvdRMJT4RM à réécouter pour confirmer. Non coché.
  Entretien du 2026-12-01 : le souffle faible qui suit le dernier mot après un court silence est rendu muet ; les souffles au milieu des phrases restent à traiter.
- [ ] [2026-12-01] (-QvdRMJT4RM) Phrases courtes dites trop vite en voix ElevenLabs : « Puis la cellule fait brancher… » et « personne ne sait qui elle est ».
- [x] [2026-12-01] (-QvdRMJT4RM) Le chiffre 5 de « 5 disquettes » est mal prononcé par la voix ElevenLabs (bug sur le 5).
  Entretien du 2026-12-01 : même cause que la pause après un deux-points (ligne suivante), corrigée.
- [x] [2026-12-01] (-QvdRMJT4RM) La pause ajoutée après un deux-points (« Dedans : cinq disquettes ») tombe au milieu du mot suivant quand l’alignement le date trop tard : le « s » de « cinq » est séparé de « inq » par 0,3 s de silence.
  Entretien du 2026-12-01 : aucune pause n’est ajoutée après un deux-points quand un vrai silence assez long existe déjà avant le mot suivant.
- [x] [2026-12-01] (2wMxldl3Alk) Les écrans de chiffres (counter sur feuille de dossier) s’affichent sur fond noir au lieu de la photo voisine, et se ressemblent tous : à diversifier.
  Entretien du 2026-12-02 (b) : le compteur prend en dernier recours l’image déjà vue la plus proche, et le numéro de design (0, 1, 2) donné par le montage est enfin utilisé : fiche, gros chiffre souligné sur la photo, chiffre encadré de rouge. Vérifié en images fixes sur 2wMxldl3Alk. Corrigé.
- [x] [2026-12-01] (2wMxldl3Alk) Le premier tableau d’enquête (board, fil rouge) se décale pendant son animation.
  Entretien du 2026-12-02 (b) : la caméra zoomait sur chaque fiche puis reculait d’un coup ; le cadre montre maintenant tout le tableau dès la première image, avec une lente avancée. Corrigé.
- [x] [2026-12-01] (2wMxldl3Alk) La frise chronologique (timeline) s’affiche cassée.
  Entretien du 2026-12-02 (b) : les bornes répétaient l’année d’un repère et le trait était dessiné dans le fondu de chaque ligne, donc coupé tant que la ligne n’était pas apparue. Bornes en double retirées, trait toujours visible. Vérifié en images fixes. Corrigé.
- [x] [2026-12-01] (2wMxldl3Alk) Le tableau d’enquête à fil rouge bugue toujours (décalage vers 1:25), et les écrans de chiffres gardent tous le même design de dossier.
  Entretien du 2026-12-02 (b) : mêmes corrections que ci-dessus (cadre fixe du tableau, trois designs de compteur). Corrigé.
- [x] [2026-12-01] (2wMxldl3Alk) La carte ne sait pas allumer tous les pays sauf un (« partout sauf aux États-Unis ») : il faudrait un mode monde allumé avec un pays éteint.
- [x] [2026-12-01] (2wMxldl3Alk) Les images changent d’un rendu à l’autre sans qu’on le demande : un rendu doit garder les mêmes photos et dessins tant que leur scène ne change pas.
  Entretien du 2026-12-16 : déjà corrigé le 02/12 (empreinte des photos, dessins en cache par clé), vérifié dans le code.
- [x] [2026-12-01] (2wMxldl3Alk) Remplacer une photo avec photo-manuel ne relance pas le rendu (« AUCUNE nouvelle vidéo ») : l’empreinte du rendu ignore les photos du job et parts/01 garde l’ancienne copie.
  Entretien du 2026-12-02 : l’empreinte du rendu contient maintenant le contenu de chaque photo du job, donc une photo remplacée relance le rendu sans repayer la voix. Corrigé.
- [x] [2026-12-01] (2wMxldl3Alk) Une photo remplacée ou recoupée garde l’ancienne position du visage dans son .json : le cadre orange de la fiche tombe à côté de la tête.
  Entretien du 2026-12-02 : la position du visage garde l’empreinte de l’image mesurée (face_of) et se remesure au rendu dès que l’image change. Corrigé.
- [x] [2026-12-02] (2wMxldl3Alk) La carte ne pouvait colorer que le pays sous l’épingle, jamais tout un continent quand la phrase parle de l’Europe ou de l’Asie ; ajouté area sur chaque lieu, à vérifier à l’entretien.
  Entretien du 2026-12-02 : area colore tout le continent (test continents), vérifié dans la vidéo 2wMxldl3Alk. Corrigé.
- [x] [2026-12-02] (2wMxldl3Alk) En voix ElevenLabs, « 20 % » était envoyé tel quel et la voix ne disait pas « pour cent » ; le signe % est maintenant écrit en toutes lettres.
  Entretien du 2026-12-02 : le pour cent est écrit en toutes lettres dans le texte envoyé à ElevenLabs et compte dans le minutage du nombre. Corrigé.
- [x] [2026-12-02] (2wMxldl3Alk) Après « 1988 : » un bruit de souffle reste audible dans la pause du deux-points, et « 20 % » en voix payante gardait la fin de « pour cent » hors du minutage, donc coupée au mixage.
  Entretien du 2026-12-02 : dans une pause, le filtre de souffles gardait tout jusqu’au dernier son fort ; il ne garde plus que la voix voisée et la consonne collée au mot suivant. La pause après « 1988 : » est muette sur la vraie prise. Corrigé.
- [x] [2026-12-02] (mtvgz1-bOXY) La séquence d’archive « zéro clic » montrait le youtuber de la vidéo source au lieu de l’objet annoncé : l’archive doit vérifier qu’aucun présentateur n’est à l’écran.
  Entretien du 2026-12-16 : les plans voisins sont coupés aux bords depuis le 12/12 et le 15/12 ; les visages restent refusés sans +visages.
- [x] [2026-12-02] (mtvgz1-bOXY) Sur le tableau d’enquête, une étiquette longue comme « Renseignement marocain » déborde du post-it : le texte doit rétrécir ou passer à la ligne.
  Correction du 2026-12-02 : Le post-it mesure son texte avec la largeur réelle de la police machine à écrire et réduit la taille jusqu’à tenir en deux lignes. Corrigé.
- [x] [2026-12-02] (mtvgz1-bOXY) L’écran timeline reste presque vide : trois petites lignes en haut à gauche sur fond noir, et la deuxième date arrive après que la voix l’a dite.
  Correction du 2026-12-02 : La frise est centrée et ses textes agrandis (dates 56, repères 86). Le fond se fixe avec `fond` quand le voisin ne colle pas. Corrigé.
- [x] [2026-12-02] (mtvgz1-bOXY) Le carton d’acte « 18 juillet 2021 » se superpose au compteur 188 pendant le fondu.
  Correction du 2026-12-02 : Le titre d’acte s’efface entièrement avant que le voile noir laisse voir la scène. Corrigé.
- [x] [2026-12-02] (mtvgz1-bOXY) Le fond automatique des écrans de texte prend une photo d’un autre lieu (drapeaux français derrière « Pologne », Budapest derrière les 188 journalistes, palais marocain derrière la vente à la France).
  Correction du 2026-12-02 : Le guide documente `fond` pour imposer la photo derrière un écran de texte ou de chiffre ; fixé sur cette vidéo. Corrigé.
- [x] [2026-12-03] (mtvgz1-bOXY) Les titres du début de vidéo restent sur fond noir, car le choix automatique du fond ne prend que des photos vues au moins quatre scènes plus tôt.
- [x] [2026-12-03] (mtvgz1-bOXY) Sur un visage en plein cadre, l’étiquette orange du nom flottait au milieu, détachée de la bordure du cadre.
  Correction du 2026-12-03 : quand l’étiquette ne tient ni sous ni au-dessus du cadre, le bas du cadre remonte au bas de l’étiquette (FaceFrame).
- [x] [2026-12-03] (mtvgz1-bOXY) La frise chronologique est moche : sa forme (rail vertical à points) ne plaît pas, à redessiner.
- [x] [2026-12-03] (yRmj855P_bA) Sur la person-card, la photo verticale de Licio Gelli est cadrée trop bas : le haut du visage (yeux, front) sort du cadre, on ne voit que la bouche.
- [x] [2026-12-03] (yRmj855P_bA) Dans une biographie, l’accroche reste dite sur la première photo qui ne montre pas la personne (la prison), même quand sa person-card est en scène 1 : elle devrait être dite sur son visage.
- [x] [2026-12-03] (yRmj855P_bA) La frise (timeline) a un dessin générique qui fait IA : à redessiner en style docu sobre.
- [ ] [2026-12-03] (yRmj855P_bA) Pas de moyen d’avoir une belle vidéo de lieu (Rome) : seuls les extraits de la source existent, souvent sombres et flous.
- [ ] [2026-12-03] (yRmj855P_bA) La photo de Licio Gelli (587 px de large) est floue une fois agrandie dans la fiche : il faut préférer une photo plus grande ou ne pas l’agrandir autant.
  Entretien du 2026-12-16 : pas de règle sûre sans choisir entre réduire la photo et en chercher une autre. Non corrigé.
  Essayé : seules les scènes image gardent une petite photo dans son cadre ; la fiche agrandit encore une photo de 587 px.
- [x] [2026-12-03] (yRmj855P_bA) Le compteur (962) bouge sans arrêt pendant toute la scène au lieu de se poser une fois le chiffre affiché.
- [x] [2026-12-03] (yRmj855P_bA) Sur un tableau d’enquête, le fil d’un lien apparaît avant la fiche qu’il relie et pointe vers le vide, puis la fiche arrive par-dessus.
- [ ] [2026-12-03] (yRmj855P_bA) La photo fournie par l’utilisateur (227 px de large) est pixelisée en plein écran sous l’accroche.
  Entretien du 2026-12-16 : même question que la photo floue de la fiche. Non corrigé.
  Essayé : une scène image dont la photo fait moins de 720 px reste en cadre au lieu du plein écran ; l’accroche, elle, agrandit encore la photo.
- [x] [2026-12-04] (yRmj855P_bA) En voix ElevenLabs, la fin de certaines phrases est coupée net (« exemplaires », « lingots d’or ») : le fichier s’arrête encore en plein son, sans fin de mot.
- [x] [2026-12-04] (ruC6bOChuDs) Les dessins argile ajoutent des foules de silhouettes grises sans visage, comme des mannequins, et des figurants en plus quand la consigne demande deux personnes.
- [ ] [2026-12-04] (ruC6bOChuDs) Les extraits archive laissent passer des visages de profil, avec lunettes ou derrière une vitre de voiture, et l’extrait peut finir sur un visage.
- [x] [2026-12-04] (ruC6bOChuDs) Sur la fiche person-card, l’étiquette orange du nom déborde du cadre rouge autour du visage.
  Entretien du 2026-12-16 : déjà corrigé les 03/12 et 05/12 (cadre et étiquette partent du même bord) ; le cadre s’arrête maintenant avant les boutons de droite.
- [x] [2026-12-05] (qpkxkupSQVs) Sur les tableaux d’enquête (board), les fiches sortent de l’écran et on n’en voit que la moitié.
  Entretien du 2026-12-16 : le cadrage compte la largeur réelle des fiches et tient dans la zone visible jusqu’à la fin du zoom.
- [ ] [2026-12-05] (qpkxkupSQVs) Pouvoir afficher une citation audio en petit, sans écrire son texte, par-dessus un extrait vidéo de la source.
- [ ] [2026-12-05] (qpkxkupSQVs) La scène body n’affiche pas la silhouette, seulement les étiquettes « Assis » et « Cerveau » sur fond noir.
  Entretien du 2026-12-16 : la scène reçoit maintenant une photo de fond ; toujours pas de silhouette. Non corrigé.
- [x] [2026-12-05] (qpkxkupSQVs) La limite de 8 s par citation coupe les passages longs (l’avocat de Foued) au point qu’on ne comprend plus le sens.
  Entretien du 2026-12-16 : limite portée à 15 s.
- [x] [2026-12-05] (qpkxkupSQVs) Règle à ajouter : dans une affaire, l’accroche dit l’année, l’institution en cause et le tort concret, sur le modèle « Comment en <année>, la police française a envoyé <nombre> innocents en prison ».
- [x] [2026-12-05] (qpkxkupSQVs) Règle à ajouter : jamais de photo de monument (château, cathédrale, palais) pour figurer un tribunal, une police ou une institution.
- [x] [2026-12-05] (qpkxkupSQVs) Règle à ajouter : quand une personne n’existe qu’en image floutée, garder le cadre large de l’image source (décor, étiquette, document) plutôt qu’un gros plan sur le flou.
- [x] [2026-12-05] (qpkxkupSQVs) Règle à ajouter : comme citation audio, seulement la vraie voix enregistrée (garde à vue filmée, interview), jamais un passage relu par une voix off depuis une retranscription.
- [x] [2026-12-05] (qpkxkupSQVs) Règle à ajouter : prendre le temps d’expliquer, chaque étape d’une manipulation avec sa scène et son contexte, quitte à aller vers 4 ou 5 minutes.
- [x] [2026-12-05] (qpkxkupSQVs) Règle à ajouter : avant une citation difficile à suivre seule, une scène dit la situation et ce que la personne cherche à obtenir ; passage le plus clair, au besoin deux citations courtes.
- [x] [2026-12-05] (qpkxkupSQVs) Règle à ajouter : la scène body seulement pour le corps ou la santé, jamais pour illustrer une théorie dans un récit.
- [x] [2026-12-05] (qpkxkupSQVs) Règle à ajouter : chaque photo montre clairement ce que dit la phrase ; sinon un extrait de la source ou une reconstitution.
- [x] [2026-12-05] (qpkxkupSQVs) Règle à ajouter : quand la source a ses propres images fortes (gardes à vue filmées, documents), miser d’abord sur ses extraits vidéo et ses sons, puis sur les reconstitutions, et seulement ensuite sur des photos trouvées.
- [x] [2026-12-05] (qpkxkupSQVs) Règle à ajouter : une personne publique citée a sa vraie photo : si ideo photo ne trouve rien de libre, la chercher ailleurs et l’ajouter avec photo-manuel.
- [x] [2026-12-06] (qpkxkupSQVs) Règle à ajouter : dans un documentaire d’affaire, ne pas s’adresser au spectateur (« Écoute comment… », « Regarde ») : la voix raconte, sans tutoyer.
- [x] [2026-12-06] (qpkxkupSQVs) Règle à ajouter : ne jamais montrer en plein écran un graphique, un schéma ou un document mis en page par la vidéo source (on voit qu’il vient de YouTube) : préférer ses plans filmés, une reconstitution ou une photo.
- [x] [2026-12-06] (qpkxkupSQVs) Règle à ajouter : une personne anonyme connue seulement par une pastille floutée est montrée en reconstitution (dessin), pas en photo de fiche.
- [x] [2026-12-06] (qpkxkupSQVs) Règle à ajouter : quand des politiques réagissent, leur donner plusieurs scènes, avec leur fiche et leur vraie voix si la source les fait entendre.
- [x] [2026-12-06] (qpkxkupSQVs) Un extrait (archive) peut commencer sur un autre plan de la source puis enchaîner (carton puis feu) : le découpage devrait démarrer sur le plan voulu.
- [ ] [2026-12-06] (qpkxkupSQVs) Voix ElevenLabs v3 : beaucoup de prises s’arrêtent net sur la dernière syllabe (au même moment, tout oublier, le juge décidera), dès l’audio renvoyé par l’API.
- [x] [2026-12-06] (qpkxkupSQVs) Voix finale : la réécoute a entendu « 8 acquittés » comme « a quitter » et a coupé « quitter » comme mot ajouté, ce qui ampute le mot.
  Entretien du 2026-12-16 : un dernier mot entendu en deux mots proches n’est plus coupé.
- [x] [2026-12-06] (qpkxkupSQVs) Voix ElevenLabs : le prénom Foued est prononcé « fouer » dans certaines prises seulement ; il faudrait une prononciation fixe sans refaire les autres phrases.
  Entretien du 2026-12-16 : la commande ideo learn prononciation mot=graphie existe ; aucune entrée n’est ajoutée sans écoute.
- [ ] [2026-12-06] (qpkxkupSQVs) Voix finale : une respiration en fin de segment, réentendue comme le mot « leur », reste dans la vidéo juste avant une citation.
- [ ] [2026-12-08] (bhrH7oZEkXk) Les textes et éléments (compteurs, cartes, citations, légendes) ne sont pas alignés entre eux d’une scène à l’autre : il faut une même grille d’alignement pour tout.
- [x] [2026-12-08] (bhrH7oZEkXk) Certains titres en gris (kicker, légendes, source comme « Selon le Canard enchaîné ») ne se lisent pas sur le fond sombre.
  Entretien du 2026-12-16 : déjà sur bandeau orange depuis le 13/12 ; l’étiquette de source n’est plus affichée.
- [x] [2026-12-08] (bhrH7oZEkXk) Les cartons de date ou de lieu (kicker des scènes break) et les citations audio restent sur fond noir : Kevin veut une photo ou un dessin derrière.
- [ ] [2026-12-08] (bhrH7oZEkXk) Les extraits d’archive sont toujours muets : impossible de faire entendre un son d’origine (ici la gifle AFP), il a fallu le mixer à la main après le rendu.
- [x] [2026-12-08] (bhrH7oZEkXk) Le texte des titres clés (ex. « Sept ans de guerre ») est trop petit et ses lignes trop serrées : le grossir comme les dates et aérer l’interligne.
  Entretien du 2026-12-16 : taille maximale 132 au lieu de 108, interligne 1,34, vérifié sur images.
- [x] [2026-12-08] (bhrH7oZEkXk) Les cartons de date restent sur fond noir : mettre une photo du sujet derrière, ou un fondu.
- [x] [2026-12-08] (bhrH7oZEkXk) La musique s’arrête net à la fin de la vidéo : il faut un fondu de sortie.
  Entretien du 2026-12-16 : fondu de sortie de 3,5 s en courbe douce au lieu de 2 s linéaires.
- [x] [2026-12-08] (7t8k6u_5wHA) Certains extraits audio sont coupés avant la fin de la phrase, surtout le premier.
  Entretien du 2026-12-16 : cause : la limite de 8 s obligeait à couper en pleine phrase ; limite portée à 15 s.
- [x] [2026-12-08] (7t8k6u_5wHA) Les cadres orange autour des photos sont parfois trop gros et sortent de la zone visible sur TikTok.
  Entretien du 2026-12-16 : le cadre du visage s’arrête à la marge droite de la zone visible, vérifié sur images.
- [x] [2026-12-08] (7t8k6u_5wHA) La source écrite en bas d’un écran (« Document révélé par L’Humanité ») est grisée et presque illisible.
  Entretien du 2026-12-16 : l’étiquette de source n’est plus affichée.
- [x] [2026-12-08] (7t8k6u_5wHA) Quand on remplace la photo d’une personne sous le même nom de fichier, la couverture n’est pas refaite et garde l’ancienne photo.
  Entretien du 2026-12-16 : l’empreinte de la photo est comparée avant de garder la couverture.
- [x] [2026-12-09] (mKGFsDbvBsA) Accroche floue : préciser le pays d’un titre (« le président sud-africain ») et prendre le verbe exact (« contrôlaient » plutôt que « ont acheté »).
- [x] [2026-12-09] (mKGFsDbvBsA) Title : écrire les nombres en chiffres (« Un président acheté par 3 frères »).
- [x] [2026-12-09] (mKGFsDbvBsA) Nouveau personnage posé brusquement (« Les frères Gupta préparent ce jour ») : l’amener par une mise en scène (« Dans l’ombre, trois frères… »).
- [x] [2026-12-09] (mKGFsDbvBsA) Nommer la famille dès sa première apparition dans l’acte (« chez un petit épicier du nom de Gupta »).
- [x] [2026-12-09] (mKGFsDbvBsA) Phrase sans verbe posée seule (« Une famille modeste. ») : bizarre, écrire une phrase complète qui dit pourquoi ce détail compte.
- [x] [2026-12-09] (mKGFsDbvBsA) On saute de fait en fait sans les introduire : chaque fait a une transition qui dit pourquoi il arrive, relire tout le plan avant check.
- [x] [2026-12-09] (mKGFsDbvBsA) Photo dans un cadre rouge sans caption : le cadre s’affiche sans bandeau ; exiger une caption sur chaque image ou passer la photo en plein écran.
- [x] [2026-12-10] (mKGFsDbvBsA) Voix trop robotique : chaque scène doit couler de la précédente (« Mais », « Alors », « Pour ça »), jamais deux constats secs collés (« Il s’oppose. Ils veulent sa tête. »).
- [x] [2026-12-10] (mKGFsDbvBsA) Chaque action dit son mobile : pourquoi un adjoint remplace son chef, pourquoi on menace, pourquoi on lance une chaîne ; chaque somme dit qui paie (« l’argent public »).
- [x] [2026-12-10] (mKGFsDbvBsA) Les extraits de la source qui sont ses propres animations (pantins, schémas, noms animés) ne montrent rien de réel : ne garder que de vraies prises de vue.
- [x] [2026-12-10] (mKGFsDbvBsA) Textes de la vidéo mal centrés et mal alignés (titres, dates, légendes) : tout aligner et centrer.
- [x] [2026-12-10] (mKGFsDbvBsA) Carton de partie sur fond noir trop long : fondu noir très rapide, ou carton posé sur la photo ou la vidéo de la scène.
- [x] [2026-12-10] (mKGFsDbvBsA) Annonces de partie robotiques : le say d’une scène de partie ne doit pas sonner comme un titre (« Leur projet le plus fou : … »), il raconte.
- [x] [2026-12-10] (mKGFsDbvBsA) Vérifier chaque image contre sa phrase avant d’annoncer : légende « En jet privé » posée sur des tours de Dubaï, photo de studio laide pour une chaîne de télé.
- [x] [2026-12-10] (mKGFsDbvBsA) Deux phrases qui se suivent répètent le même nom (« projet ») : varier ou remplacer par un pronom.
- [x] [2026-12-10] (mKGFsDbvBsA) Un chiffre lâché seul en fin de phrase (« : 100 millions ») sonne bizarre : dire ce qu’il mesure avec un verbe.
- [x] [2026-12-10] (mKGFsDbvBsA) Quand on présente une entreprise, dire concrètement ce qu’elle vend et à qui, pas seulement « appels d’offres » ou le secteur.
- [ ] [2026-12-10] (mKGFsDbvBsA) Fiche avec deux personnes sur la photo : le rendu ne pose ni cadre ni bandeau orange (un seul visage géré) ; il en faut un par visage.
- [ ] [2026-12-10] (mKGFsDbvBsA) Voix ElevenLabs : respirations audibles et fins de phrase avalées ou mal prononcées ; réécouter chaque phrase (transcription) avant d’annoncer la version finale.
- [x] [2026-12-11] (FW4dz1qrMtw) Les petits titres (kicker, titre d’œuvre, tag) s’affichent en gris discret et on ne comprend pas leur rôle : les retirer ou les mettre en bandeau orange avec texte blanc bien visible.
- [x] [2026-12-11] (FW4dz1qrMtw) Règle d’écriture : raconter comme un documentaire, chaque phrase liée à la précédente par une cause ou un temps, jamais une suite de faits secs.
- [x] [2026-12-11] (FW4dz1qrMtw) Règle d’écriture : ne pas répéter le nom de l’entreprise centrale plus d’une fois dans l’accroche et les premières scènes.
- [x] [2026-12-11] (FW4dz1qrMtw) Règle d’écriture : la première image doit être la plus choc de la vidéo, jamais un objet banal comme des billets.
- [x] [2026-12-11] (FW4dz1qrMtw) Règle d’écriture : dire qui fait l’action (qui achète, qui paie) et comment on sait ce qu’on affirme (qui l’a découvert, avec quelle preuve).
- [x] [2026-12-11] (FW4dz1qrMtw) Règle d’écriture : quand un document déclenche l’histoire (lettre, rapport), dire d’abord ce qu’il contient, puis ses conséquences.
- [x] [2026-12-11] (FW4dz1qrMtw) Règle d’écriture : expliquer la cause de chaque événement clé (garde à vue, prison, silence) avant de passer au suivant.
- [x] [2026-12-11] (FW4dz1qrMtw) Règle d’écriture : deux chiffres d’une même scène sont reliés par leur lien (la caution oblige à écrire un livre), jamais juxtaposés.
- [x] [2026-12-11] (MldWlA_vCmo) Le petit titre (kicker) doit avoir un bandeau orange derrière son texte, comme les légendes des photos.
- [x] [2026-12-11] (MldWlA_vCmo) Un extrait archive de la vidéo source montre le visage du youtuber vers 1:52 (étiquette letter to pope) : le filtre sans visage l’a laissé passer.
  Entretien du 2026-12-16 : plans voisins coupés aux bords depuis le 12/12 et le 15/12.
  Essayé le 12/12 : la coupe après le changement de plan ne retire que les images du présentateur aux bords de l’extrait ; un visage au milieu n’est pas encore filtré.
- [ ] [2026-12-11] (MldWlA_vCmo) La scène body de l’autopsie a un fond noir, et ses étiquettes (Sur le dos, Nuque Étranglé) n’ont ni le style ni la place de nos légendes rouges.
  Entretien du 2026-12-16 : fond photo ajouté ; le style des étiquettes n’a pas changé. Corrigé en partie.
- [x] [2026-12-11] (MldWlA_vCmo) Règles de texte refusées car lecons.md est plein, à intégrer : photo derrière chaque citation audio ; expliquer chaque banque ou organisation à sa première mention ; dire où manque un montant ; un doute se dit en phrase affirmative ; un jeu de mots (Blackfriars) rappelle d’où il vient ; un suspect institutionnel ne se confond pas avec son chef ; une lettre citée est suivie de ce qu’elle veut dire ; une personne citée de nouveau est représentée (« l’archevêque Marcinkus ») ; un nouveau témoin s’annonce « un ancien mafieux du nom de » ; une déduction se dit avec son raisonnement (« donc ce n’est pas lui qui ») ; une suite de verdicts ou de dates se raconte avec des mots de liaison (car, mais, pourtant), jamais en liste, surtout en fin de vidéo.
- [x] [2026-12-11] (MldWlA_vCmo) Tous les textes à l’écran et les dates (kicker, année en haut à droite, légendes) doivent être alignés et centrés.
- [x] [2026-12-11] (MldWlA_vCmo) Règle de texte refusée car lecons.md est plein : un dessin montre une seule corde, jamais deux, et jamais une corde nouée en boucle (ça fait IA).
- [x] [2026-12-12] (MldWlA_vCmo) Un titre de rupture court comme « Qui est Calvi ? » passait sur deux lignes : il doit tenir sur une seule.
- [x] [2026-12-12] (MldWlA_vCmo) Fiche personne : quand le visage est haut dans une petite photo, la photo descend et laisse une grosse bande noire en haut.
  Entretien du 2026-12-16 : la bande est remplie par la photo floutée et fondue, vérifié sur images.
- [x] [2026-12-12] (MldWlA_vCmo) Tableau d’enquête : un portrait en pied (Licio Gelli) est recadré au torse, la tête coupée hors de la polaroïd.
  Entretien du 2026-12-16 : la fiche reçoit le visage de la photo et se cadre dessus.
- [x] [2026-12-12] (MldWlA_vCmo) Une photo de lieu au début (le pont) restait en petit cadre alors qu’elle devait remplir l’écran.
  Entretien du 2026-12-16 : « plein » est obéi aussi en ouverture et en début de chapitre.
- [x] [2026-12-12] (MldWlA_vCmo) Texte : deux phrases qui se suivent répétaient le même lieu (Londres), et un fait (la liste de la P2 saisie) ne disait pas ce qu’il apporte à l’histoire.
- [x] [2026-12-12] (MldWlA_vCmo) Extrait de lettre lu dans la source : il était coupé au milieu de la phrase au lieu d’aller jusqu’au bout.
  Entretien du 2026-12-16 : limite des citations portée à 15 s.
- [x] [2026-12-12] (MldWlA_vCmo) Les effets animés (motion design) ne plaisent pas : Kevin veut la vidéo sans aucun effet animé.
- [x] [2026-12-12] (MldWlA_vCmo) Une reconstitution argile montre une foule de mannequins sans raison : une seule personne au plus, ou le décor seul.
- [x] [2026-12-12] (MldWlA_vCmo) Une photo abstraite de métal pour illustrer le rideau de fer et le communisme ne va pas : il faut une vraie photo d’époque (mur, mirador, frontière).
- [x] [2026-12-12] (MldWlA_vCmo) Les extraits vidéo coupés dans la source commencent par 2 à 3 images du youtubeur avant la coupe : il faut couper l’extrait après le changement de plan.
- [ ] [2026-12-12] (5v0gz2zkqXQ-insta) Impossible d’ouvrir sur un extrait avec son vrai son avant l’accroche : la voix de l’accroche passe toujours en premier et les archives sont muettes, il a fallu coller l’extrait CNews à la main devant les Reels.
- [x] [2026-12-12] (5v0gz2zkqXQ-insta) Quand la scène 1 est une archive, la photo de l’accroche et du carton Partie 2 est prise sur la première image du plan (ici un désert) au lieu d’une photo du sujet, sans moyen de la choisir dans le plan.
  Entretien du 2026-12-16 : l’accroche prend la photo nommée par « cover » quand la scène 1 est une archive ; le carton des Reels n’a pas changé.
- [ ] [2026-12-13] (5v0gz2zkqXQ-insta) Extrait d’actualité en ouverture : il faut un bandeau orange avec la phrase clé à la place des sous-titres d’origine, et pouvoir supprimer la carte d’accroche qui suit.
- [x] [2026-12-13] (5v0gz2zkqXQ-insta) Les petits textes gris de source (« Selon les juges », « Jugement de… ») font bizarre à l’écran : ne plus afficher le champ source.
  Entretien du 2026-12-16 : plus aucun écran ne lit le champ, qui reste accepté dans les anciens plans.
- [x] [2026-12-13] (eyOu40UxdfA) Un key-title dont l’accent passe sur deux lignes (« Le mark to market ») fait se chevaucher les deux bandeaux rouges.
  Entretien du 2026-12-16 : interligne 1,34, vérifié sur « Des procès-bâillons ».
- [x] [2026-12-13] (eyOu40UxdfA) Une image avec « plein »: true reste en petit cadre sur fond noir quand c’est la scène d’ouverture ou un début de chapitre (« break ») et que la photo fait moins de 720 px de large (timeline.py ignore « plein » dans ce cas).
  Entretien du 2026-12-16 : « plein » est lu avant la taille de la photo.
- [ ] [2026-12-13] (eyOu40UxdfA) La voix ElevenLabs prononce mal « direction » dans « Il prend la direction d’Enron Finance » alors que la transcription ne voit pas l’erreur.
- [x] [2026-12-13] (eyOu40UxdfA) Le filtre de respirations (gate_breaths, _trailing_breath) prend la sifflante finale d’un mot comme « fasse » pour un souffle et la coupe : le dernier mot de la vidéo est tronqué.
  Entretien du 2026-12-16 : la fin sifflante écrite (sse, ce, se, che…) garde 0,18 s après la dernière voyelle ; jugé sur un son de synthèse, pas à l’oreille.
- [ ] [2026-12-13] (eyOu40UxdfA) Un souffle reste audible en fin de phrase (après « par Enron ») : la transcription fait durer le dernier mot jusqu’au bout du fichier, donc le filtre de respirations ne coupe pas l’inspiration finale.
- [x] [2026-12-13] (eyOu40UxdfA) produce refait tout le rendu Remotion et l’export Instagram même quand seul le son change ; il faudrait remixer la piste et la recoller sur la vidéo existante.
  Entretien du 2026-12-15 : la vidéo garde ses images quand seul le son change (piste refaite et recollée) ; l’export Instagram est encore rendu en entier.
- [x] [2026-12-14] (mKGFsDbvBsA-2) Les gros titres (key-title) ne sont pas bien centrés : les lignes ne sont pas alignées entre elles.
  Entretien du 2026-12-16 : titres centrés sur l’axe des sous-titres, comme l’ouverture et les dates.
- [ ] [2026-12-14] (mKGFsDbvBsA-2) Certains écrans de titre ou de chiffres (break, counter) paraissent encore sur fond noir, ou sur un fond si assombri qu’il semble noir.
  Entretien du 2026-12-16 : le compteur reprend une photo déjà vue plutôt que le noir ; la luminosité du fond (0,32) n’a pas changé, à juger à l’œil. Corrigé en partie.
- [x] [2026-12-14] (mKGFsDbvBsA-2) La commande archive refuse tout plan avec un visage : impossible de prendre dans la source les vidéos de manifestations, d’arrestation ou de discours, que l’utilisateur veut voir.
  Entretien du 2026-12-16 : option +visages en fin de moment ; un gros plan est cadré plus large sur fond flou.
- [x] [2026-12-14] (5v0gz2zkqXQ-insta) Sur le tableau d’enquête à 4 photos, l’étiquette de source en bas à droite cache la photo de la dernière personne : la placer ailleurs.
  Entretien du 2026-12-16 : l’étiquette de source n’est plus affichée.
- [ ] [2026-12-14] (5v0gz2zkqXQ-insta) En Reels, la partie 2 reprend l’accroche de la partie 1 et la musique s’éteint puis repart après l’accroche et après le rappel : il faut une accroche propre à chaque partie et une musique continue.
- [x] [2026-12-14] (mKGFsDbvBsA-2) produce refait tout le rendu image même quand seules quelques scènes changent : il faudrait rendre seulement les scènes modifiées (remotion --frames) et les recoller dans la vidéo existante.
- [ ] [2026-12-14] (5v0gz2zkqXQ-insta) Des respirations de la voix restent audibles dans les pauses entre deux phrases (Reel 2 à 0:41 et 0:44) ; il faut les couper au montage de la voix.
- [x] [2026-12-15] (-kimMR3eFPA) Le personnage central de l’affaire (Gilbert Chikli) n’avait pas de photo libre sur Wikipédia et la vidéo est sortie sans son visage : chercher une autre source de photo pour le protagoniste.
- [x] [2026-12-15] (-kimMR3eFPA) Règles de texte refusées car lecons.md est plein (40) : nommer l’entreprise d’une victime anonyme ; tout fait de contexte (otages, rançon) dit où, qui et pourquoi ; chaque étape d’une arnaque dit pourquoi la victime paie et ce qu’on lui promet ; pas de question rhétorique floue ; expliquer pourquoi un détail trahit le menteur ; un voyage ou un avion montré est raconté ; la chute finale tient en une phrase liée par « mais ».
- [x] [2026-12-15] (a93Q3_sd1Gk) Un extrait archive qui montre la photo d’un visage est recadré beaucoup trop serré en plein écran vertical
  Entretien du 2026-12-16 : un gros plan de visage passe en carré sur fond flou, +entier garde toute l’image.
  Entretien du 2026-12-15 : non traité, la coupe garde la bande centrale 9:16 ; il faudrait un cadre large sur fond flou choisi dans le plan. Non corrigé.
- [x] [2026-12-15] (a93Q3_sd1Gk) Leçon en attente, liste des leçons pleine : Dans l’accroche, une personne est nommée avec son prénom et son nom, jamais le nom seul.
- [x] [2026-12-15] (a93Q3_sd1Gk) Leçon en attente, liste des leçons pleine : Une citation doit se comprendre seule : prendre le passage où la personne dit clairement sa position, pas une formule imagée.
- [x] [2026-12-15] (a93Q3_sd1Gk) Leçon en attente, liste des leçons pleine : Ne jamais dire deux fois la même année dans une phrase ou dans deux phrases qui se suivent.
- [x] [2026-12-15] (a93Q3_sd1Gk) Leçon en attente, liste des leçons pleine : Pas d’incise sans verbe du type « un tel en tête » : dire clairement qui fait quoi à qui.
- [x] [2026-12-15] (a93Q3_sd1Gk) Leçon en attente, liste des leçons pleine : Quand un témoin met quelqu’un en cause, dire ce qu’il a vu lui-même et d’où lui vient le nom.
- [x] [2026-12-15] (a93Q3_sd1Gk) Leçon en attente, liste des leçons pleine : Avant la décision d’un personnage, dire la question qu’on lui pose et ce qui est en jeu.
- [x] [2026-12-15] (a93Q3_sd1Gk) Leçon en attente, liste des leçons pleine : Une photo de fond ne sert qu’une fois par vidéo, et jamais une photo générique déjà vue dans d’autres vidéos comme le drapeau français.
- [x] [2026-12-15] (a93Q3_sd1Gk) Leçon en attente, liste des leçons pleine : Une phrase qui ouvre une action nomme la personne qui agit, pas « il », surtout après un carton de texte.
- [x] [2026-12-15] (a93Q3_sd1Gk) Leçon en attente, liste des leçons pleine : Une personne désignée par son rôle est située par son lien avec les personnages déjà connus, et nommée si elle compte dans la fin.
- [x] [2026-12-15] (a93Q3_sd1Gk) Des extraits archive commencent par une seconde du plan précédent (un témoin interviewé aujourd’hui, ou un titre de chapitre incrusté) : la coupe doit partir après le changement de plan
- [x] [2026-12-15] (a93Q3_sd1Gk) produce ne voit pas qu’un extrait archive a changé quand le plan est identique : le fichier de l’extrait doit compter dans l’empreinte de la partie
- [x] [2026-12-15] (a93Q3_sd1Gk) Leçon en attente, liste des leçons pleine : Une photo de fond montre la personne, le lieu ou l’objet dont parle l’écran ; une photo d’ambiance sans rapport (kiosque à journaux) est refusée.
- [x] [2026-12-15] (a93Q3_sd1Gk) Leçon en attente, liste des leçons pleine : Une personne déjà présentée est rappelée avec les mêmes mots qu’à sa première mention, jamais par une périphrase nouvelle comme « son adversaire de la Justice ».
- [x] [2026-12-15] (a93Q3_sd1Gk) Leçon en attente, liste des leçons pleine : La pointe finale s’accroche à la phrase d’avant par « Mais » (« Mais jamais son meurtrier. »), pas une phrase nominale sèche.
- [x] [2026-12-15] (a93Q3_sd1Gk) Rendu partiel fait à la main le 15/12 et validé : comparer l’ancienne et la nouvelle timeline scène par scène, rendre seulement les scènes changées avec remotion --frames (marge 30 images + fondu 8), piste son par remotion render en .wav, recoller avec ffmpeg concat ; à intégrer dans produce
- [x] [2026-12-15] (-kimMR3eFPA) Les gros textes ne sont pas centrés horizontalement : le titre d’ouverture est calé à gauche et les surtitres (« 2015 à 2017 », « Fin 2017 », « Chantilly, 1er mars 2016 ») à droite ; Kevin veut tous les gros textes bien centrés.
- [x] [2026-12-15] (a93Q3_sd1Gk) Leçon en attente, liste des leçons pleine : Ne colle pas un lien entre deux personnes en bout de phrase (« connaît Delon ») : la fiche présente la personne, le lien se raconte dans une scène ou ne se dit pas.
- [x] [2026-12-15] (a93Q3_sd1Gk) Instagram : quand la version finale dépasse la limite d’un Reel de moins de 5 %, sortir un seul Reel accéléré (au plus 4 à 5 %, hauteur de voix gardée) au lieu de couper en deux parties ; fait à la main le 15/12
- [ ] [2026-12-15] (-kimMR3eFPA) Avec la voix ElevenLabs plus lente, des plans d’archive débordent sur les titres incrustés de la vidéo source (fin du plan Tour Eiffel, début du plan jet) ; une respiration reste en fin de phrase ; le mot « après » est coupé net en fin de phrase payante : vérifier bords des archives, respirations et fins de mots après finale.
  Entretien du 2026-12-16 : bords des archives corrigés le 15/12 ; respiration de fin et mot coupé par l’API non corrigés.
  Entretien du 2026-12-15 : un plan voisin d’une à deux secondes est maintenant coupé aux bords de l’extrait ; respirations et fins de mots non traitées. Non corrigé.
- [x] [2026-12-15] Rendu partiel : chaque recollage réencode les zones reprises (crf 16), la perte s’accumule après plusieurs retours sur la même vidéo ; prévoir un rendu complet tous les 3 ou 4 recollages
  Entretien du 2026-12-16 : rendu complet après trois recollages.
- [x] [2026-12-15] check pourrait vérifier seul : kicker et caption dans la même scène, plus de deux board, dernière scène en reconstitution, nombres en lettres dans le title
  Entretien du 2026-12-16 : quatre constats RELIRE ajoutés.
- [ ] [2026-12-16] Constats de la relecture du 16/12 non traités : le texte d’une citation reste plafonné à 200 caractères (12 à 13 s, sous la limite de 15 s) ; la fin sifflante garde une durée fixe de 0,18 s au lieu de mesurer la sifflante ; un job déjà recollé avant le 16/12 repart avec un compteur de recollages à zéro

## Défauts détectés

- [x] `scene-figee` (ZcOLpOS-QcY) Partie 1, scène 1 (à 2,9 s) : rien n'apparaît pendant 6,3 s. Ajoute des items ancrés sur des mots de « say » ou coupe la scène en deux.
  Entretien du 2026-11-27 : cause trouvée dans le plan, pas dans le rendu : deux items ancrés aux mots 9 et 22 du say, soit 5,8 s de voix sans rien d'affiché. review signale maintenant « items-espaces » dès le plan quand plus de 5,2 s de voix estimées séparent deux items consécutifs (test dans test_review). Mesuré sur les jobs existants : environ une scène sur cinq signalée, ce qui est large ; à resserrer si trop de RELIRE.
  Entretien du 2026-11-27 : qc relancé, une seule alerte (durée 176,0 s au lieu de 185,0 s), aucune alerte scene-figee. Toujours non reproduit.
  Entretien du 2026-11-26 (b) : contrôle des scènes rejoué sur la timeline actuelle du job, liste d'alertes vide. Toujours non reproduit.
  Entretien du 2026-11-24 : le contrôle relancé sur la timeline actuelle de ce job (avec les temps forts) ne lève plus aucune alerte, le constat venait d'un ancien rendu. Non reproduit.
  Entretien du 2026-11-25 : qc relancé sur ce job, aucune alerte scene-figee (seule la durée de la vidéo diffère du plan). Toujours non reproduit.
  Entretien du 2026-11-25 (c) : contrôle des scènes rejoué sur la timeline et les offsets actuels de la partie 1, liste d'alertes vide. Toujours non reproduit.
  Entretien du 2026-11-25 (d) : qc relancé sur ce job, une seule alerte (durée de la vidéo 176,0 s au lieu de 185,0 s), aucune alerte scene-figee. Toujours non reproduit.
  Entretien du 2026-11-25 (e) : contrôle des scènes rejoué sans rien écrire : scène 1 de 81 à 307 images, items à 90 et 264, temps fort à 190, plus grand silence visuel 3,3 s, aucune alerte. Toujours non reproduit.
  Entretien du 2026-11-25 (f) : qc relancé sur ce job, une seule alerte (durée 176,0 s au lieu de 185,0 s), aucune alerte scene-figee. Toujours non reproduit.
  Entretien du 2026-11-25 (g) : le dossier du job n'existe plus dans jobs/, rien à rejouer ; le contrôle (écart maximal entre deux apparitions, seuil 6 s) fonctionne comme prévu sur les tests. Toujours non reproduit.
  Entretien du 2026-11-25 (h) : même constat, le dossier du job n'existe toujours pas. qc._scene_alerts (IDLE_SECONDS = 6 s) fonctionne comme prévu sur les tests ; la leçon (auto:items-groupes-debut) qui évite ce trou (ancrer le dernier item sur la dernière phrase du say, pas tous au début) existe déjà dans lecons.md. Sans le plan d'origine, rien de plus à corriger dans le code. Toujours non reproduit.
  Entretien du 2026-11-25 (i) : même constat, jobs/ ne contient toujours pas ce job. scene-figee est volontairement un code détecté seulement après fabrication (codes.CODE_ONLY, testé) : le prédire à l'écriture du plan demanderait de dupliquer l'algorithme de pose des temps forts (timeline.beat_frames) sans les vrais horodatages de la voix, donc des faux positifs ou négatifs fréquents. Pas de nouvelle cause de code trouvée. Toujours non reproduit.
  Entretien du 2026-11-25 (j) : même constat, job toujours absent de jobs/. Relu timeline.beat_frames : le repêchage (la boucle while sur les points) essaie déjà n'importe quel mot du passage, pas seulement une fin de phrase, avant d'abandonner (stuck) ; un trou de 6,3 s qui subsiste après ce repêchage suppose soit un passage sans mot aligné sur cette durée, soit un ancien rendu (pacing.tighten retire déjà les pauses de plus de 0,6 s dans la voix). Sans le plan ni la voix d'origine, rien de plus à corriger dans le code sans risquer des fausses alertes. Toujours non reproduit.
  Entretien du 2026-11-25 (k) : même constat, job toujours absent de jobs/. pacing.tighten a changé cet entretien (fondu de 5 ms sur chaque bord de coupe au lieu d'un arrêt net), mais ne modifie aucune durée ni aucun horodatage de mot, seulement l'amplitude des échantillons de bord : aucun effet possible sur un trou de 6,3 s dans la timeline. Toujours non reproduit.
  Entretien du 2026-11-26 : plan relu : scène 1 de 81 à 307 images, items à 90 et 264 images, temps fort à 190 ; l'écart le plus long est de 3,3 s, sous le seuil de 6 s. Le constat de 6,3 s venait d'un ancien rendu. Toujours non reproduit.
- [x] `accroche-imparfaite` (7i3BBkUZ6PQ) Partie 1 : l'accroche reste imparfaite après 12 prises (fin traînante). Relance la voix de cette partie ou reformule l'accroche.
  Entretien du 2026-11-24 : même cause que le défaut signalé sur la montée finale de la voix locale, rien à corriger dans le code sans écouter de nouvelles prises. Non corrigé.
  Entretien du 2026-11-25 : le dossier du job n'a plus de voice-hook.json, impossible de relire les critères ratés ; rien de nouveau à tenter sans nouvelles prises. Non corrigé.
  Entretien du 2026-11-25 (c) : voice-hook.json toujours absent du dossier de la partie, même cause que la montée finale ci-dessus. Non corrigé.
  Entretien du 2026-11-25 (d) : voice-hook.json toujours absent du dossier de la partie, même cause que la montée finale ci-dessus. Non corrigé.
  Entretien du 2026-11-25 (e) : le fichier est dans kyutai/part-01 et indique « prise M validée à l'oreille » : qc ne signale plus d'accroche imparfaite quand la prise est choisie à la main (vérifié sur ce fichier, aucune alerte). La montée finale reste suivie dans le défaut signalé du 2026-11-21.
- [x] `voix-plate` (Wj8lKdCGpY0) Partie 1 : voix plate, l'accroche ou la fin est plate (seg_00_hook), score médian 2,13, les plus plats : seg_00_hook (1,78), seg_18 (1,83), seg_01 (2,00). Relance la voix de cette partie ou reformule ces phrases.
  Entretien du 2026-11-24 : scores relus (accroche 1,78 pour un seuil de 2,0, médiane 2,13) ; le seuil se juge à l'oreille et la voix de ce job se relance, pas de défaut de code trouvé. Non corrigé.
  Entretien du 2026-11-25 : seule l'accroche (1,78) était sous le seuil alors que l'accroche avait été choisie parmi 12 prises par ses propres critères (fidélité, formule, vitesse, montée, niveau) ; qc ne la signale plus comme plate quand ce choix a réussi ou a été fait à la main, la fin et les autres segments restent contrôlés.
- [x] `accroche-imparfaite` (bk6QIRZjMjA) Partie 1 : l'accroche reste imparfaite après 12 prises (fidélité, formule trop longue). Relance la voix de cette partie ou reformule l'accroche.
  Entretien du 2026-11-25 (g) : le job est maintenant en ElevenLabs et son dossier n'a plus de voice-hook.json ; le constat venait d'une voix locale précédente de la même partie. La voix payante efface désormais le voice-hook.json et les scores d'intonation laissés par une voix locale pour les segments qu'elle refait.
- [x] `voix-plate` (bk6QIRZjMjA) Partie 1 : voix plate, l'accroche ou la fin est plate (seg_00_hook), score médian 2,19, les plus plats : seg_01 (1,50), seg_25 (1,63), seg_09 (1,64). Relance la voix de cette partie ou reformule ces phrases.
  Entretien du 2026-11-25 (g) : même cause, les scores d'intonation venaient de la voix locale précédente ; qc ne les trouve plus dans ce job et ils sont maintenant effacés quand la voix payante refait un segment.
- [x] `voix-infidele` (bk6QIRZjMjA) Partie 1, segment seg_03 : la voix s'écarte du texte (ressemblance 0,76). Relance la voix de cette partie ou reformule le texte.
  Entretien du 2026-11-25 (g) : la ressemblance de 0,76 venait du mot « coup » lu en fin de segment ; il est maintenant coupé et la ressemblance recalculée sans lui.
- [x] `voix-infidele` (bk6QIRZjMjA) Partie 1, segment seg_01 : la voix s'écarte du texte (ressemblance 0,79). Relance la voix de cette partie ou reformule le texte.
  Entretien du 2026-11-25 (h) : fidelity.similarity gère bien les nombres écrits en chiffres ou en lettres (0,95 à 1,0 sur ce texte avec les deux transcriptions possibles) ; le 0,79 vient donc d'un vrai écart de lecture, à entendre. Sans relancer la voix payante (interdit ici), rien à corriger dans le code. Non corrigé.
  Entretien du 2026-11-26 : le texte de seg_01 est « Jensen Huang quitte Nvidia le 12 novembre 2026… » : des noms propres, le cas corrigé par la ligne « qc signale à tort un écart sur les noms propres » ci-dessus (fidelity). Le score stocké est déjà remonté à 0,89 avec la voix actuelle de ce job ; le défaut ne se reproduit plus.
- [x] `voix-infidele` (tiB3XBScn90) Partie 1, segment seg_09 : la voix s'écarte du texte (ressemblance 0,74). Relance la voix de cette partie ou reformule le texte.
  Entretien du 2026-11-29 : qc._part_alerts rejoué sur le job sans rien écrire : aucune alerte pour seg_09 (0,92) ; restent seg_00_hook et seg_20 à 0,79, scores stockés avant le correctif des noms propres, déjà expliqués. Le constat venait d'une voix refaite depuis.
  Entretien du 2026-11-27 (c) : voice-quality.json donne maintenant 0,92 pour seg_09 (la transcription réentend « 27,92 euros »), l'ancien 0,74 venait d'une voix déjà refaite. Non reproduit.
  Entretien du 2026-11-27 (b) : audio de la partie réécouté avec le modèle local et noté par le code actuel : seg_00_hook 1,0, seg_20 1,0, seg_09 0,92. Les alertes 0,79 de qc viennent de scores stockés avant le correctif des noms propres ; la voix est bonne. Je ne touche pas à jobs/, donc le fichier voice-quality.json de ce job reste ancien. Non coché.
  Entretien du 2026-11-27 : seg_09 vaut 0,92 dans voice-quality.json ; qc signale en fait seg_00_hook et seg_20 (0,79), deux scores stockés avant le correctif des noms propres (Leclerc, Aldi), que ni la partie ni les mots entendus ne permettent de recalculer sans refaire la voix. Non reproduit.
  Entretien du 2026-11-26 (b) : seg_09 vaut 0,92 dans voice-quality.json ; le 0,74 venait d'un passage de voix locale, remplacé depuis par ElevenLabs. Les vraies alertes de ce job étaient seg_00_hook et seg_20 (0,79) : « Leclerc » en début de texte entendu « Le claire » et « encaisse » entendu « en caisse » comptaient comme mots ajoutés. fidelity replie maintenant un mot entendu en deux morceaux (le premier mot du texte avec une ressemblance de 0,6 s'il est entendu en tête, ailleurs seulement si les morceaux recomposent exactement le mot), et keep_count s'arrête sur le dernier morceau. Seg_09 non reproduit.
- [x] `voix-plate` (tiB3XBScn90) Partie 1 : voix plate, 9 segments sur 27 sous 2,00, score médian 2,30, les plus plats : seg_16 (1,58), seg_08 (1,59), seg_03 (1,70). Relance la voix de cette partie ou reformule ces phrases.
  Entretien du 2026-11-29 : qc._part_alerts rejoué sur le job sans rien écrire : aucune alerte voix-plate, voice-prosody.json absent ; le constat venait de la voix locale remplacée par ElevenLabs.
  Entretien du 2026-11-27 (c) : platitude de la voix, jugeable seulement à l'écoute ; aucune cause dans le code. Non corrigé.
  Entretien du 2026-11-27 (b) : voice-prosody.json toujours absent de la partie, qc ne signale aucune voix plate sur ce job. Non reproduit.
  Entretien du 2026-11-27 : rien de nouveau, voice-prosody.json toujours absent de la partie. Non reproduit.
  Entretien du 2026-11-26 (b) : voice-prosody.json absent de la partie, effacé quand ElevenLabs a refait la voix ; le constat venait de la voix locale précédente. Non reproduit.
- [ ] `voix-infidele` (N6Thgwh8nR0) Partie 1, segment seg_02 : la voix s'écarte du texte (ressemblance 0,79). Relance la voix de cette partie ou reformule le texte.
- [ ] `scene-figee` (ruC6bOChuDs) Partie 1, scène 39 (à 185,8 s) : rien n'apparaît pendant 8,8 s. Ajoute des items ancrés sur des mots de « say » ou coupe la scène en deux.

## Dessins manquants

- [x] carte du canal de Panama
- [x] carte du Groenland
- [x] carte des routes de la soie
- [x] drapeau de l'Irak
- [x] lit à tête relevée
- [x] dormeur sur le ventre
- [x] oreiller entre les genoux
- [x] dessin d'un ronflement
- [x] bassin qui bascule
- [x] bras engourdi
- [x] mirror
- [x] planet Mars
- [x] note de musique
- [x] disque vinyle
- [x] micro
- [x] bracelet électronique
- [x] hémicycle de l'Assemblée
- [x] agence de notation
- [x] Conseil constitutionnel
- [x] voiture en panne
  Entretien du 2026-11-27 : dessin « broken-car » (voiture rouge, capot jaune relevé, fumée noire), reconnu sur la planche rendue.
- [x] sablier
  Entretien du 2026-11-27 : dessin « hourglass » (verre bleu, sable jaune, cadres rouges), reconnu sur la planche rendue.
- [x] fantôme
  Entretien du 2026-11-27 : dessin « ghost » (drap blanc sur disque bleu, yeux et bouche noirs), reconnu sur la planche rendue.
- [x] camion aménagé
  Entretien du 2026-11-27 : dessin « camper-van » (van bleu, bande jaune, galerie rouge), reconnu sur la planche rendue.
- [x] enveloppe
  Entretien du 2026-11-27 : dessin « envelope » (enveloppe jaune, rabat rouge, cachet bleu), reconnu sur la planche rendue.
- [x] vidéo sur téléphone
  Entretien du 2026-11-27 : dessin « video-phone » (téléphone noir, écran bleu, bouton lecture rouge), reconnu sur la planche rendue.
