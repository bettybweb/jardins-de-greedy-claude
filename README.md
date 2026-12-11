# Les Jardins de Greedy · outils Claude

Ce dépôt apprend à Claude Code à écrire les fiches produit et les articles du blog de
[lesjardinsdegreedy.fr](https://lesjardinsdegreedy.fr), puis à les enregistrer **en brouillon**
sur le site. Tu relis l'aperçu et tu cliques toi-même sur Publier : rien ne part en ligne sans toi.

Il contient un plugin Claude (`jardins-de-greedy`) avec :

- un skill qui connaît le gabarit des fiches produit (description en 6 parties, fiche
  botanique, classes de livraison), celui des fiches d'entretien et des articles, le ton du site
  (tutoiement, première personne) et sa typographie ;
- `greedy.py`, le seul passage vers le site : il lit ce qu'il faut, vérifie le gabarit, applique
  la typographie française et n'enregistre que des brouillons ;
- l'envoi des photos à la médiathèque, après en avoir retiré la position GPS (le site les
  convertit lui-même en WebP, le format léger de toutes ses images) ;
- `typo.py`, la typographie française seule.

Il fonctionne dans **Claude Code, sur Mac comme sur PC**. Le plugin n'installe rien sur le site.

## À faire une seule fois

1. **Protège ton compte WordPress par la double authentification.** Dans l'admin, menu
   Wordfence, rubrique de sécurité de connexion. Utilise l'app Mots de passe de ton iPhone pour
   les codes, imprime les codes de secours et range-les hors de ton ordinateur.
   Si la rubrique n'apparaît pas pour ton compte, demande à Betty.
2. **Crée une clé d'application** : Utilisateurs > Profil, tout en bas « Mots de passe
   d'application », nomme-la « Claude Code », puis copie la clé affichée (elle ne sera plus
   jamais montrée).
3. **Range la clé sur ton ordinateur** : ouvre le **Terminal** (Mac) ou **Git Bash** (PC : il
   s'est installé avec Claude Code, cherche « Git Bash » dans le menu Démarrer), colle cette
   ligne, puis réponds aux deux questions (la clé ne s'affiche pas quand tu la colles, c'est
   normal) :

   ```bash
   bash <(curl -fsSL https://raw.githubusercontent.com/bettybweb/jardins-de-greedy-claude/main/brancher-claude-code.sh)
   ```

   Le plugin a besoin de Python (gratuit, sans compte). Sur Mac, si macOS propose d'installer
   les « outils de développement en ligne de commande », accepte. Sur PC, si le script dit que
   Python manque, installe-le depuis python.org en cochant « Add python.exe to PATH », puis
   relance la ligne.
4. **Installe le plugin** dans Claude Code, en tapant ces deux lignes l'une après l'autre :

   ```
   /plugin marketplace add bettybweb/jardins-de-greedy-claude
   /plugin install jardins-de-greedy@greedy
   ```

5. **Supprime les clés que tu n'utilises plus** dans la même rubrique du profil (par exemple la
   clé « claude » créée le 10 décembre, si tu en refais une).

## Au quotidien

Ouvre Claude Code et parle-lui normalement, par exemple :

- « J'ai un nouveau pothos à vendre : 40 cm pot compris, 25 €, 2 en stock. Les photos sont
  dans Images/pothos. » La 1re photo : carrée, sur fond blanc, plante entière. Si elle ne l'est
  pas, Claude te donne un texte à coller dans ChatGPT avec ta photo et une photo d'exemple du
  site (il faut un compte ChatGPT), puis vérifie que la plante n'a pas changé (il faut souvent
  un second message pour que ChatGPT garde les vraies couleurs des feuilles). Une photo
  d'iPhone en HEIC est à exporter en JPEG d'abord (sur Mac, Claude s'en charge).
- « Écris la fiche d'entretien du calathea. »
- « Écris un article sur l'arrosage des plantes d'intérieur en hiver. »
- « Reprends le brouillon du pothos et passe le prix à 22 €. »

Claude te pose les questions qui manquent (taille, âge, prix, stock), envoie les photos,
écrit, enregistre le brouillon et te donne le lien d'aperçu avec ce qu'il faut vérifier. Si la
fiche d'entretien d'une plante n'existe pas encore, il l'écrit d'abord : publie-la avant le
produit.

## Ce qui se fait dans l'admin ou avec Betty

- Publier, modifier ou retirer un contenu déjà en ligne (prix ou stock d'une plante publiée,
  par exemple) : dans l'admin.
- Une plante en plusieurs tailles, une nouvelle catégorie, autre chose qu'une plante en pot,
  un changement de tarif ou de zone de livraison, la mise en page : avec Betty.

## Pour la maintenance

- Une modification n'arrive chez l'utilisateur que si `version` change dans
  `plugins/jardins-de-greedy/.claude-plugin/plugin.json` : l'augmenter à chaque publication.
- Le gabarit est décrit par le skill (il conseille) et vérifié par `greedy.py` (il refuse) :
  les changer ensemble, et en même temps que le site (classes CSS, catégories, attributs).
- La clé de Thomas n'est pas limitée : seule la consigne du skill demande à Claude de passer par
  `greedy.py`. Une limite côté site pourra s'ajouter si besoin.
