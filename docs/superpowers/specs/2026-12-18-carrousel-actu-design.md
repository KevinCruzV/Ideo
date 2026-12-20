# Carrousels d'actualité

## Intention

En plus des vidéos qui racontent une affaire, ide publie des posts carrousel sur l'actualité : dès qu'un fait divers, un procès ou un scandale sort, on doit pouvoir sortir en quelques minutes une série d'images à poster sur Instagram (@ide_videos) et sur TikTok en mode photo.

La direction artistique mélange trois références de presse française et le style docu d'ide :

- couverture photo sombre avec titre serif en bas et petite rubrique au-dessus ;
- pages de texte lisibles, mots clés surlignés, chronologies datées ;
- étiquettes de nom et de dates posées sur la photo ;
- un bandeau fort, rare, pour les sujets choc.

Le tout passé dans la DA d'ide : fond presque noir, blanc cassé, gris, un seul rouge brique qui sert seulement à désigner.

## Objectifs

- Une commande `python -m ideo carrousel <dossier>` qui transforme un fichier `carrousel.json` en images PNG 1080×1350.
- Le skill ideo sait, à partir d'un sujet ou d'un lien d'article, chercher les faits et les sources, écrire `carrousel.json`, trouver les photos, lancer la commande, relire la planche et annoncer le résultat.
- Le résultat est copié dans `sorties-video/<Titre-avec-tirets>/` avec la légende du post (texte + sources + hashtags) dans `legende.txt`.

## Non-objectifs

- Pas de publication automatique sur Instagram ou TikTok : Kevin poste lui-même.
- Pas de voix, pas de musique, pas de vidéo : aucun crédit ElevenLabs.
- Pas d'animation.
- Pas de veille automatique de l'actualité : Kevin donne le sujet.

## Anti-objectifs

- Une page qui affirme un fait non sourcé, ou qui écrit « condamné » quand il n'y a que des réquisitions. Chaque fait vient d'une source citée sur la dernière page.
- Un rendu qui copie un média : ni leurs polices, ni leurs logos, ni leurs mises en page exactes, ni leurs noms de rubrique. Leurs noms ne sont jamais écrits dans le dépôt.
- Un rendu « IA » : pas de dégradés, pas de néon, pas d'emojis dans les images.

## Contraintes

