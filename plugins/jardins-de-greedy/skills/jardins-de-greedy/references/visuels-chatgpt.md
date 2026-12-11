# Photo principale d'un produit avec ChatGPT

Sommaire : 1. Quand s'en servir · 2. La prise de vue · 3. Le prompt et la photo d'exemple ·
4. Comparer avant d'envoyer · 5. Si la plante a changé · 6. Ce qu'ont donné les essais

## 1. Quand s'en servir

Pour la **photo principale** seulement, quand celle de Thomas n'est pas déjà carrée sur fond
blanc. Thomas colle le prompt dans ChatGPT avec deux images, sa photo et une photo d'exemple du
site, puis te rapporte l'image obtenue. Il lui faut un compte ChatGPT ; en formule gratuite, le
nombre d'images par jour est limité.

Le **gros plan** (2e photo) reste une vraie photo, sans ChatGPT : sur le site, les gros plans
montrent le feuillage dans son vrai décor (mur, autres feuilles), cadré serré. Le site le coupe
en carré au centre.

Le style à obtenir est celui des fiches en place, mesuré sur leurs photos : fond blanc pur,
plante entière dans son vrai pot, qui remplit 85 à 98 % de la hauteur avec une petite marge, et
une ombre grise légère sous le pot, vers la droite. La photo d'exemple le montre mieux qu'une
description : c'est celle du baobab en ligne (`assets/exemple-photo-produit.jpg`, 1024 px).

La règle qui passe avant tout : **la plante de la photo est celle que le client reçoit.**
ChatGPT redessine toute l'image, même quand on lui demande de ne changer que le fond : il peut
ajouter une feuille, boucher les trous d'un Monstera, effacer une panachure, embellir la plante,
ou même lui donner des traits de la plante d'exemple. Une photo qui montre une plante plus belle
que celle vendue trompe le client, et Thomas en répond. D'où la comparaison de la partie 4, à ne
jamais sauter.

## 2. La prise de vue

Moins ChatGPT a à inventer, moins il change la plante. Conseille à Thomas, s'il peut refaire
la photo :

- devant un mur blanc ou une grande feuille blanche (papier, drap tendu), la plante posée sur du
  blanc aussi ;
- près d'une fenêtre, à la lumière du jour, sans soleil direct ;
- le téléphone à la hauteur du milieu de la plante, tenu droit ;
- la plante entière dans le cadre, du haut de la plus haute feuille au bas du pot, avec de l'air
  autour ;
- en JPEG (voir les photos HEIC dans SKILL.md).

## 3. Le prompt et la photo d'exemple

Le prompt est le même pour toutes les plantes : ne le modifie pas. Mets la photo d'exemple à
côté de celles de Thomas pour qu'il la trouve facilement :

```bash
cp "${CLAUDE_SKILL_DIR}/assets/exemple-photo-produit.jpg" "<dossier des photos de Thomas>/"
```

Puis explique-lui, dans cet ordre :

