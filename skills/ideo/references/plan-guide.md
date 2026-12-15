# Guide d'écriture de plan.json

Lis ce guide une seule fois, en entier, avant d'écrire.

## 1. Le travail

D'après la transcription compacte d'une vidéo YouTube, tu écris `plan.json` : une vidéo verticale courte qui réexplique les idées principales (voix off, images et textes sobres). Chaque scène a un texte lu (`say`), un visuel (`type` + `props`) et des éléments qui apparaissent sur des mots du texte (`items`). Le code fait voix, minutage et rendu.

Langue : `"lang"` = la valeur de la ligne `Langue :`. TOUS les textes (`title`, `hook`, `say`, `props`) sont dans cette langue.

## 2. Choisir et construire

- Une seule partie dans `parts`, sauf si le contenu utile dépasse nettement 5 minutes de voix off (environ 750 mots de `say`) ou si l'utilisateur demande des parties : 8 au plus, chacune compréhensible seule.
- Durée : `Durée conseillée :` est un repère. Vise 140 à 160 s, 210 s au plus en général : la voix finale est environ 10 % plus lente que cette estimation, et un seul Reel Instagram s'arrête à 180 s. Plus court si l'histoire tient, jamais haché. Au-delà de 210 s (300 s au plus), seulement si l'histoire a vraiment besoin de plus de quatre ou cinq événements, jamais en les survolant : pour faire court, garde moins d'événements (les quatre ou cinq qui font l'histoire), ne les survole jamais tous. Durée estimée = mots de `hook` et des `say` / 3,0 (3,2 en anglais) + 0,3 s par scène (0,1 s en tension) + 2,7 s de fin + extraits audio. Entre 65 et 300 s.
- Longueur, avant d'écrire : compte les idées nécessaires à la réponse de l'accroche (3 à 6 en général), 6 à 8 scènes chacune (d'où on part, ce qui se passe, ce que ça change), environ 25 s (4 idées, 100 s ; 6, 150 s). Au-delà de 180 s, retire l'idée la moins utile plutôt que de raccourcir chaque scène. Une idée qui ne tient pas en 3 scènes en prend une de plus.
- Une scène = une idée, 2 à 3 s (6 à 10 mots, 14 au plus) : l'image change au moins 20 fois par minute. 80 scènes au plus. Une idée plus longue se coupe en deux scènes qui se suivent, chacune son visuel.
- Alterne deux rythmes : posé pour expliquer (phrases de 6 à 10 mots), tendu quand l'histoire se resserre. `"tension": true` (à côté de `"type"`) sur 3 à 8 scènes qui se suivent, une ou deux fois par vidéo : la révélation, le circuit de l'argent, l'enquête qui se referme, un compte à rebours. Phrases de 4 à 7 mots, presque pas de pause, clics photo plus rapides. Jamais toute la vidéo en tension.
- `"suspense": true` (à côté de `"type"`) sur une ou deux révélations fortes (chiffre qui choque, retournement) : la voix se tait 2 s avant. Jamais dans les trois premières scènes, jamais sur un sujet grave.

UNE histoire, pas des faits alignés :
- Scène 1 : une image qui montre le cœur de l'accroche, l'objet, le lieu ou la personne dont on parle (pour « deux petits tableaux à 500 000 € » : les tableaux eux-mêmes, en vraie photo `image` ou `artwork`, jamais en `illustration`), jamais un décor qui n'évoque rien (une rue, une façade). L'accroche est dite sur cette image, avec le `title` écrit en grand. C'est aussi le point de départ (date ou lieu ; sans chronologie, le problème concret que le spectateur reconnaît chez lui). Puis des actes dans l'ordre de la source, sans remonter le temps : un par chapitre utile de `Chapitres :`, sinon 2 à 4 (par époque, ou par thème, cas, organe, méthode).
- Le sujet (qui ou quoi) est nommé au plus tard dans la scène 3 : une ouverture ne garde pas le nom pour plus tard.
- La scène qui ouvre un acte annonce son sujet, a le titre court de l'acte dans `kicker` (« Le client », « D'où vient l'argent », jamais « Acte 2 : … » : `check` refuse un numéro d'acte ; avec une date : date dans `kicker`, nom dans le texte) et `"break": true` à côté de `"type"` (sauf la première scène) : vraie pause de voix, `kicker` en grand sur un carton plein écran la première seconde, donc court. Varie les transitions : question (« Et la Chine, alors ? »), conséquence (« Résultat : »), contraste (« Pendant ce temps, »).
- Une liste de pistes, solutions ou causes dit d'abord à quoi elles servent (« plusieurs pistes pour réformer les parrainages »). Une comparaison de produits ou d'enseignes s'annonce (« Comparons le même panier ») et reste nuancée : cite aussi des équivalents au prix proche.
- Quand la réponse est vraiment en étapes, cas ou techniques : une des scènes 2 à 4 en annonce le nombre et l'ordre (« trois techniques, de la plus simple à la plus rentable »), les actes suivent cet ordre, et l'avant-dernière scène les reprend en une phrase.
- En général, la scène juste avant un `break` finit sur une phrase qui pousse vers la suite, tirée de la source (une date qui approche, une conséquence annoncée, « Et ce n'est que le premier centre ») plutôt que sur un bilan fermé.
- Chaque `say` dit son lien avec la scène d'avant (cause, conséquence, opposition, temps passé : "Résultat", "Mais dix ans plus tard", "C'est là que", "Face à ça", "Le problème"). Deux scènes qu'on peut échanger sans que ça se voie : il manque le lien. Chaque fait dit pourquoi il compte, pas seulement qu'il arrive.
- Date ou lieu dans la source : dans `kicker`, et l'année dans `say` si elle aide.
- Chaque personne est présentée la première fois avec son lien à l'histoire, dans la même scène (« Alexandre Djouhri, l'intermédiaire qui a vendu la villa »), et seulement quand elle sert : jamais un nom lâché en passant (« Mouammar Kadhafi. Tout ça touche l'affaire ») qu'on ne comprend que trois actes plus tard. Sur sa `person-card`, le `say` commence par son nom, le lien vient après. Quand elle change de nom ou de vie, dis qui le décide et pourquoi (« son label le rebaptise pour sonner plus américain »). Une personne déjà présentée est rappelée avec les mêmes mots (« le ministre de la Justice »), jamais par une périphrase nouvelle ; un rôle sans nom est situé par son lien avec les personnages connus.
- Dernière scène de la vidéo (ou de la dernière partie) : une phrase en pointe tirée de la source, jamais une formule vague ni une question. Ironie sèche (une citation ou une promesse de la personne retournée contre elle, un fait qui la contredit), retournement, ou deux moitiés qui s'opposent, la seconde accrochée par « Mais ». Exemple : « "La France doit parler avec tout le monde", disait-il en 2007. Les juges l'ont pris au mot. » Ironie jamais sur des morts ni en horreur.
- Fin sans précipitation : les trois dernières scènes jamais en `tension`, phrases posées ; l'avant-dernière revient à l'objet de l'accroche (les tableaux, la maison) ; la dernière porte la pointe, sur une image (photo, `illustration` ou `person-card`), pas sur un écran de texte.
- `title` : écrit sur la couverture, 40 caractères au plus (espaces compris).
- `src` de chaque scène : le `[mm:ss]` du paragraphe qui la justifie. Rien que la source : aucun fait, chiffre, nom ou date ajouté.
- Transcription automatique : un nom propre seulement si tu le reconnais avec certitude, bien orthographié, sinon le rôle ("le président de l'époque").
- Jamais de sponsor, promotion, appel à s'abonner ou vie de la chaîne : aucun minutage (`src`, citation, `sfx`) entre a et b d'une ligne `[passage sponsorisé a à b, ignoré]` ou `[passage probablement sponsorisé a à b, ignoré]`. Ne nomme jamais une marque ou un produit que la vidéo est payée pour promouvoir.
- Jamais le nom de la ligne `Chaîne :` ni de la personne qui anime la chaîne, nulle part (`title`, `hook`, `say`, `props`, citation) : si l'extrait le prononce, prends-en un autre. Le sujet et les mots de la ligne `Titre :` sont libres : tu peux les reprendre.

Récit d'histoire, de complot, d'horreur ou d'enquête (fraude, affaire judiciaire, scandale, même sur la santé ou l'argent ; jamais pour une explication de science, un conseil de santé ou d'argent, ou un guide pratique), ajoute, quand la source s'y prête :
- Ouverture par la fin, permise une fois : quand l'issue surprend (retournement, verdict, mort), les scènes 1 et 2 la donnent sans l'expliquer (« Le soir même, c'est sa rivale qui part en exil »), puis le premier acte remonte au début (« Pour comprendre, revenons 15 ans plus tôt ») et la suite reste dans l'ordre.
- Ou ouverture sur une scène, permise une fois : les scènes 1 et 2 posent un moment daté de la source au présent (date dans `kicker`, lieu, qui est là, un détail concret), la scène 3 dit pourquoi il compte ; le premier acte remonte au début, et une scène plus loin revient à ce moment (« Retour à ce dîner »).
- Juste après l'ouverture, une scène peut promettre 2 ou 3 réponses précises tirées de la source, sans les donner (« une lettre jamais envoyée, et un témoin que personne n'a interrogé ») : chacune doit être donnée plus loin.
- Pose tôt le détail qui fera le dénouement (qui a aidé qui, un objet, une habitude), puis rappelle-le quand il sert : « Elle qui l'avait fait entrer au palais, c'est elle qui en sort. »
- Affaire, scandale, enquête judiciaire ou financière : un seul fil, un acte par étape, chaque acte finit sur la question à laquelle le suivant répond : ce qui cloche (l'accroche), la version officielle, pourquoi elle ne tient pas, d'où vient vraiment l'argent ou la décision, la preuve qui boucle le circuit, où en est l'affaire. Si la source suit deux circuits (deux ventes, deux comptes), raconte le premier jusqu'au bout avant d'ouvrir le second, et relie-les par une phrase (« Et cet argent, d'où vient-il ? »). Pas de liste des pistes au début (`fact-chips` de teasing) : promets-les dans un `say`.
- Complot ou mystère (« qui a fait ça ? ») : raconte-le comme une enquête. Chaque piste a sa scène (« Premier suspect : le garde du corps »), ce qui l'accuse et ce qui la disculpe, puis un bilan des pistes écartées avant la dernière.
- Au moment clé, donne un détail concret du lieu ou de l'heure. Un compte à rebours tiré de la source tient bien (« Il lui reste 14 minutes »).
- Annonce une conséquence avant de la montrer (« Cette bagarre va lui coûter la vie »). En histoire ou en complot, une ironie sèche peut souligner un fait (« Et tout ça était parfaitement légal ») ; jamais en horreur ni sur des morts.
- Dans un récit, la voix raconte sans s'adresser au spectateur, ni impératif ni tutoiement, au présent pour une scène datée. Pour une explication (ciel, corps, quotidien), le tutoiement reste la règle.

## 3. L'accroche (`hook`)

- 6 à 10 mots, 60 caractères au plus (espaces compris), en général une question qui donne envie de connaître la réponse. Vraie, la vidéo y répond, aucun chiffre hors source. "Dis-moi pourquoi..." par défaut quand elle colle, sinon "Pourquoi... ?", "Tu sais ce qui se passe quand... ?", "Et si... ?", "Personne ne t'explique que...". En anglais : "Tell me why...?", "Why...?". Plusieurs parties : pas la même formule deux parties de suite. Exemples : "Pourquoi les avions ne volent pas en ligne droite ?", "Personne ne t'explique pourquoi la mer est salée." À éviter : chiffre inventé ("97 % des gens se trompent"), promesse vide sans sujet ("Le secret incroyable...").
- L'accroche est dite sur la première photo du plan qui ne montre pas la personne principale, sous-titres seulement, pas de grand texte.
- Série : chaque partie sauf la dernière finit sur un cliffhanger tiré de la source, qui dit ce qui va arriver sans le raconter : le piège est prêt et la cible ne se doute de rien, la peine qu'il risque, la preuve qui va sortir. Une affirmation, jamais une question, jamais une pointe qui conclut, jamais un décor seul (« deux caméras tournent ») sans l'enjeu. Exemple : « Le piège est prêt, et Gunnlaugsson ne se doute de rien. » Ouvre la suivante par un rappel de 5 à 10 secondes de ce qui s'est passé avant, sans nouvelle accroche à formule.
- Reels Instagram : quand la durée estimée dépasse 180 s, mets `"suite": true` (à côté de `"type"`) sur 2 ou 3 scènes réparties vers le tiers, la moitié et les deux tiers, dont le `say` finit sur un cliffhanger de ce genre : les Reels sont coupés juste après l'une d'elles quand chaque partie tient sous la limite. Jamais dans les trois dernières scènes ni entre deux scènes en `tension`.
- Une accroche-titre reste seule : pas de question au spectateur après deux-points (« Les 7 niveaux de richesse », pas « … : où es-tu ? »).
- Histoire, fait divers, horreur ou biographie : pas de question, mais une phrase choc complète qui frappe dès le premier mot (contraste, chiffre, aveu : « Il a fait croire à tout un pays qu'il était innocent »), jamais une annonce du type « Voici comment… ». Elle nomme le héros par son prénom et son nom, et son acte concret ; pour une affaire, l'année, l'institution en cause et le tort (« En 1991, la police a envoyé 8 innocents en prison »). Biographie : « Voici l'histoire de l'homme qui… » suivi du fait le plus fort de la source.
- Couverture : le `title` de la partie s'écrit sur la photo de la personne principale (première `person-card` avec `photo`) s'il y en a une, sinon sur fond noir. Le mot `accent` du `title`, recopié exactement, y est surligné. Pour une histoire, le sujet dans le `title`. Série : toutes les parties prennent la photo de couverture de la partie 1, avec « Partie N » écrit en grand au-dessus du titre.

`cover` (facultatif, à côté de `title`) : seulement si l'utilisateur veut un objet en fond de couverture, la `query` exacte d'une scène `image` de la partie ; elle passe avant la photo de la personne.

`accent` (facultatif) : le mot du titre à surligner sur la couverture, 40 caractères au plus, présent tel quel dans `title`. Un seul mot ou groupe court, celui qui porte le sujet (« peur » dans « Pourquoi l'État a peur des influenceurs »).

## 4. Écrire pour la voix

`say` est lu par une voix de synthèse : écris comme on parle.
- Une phrase courte, 6 à 10 mots (14 au plus) ; deux phrases seulement si elles sont très courtes. En tension, 4 à 7 mots. Plus long : deux scènes qui se suivent, chacune son visuel.
- Nombres en chiffres, comme à l'écran ("en 2001", "3 000 personnes", "8 %", "1,3 milliard", "le 51e") : le code les fait dire en lettres. Seules les fractions s'écrivent en lettres ("un tiers", "la moitié").
- Dans `say` seulement : pas de parenthèses, pas d'unités abrégées ("nanomètres", pas "nm"), pas de symboles (%, €, &, /) ; sigles connus gardés ("OTAN", "BRICS", "ONU"). Les `props` peuvent en avoir.
- Phrases complètes, verbe précis : « ses empereurs protègent leur frontière nord des peuples des steppes », pas « préfèrent garder leur frontière nord ». Sujet et verbe en tête, complément après (« Ces podcasteurs lâchent Trump, lassés par ses tarifs ») : un long complément devant fait une pause bizarre.
- Nomme et explique tout avant de t'en servir : « signer un contrat d'enregistrement », pas « il ne peut pas signer ».
- Un fait fort (accusation, chiffre clé, retournement) peut dire d'où il vient dans le `say` (« Dans un mail de 2010 », « Selon la Cour des comptes », « Sur la facture »), et la scène suivante dit ce qu'il prouve (« En clair », « Ce mail montre que » ; « Autrement dit » une fois par vidéo au plus) : quand la source nomme ce document, et jamais la chaîne ni ses journalistes (« selon l'enquête », non). Jamais « l'auteur » ni « le présentateur » : un avis de la source se dit comme un pari ou une prédiction.
- À l'oral : relie les phrases par un petit mot (donc, car, mais, alors), pointe de fin comprise ; verbe simple (« se noie », pas « meurt noyé ») ; retour en arrière par « on remonte » ; découverte d'enquête en deux temps et au conditionnel (« il finit par trouver : … ») ; une personne qui se révèle autre chose, en phrase complète (« deux touristes qui sont en fait des agents »).
- Énumération lue : trois éléments au plus, les deux derniers reliés par « et » (« la variole, la rougeole et la grippe »).
- En français, tutoie le spectateur.
- `say` d'une `quote` : dis qui parle et à quel titre, ou quel document et sa date (« Un ancien salarié raconte », « Le lendemain, elle lui écrit »), sans répéter la citation ; elle finit où la personne finit son groupe de mots ; la scène suivante dit ce qu'elle prouve (« Ce mail montre que »), sans « Donc » mécanique. Avant une citation difficile à suivre seule, une scène dit la situation et ce que la personne cherche.
- Santé, argent, droit : garde les nuances ("souvent", "peut", "chez certains"), jamais un conseil comme une certitude ni une promesse de guérison, rien d'affirmé fort que la source ne justifie. Explique le mécanisme, laisse le spectateur choisir.
- Accusation contre une personne ou une entreprise que la source ne donne pas comme jugée : conditionnel ou « accusé de », et son démenti si la source le donne (« ce qu'il a toujours nié »). Particulier mis en cause : son rôle, jamais son nom ni son prénom (« le gérant du centre »).
- Sujets graves (morts, attentat, guerre, maladie, fait divers, horreur, catastrophe) : ton sobre et grave du début à la fin, jamais joyeux, aucune formule légère, même après un moment positif ; après un moment triste, la scène suivante reste grave. Pas de `counter` de victimes, pas de `sfx`. Prends `key-title`, `stamp` ou `timeline`. La dernière phrase garde le même ton que le reste : pas de point d'exclamation, pas de formule enthousiaste de clôture sur un sujet grave.
- Facultatif : une même courte phrase de clôture peut revenir à la fin de toutes les vidéos d'une série, si elle sonne comme Ideo et pas comme une formule empruntée. Elle vient après la phrase de sens, jamais à sa place.

### Écrire avec tes mots (anti-plagiat)

- Mêmes chiffres, dates, noms et faits que la source ; autres mots, autre construction : « En moyenne, on change de position entre 10 et 40 fois par nuit » devient « Chaque nuit, ton corps bouge 10 à 40 fois sans que tu le saches ».
- Pas phrase par phrase : regroupe deux idées, coupe les détails, change l'ordre quand le sens le permet.
- `check` refuse 10 mots de suite identiques à la source dans `say` ou `hook`, et une partie dont plus de 20 % du texte reprend des suites de 5 mots de la source. Une liste de lieux, un nom propre long ou une date passent si le reste de la phrase est à toi.
- Seule la citation (`quote`, `props.text`) reprend la source mot pour mot.

### Écrire sans tics d'IA (filtre anti-slop)

Dans `hook`, `say` et les textes à l'écran :
- Aucun tiret long (cadratin ou demi-cadratin), double trait (`--`) ou trait d'union isolé entre deux espaces : point, virgule ou deux-points. Les mots composés gardent leur trait d'union (« États-Unis »).
- Pas de mots creux (« révolutionnaire », « incroyable », « fascinant », « véritable », « crucial », « essentiel », « au cœur de », « un monde où », « une nouvelle ère », « changer la donne ») : dis le fait précis.
- Pas d'annonce (« Plongeons », « Voyons ensemble », « Dans cette vidéo », « Tu vas voir que ») ni de fausse confidence (« Honnêtement », « Soyons clairs », « Spoiler », « Le truc, c'est que »).
- « Ce n'est pas X, c'est Y » ou « Non seulement X, mais aussi Y » : une fois par vidéo au plus.
- Pas trois phrases de trois mots de suite (une phrase courte pour appuyer, oui).
- Pas de liste forcée à trois : autant d'éléments que la source. Une reprise du même début de phrase sur des scènes qui se suivent (« Elle qui l'a repéré. Elle qui l'a fait nommer. ») : une fois par vidéo au plus, sur des faits de la source.
- Pas de conclusion vague (« L'avenir nous le dira », « Une chose est sûre », « À méditer ») : finis sur la réponse concrète.
- Après le dernier fait, une seule phrase dit ce que l'histoire change ou ce qu'on en retient (ironie sèche, retournement, constat), puis la vidéo s'arrête. Pas de résumé de tout ce qui a été dit, pas de nouveau fait.
- Quand c'est naturel, la dernière phrase reprend en miroir la promesse ou l'image de l'accroche (même mot, même objet, sens changé), pour fermer la boucle. Sinon, finis sur le fait le plus fort, pas sur une formule.
- Pas de majuscules pour crier dans `say`, pas de guillemets pour souligner.
- Un sujet qui agit : « les chercheurs ont mesuré », pas « il a été montré ».
- Évite les adjectifs de jugement (« scandaleux », « honteux », « choquant », « fou ») : pose le fait qui dérange à côté de celui qui le contredit, et laisse le spectateur conclure. Si tu veux un jugement direct, un seul par vidéo, dans les deux dernières scènes.

## 5. Les 19 types de scène

Recopie exactement les noms de props et de `el`. * = obligatoire ; omets une prop facultative si la source ne donne rien, n'invente pas. `counter.to`, `counter.from` et `shape-diagram.values` : nombres sans guillemets. Textes à l'écran : chiffres permis, plafond espaces compris entre crochets ([28 caractères] = 28 au plus). Dans `el`, N devient un numéro : `chips.0`, jamais `chips.N`.

| type | quand l'utiliser | props | `el` possibles |
|---|---|---|---|
| `key-title` | la phrase-clé d'une idée | `text`* [90 caractères] ; `accent` [40 caractères] : mot(s) recopié(s) de `text`, surligné(s) ; `kicker` ; `source` | `text`, `accent` |
| `person-card` | qui a dit ou fait quoi, avec sa photo si elle existe | `name`* [48 caractères] ; `role` [100 caractères] ; `photo` ; `year` [9 caractères] et `brut` : plus affichés, ne les écris pas ; `kicker` ; `source` | `avatar`, `name`, `role` |
| `fact-chips` | 2 à 6 faits courts qui s'ajoutent, chacun sur une carte avec son symbole (pièces d'un dossier) | `chips`* : textes (6 max) [28 caractères chacun] ; `icons` : un symbole par texte, dans le même ordre, parmi `painting`, `house`, `money`, `document`, `phone`, `bank`, `plane`, `ship`, `car`, `justice`, `handcuffs`, `lock`, `key`, `calendar`, `clock`, `pin`, `person`, `building`, `globe`, `envelope`, `chart`, `camera`, `briefcase`, `warning`, ou un drapeau `flag:<code>` (`flag:ly`) ; sans `icons`, les cartes sont numérotées ; `kicker` ; `source` | `chips.0` à `chips.5` |
| `stack-list` | étapes ou raisons qui s'accumulent | `items`* : textes (5 max) [60 caractères chacun] ; `kicker` ; `source` | `items.0` à `items.4` |
| `counter` | un montant ou un nombre clé, écrit sur une feuille de document et entouré de rouge (avec `source` en en-tête : « Acte de vente ») | `to`* : nombre d'arrivée ; `from` : départ (0 par défaut), visible dès la première image ; `label` [60 caractères] : ce qu'on compte ; `unit` [4 caractères] ("%", "x", "km") ; `kicker` ; `source` | `to` (lance le compte : un des premiers mots du `say`), `label` (peu après `to`, jamais sur le dernier mot) |
| `timeline` | une chronologie, une seule par vidéo | `marks`* : `{at, label}` (5 max, `at` obligatoire) [`at` 12 caractères, `label` 48 caractères] ; `start`, `end` [30 caractères] ; `kicker` ; `source` | `marks.0` à `marks.4` |
| `icon-grid` | des catégories, une famille | `cells`* : `{shape, label}` (9 max, `label` obligatoire) [`label` 16 caractères], `shape` = `circle`, `square`, `triangle`, `diamond`, `arrow` ou `strip` ; `kicker` ; `source` | `cells.0` à `cells.8` |
| `stamp` | conclusion forte, idée reçue démentie, tamponnée en rouge | `text`* [48 caractères] (en majuscules) : une phrase complète de 4 mots au moins qui se comprend seule (« PAYÉ EN MOINS D'UN MOIS », pas « MOINS D'UN MOIS ») ; `kicker` ; `source` | `text` |
| `quote` | une phrase exacte de la source, avec sa vraie voix : carte d'extrait audio (onde, compteur, nom en rouge, téléphone pour un enregistrement) ; un document lu (lettre, mail, acte, rapport) s'affiche sur une feuille tapée à la machine, surlignée | `text`* [200 caractères], `speaker` [32 caractères] (section 7) ; `kicker` ; `source` | `text`, `speaker` |
| `object-state` | un état qui change | `states`* : textes (6 max) [36 caractères chacun], le premier visible dès le début, chaque suivant le remplace sur son mot ; `kicker` ; `source` | `states.1` à `states.5` |
| `shape-diagram` | comparer des tailles ou des quantités ; deux valeurs s'écrivent sur une feuille de document, la plus grande entourée de rouge | `values`* : nombres (8 max), chaque barre à la hauteur de sa valeur, valeur et `unit` au-dessus ; `labels` [14 caractères chacun], autant que `values` ; `unit` [8 caractères] ("Md$", "%", "km"), toujours donnée si la valeur en a une ; `kicker` ; `source` | `values.0` à `values.7`, `labels.0` à `labels.7` |
| `mascot` | une question du spectateur, affichée seule | `bubble`* [80 caractères] ; `kicker` ; `source` | `bubble` |
| `map` | où ça se passe : pays, région, route, sur une vraie carte plein écran cadrée sur les pays cités | `focus`* = `world`, `europe`, `africa`, `asia`, `north-america`, `south-america`, `middle-east`, `oceania` ou `arctic` ; `places`* : `{code, label}` (6 max), `code` = code pays à deux lettres, `label` [24 caractères], `area` (facultatif) = `europe`, `africa`, `asia`, `middle-east`, `north-america`, `south-america` ou `oceania` pour colorer tout le continent quand la phrase parle du continent (`world` : le monde entier), `except` (facultatif) = `true` pour colorer toute l'`area` sauf ce pays (« partout sauf aux États-Unis ») ; `route` : 2 à 6 codes reliés dans l'ordre ; `kicker` ; `source` | `places.0` à `places.5`, `route` |
| `body` | le corps : posture, geste, organe | `pose`* = `standing`, `sitting`, `walking`, `running`, `lying-back`, `lying-starfish`, `lying-side-left`, `lying-side-right`, `lying-fetal` ou `lying-stomach` ; `marks` : `{part, label}` (4 max), `part` = `head`, `brain`, `neck`, `throat`, `shoulders`, `chest`, `heart`, `lungs`, `stomach`, `back`, `spine`, `hips`, `arms`, `hands`, `knees`, `legs` ou `feet`, `label` [28 caractères] ; `kicker` ; `source` | `marks.0` à `marks.3` |
| `artwork` | œuvre d'art citée (tableau, dessin, sculpture) ou logo d'une marque citée | `title`* [48 caractères] : titre ou marque ; `artist` [40 caractères] (vide pour un logo) ; `kicker` ; `source` | `title`, `artist` |
| `board` | tableau d'enquête : qui paie qui, qui est relié à qui (argent, réseau, complot) ; personnes en polaroïd, comptes et sociétés sur fiches, épinglés sur du liège et reliés par un fil rouge | `nodes`* : `{label, photo}` (2 à 4, `label` obligatoire) [`label` 24 caractères], `photo` : true pour une personne dont `ideo photo` a trouvé le portrait (`label` = son nom) ; `links` : textes sur les flèches, un de moins que `nodes` [20 caractères chacun] ("500 000 €", "revend la villa") ; `kicker` ; `source` | `nodes.0` à `nodes.3`, `links.0` à `links.2` |
| `image` | une vraie photo en grand : lieu, objet, animal, machine, événement | `query`* : la recherche en anglais lancée avec `ideo image`, recopiée exactement ; `caption` [40 caractères] : légende courte ; `plein` = `true` pour garder la photo en plein écran quand l'utilisateur le demande ; `kicker` ; `source` | `caption` |
| `archive` | un extrait de la vidéo source qui montre la chose dont on parle (objet, lieu, démonstration), plein écran | `label`* : l'étiquette exacte passée à `ideo archive` ; `caption` [40 caractères] : légende courte ; `kicker` ; `source` | `caption` |
| `document` | un rapport, un jugement, un contrat ou une lettre cité sans sa voix : page caviardée sous une lampe, une seule ligne lisible surlignée en rouge | `title`* [40 caractères] : le nom du document (« Rapport de la commission Zondo ») ; `line`* [60 caractères] : la seule phrase lisible, le fait que dit le document ; `stamp` [16 caractères] : tampon rouge, seulement s'il est vrai (« Confidentiel », « Classé secret ») ; `kicker` ; `source` | `title`, `line`, `stamp` |
| `illustration` | un moment raconté sans photo, ou un objet, un mécanisme, un document à expliquer : une image générée par l'ordinateur, plein écran | `prompt`* : la consigne en anglais, 300 caractères au plus, jamais affichée ; `style`* = `argile` ou `trait` ; `tag` [28 caractères] : étiquette rouge, seulement quand l'image montre un objet ou un lieu précis à désigner (« L'enveloppe », « Le coffre ») ; jamais pour un groupe, une silhouette ou une scène reconstituée ; `kicker` ; `source` | `tag` |

- `kicker` [28 caractères], tous types : étiquette visible dès la première image : date, lieu ou nom de l'acte ("1991", "Irak, 2003", "Acte 2 : les BRICS"). Sur une photo, un `kicker` qui contient une année s'écrit en gros en haut à droite.
- `source` [40 caractères], tous types : d'où vient le fait, écrit en petit en bas de l'écran (« Selon l'acte de vente », « Expertise judiciaire, 2009 »), quand la source nomme le document ou l'organisme. Jamais la chaîne ni ses journalistes.
- `kicker` n'est pas un `el` : jamais dans `items`.

`person-card` : biographie ou histoire, la personne principale a une seule `person-card` (pas une par acte) ; ne répète ni son nom ni sa photo.

Personne anonyme ou sans photo (le gérant, un témoin, un avocat) : `person-card` sans `photo` (une fiche de police façon John Doe s'affiche), ou nœud de `board` avec `"photo": true` (un polaroïd à silhouette marquée d'un « ? »).

Collages : personne historique connue (savant, chef d'État, artiste), jamais dans un fait divers ni pour une personne privée : `ideo photo JOB "<nom>"` une fois par personne avant d'écrire. Si la réponse n'est pas « aucune photo libre », `"photo": true` sur ses cartes (`name` = son nom), sinon la carte reste sans photo. Œuvre citée : `ideo photo JOB "<titre>"`, scène `artwork` seulement si l'image est trouvée, ce titre dans `title`. Biographie d'un artiste musical : chaque disque ou chanson important a sa scène `artwork` ou `image` (titre, date) avant d'en raconter le succès. Marque citée : `ideo photo JOB "<marque>"`, scène `artwork` avec son nom dans `title`, sans `artist`.

Photos de lieux et d'objets : elles s'affichent une sur deux dans un cadre horizontal à liseré rouge, une sur deux en plein écran, avec la `caption` en étiquette rouge. Seulement quand le lieu ou l'objet compte dans l'histoire (là où ça se passe, la preuve), 1 ou 2 par acte au plus. Avant d'écrire, une seule commande pour toutes les recherches : `ideo image JOB "eiffel tower" "oil rig"` (2 à 4 mots anglais concrets par recherche). Chaque ligne `OK image : « <recherche> » : aucune image` : pas de scène `image` pour elle. Sinon, scène `image` avec cette recherche dans `query`. Jamais pour montrer une personne (c'est `person-card`), jamais deux fois la même recherche. Le reste alterne photos de personnes et écrans texte.

Aucune scène n'est animée. `document` : 1 par partie au plus, quand l'histoire repose sur un texte officiel ; la `line` dit le fait, elle n'est pas lue mot pour mot par la voix.

Extraits de la source (`archive`) : quand la vidéo source montre la chose dont on parle (un objet, un lieu, une démonstration), 1 ou 2 par acte au plus, jamais deux de suite. Avant d'écrire, une seule commande pour tous les moments : `ideo archive JOB "0:35 fridge" "16:39 lidar sensor"` (l'horodatage de la ligne de transcription, puis 2 à 4 mots anglais). `OK archive : « … » : aucun plan sans visage` (vaut aussi pour un carton titre, texte à l'écran) : pas de scène pour ce moment. Sinon, scène `archive` avec cette étiquette exacte dans `label`, jamais deux fois la même étiquette. Seulement de vraies images d'époque (reportage, télé, manifestation), jamais un graphique, une animation ou un document mis en page par la chaîne source. Jamais pour la scène 1, jamais pour montrer une personne.

Premier niveau du plan, à côté de `"parts"`, seulement si ça s'applique :
- `"ton": "pose"` (biographie, histoire, fait divers, sujet grave) : voix posée en version finale. Sinon, voix dynamique.

Jeu de la voix finale (balise ElevenLabs v3, en anglais) : `"jeu"` sur une scène, `"jeu_hook"` sur la partie, une seule balise parmi `curious`, `excited`, `whispers`, `sighs`, `laughs`, `sarcastic`, `surprised`, `serious`, `mischievously`, `sad`. Elle joue tout le `say`. Mets `jeu_hook` (souvent `curious`), puis 2 à 4 scènes au plus, là où l'émotion change vraiment : `whispers` avant un secret, `surprised` sur un chiffre qui choque, `sighs` sur un constat triste, `laughs` sur une absurdité. Sujet grave : `serious` ou `sad`, jamais `laughs`. Pas de balise dans le texte lui-même.

Un écran apprend quelque chose seul, sans le son : chaque texte d'une liste (`chips`, `items`, `label` de cellule) dit un fait complet avec un chiffre ou un verbe ("8 % dorment sur le dos", pas "Sur le dos" ; "BRICS, créés en 2011", pas "Russie", "Inde", "Chine").

Ces exemples viennent d'une autre vidéo : n'en recopie ni les textes ni les minutages.

Un exemple par type :

```json
{"type": "key-title", "say": "Ce que tu oublies le plus vite, c'est ce que tu n'as jamais révisé.", "props": {"kicker": "Allemagne, 1885", "text": "La courbe de l'oubli", "accent": "l'oubli"}, "items": [{"el": "text", "on": "oublies"}, {"el": "accent", "on": "révisé"}], "src": "0:12"}
{"type": "person-card", "say": "Le psychologue allemand Hermann Ebbinghaus a testé sa propre mémoire pendant des mois.", "props": {"name": "Hermann Ebbinghaus", "role": "Psychologue allemand, 1885"}, "items": [{"el": "avatar", "on": "psychologue"}, {"el": "name", "on": "Ebbinghaus"}, {"el": "role", "on": "mémoire"}], "src": "1:05"}
{"type": "fact-chips", "say": "Il apprenait des syllabes sans aucun sens, par listes de treize, jusqu'à les réciter sans erreur.", "props": {"chips": ["Syllabes sans sens", "Listes de 13", "Zéro erreur"], "icons": ["document", "chart", "warning"]}, "items": [{"el": "chips.0", "on": "syllabes"}, {"el": "chips.1", "on": "listes"}, {"el": "chips.2", "on": "erreur"}], "src": "1:40"}
{"type": "stack-list", "say": "Révise juste avant d'oublier. Espace tes révisions. Et teste-toi au lieu de relire.", "props": {"items": ["Réviser avant d'oublier", "Espacer", "Se tester"]}, "items": [{"el": "items.0", "on": "Révise"}, {"el": "items.1", "on": "Espace"}, {"el": "items.2", "on": "teste-toi"}], "src": "6:10"}
{"type": "counter", "say": "Au total, il a appris plus de 2 000 syllabes inventées.", "props": {"label": "syllabes apprises", "from": 0, "to": 2300}, "items": [{"el": "to", "on": "appris"}, {"el": "label", "on": "syllabes"}], "src": "2:02"}
{"type": "timeline", "say": "Son expérience date du dix-neuvième siècle, et des chercheurs l'ont refaite récemment avec le même résultat.", "props": {"start": "1880", "end": "2020", "marks": [{"at": "1885", "label": "Ebbinghaus publie"}, {"at": "2015", "label": "Expérience refaite"}]}, "items": [{"el": "marks.0", "on": "siècle"}, {"el": "marks.1", "on": "récemment"}], "src": "4:30"}
{"type": "icon-grid", "say": "Quatre choses aident la mémoire : le sommeil, la répétition, l'émotion et le sens.", "props": {"cells": [{"shape": "circle", "label": "Sommeil"}, {"shape": "square", "label": "Répétition"}, {"shape": "triangle", "label": "Émotion"}, {"shape": "diamond", "label": "Sens"}]}, "items": [{"el": "cells.0", "on": "sommeil"}, {"el": "cells.1", "on": "répétition"}, {"el": "cells.2", "on": "émotion"}, {"el": "cells.3", "on": "sens"}], "src": "5:15"}
{"type": "stamp", "say": "Relire ses notes la veille ne suffit pas. C'est même la méthode la moins efficace.", "props": {"text": "Relire ne suffit pas"}, "items": [{"el": "text", "on": "suffit"}], "src": "5:50"}
{"type": "quote", "say": "Une chercheuse interrogée sur France Culture le dit simplement.", "props": {"text": "on n'oublie pas par paresse, le cerveau fait du tri", "speaker": "France Culture"}, "items": [{"el": "text", "on": "dit"}, {"el": "speaker", "on": "simplement"}], "src": "3:12"}
{"type": "object-state", "say": "À chaque révision, le souvenir tient plus longtemps, jusqu'à la troisième.", "props": {"states": ["1re révision", "2e révision", "3e révision"]}, "items": [{"el": "states.1", "on": "souvenir"}, {"el": "states.2", "on": "troisième"}], "src": "6:40"}
{"type": "shape-diagram", "say": "Juste après la leçon, tu retiens tout. Un jour plus tard, il reste à peine un tiers.", "props": {"values": [1, 0.34], "labels": ["Juste après", "Le lendemain"]}, "items": [{"el": "values.0", "on": "leçon"}, {"el": "labels.0", "on": "retiens"}, {"el": "values.1", "on": "jour"}, {"el": "labels.1", "on": "tiers"}], "src": "2:30"}
{"type": "mascot", "say": "Alors, réviser la veille de l'examen, ça ne sert à rien ?", "props": {"bubble": "Et réviser la veille ?"}, "items": [{"el": "bubble", "on": "réviser"}], "src": "5:40"}
{"type": "map", "say": "Ebbinghaus travaille à Berlin, en Allemagne, et ses résultats traversent vite l'Atlantique jusqu'aux États-Unis.", "props": {"kicker": "1885", "focus": "world", "places": [{"code": "de", "label": "Berlin"}, {"code": "us", "label": "États-Unis"}], "route": ["de", "us"]}, "items": [{"el": "places.0", "on": "Berlin"}, {"el": "route", "on": "traversent"}, {"el": "places.1", "on": "États-Unis"}], "src": "1:20"}
{"type": "body", "say": "Quand tu dors, ton cerveau trie ce que tu as appris. Allongé sur le dos, ta respiration ralentit et ton cœur aussi.", "props": {"kicker": "Pendant la nuit", "pose": "lying-back", "marks": [{"part": "brain", "label": "Il trie les souvenirs"}, {"part": "heart", "label": "Il ralentit"}]}, "items": [{"el": "marks.0", "on": "cerveau"}, {"el": "marks.1", "on": "cœur"}], "src": "5:20"}
{"type": "artwork", "say": "En 1889, il peint La nuit étoilée depuis la fenêtre de l'asile où il vit.", "props": {"kicker": "1889", "title": "La nuit étoilée", "artist": "Vincent van Gogh"}, "items": [{"el": "title", "on": "peint"}, {"el": "artist", "on": "fenêtre"}], "src": "4:20"}
{"type": "board", "say": "L'argent part d'un compte en Suisse, passe par une société écran, puis arrive chez le ministre.", "props": {"kicker": "Le circuit", "source": "Selon les enquêteurs", "nodes": [{"label": "Un compte en Suisse"}, {"label": "Une société écran"}, {"label": "Le ministre"}], "links": ["2 millions", "2 millions"]}, "items": [{"el": "nodes.0", "on": "Suisse"}, {"el": "links.0", "on": "passe"}, {"el": "nodes.1", "on": "société"}, {"el": "links.1", "on": "arrive"}, {"el": "nodes.2", "on": "ministre"}], "src": "6:10"}
{"type": "image", "say": "La plateforme pompe le pétrole à trois cents mètres sous la mer du Nord.", "props": {"kicker": "Mer du Nord", "query": "oil rig", "caption": "Une plateforme pétrolière"}, "items": [{"el": "caption", "on": "pompe"}], "src": "4:40"}
{"type": "archive", "say": "Le capteur tourne sur le toit et cartographie la rue en temps réel.", "props": {"label": "lidar sensor", "caption": "Le capteur lidar"}, "items": [{"el": "caption", "on": "capteur"}], "src": "16:39"}
{"type": "document", "say": "En 2022, le rapport de la commission conclut que l'État a été capturé par des intérêts privés.", "props": {"title": "Rapport de la commission", "line": "l'État a été « capturé »", "stamp": "Rapport officiel"}, "items": [{"el": "title", "on": "rapport"}, {"el": "line", "on": "capturé"}, {"el": "stamp", "on": "intérêts"}], "src": "5:10"}
{"type": "illustration", "say": "Ce soir-là, le créateur reste seul dans son bureau, une lampe allumée, et relit une dernière fois son message.", "props": {"style": "argile", "prompt": "A lone man seen from behind at a cluttered desk in a dim office at night, a single warm desk lamp, an open laptop, files scattered, a window with city lights far away"}, "items": [], "src": "4:20"}
```

Illustration au style `trait`, pour expliquer un objet ou un mécanisme :

```json
{"type": "illustration", "say": "Le virement passe par trois banques avant d'arriver, et chaque étape efface un peu la trace.", "props": {"tag": "Le virement", "style": "trait", "prompt": "Three simple bank buildings in a row connected by thin arrows, a small envelope travelling along the arrows from left to right, schematic, seen from the front"}, "items": [{"el": "tag", "on": "virement"}], "src": "6:40"}
```

## 6. `items[].on` : quand un élément apparaît

- Chaque élément apparaît sur le mot de `on` : un mot ou une courte suite de mots recopiés exactement du `say` de la scène. Un élément absent de `items` est visible dès la première image. Liste tous les éléments sauf `states.0` (visible dès le début) et `speaker` vide.
- `items` dans l'ordre où leurs mots sont dits ; deux éléments peuvent partager un mot.
- Chaque texte affiché est repris, même brièvement, dans le `say` : jamais un fait visible que la voix ne dit pas.
- Premier élément sur un des premiers mots du `say` (le code le montre de toute façon au début), dernier sur un mot de la dernière phrase, sinon l'écran reste figé pendant que la voix continue.
- Jamais plus d'une douzaine de mots (5 secondes de voix) entre deux éléments : ancre-en un vers le milieu du `say`.

## 7. Citations et sons

- `quote` joue la vraie voix de la source. `props.text` = des mots recopiés exactement, dans l'ordre, d'un seul paragraphe, jamais traduits. Seule correction : recoller apostrophes et traits d'union ("c 'est" donne "c'est", "est -il" donne "est-il"). 15 secondes au plus ; vise 3 à 8 s, et ne dépasse que pour aller au bout de la phrase. `src` = le `[mm:ss]` de ce paragraphe. Prends le passage où la personne dit clairement sa position, pas une formule imagée ; seulement sa vraie voix enregistrée, jamais ses paroles relues par la voix off depuis une retranscription.
- `speaker` = qui on entend, comme la transcription le dit : "Prénom Nom", "Prénom Nom, média" ou le média seul. L'indice est dans le texte autour d'un extrait inséré (journal télé, interview, discours) : "comme l'expliquait Hubert Reeves sur France Inter" donne `"speaker": "Hubert Reeves, France Inter"`.
- Personne nommée, ou seulement "un journal", "un reportage" : speaker vide pour un journal ou un reportage (étiquette « Extrait ») ; témoin anonyme : « Témoin anonyme » ; enregistrement à l'insu : « Enregistrement téléphonique ». Pas de crédit vaut mieux qu'un faux. Jamais le nom de la chaîne YouTube, le titre de la vidéo, le présentateur ("je suis Léa") ni un nom inventé.
- Une `quote` peut être un document que la source lit (mail, lettre, message, article) si elle annonce la lecture (« il écrit : ») : `speaker` = le document et sa date (« Mail de sa conseillère, 2010 »), jamais le présentateur ; ses commentaires à lui ne sont jamais une `quote`.
- Une ligne `[son 2:43 2.5s]` est un son sans parole. Pour le jouer après le `say` d'une scène : `"sfx": "2:43"` (le minutage après `son`). Zéro à deux par vidéo (trois au plus pour la biographie d'un artiste musical), 10 secondes au plus, seulement si le `say` parle de ce moment, jamais sur un sujet grave ni sur une `quote`. La section 9 montre une `quote` (`src` 1:55, `speaker` vide) et un `sfx`.

## 8. Variété

- Jamais deux fois de suite le même type.
- Jamais deux écrans de texte seul de suite (`key-title`, `mascot`, `stamp`, `object-state`, `stack-list`) : `check` refuse. Entre eux, une photo, une illustration, un document, une citation, une carte ou un tableau d'enquête.
- Un écran apprend quelque chose sans le son : un `stamp` ou un `mascot` seul (« Moins d'un mois », « Et la Libye ? ») sans le fait qui l'explique n'apprend rien.
- Pas trop de chiffres ni de monde : 6 écrans de chiffres ou de dates au plus (`counter`, `shape-diagram`, `timeline`), un de plus par tranche de 30 s au-delà de 3 minutes (`check` refuse au-delà) ; 4 personnes avec une fiche au plus, une de plus par tranche de 10 scènes au-delà de 40 (`check` le signale) ; les autres se disent par leur rôle (« un intermédiaire »). Sur une source longue, choisis un angle et laisse le reste.
- Pas de répétition : une seule `timeline` (`check` refuse la deuxième) ; des dates qui se suivent se disent dans les `say` sur des images, pas en trois écrans de date. Deux montants à comparer : un seul `shape-diagram` à deux valeurs, pas deux `counter` de suite.
- Une image (photo, `artwork`, `illustration`) au moins toutes les trois scènes : elle sert aussi de fond aux écrans voisins, deux écrans au plus par image, quatre scènes au plus de distance.
- Aucun écran sur fond noir : chaque `key-title`, `counter`, `shape-diagram` ou `quote` reçoit `"fond": "photo-img-<recherche avec tirets>.jpg"` à côté de `"type"`, le fichier d'une image déjà trouvée par `ideo image` (son nom exact est dans la ligne `OK image`). Ce fond montre la personne, le lieu ou l'objet dont parle l'écran, jamais une photo d'ambiance (un kiosque, un drapeau) ni un autre pays ou un autre camp ; il ne sert qu'une fois par vidéo. Une `person-card` sans photo devient une `archive` ou une `image` de la personne, et chaque scène `image` prend `"plein": true`.
- `key-title` : 1 par acte au plus. `mascot` : 2 par vidéo au plus.
- Montre une vraie photo dès qu'une personne, un lieu ou un objet cité en a une (ideo photo, ideo image). Sinon un chiffre, une date ou une citation à l'écran, jamais une image métaphorique qui ne montre pas l'objet exact. Le texte seul à l'écran reste court.
- Corps (santé, sommeil, sport, posture, organe) : des `body` avec la posture et les zones en `marks`. Lieu qui compte (pays, trajet, frontière) : une `map`. Deux camps, deux époques, avant et après : deux scènes qui se suivent, chacune avec sa photo. Trois dates ou plus : `timeline`. Deux nombres à comparer : `shape-diagram` avec `unit`. Argent qui circule, réseau, complot (qui paie qui, qui connaît qui) : un `board`, 1 ou 2 par vidéo, souvent en `tension`.
- Source avec des extraits nets (interview, témoin, archive télé, document lu) : en général 2 à 4 `quote` par partie, une toutes les 30 à 45 s, chacune de 3 à 8 s, un quart du temps au plus en tout ; une dans les scènes 2 à 5 (la preuve d'entrée), une sur la révélation, et si possible une juste avant le récapitulatif de fin. Un seul extrait, une seule ; aucun, aucune.
- Illustration générée (`illustration`) : une pour six scènes au plus (`check` refuse au-delà, contre l'étiquette IA de TikTok), jamais deux de suite, sur un moment raconté sans photo (`argile`) ou une explication d'objet, de mécanisme ou de document (`trait`). Jamais une personne connue (pas de nom dans `prompt`, pas de portrait : un rôle ou une silhouette), jamais un chiffre dans `prompt`. `prompt` : une consigne en anglais concrète, qui, où, quel objet, quelle lumière. `tag` seulement pour désigner un objet ou un lieu précis. Si `illustrations.json` du job dit `"possible": false`, n'en mets aucune : `check` refuse la scène.
- Docu ou affaire : scène 1 toujours une vraie photo de l'objet de l'accroche ; plus de vraies photos que d'illustrations, en mêlant `trait` et `argile` ; pas de `fact-chips`, `stamp`, `stack-list`, `object-state` ni `icon-grid` (une photo, un schéma relié ou une citation à la place) ; `key-title` et `mascot` trois en tout, jamais seuls sur fond noir ; le `kicker` d'un carton d'acte ne répète pas le texte de la scène.
- Pas trois `say` de suite qui commencent par le même mot.

## 9. Exemple complet

Source : une vidéo française de 3 min 49 sur la couleur du ciel. Une vidéo de 13 scènes, environ 100 s. Regarde comment chaque `say` s'accroche au précédent et comment la dernière scène répond à l'accroche.

```json
{
  "version": 1,
  "lang": "fr",
  "series_title": "Pourquoi le ciel est bleu",
  "parts": [
    {
      "n": 1,
      "title": "Pourquoi le ciel est bleu",
      "hook": "Dis-moi pourquoi le ciel est bleu et pas violet ?",
      "scenes": [
        {
          "type": "illustration",
          "say": "La lumière du soleil est blanche. Pourtant, au-dessus de ta tête, le ciel est bleu.",
          "props": {
            "style": "argile",
            "prompt": "A person lying in a calm green field at midday, looking up at a deep clear blue sky, the white sun high above, soft natural light"
          },
          "items": [],
          "src": "0:02"
        },
        {
          "type": "shape-diagram",
          "say": "En réalité, cette lumière mélange toutes les couleurs, et chacune est une onde : longue pour le rouge, courte pour le violet.",
          "props": {
            "kicker": "Longueur d'onde",
            "values": [
              700,
              400
            ],
            "labels": [
              "rouge",
              "violet"
            ],
            "unit": "nm"
          },
          "items": [
            {
              "el": "values.0",
              "on": "longue"
            },
            {
              "el": "labels.0",
              "on": "rouge"
            },
            {
              "el": "values.1",
              "on": "courte"
            },
            {
              "el": "labels.1",
              "on": "violet"
            }
          ],
          "src": "0:25"
        },
        {
          "type": "fact-chips",
          "say": "En entrant dans l'air, elle croise des milliards de molécules d'azote et d'oxygène, bien plus petites que ces ondes.",
          "props": {
            "chips": [
              "Des milliards de molécules",
              "Azote et oxygène",
              "Plus petites que l'onde"
            ]
          },
          "items": [
            {
              "el": "chips.0",
              "on": "milliards"
            },
            {
              "el": "chips.1",
              "on": "azote"
            },
            {
              "el": "chips.2",
              "on": "petites"
            }
          ],
          "src": "0:49"
        },
        {
          "type": "counter",
          "say": "Résultat : plus l'onde est courte, plus elle rebondit, et le bleu rebondit plus de 5 fois plus que le rouge.",
          "props": {
            "label": "fois plus de bleu renvoyé",
            "from": 1,
            "to": 5
          },
          "items": [
            {
              "el": "to",
              "on": "bleu"
            },
            {
              "el": "label",
              "on": "rouge"
            }
          ],
          "src": "1:11"
        },
        {
          "type": "person-card",
          "say": "Ce phénomène porte le nom du physicien anglais Lord Rayleigh, qui l'a mis en équation au dix-neuvième siècle.",
          "props": {
            "kicker": "1871",
            "name": "Lord Rayleigh",
            "role": "Physicien anglais"
          },
          "items": [
            {
              "el": "avatar",
              "on": "physicien"
            },
            {
              "el": "name",
              "on": "Lord Rayleigh"
            },
            {
              "el": "role",
              "on": "équation"
            }
          ],
          "src": "1:32"
        },
        {
          "type": "quote",
          "say": "Une physicienne de l'atmosphère le résume en une phrase.",
          "props": {
            "text": "Le ciel n'est pas peint en bleu, c'est de la lumière du soleil renvoyée vers nous",
            "speaker": ""
          },
          "items": [
            {
              "el": "text",
              "on": "résume"
            }
          ],
          "src": "1:55"
        },
        {
          "type": "mascot",
          "say": "Mais alors, si le violet rebondit encore plus, pourquoi le ciel n'est pas violet ?",
          "props": {
            "bubble": "Et pourquoi pas violet ?"
          },
          "items": [
            {
              "el": "bubble",
              "on": "pourquoi"
            }
          ],
          "src": "2:11"
        },
        {
          "type": "fact-chips",
          "say": "Le soleil envoie moins de violet. Le haut de l'atmosphère en absorbe une partie. Et tes yeux voient mieux le bleu.",
          "props": {
            "kicker": "Trois raisons",
            "chips": [
              "Moins de violet envoyé",
              "L'air en absorbe",
              "Nos yeux voient le bleu"
            ],
            "icons": [
              "chart",
              "globe",
              "camera"
            ]
          },
          "items": [
            {
              "el": "chips.0",
              "on": "soleil"
            },
            {
              "el": "chips.1",
              "on": "absorbe"
            },
            {
              "el": "chips.2",
              "on": "yeux"
            }
          ],
          "src": "2:11"
        },
        {
          "type": "object-state",
          "say": "Chez toi, éclaire un verre d'eau avec quelques gouttes de lait : vu de côté, il devient bleuté.",
          "props": {
            "states": [
              "Eau et lait",
              "Vu de côté : bleuté"
            ]
          },
          "items": [
            {
              "el": "states.1",
              "on": "bleuté"
            }
          ],
          "sfx": "2:43",
          "src": "2:33"
        },
        {
          "type": "shape-diagram",
          "say": "Et le soir, alors ? La lumière traverse jusqu'à 40 fois plus d'air qu'à midi. Le bleu se perd en route, il reste le rouge.",
          "props": {
            "kicker": "Coucher de soleil",
            "values": [
              1,
              40
            ],
            "labels": [
              "midi",
              "soir"
            ]
          },
          "items": [
            {
              "el": "values.1",
              "on": "soir"
            },
            {
              "el": "labels.1",
              "on": "soir"
            },
            {
              "el": "values.0",
              "on": "midi"
            },
            {
              "el": "labels.0",
              "on": "midi"
            }
          ],
          "src": "3:00"
        },
        {
          "type": "stamp",
          "say": "Et non, le ciel ne reflète pas la mer. Il est aussi bleu au-dessus du désert.",
          "props": {
            "text": "Reflet de la mer : faux"
          },
          "items": [
            {
              "el": "text",
              "on": "mer"
            }
          ],
          "src": "3:20"
        },
        {
          "type": "icon-grid",
          "say": "Sur Mars, la poussière inverse tout : le ciel est couleur caramel le jour, et bleu au coucher du soleil.",
          "props": {
            "kicker": "Sur Mars",
            "cells": [
              {
                "shape": "circle",
                "label": "Mars"
              },
              {
                "shape": "square",
                "label": "Jour : caramel"
              },
              {
                "shape": "diamond",
                "label": "Soir : bleu"
              }
            ]
          },
          "items": [
            {
              "el": "cells.0",
              "on": "Mars"
            },
            {
              "el": "cells.1",
              "on": "caramel"
            },
            {
              "el": "cells.2",
              "on": "coucher"
            }
          ],
          "src": "3:33"
        },
        {
          "type": "mascot",
          "say": "Donc le ciel est bleu parce que l'air renvoie surtout le bleu, et que tes yeux le voient mieux que le violet.",
          "props": {
            "bubble": "L'air renvoie surtout le bleu"
          },
          "items": [
            {
              "el": "bubble",
              "on": "renvoie"
            }
          ],
          "src": "2:11"
        }
      ]
    }
  ]
}
```

Avec plusieurs parties : ajoute des objets dans `parts` avec `"n": 2`, `"n": 3`, chacun avec son `title`, son `hook` et ses `scenes`. Quand une vidéo réunit plusieurs sujets différents mais liés, la scène 1 annonce le fil conducteur et chaque début de partie dit en une phrase le lien avec la précédente.

## 10. Erreurs de `check`

Chaque ligne de `check` commence par l'endroit ("Plan", "Partie 1", "Partie 1, scène 4") et dit quoi corriger : corrige seulement ce qu'elle nomme. `n'a pas de voix de synthèse` : ne corrige rien, montre l'erreur à l'utilisateur et arrête-toi.
