# Motion design dans les vidéos

## Pourquoi

Les vidéos font encore statiques : les photos restent figées dans leur cadre. Kevin veut des documentaires plus pro, avec du mouvement : couches à des vitesses différentes, traits qui se tracent, éléments qui arrivent l'un après l'autre. Ces effets alternent avec l'effet photo actuel, ils ne le remplacent pas.

## Buts

- Cinq effets, rendus dans Remotion à partir de vraies photos ou de formes dessinées :
  1. Portrait animé : personne détourée devant sa propre photo floutée, année en grand derrière la tête (si le plan la donne), cercle rouge tracé sur le visage, trait vers l'étiquette du nom.
  2. Objet qui sort du cadre : photo dans le cadre à liseré rouge, l'objet détouré devient net et grossit plus vite que le fond jusqu'à déborder.
  3. Titre derrière le bâtiment : un titre court (`headline`) tombe mot par mot, à moitié caché derrière le bâtiment détouré, après un flash.
  4. Document caviardé : nouvelle scène `document`, page inclinée sous une lampe, une seule ligne lisible surlignée en rouge, tampon facultatif bien lisible.
  5. Carte avec nuages : arrivée dans les nuages qui s'écartent, puis la caméra descend sur les pays cités.
- Détourage local par le Mac (Vision, comme la détection de visage), sans crédit, sans réseau.
- Alternance automatique : pour `person-card` et `map` (et `image` seulement avec un `headline`, l'objet qui sort du cadre est retiré car il rend mal sur les paysages), une scène sur trois d'un même type prend l'effet animé, 4 au plus par partie, jamais deux scènes animées de suite (photos et extraits bruts le reste du temps, pour que ça fasse naturel).

## Hors champ

- Pas d'IA vidéo (coût, étiquette « contenu IA »).
- Pas de logos en formes géométriques ni de nouveaux flashs (les clics existent déjà).
- Pas de nouvelle photo cherchée pour le fond du portrait : il reprend sa propre photo.

## Contraintes

- Si le détourage échoue (pas de sujet, sujet qui couvre presque toute l'image, Mac sans Vision récent), la scène garde l'effet photo actuel sans erreur.
- Direction docu : fond sombre, accent rouge seulement pour désigner, grain.
- Aucun crédit ElevenLabs en plus. Aucun nom de chaîne ou de créateur dans le dépôt.

## Approches étudiées

- Remotion à partir des vraies photos (retenue) : gratuit, contrôlable, garde la direction docu, pas d'étiquette IA.
- IA vidéo (image vers vidéo) : rapide mais payante, résultat peu maîtrisé, marquée « contenu IA ».

## Conception

- `ideo/cutout.py` : `cut(src, dst)` lance la requête Vision de sujet au premier plan, écrit un PNG transparent, puis mesure la part opaque. Refus si elle est sous 4 % ou au-dessus de 80 %. Résultat mis en cache dans le job par empreinte de la photo.
- `timeline.py` : chaque photo mise en scène reçoit `cutout` quand le détourage marche ; `person-card` et `image` le reçoivent dans leurs props. Une passe d'alternance pose `motion: true`.
- Plan : `person-card` gagne `year` facultatif, `image` gagne `headline` facultatif, nouvelle scène `document` (`title`*, `line`*, `stamp`). Le guide du plan explique quand les utiliser.
- Remotion : `PersonCard`, `ImageScene` et `MapScene` passent à leur version animée quand `motion` est vrai (et `cutout` présent pour les deux premiers). Nouvelle scène `DocumentScene`. Les temps suivent les mots (`items`) comme les autres scènes.