1. ouvrir une **nouvelle** conversation ChatGPT (une ancienne garde le souvenir d'autres plantes) ;
2. joindre **d'abord sa photo, puis `exemple-photo-produit.jpg`** : l'ordre compte, le prompt
   parle de l'image 1 et de l'image 2 ;
3. coller le texte ci-dessous et envoyer ;
4. télécharger l'image obtenue (bouton de téléchargement de ChatGPT, fichier PNG) et te donner
   son chemin.

Donne-lui le texte dans un bloc à copier :

```text
Je joins deux images.
Image 1 : ma photo, la plante que je vends. C'est la seule plante à garder.
Image 2 : une photo de ma boutique en ligne, seulement pour te montrer le style à obtenir. Ne reprends rien de sa plante ni de son pot.

Retouche l'image 1 pour lui donner le style de l'image 2. Le client doit recevoir exactement la plante qu'il voit sur la photo.

Garde la plante de l'image 1 et son contenant strictement identiques : même nombre de feuilles, mêmes formes, mêmes trous, taches et panachures, mêmes fleurs et boutons (nombre, taille, ouverture), mêmes tiges, même tuteur, même pot ou bocal (forme, couleur, matière, étiquette). N'ajoute, ne retire et ne redresse aucune feuille ni aucune fleur. Ne la rends ni plus fournie, ni plus brillante.

Les couleurs de la plante restent celles de l'image 1 : le même vert, aussi sombre ou aussi clair, aussi terne ou aussi vif. Ne reprends pas les couleurs de la plante de l'image 2.

De l'image 2, reprends seulement :
- le fond blanc pur (#FFFFFF), uniforme, sans dégradé, sans texture, sans ligne de sol : retire tout le décor de l'image 1 (mur, meuble, sol, autres plantes, objets, mains) ;
- l'ombre douce et légère sous le pot, gris très clair, un peu décalée vers la droite, sans reflet ;
- le cadrage : image carrée (1:1), d'au moins 1024 × 1024 pixels, plante entière, de son point le plus haut (feuille ou fleur) jusqu'au bas du pot, centrée, qui remplit presque toute la hauteur (ou la largeur si elle est plus large que haute), avec une petite marge tout autour : rien de coupé ;
- la lumière : jour doux et égal, sans effet HDR, sans vignettage, sans flou d'arrière-plan. Ne corrige les couleurs que si l'image 1 a une dominante nette (jaune, orange ou bleue), et alors toute l'image de la même façon, pot compris.

Aucun texte, logo, filigrane, cadre ni accessoire ajouté. Rendu de vraie photo de fiche produit, pas une illustration ni une image 3D. Donne-moi le résultat en PNG.
```

## 4. Comparer avant d'envoyer

Ouvre les deux images, la photo de Thomas et celle de ChatGPT, et compare-les toi-même, partie
par partie :

- le nombre de feuilles et leur place, branche par branche ;
- la forme de chaque feuille, ses trous, ses découpes, ses taches ou panachures ;
- les fleurs et les boutons : même nombre, même taille, même ouverture (une fleur floue à
  l'arrière-plan de la photo peut revenir nette : c'est le rendu, pas un embellissement) ;
- les couleurs : aucune feuille jaunie, tachée ou abîmée effacée. Une nuance **un peu plus
  vive** est admise : ChatGPT ne rend jamais le vert à l'identique, et la lumière du jour
  remplace celle de la pièce. Un vert **nettement** plus vif ou plus clair, non. Pour juger,
  regarde une même feuille et le pot côte à côte : si le pot garde sa couleur alors que les
  feuilles sautent aux yeux comme plus vertes, sans avoir à chercher, ChatGPT a embelli la
  plante (c'est le défaut le plus fréquent). Repères des essais de la partie 6 : le résultat
  corrigé passe, le premier résultat ne passe pas ;
- les tiges, le tuteur, les liens ;
- le pot ou le bocal : forme, couleur, matière, étiquette, soucoupe ;
- rien de la photo d'exemple dans le résultat : ni feuilles de baobab, ni tuteur noir, ni pot
  noir à soucoupe, ni étiquette verte si la plante de Thomas n'en a pas ;
- le cadrage : carré, plante entière, rien de coupé, fond blanc sans trace de décor.

Dis à Thomas ce que tu vois, en clair. La tolérance ne vaut que pour cette nuance de couleur :
une différence de forme, même petite (une feuille en plus ou en moins, un trou bouché, une
fleur plus grande), et on n'envoie pas, voir partie 5. Seuls le fond, l'ombre, la lumière, le
cadrage et cette légère nuance ont le droit d'avoir changé. Le prompt, lui, reste strict sur
les couleurs : demander l'identique donne un résultat proche. Si tu ne peux pas voir les
images, demande à Thomas de les comparer lui-même avec cette liste.

Si tout concorde, envoie-la par `photo` comme les autres (elle arrive en PNG carré d'environ 1250 px, 1,5 Mo : le site
la convertit en WebP ; `photo` retire aussi les métadonnées ajoutées par ChatGPT). Texte
alternatif : ce que montre la photo, comme pour une vraie (« Caoutchouc Ficus elastica de 150 cm
en pot carré en terre cuite, vue d'ensemble »).

## 5. Si la plante a changé

Préviens Thomas que c'est normal : le premier résultat revient presque toujours avec des
feuilles plus vives, et un message de correction suffit en général. Donne-lui ce message pour
la **même conversation** ChatGPT (sans rejoindre d'image), en remplaçant les deux parties entre
crochets : ce que tu as vu, puis les vraies couleurs de la plante, décrites avec des mots
concrets. C'est ce qui a marché aux essais ; une consigne générale (« garde les couleurs »)
n'a rien changé.

```text
La plante a changé par rapport à l'image 1 : [les feuilles sont nettement plus vertes, plus claires et plus vives que sur ma photo ; la petite fleur de gauche est plus grande et plus ouverte]. Recommence à partir de l'image 1 en gardant la plante exactement comme elle est, avec [le vert sombre et un peu terne] de ma photo. Change seulement le fond, l'ombre et le cadrage.
```

Puis compare de nouveau. Si la correction ne suffit pas (deux essais en tout, le premier
résultat et la correction), n'insiste pas : la photo d'origine bien cadrée vaut mieux qu'une
plante embellie. Propose à Thomas de refaire la photo sur fond blanc (partie 2), ou de demander
à Betty.

## 6. Ce qu'ont donné les essais

Essais de Betty du 11/12/2026, spathiphyllum en pot de terre cuite photographié dans un
intérieur (rideau, échelle, livres), mesures faites sur les images :

- la forme de la plante a été gardée les 3 fois : mêmes feuilles à la même place, deux fleurs,
  même pot, mêmes proportions ; fond à 253 sur 255, plante sur 94 à 96 % de la hauteur, ombre à
  droite, carré de 1254 px ;
- les feuilles sont revenues **avivées** les 2 premières fois (saturation 57 et 58 % contre 41 %
  sur la photo, pot inchangé), même avec la consigne de garder les couleurs, et la petite fleur
  à moitié cachée est revenue plus grande et opaque ;
- le message de correction de la partie 5 a ramené les feuilles à 47 % et la fleur à sa taille.
  Résultat accepté : le vert est un peu plus vif que sur la photo, sans sauter aux yeux côte à
  côte. Les 57 et 58 % des premiers résultats, eux, se voyaient au premier regard.

Non essayé : une plante à feuilles trouées ou panachées, où le risque de changement est plus
grand. Compare-la avec d'autant plus de soin.
