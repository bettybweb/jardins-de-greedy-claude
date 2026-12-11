# Article du blog

Sommaire : 1. Écrire en blocs · 2. Fiche d'entretien · 3. Article de conseil · 4. Titre,
adresse, catégories, bandeau · 5. Liens internes · 6. Le fichier JSON · 7. À vérifier par Thomas

## 1. Écrire en blocs

Le contenu d'un article s'écrit en blocs Gutenberg : chaque élément est entouré de son
commentaire d'ouverture et de fermeture, et les blocs sont séparés par une ligne vide. Le HTML
doit correspondre exactement au bloc, sinon l'éditeur affiche « Ce bloc contient un contenu
inattendu » et Thomas ne peut plus le modifier proprement. Reprends ces formes telles quelles :

```html
<!-- wp:paragraph {"className":"greedy-chapeau"} -->
<p class="greedy-chapeau">Le chapeau : 2 ou 3 phrases qui résument l’article. Toujours le premier bloc.</p>
<!-- /wp:paragraph -->

<!-- wp:heading -->
<h2 class="wp-block-heading">Un intertitre, souvent une question</h2>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>Un paragraphe court. Un <a href="https://lesjardinsdegreedy.fr/rempoter-plante-interieur/">lien interne</a> si utile.</p>
<!-- /wp:paragraph -->

<!-- wp:list -->
<ul class="wp-block-list"><!-- wp:list-item -->
<li><strong>Libellé :</strong> le texte.</li>
<!-- /wp:list-item -->

<!-- wp:list-item -->
<li><strong>Autre libellé :</strong> le texte.</li>
<!-- /wp:list-item --></ul>
<!-- /wp:list -->

<!-- wp:heading {"level":3,"className":"greedy-question"} -->
<h3 class="wp-block-heading greedy-question">Une question rapide ?</h3>
<!-- /wp:heading -->

<!-- wp:image {"id":107,"sizeSlug":"full","linkDestination":"none"} -->
<figure class="wp-block-image size-full"><img src="ADRESSE-DE-L-IMAGE" alt="Ce que montre l’image" class="wp-image-107"/></figure>
<!-- /wp:image -->

<!-- wp:paragraph {"className":"greedy-appel"} -->
<p class="greedy-appel"><strong>Une phrase d’appel ?<br><a href="https://lesjardinsdegreedy.fr/contact/">Envoie-moi une photo</a>, je t’aide !</strong></p>
<!-- /wp:paragraph -->
```

- Pas de `h1` : le titre de l'article l'est déjà. Intertitres en `h2` (au moins 2), questions
  rapides en `h3` de classe `greedy-question`.
- Pour une image dans le texte : son numéro dans `"id"` et dans `wp-image-…`, son adresse
  (champ `adresse` de `medias`), et un texte alternatif dans `alt`.
- Dernier bloc : l'appel final `greedy-appel`, qui invite à écrire à Thomas.

## 2. Fiche d'entretien

