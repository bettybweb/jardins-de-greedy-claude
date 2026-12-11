# Fiche produit

Sommaire : 1. Ce qu'il faut savoir avant d'écrire · 2. Nom, prix, stock, classe ·
3. Description en 6 parties · 4. Description courte · 5. Attributs · 6. Description SEO ·
7. Le fichier JSON · 8. À vérifier par Thomas

## 1. Ce qu'il faut savoir avant d'écrire

Demande à Thomas ce qu'il ne t'a pas déjà dit, en une seule fois :

- l'espèce exacte (nom courant et nom botanique) ;
- la hauteur en cm, **pot compris** (elle décide de la classe de livraison), et l'âge s'il le
  connaît ;
- le prix payé par le client (pas de TVA à ajouter) et le nombre de plantes (1 pour une
  plante unique) ;
- ce qui rend ce sujet particulier (feuillage, port, forme) : ses mots à lui, pas les tiens ;
- les photos : une vue d'ensemble carrée sur fond blanc, et un gros plan (voir « Les photos »
  dans SKILL.md ; si la vue d'ensemble n'est pas sur fond blanc, references/visuels-chatgpt.md).

Tout le reste (famille, origine, exposition, arrosage, toxicité) relève de la botanique : tu
peux le proposer, Thomas le valide.

## 2. Nom, prix, stock, classe

- **Nom** : nom courant puis nom botanique, comme les fiches en place : « Caoutchouc Ficus
  elastica », « Baobab africain (Adansonia digitata) », « Bouture de Monstera adansonii ».
  L'adresse de la page se crée au moment où Thomas publie, à partir du nom.
- **Prix** : `"35"` ou `"12,50"`. **Stock** : un nombre ; la fiche passe seule en « Rupture de
  stock » à 0.