- Rendu avec Remotion, comme la couverture des Reels (`remotion still`), pour partager thème, grain et composants avec les vidéos.
- Format 4:5 seul, 1080×1350 (décidé par Kevin : la même série sert pour TikTok, avec des bandes ; pas de version 9:16 pour l'instant), marges sûres pour la grille du profil Instagram, qui affiche les posts en 3:4 : elle rogne environ 34 px de chaque côté, donc aucun texte ni « ide » à moins de 60 px des bords gauche et droit.
- 2 à 10 pages (limite Instagram 20, mais au-delà de 10 on perd le lecteur).
- Règles du dépôt : branche + PR, pas de commentaires dans le code, tests ciblés en local.

## Approches envisagées

1. **Composition Remotion « Carrousel »** (choisie par Kevin) : une image fixe par page, même moteur que la couverture, réutilise thème, polices, grain, cadres rouges.
2. Images en Python (Pillow) : plus simple à lancer, mais tout le style serait refait à part et divergerait des vidéos.
3. Page HTML capturée : un troisième moteur de rendu à entretenir. Écartée.

## Direction artistique

- Fond `#0e0e0e` environ (le noir des vidéos), texte blanc cassé, gris pour le secondaire, rouge brique du thème pour désigner.
- Nouvelle police serif libre pour titres et texte (proposition : Newsreader ou Source Serif 4, à trancher sur maquette). La police de marque reste pour le petit « ide ».
- Photos désaturées avec grain, comme dans les vidéos.
- Petit « ide » en haut à gauche de chaque page, numéro de page discret en bas à droite (« 2/6 »).

## Types de pages

Chaque page de `carrousel.json` a un `type` :

| type | contenu |
|------|---------|
| `couverture` | photo plein cadre assombrie en bas, rubrique en petites capitales rouges (ex. « AFFAIRE », « VERDICT », « PROCÈS »), titre serif blanc en bas (3 lignes max) |
| `bandeau` | variante choc de la couverture : photo + titre en capitales sur bandeaux rouges |
| `texte` | un paragraphe court (≈ 60 mots max), mots entre `**` surlignés en rouge |
| `chronologie` | 2 à 5 dates avec une phrase chacune |
| `portrait` | photo d'une personne, étiquette nom + rôle (ou dates) en blanc sur rouge |
| `citation` | phrase entre guillemets, auteur et contexte dessous, photo floutée en fond facultative |
| `document` | image d'un document ou d'une capture, une ligne entourée ou surlignée en rouge, légende |
| `chiffre` | un chiffre en grand et sa phrase d'explication |
| `fin` | sources (média + date), « Abonnez-vous » et « ide » |

Chaque photo porte un crédit discret en bas de page.

## Format de `carrousel.json`

```json
{
  "titre": "Bolloré giflé au tribunal",
  "date": "2026-12-18",
  "pages": [
    {"type": "couverture", "rubrique": "PROCÈS", "titre": "…", "photo": "photos/bollore.jpg", "credit": "…"},
    {"type": "texte", "texte": "Le parquet a **requis** …"},
    {"type": "fin", "sources": [{"media": "franceinfo", "date": "2026-12-17"}]}
  ],
  "legende": "…",
  "hashtags": ["bolloré", "justice"]
}
```

Les chemins de photo sont relatifs au dossier du carrousel.

## Commande

- Dossiers de travail : `jobs/carrousel-<slug>/` avec `carrousel.json` et `photos/`.
- `python -m ideo carrousel <dossier>` valide le JSON (types connus, champs requis, longueurs maximales, 2 à 10 pages), rend chaque page en `page-01.png` …, fait une planche `planche.png` de toutes les pages pour la relecture, écrit `legende.txt` et copie le tout dans `sorties-video/<Titre-avec-tirets>/`.
- Ne refait que les pages changées (même logique que la couverture : props identiques et rendu plus récent que les sources Remotion).
- Les photos viennent de `photo.py` quand c'est une personne connue : le crédit est repris de ses métadonnées. Sinon le skill télécharge une photo de presse depuis un article (accepté : usage privé, voir les règles du projet), la range dans `photos/` et écrit le crédit lui-même. `archive.py` ne sert que si le sujet a déjà une vidéo source.
- Le dossier de sortie est `sorties-video/<Titre-avec-tirets>-carrousel/`, à part des vidéos, pour ne jamais écraser `video.mp4` ni `description.txt`. Au nouveau rendu, les anciens `page-*.png` en trop sont supprimés.

## Sources et exactitude

- Le validateur exige une page `fin` avec au moins deux sources.
- Le vocabulaire judiciaire (mis en examen, réquisitions, condamné, relaxé, appel) est une consigne de relecture du skill : le skill vérifie chaque mot contre les sources avant le rendu. Le code ne le contrôle pas.

## Côté skill

Une nouvelle section du skill ideo : « Carrousel d'actu ». Déclenchée par « carrousel », « post », « post d'actu » avec un sujet ou un lien. Étapes : chercher les faits récents et au moins deux sources, écrire 5 à 8 pages, trouver les photos, lancer la commande, regarder la planche, corriger, annoncer avec le dossier de sortie et le coût en tokens.

Le carrousel reste à part du suivi des vidéos : il ne compte pas dans le quota de TikTok par jour, ni dans l'historique, le plan sur 30 jours ou l'entretien.

## Laissé au builder

- Le choix final de la police serif (sur maquette).
- La mise en page exacte de chaque type de page, dans le cadre ci-dessus.
- La structure interne des composants Remotion.