Une fiche par espèce, catégories « Fiches techniques » + la catégorie de la plante (Plantes
d'intérieur…). C'est vers elle que pointent les fiches produit. Gabarit, dans cet ordre :

1. **Chapeau** : la plante en 2 ou 3 phrases, son caractère et son point faible.
2. **« La fiche en bref »** (`h2` + liste, libellés en gras suivis de « : ») : Nom botanique,
   Nom courant, Origine, Port, Lumière, Arrosage, Température, Humidité, Difficulté, Toxicité.
3. **Lumière** : « Quelle lumière pour un … ? »
4. **Arrosage** : « Comment l’arroser ? », avec un rythme indicatif été et hiver.
5. Une ou deux parties propres à la plante (humidité, hivernage, taille, tuteur…).
6. **« Terreau, engrais et rempotage »**.
7. **« Bouturer un … »** si elle se bouture.
8. **« Les problèmes fréquents »** : liste « symptôme en gras : cause, puis le geste ».
9. **« Bon à savoir »** : la toxicité, et un lien vers une fiche voisine si utile.
10. **« Questions rapides »** : 3 questions en `h3 greedy-question`, chacune suivie d'une
    réponse de 1 à 3 phrases. Ce sont les questions que les gens tapent dans Google.
11. **Appel final** (`greedy-appel`).

Pour le ton et la longueur, lis une fiche en place avec `lire` (par exemple celle du
Monstera adansonii, dans `fiches_techniques` du contexte) avant d'écrire la première.

## 3. Article de conseil

Un geste, un problème ou une saison (rempoter, feuilles jaunes, balcon en hiver…).
Chapeau, puis 3 à 6 parties en `h2`, des listes quand il y a des étapes ou des causes, une
illustration si Thomas en a une, éventuellement des questions rapides, et l'appel final.
Catégories : celle du sujet (Techniques & Savoir-faire, Au fil des saisons, Potager &
Comestibles…) et celle des plantes concernées.

## 4. Titre, adresse, catégories, bandeau

- **Titre** : ce que les gens cherchent, 70 caractères au plus, sur le modèle des titres en
  place : « Monstera adansonii : entretien, humidité et bouturage », « Feuilles jaunes sur une
  plante : 8 causes et leurs solutions », « Bouturer un pothos dans l’eau : la méthode pas à pas ».
- **Adresse** (`slug`) : courte, en minuscules et tirets. Fiche d'entretien :
  `<plante>-entretien` (`ficus-elastica-entretien`).
- **Catégories** : numéros de `categories_blog` du contexte ; jamais « Non classé ».
- **Bandeau** (`image_une`) : photo en paysage, 1920 px de large idéalement, sujet au centre,
  envoyée par la commande `photo`. Elle est recadrée en bande 4:1 en haut de l'article et en
  16:9 sur les cartes du blog : la plante au milieu, avec de l'air autour. Pour une nouvelle
  fiche d'entretien, demande à Thomas une photo de la plante en paysage (chez lui, à la
  lumière du jour). S'il n'en a pas, enregistre sans `image_une` : le brouillon passe, avec
  un rappel de ne pas publier sans bandeau, et Thomas demande une photo à Betty.
- **Description SEO** : environ 150 caractères, ce que l'article apporte, sans formule creuse.

## 5. Liens internes

- 2 à 4 liens vers d'autres articles, des catégories du blog, la boutique
  (`https://lesjardinsdegreedy.fr/boutique/`) ou le contact, avec leur adresse exacte tirée
  du contexte et un texte de lien qui dit où il mène.
- **Jamais vers une fiche produit** (`/produit/…`) : la plante finit par être vendue, et le
  lien mourrait dans le blog. Le script refuse ces liens.
- Un lien vers un article encore en brouillon déclenche un avertissement : il faudra le
  publier en premier.

## 6. Le fichier JSON

Le plus simple : le contenu dans un fichier `article.html`, à côté d'un `article.json` qui le
désigne. Puis :

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/greedy.py" verifier article article.json
python3 "${CLAUDE_SKILL_DIR}/scripts/greedy.py" envoyer article article.json
```

```json
{
  "titre": "Ficus elastica (caoutchouc) : entretien, arrosage et taille",
  "slug": "ficus-elastica-entretien",
  "categories": [22, 17],
  "image_une": 244,
  "description_seo": "Arrosage, lumière, taille et bouturage : tout pour garder un Ficus elastica en pleine forme, avec ses grandes feuilles vert profond et brillantes.",
  "contenu_fichier": "article.html"
}
```

La description SEO devient l'extrait de l'article : c'est elle que Google affiche. Pour
modifier un brouillon, ajoute `"id"` et ne mets que les champs qui changent.

Les numéros de l'exemple sont ceux d'une fiche existante : prends les tiens dans le contexte
et dans `medias`.

## 7. À vérifier par Thomas

Donne-lui le lien d'aperçu et cette liste : le bandeau (recadrage), les intertitres, les
liens, les conseils d'entretien (c'est lui le jardinier), puis Publier. Pour une fiche
d'entretien liée à un produit en brouillon : publier la fiche d'abord, le produit ensuite.