- **Classe de livraison**, obligatoire (elle choisit le tarif du colis), d'après la hauteur pot
  compris écrite dans l'attribut « Taille » :
  - `petit-format` : boutures et jeunes plantes, 20 cm au plus (colis d'environ 20 × 15 × 15 cm) ;
  - `moyen-format` : de 21 à 50 cm ;
  - `grand-format` : plus de 50 cm (pas d'envoi par colis : retrait, main propre ou devis).
  Le script **refuse** une plante de plus de 20 cm en petit format et de plus de 50 cm en moyen
  format : elle partirait dans un colis trop petit, à un tarif trop bas. Il **avertit** pour une
  petite plante en classe plus grande : c'est permis si elle est très large ou fragile, sinon le
  client paie trop cher. Une bouture sans hauteur écrite va en petit format.
- **Catégorie** : celle de `categories_produits` du contexte (aujourd'hui « Plantes
  d'intérieur »). Une nouvelle catégorie se crée avec Betty.

## 3. Description en 6 parties

HTML simple, **sans blocs Gutenberg**. Chaque partie tient sa mise en forme de sa classe :
garde les classes exactement, change seulement les textes.

| Partie | Ce que tu écris |
|---|---|
| Chapeau `p.greedy-chapeau` | 1 ou 2 phrases d'accroche, avec la taille et l'âge. Affiché en plus gros. |
| Paragraphe(s) libres | Ce qui rend la plante attachante : feuillage, port, saisons. 1 à 2 paragraphes courts. |
| `h2` + `ul.greedy-atouts` | Un titre à toi, puis **3** atouts : quelques mots en `<strong>`, puis une phrase. Les numéros 01 à 03 s'ajoutent seuls. |
| `div.greedy-encadre` | Titre fixe « Comment l’entretenir ? », l'entretien en 2 ou 3 phrases, puis `p.greedy-lien-fiche` vers la fiche d'entretien. |
| `h2` « À la réception » + `ol.greedy-etapes` | **3** étapes : un moment en `<strong>` (Dès son arrivée, Les premières semaines, Au printemps…), puis le conseil. |
| `p.greedy-bon-a-savoir` | « Bon à savoir : » en `<strong>`, puis une astuce ou un signe à surveiller (souvent la toxicité). |

Le lien de l'encadré prend l'adresse exacte d'une fiche de `fiches_techniques` (contexte),
avec un texte du type « Lire la fiche d’entretien du caoutchouc ». Si la fiche n'existe pas
encore, écris-la d'abord (voir `article.md`). Ne mets jamais l'adresse de la fiche d'une
autre plante : le script la refuserait si ce n'est pas une fiche, et le client serait trompé si
c'en est une.

Les liens vers d'autres articles du blog sont bienvenus dans les étapes (rempotage, bouture
reçue par colis…), avec leur adresse exacte tirée du contexte.

### Exemple réel (bouture de Monstera adansonii)

```html
<p class="greedy-chapeau">Une bouture de Monstera adansonii, le monstera à trous, enracinée dans l’eau et rempotée à la commande. La façon la plus simple d’adopter cette liane aux feuilles percées, et de la regarder démarrer chez toi.</p>
<p>En grandissant, elle grimpe le long d’un tuteur ou retombe en cascade depuis une suspension. Ses feuilles fines, percées de trous ovales, sont plus petites que celles du grand Monstera deliciosa.</p>
<p>Sur la photo, plusieurs boutures partagent le même bocal : tu en reçois une, déjà en pot.</p>
<h2>Pourquoi commencer par une bouture ?</h2>
<ul class="greedy-atouts">
<li><strong>Elle est déjà enracinée</strong> Ses racines se sont formées dans l’eau, et je la rempote avec un substrat frais juste avant l’envoi ou le retrait.</li>
<li><strong>Tu choisis son style</strong> Grimpante sur un tuteur en fibre de coco, ou retombante en suspension.</li>
<li><strong>Elle est facile</strong> Il lui faut surtout une lumière indirecte et un air pas trop sec.</li>
</ul>
<div class="greedy-encadre">
<h2>Comment l’entretenir ?</h2>
<p>Une lumière vive mais indirecte, une terre légèrement fraîche sans jamais être détrempée, et de l’humidité dans l’air : c’est son point faible. Tout est détaillé dans sa fiche technique.</p>
<p class="greedy-lien-fiche"><a href="https://lesjardinsdegreedy.fr/monstera-adansonii-entretien/">Lire la fiche d’entretien du monstera à trous</a></p>
</div>
<h2>À la réception</h2>
<ol class="greedy-etapes">
<li><strong>Dès son arrivée</strong> Elle est déjà dans son pot, avec un substrat frais : pas besoin de la rempoter. Installe-la à la lumière vive mais indirecte. <a href="https://lesjardinsdegreedy.fr/acclimater-bouture-recue/">Voici quoi faire à son arrivée</a>.</li>
<li><strong>Les premières semaines</strong> Garde la terre légèrement humide : des racines nées dans l’eau ont besoin de temps pour s’habituer à la terre.</li>
<li><strong>Ensuite</strong> Installe un tuteur pour qu’elle grimpe, ou laisse-la retomber. Quand les racines remplissent le pot, <a href="https://lesjardinsdegreedy.fr/rempoter-plante-interieur/">il est temps de la rempoter</a>.</li>
</ol>
<p class="greedy-bon-a-savoir"><strong>Bon à savoir :</strong> comme tous les monstera, elle contient des cristaux d’oxalate de calcium, irritants si on la mâche. Installe-la hors de portée des chats, des chiens et des jeunes enfants.</p>
```

Pour voir les deux autres fiches en place (baobab, caoutchouc), utilise `lire` avec
leur numéro (liste `produits` du contexte).

## 4. Description courte

2 ou 3 phrases dans un `<p>`, affichées sous le prix : nom botanique et surnom, taille,
l'essentiel de l'entretien. Exemples en place :

- « Ficus elastica, dit caoutchouc. Un grand sujet de 150 cm aux feuilles vert profond et
  brillantes, âgé de 1 à 2 ans. Très facile : de la lumière et un arrosage par semaine en été. »
- « Monstera adansonii, le monstera à trous. Une bouture enracinée dans l’eau, rempotée à la
  commande : la façon la plus simple de l’adopter. »

## 5. Attributs (la fiche botanique)

Une liste de `{"nom": …, "valeurs": […]}`, **dans cet ordre** :

| Nom | Exemple | À savoir |
|---|---|---|
| Taille | Jeune arbre · 70 cm | **Toujours en premier.** Forme « type · hauteur en cm, pot compris » : le script y lit la hauteur pour contrôler la classe de livraison (le diamètre du pot, écrit « pot Ø 12 cm », est ignoré). Une bouture peut s'en passer : « Bouture enracinée · en pot ». S'affiche près du bouton d'achat. |
| Nom botanique | Adansonia digitata | |
| Famille | Malvacées | |
| Origine | Afrique tropicale | |
| Autres noms | Baobab africain · Arbre à pain de singe | Une valeur par nom, dans le tableau `valeurs`. |
| Âge | 2 à 3 ans | Facultatif, seulement si Thomas le connaît. |
| Exposition | Lumière vive mais indirecte | |
| Arrosage | Quand la terre est sèche sur 2 à 3 cm | |
| Difficulté | Facile | |
| Toxicité | Non toxique | **Toujours en dernier**, une seule valeur, exactement l'une des 3 formules. |

Les 3 formules de toxicité (aussi dans `toxicite_formules` du contexte) :

- « Non toxique »
- « Toxique · attention, peut être dangereux pour les animaux »
- « Toxique · attention, dangereux pour les animaux »

## 6. Description SEO

Environ 150 caractères (entre 140 et 160), ce que Google affiche sous le titre. Modèle en place :
« Bouture enracinée de Monstera adansonii, le monstera à trous, rempotée à la commande.
Retrait gratuit au Kremlin-Bicêtre ou main propre à Paris. » C'est la seule phrase de la
fiche qui parle du retrait : elle reprend la formule déjà utilisée sur tout le site.

## 7. Le fichier JSON

Écris un fichier `fiche.json` (le nom est libre), puis :

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/greedy.py" verifier produit fiche.json
python3 "${CLAUDE_SKILL_DIR}/scripts/greedy.py" envoyer produit fiche.json
```

```json
{
  "nom": "Caoutchouc Ficus elastica",
  "prix": "45",
  "stock": 1,
  "classe_livraison": "grand-format",
  "categories": [26],
  "images": [252, 253],
  "description": "<p class=\"greedy-chapeau\">…</p> … (les 6 parties)",
  "description_courte": "<p>Ficus elastica, dit caoutchouc. …</p>",
  "attributs": [
    {"nom": "Taille", "valeurs": ["Grande plante · 150 cm"]},
    {"nom": "Nom botanique", "valeurs": ["Ficus elastica"]},
    {"nom": "Famille", "valeurs": ["Moracées"]},
    {"nom": "Origine", "valeurs": ["Inde et Asie du Sud-Est"]},
    {"nom": "Autres noms", "valeurs": ["Caoutchouc", "Figuier élastique"]},
    {"nom": "Âge", "valeurs": ["1 à 2 ans"]},
    {"nom": "Exposition", "valeurs": ["Lumière vive, sans soleil brûlant"]},
    {"nom": "Arrosage", "valeurs": ["Quand la terre est sèche sur 2 à 3 cm"]},
    {"nom": "Difficulté", "valeurs": ["Très facile"]},
    {"nom": "Toxicité", "valeurs": ["Toxique · attention, peut être dangereux pour les animaux"]}
  ],
  "description_seo": "Grand Ficus elastica de 150 cm aux feuilles vert profond, très facile à vivre, rempoté à la commande. Retrait gratuit au Kremlin-Bicêtre ou main propre à Paris."
}
```

Vérifie les numéros (catégorie, images) dans le contexte et dans `medias` : ceux de
l'exemple sont ceux d'une fiche existante. La description peut rester dans un fichier à part :
`"description_fichier": "description.html"` à la place de `"description"`. Pour modifier un
brouillon, ajoute `"id"` et ne mets que les champs qui changent.

## 8. À vérifier par Thomas

Donne-lui le lien d'aperçu et cette liste :

- les photos (la 1re carrée sur fond blanc, plante entière ; la 2e au survol de la carte dans
  la boutique) ;
- la taille près du bouton d'achat, la fiche botanique jusqu'à « Toxicité » ;
- le prix et le stock ;
- si la fiche d'entretien est encore en brouillon : la publier d'abord ;
- au moment de publier, l'adresse sous le titre : courte et juste.
