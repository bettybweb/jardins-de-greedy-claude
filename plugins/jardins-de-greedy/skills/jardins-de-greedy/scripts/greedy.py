#!/usr/bin/env python3
"""Outils de Claude pour le site Les Jardins de Greedy (lesjardinsdegreedy.fr).

Lit et écrit par l'API de WordPress avec la clé d'application rangée par le script de
branchement. N'enregistre que des brouillons : ne publie, ne modifie un contenu en ligne et ne
supprime jamais rien. Refuse un contenu qui ne respecte pas le gabarit du site, et applique la
typographie française (scripts/typo.py) avant l'envoi.

    python3 greedy.py contexte
    python3 greedy.py medias [nombre] [recherche]
    python3 greedy.py lire <numéro>
    python3 greedy.py verifier article|produit <fichier.json>
    python3 greedy.py envoyer article|produit <fichier.json> [--essai]
    python3 greedy.py photo <fichier> <nom> [--alt "texte"] [--essai]
    python3 greedy.py alt <numéro> "texte" [--remplacer]

Sur PC, « python » (ou « py ») remplace « python3 ».
Le fichier JSON reprend les champs décrits dans references/fiche-produit.md et article.md.
Un champ long peut venir d'un fichier HTML à côté : "contenu_fichier": "article.html".
`photo` retire les métadonnées (position GPS comprise) d'un JPEG, PNG ou WebP puis l'envoie à
la médiathèque ; le site le convertit en WebP.
Résultats en JSON sur la sortie standard ; refus sur la sortie d'erreur, avec le code 1.
Bibliothèque standard de Python et curl seulement : marche sur Mac et sur PC.
"""

import html
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unicodedata
import urllib.parse
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from typo import tirets_longs, typographie  # noqa: E402

SITE = "https://lesjardinsdegreedy.fr"
IDENTIFIANTS = os.path.expanduser("~/.config/jardins-de-greedy/identifiants")
CATEGORIES_EXCLUES = {"non-classe", "uncategorized"}
SLUG_FICHES = "fiches-techniques"
MODIFIABLES = {"draft", "pending", "auto-draft"}
TOXICITE = [
    "Non toxique",
    "Toxique · attention, peut être dangereux pour les animaux",
    "Toxique · attention, dangereux pour les animaux",
]
ATTRIBUTS_CONSEILLES = ["Nom botanique", "Famille", "Origine", "Exposition", "Arrosage", "Difficulté"]
CLASSES_DESCRIPTION = ["greedy-chapeau", "greedy-atouts", "greedy-encadre", "greedy-etapes", "greedy-bon-a-savoir"]
REGLES_CLASSES = {
    "petit-format": "boutures et jeunes plantes, 20 cm au plus pot compris (colis d'environ 20 × 15 × 15 cm)",
    "moyen-format": "de 21 à 50 cm, pot compris",
    "grand-format": "plus de 50 cm, pot compris (pas d'envoi par colis)",
}
RAPPELS = [
    "Tout s'enregistre en brouillon : Thomas ouvre l'aperçu, relit et publie lui-même.",
    "La fiche produit renvoie vers sa fiche d'entretien, jamais l'inverse : un article ne pointe jamais vers un produit.",
    "Photos : envoyées par la commande photo (position GPS retirée, converties en WebP par le site), puis désignées par leur numéro.",
    "Tutoiement, première personne, rien d'inventé : demande à Thomas ce qui manque.",
    "Produit en plusieurs tailles, nouvelle catégorie, tarifs, pages et réglages : c'est pour Betty.",
]


class Refus(Exception):
    pass


class Introuvable(Refus):
    pass


# Accès au site --------------------------------------------------------------------------

_IDENTIFIANTS = None


def identifiants():
    global _IDENTIFIANTS
    if _IDENTIFIANTS:
        return _IDENTIFIANTS
    util, cle = os.environ.get("WP_USER"), os.environ.get("WP_APP_PASSWORD")
    if not (util and cle) and os.path.exists(IDENTIFIANTS):
        valeurs = {}
        with open(IDENTIFIANTS, encoding="utf-8") as f:
            for ligne in f:
                if "=" in ligne:
                    k, v = ligne.rstrip("\n").split("=", 1)
                    valeurs[k] = v
        util, cle = valeurs.get("WP_USER"), valeurs.get("WP_APP_PASSWORD")
    if not (util and cle):
        raise Refus(f"Identifiants absents ({IDENTIFIANTS}) : lance d'abord le script de branchement (README du plugin).")
    _IDENTIFIANTS = (util, cle)
    return _IDENTIFIANTS


def api(methode, chemin, donnees=None, fichier=None, champs=None, **params):
    """Appelle l'API par curl (identifiants passés par l'entrée, jamais dans la ligne de commande).

    fichier = (chemin, type MIME) envoie un formulaire multipart (téléversement de média), avec
    les champs texte de `champs`."""
    util, cle = identifiants()
    url = SITE + "/wp-json" + chemin
    if params:
        url += "?" + urllib.parse.urlencode(params)
    echappe = lambda s: s.replace("\\", "\\\\").replace('"', '\\"')  # noqa: E731
    commande = ["curl", "-sS", "--config", "-", "-X", methode, "-D", "-", "-w", "\n%{http_code}",
                "--max-time", "300", "-H", "Accept: application/json", "-H", "Expect:"]
    corps = None
    if fichier:
        chemin_fichier, mime = fichier
        commande += ["-F", f'file=@"{echappe(chemin_fichier)}";type={mime}']
        for k, v in (champs or {}).items():
            commande += ["--form-string", f"{k}={v}"]
    elif donnees is not None:
        corps = tempfile.NamedTemporaryFile("wb", suffix=".json", delete=False)
        corps.write(json.dumps(donnees, ensure_ascii=False).encode("utf-8"))
        corps.close()
        commande += ["-H", "Content-Type: application/json; charset=utf-8", "--data-binary", "@" + corps.name]
    commande.append(url)
    try:
        r = subprocess.run(commande, input=f'user = "{echappe(util)}:{echappe(cle)}"\n'.encode("utf-8"),
                           capture_output=True)
    finally:
        if corps:
            os.unlink(corps.name)
    if r.returncode != 0:
        raise Refus("Site injoignable : " + r.stderr.decode("utf-8", "replace").strip())
    sortie = r.stdout.decode("utf-8", "replace")
    reste, code = sortie.rsplit("\n", 1)
    entetes_bruts, _, corps_reponse = reste.partition("\r\n\r\n")
    entetes = {}
    for ligne in entetes_bruts.split("\r\n")[1:]:
        k, _, v = ligne.partition(":")
        entetes[k.strip().lower()] = v.strip()
    code = int(code)
    try:
        donnees_reponse = json.loads(corps_reponse) if corps_reponse.strip() else None
    except ValueError:
        donnees_reponse = None
    if code >= 400 or (code >= 300 and donnees_reponse is None):
        message = donnees_reponse.get("message") if isinstance(donnees_reponse, dict) else re.sub(r"<[^>]+>", " ", corps_reponse)
        message = re.sub(r"\s+", " ", str(message)).strip()[:300]
        if code == 401:
            message += " (clé refusée : relance le script de branchement)"
        raise (Introuvable if code == 404 else Refus)(f"Le site a répondu {code} : {message}")
    return donnees_reponse, entetes


def tout(chemin, **params):
    params.setdefault("per_page", 100)
    page, resultats = 1, []
    while True:
        donnees, entetes = api("GET", chemin, page=page, **params)
        resultats += donnees or []
        if page >= int(entetes.get("x-wp-totalpages") or 1):
            return resultats
        page += 1


# Ce que le site contient (lu une fois par commande) --------------------------------------

def cle_url(url):
    p = urllib.parse.urlsplit(html.unescape(url))
    chemin = (p.path or "/").lower()
    if not chemin.endswith("/"):
        chemin += "/"
    return chemin + ("?" + p.query if p.query else "")


def adresse_article(a):
    if a["status"] == "publish":
        return a["link"]
    modele, slug = a.get("permalink_template") or "", a.get("slug") or a.get("generated_slug") or ""
    return modele.replace("%postname%", slug) if "%postname%" in modele and slug else a["link"]


def lien_fiche(description):
    m = re.search(r'class="[^"]*\bgreedy-lien-fiche\b[^"]*"[^>]*>.*?href="([^"]*)"', description or "", re.S)
    return html.unescape(m.group(1)) if m else None


class Site:
    def __init__(self):
        self._cache = {}

    def _lire(self, cle, fonction):
        if cle not in self._cache:
            self._cache[cle] = fonction()
        return self._cache[cle]

    def categories_blog(self):
        return self._lire("cb", lambda: {c["id"]: c for c in tout("/wp/v2/categories", _fields="id,name,slug,link")})

    def categorie_fiches(self):
        return next((i for i, c in self.categories_blog().items() if c["slug"] == SLUG_FICHES), None)

    def categories_produits(self):
        return self._lire("cp", lambda: {c["id"]: c for c in tout("/wc/v3/products/categories", _fields="id,name,slug")})

    def classes(self):
        return self._lire("cl", lambda: {c["slug"]: c for c in tout("/wc/v3/products/shipping_classes", _fields="id,name,slug")})

    def articles(self):
        return self._lire("ar", lambda: tout(
            "/wp/v2/posts", status="publish,draft,pending,future", context="edit",
            _fields="id,title,status,link,slug,generated_slug,permalink_template,categories"))

    def produits(self):
        return self._lire("pr", lambda: tout(
            "/wc/v3/products", status="any", context="edit",
            _fields="id,name,status,type,stock_quantity,shipping_class,permalink,description"))

    def index(self):
        def construire():
            idx = {}
            for a in self.articles():
                info = {"type": "article", "id": a["id"], "statut": a["status"], "titre": a["title"]["raw"],
                        "categories": a["categories"]}
                idx[cle_url(adresse_article(a))] = info
                idx.setdefault(cle_url(a["link"]), info)
            for p in self.produits():
                idx[cle_url(p["permalink"])] = {"type": "produit", "id": p["id"], "statut": p["status"], "titre": p["name"]}
            for page in tout("/wp/v2/pages", status="publish", _fields="id,link"):
                idx[cle_url(page["link"])] = {"type": "page", "id": page["id"], "statut": "publish", "titre": ""}
            for c in self.categories_blog().values():
                idx[cle_url(c["link"])] = {"type": "categorie", "id": c["id"], "statut": "publish", "titre": c["name"]}
            for c in self.categories_produits().values():
                idx[cle_url(f"{SITE}/categorie-produit/{c['slug']}/")] = {
                    "type": "categorie-produit", "id": c["id"], "statut": "publish", "titre": c["name"]}
            return idx
        return self._lire("ix", construire)


# Contrôles -------------------------------------------------------------------------------

def texte(h):
    """Texte visible d'un morceau de HTML (les espaces insécables sont gardées)."""
    h = re.sub(r"<!--.*?-->", " ", h or "", flags=re.S)
    return re.sub(r"[ \t\r\n]+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).strip()


def normal(s):
    return re.sub(r"[   ]+", " ", s.replace("’", "'")).strip().lower()


def typo(valeur, ou, avert):
    """Applique la typographie du site et signale les tirets longs, que le script ne corrige pas."""
    corrige = typographie(valeur)
    if tirets_longs(corrige):
        avert.append(f"{ou} : tiret cadratin ou demi-cadratin, à remplacer par deux-points, une virgule ou « · ».")
    return corrige


def controler_liens(site, h, interdire_produits, ou, erreurs, avert):
    for url in re.findall(r'href="([^"]*)"', h or ""):
        p = urllib.parse.urlsplit(html.unescape(url))
        if p.scheme in ("mailto", "tel"):
            continue
        hote = p.netloc.lower().removeprefix("www.")
        if hote and hote != "lesjardinsdegreedy.fr":
            continue
        if not hote and not p.path:
            continue  # ancre dans la page
        if not hote:
            avert.append(f"{ou} : adresse relative « {url} », écris l'adresse complète (https://lesjardinsdegreedy.fr/…).")
        info = site.index().get(cle_url(url))
        produit = (info and info["type"] == "produit") or p.path.lower().startswith("/produit/") or "post_type=product" in p.query
        if produit:
            if interdire_produits:
                erreurs.append(f"{ou} : lien vers une fiche produit ({url}). Un article ne renvoie jamais vers un produit :"
                               " le jour où la plante est vendue, le lien serait mort. Retire-le.")
            continue
        if not info:
            avert.append(f"{ou} : lien interne inconnu ({url}). Vérifie l'adresse dans le contexte.")
        elif info["statut"] != "publish":
            avert.append(f"{ou} : lien vers « {info['titre']} », encore en brouillon. À publier en premier.")


def format_media(m):
    """Format du fichier servi, lu à son extension : une photo que le site a convertie en WebP
    garde l'étiquette d'origine (image/jpeg) dans mime_type."""
    fichier = (m.get("media_details") or {}).get("file") or m.get("source_url") or ""
    return os.path.splitext(fichier)[1].lstrip(".").lower().replace("jpeg", "jpg")


def controler_image(numero, usage, erreurs, avert):
    try:
        m, _ = api("GET", f"/wp/v2/media/{int(numero)}", context="edit",
                   _fields="id,media_type,mime_type,alt_text,media_details,source_url")
    except Introuvable:
        erreurs.append(f"Image n° {numero} introuvable dans la médiathèque.")
        return None
    if m.get("media_type") != "image":
        erreurs.append(f"Le média n° {numero} n'est pas une image.")
        return None
    d = m.get("media_details") or {}
    largeur, hauteur, ko = d.get("width") or 0, d.get("height") or 0, (d.get("filesize") or 0) // 1024
    if format_media(m) and format_media(m) != "webp":
        avert.append(f"Image n° {numero} en {format_media(m).upper()}, pas en WebP comme le reste du site"
                     " (3 fois plus lourde environ) : renvoie la photo par la commande photo, ou préviens Betty si le site ne la convertit pas.")
    if usage != "contenu" and not (m.get("alt_text") or "").strip():
        avert.append(f"Image n° {numero} : pas de texte alternatif (commande alt).")
    if usage == "produit" and largeur and hauteur:
        if abs(largeur / hauteur - 1) > 0.02:
            avert.append(f"Image n° {numero} ({largeur} × {hauteur}) : la photo principale doit être carrée, sinon elle sera recadrée au centre.")
        if largeur < 1000:
            avert.append(f"Image n° {numero} : {largeur} px de large, moins net que les 1200 px attendus.")
    if usage == "bandeau" and largeur and hauteur:
        if largeur < 1600:
            avert.append(f"Bandeau n° {numero} : {largeur} px de large, flou sur grand écran (1920 attendus).")
        if abs(largeur / hauteur - 16 / 9) > 0.2:
            avert.append(f"Bandeau n° {numero} ({largeur} × {hauteur}) : pas au format paysage 16:9, le recadrage risque de couper le sujet.")
    plafond = 400 if usage == "bandeau" else 300
    if ko > plafond:
        avert.append(f"Image n° {numero} : {ko} Ko, au-delà des {plafond} Ko conseillés (page plus lente).")
    return m


def refuser_si(erreurs, avert):
    if erreurs:
        suite = ("\n\nÀ corriger aussi (avertissements) :\n" + "\n".join(avert)) if avert else ""
        raise Refus("\n".join(erreurs) + suite)


def verifier_existant(chemin, numero, genre):
    try:
        actuel, _ = api("GET", chemin, context="edit")
    except Introuvable:
        raise Refus(f"Aucun {genre} n° {numero}.")
    if actuel["status"] not in MODIFIABLES:
        raise Refus(f"Le {genre} n° {numero} est publié (statut « {actuel['status']} ») : il ne se modifie pas par ce script."
                    " Thomas le modifie dans l'admin, ou le repasse d'abord en brouillon.")
    return actuel


MESURE = re.compile(r"(\d+(?:[.,]\d+)?)\s*(cm|m)\b", re.I)
DIAMETRE_POT = re.compile(r"(?:Ø|⌀|diam[eè]tre|pot\s+de)\s*(?:de\s*)?\d+(?:[.,]\d+)?\s*cm", re.I)


def hauteur_cm(valeurs):
    """Plus grande hauteur écrite dans la taille (« 20 à 30 cm », « 1,20 m »), diamètre du pot exclu."""
    mesures = []
    for v in valeurs:
        for nombre, unite in MESURE.findall(DIAMETRE_POT.sub(" ", v)):
            x = float(nombre.replace(",", "."))
            mesures.append(x * 100 if unite.lower() == "m" else x)
    return max(mesures) if mesures else None


def controler_classe(classe, taille, erreurs, avert):
    """La classe de livraison doit suivre la hauteur pot compris écrite dans l'attribut Taille."""
    if not classe or not taille or not all(isinstance(v, str) for v in taille):
        return
    h, libelle = hauteur_cm(taille), " / ".join(taille)
    if h is None:
        if any("bouture" in normal(v) for v in taille):
            if classe != "petit-format":
                avert.append(f"Une bouture part en principe en petit-format, pas en {classe}.")
        else:
            avert.append(f"Taille « {libelle} » sans hauteur en cm : écris-la pot compris (« Jeune plante · 35 cm »),"
                         " sinon la classe de livraison n'est pas vérifiée.")
        return
    if h > 50 and classe != "grand-format":
        erreurs.append(f"Plante de {h:g} cm pot compris : classe grand-format (plus de 50 cm, pas d'envoi par colis), pas {classe}.")
    elif h > 20 and classe == "petit-format":
        erreurs.append(f"Plante de {h:g} cm pot compris : trop haute pour le petit colis (environ 20 × 15 × 15 cm),"
                       " classe moyen-format.")
    elif classe == "grand-format" and h <= 50:
        avert.append(f"Plante de {h:g} cm en grand-format : elle ne partira jamais en colis (sur devis seulement)."
                     " À garder seulement si elle est très large ou fragile, sinon moyen-format.")
    elif h <= 20 and classe == "moyen-format":
        avert.append(f"Plante de {h:g} cm en moyen-format : le petit colis suffit sans doute (petit-format, moins cher pour le client).")


def preparer_article(site, d, avert):
    erreurs, envoi = [], {}
    numero = d.get("id")
    actuel = verifier_existant(f"/wp/v2/posts/{int(numero)}", numero, "article") if numero else None
    if not numero:
        manque = [k for k in ("titre", "contenu", "categories") if not d.get(k)]
        if manque:
            erreurs.append("Champs obligatoires pour un nouvel article : " + ", ".join(manque) + ".")
        if not d.get("image_une"):
            avert.append("Pas de bandeau (image_une) : le brouillon s'enregistre, mais il ne se publie pas sans."
                         " Une photo de la plante en paysage, envoyée par la commande photo, ou demande à Betty.")
        envoi["status"] = "draft"
    if d.get("titre"):
        titre = typo(d["titre"].strip(), "Titre", avert)
        if not 5 <= len(titre) <= 120:
            erreurs.append("Le titre doit faire entre 5 et 120 caractères.")
        elif len(titre) > 70:
            avert.append(f"Titre de {len(titre)} caractères : Google coupe vers 60 à 70.")
        envoi["title"] = titre
    if d.get("slug"):
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", d["slug"]):
            erreurs.append("L'adresse (slug) s'écrit en minuscules sans accents, mots séparés par des tirets.")
        envoi["slug"] = d["slug"]
    if "categories" in d:
        cats = site.categories_blog()
        if not 1 <= len(d["categories"]) <= 3:
            erreurs.append("Un article a 1 à 3 catégories.")
        for c in d["categories"]:
            if c not in cats:
                erreurs.append(f"Catégorie n° {c} inconnue (voir categories_blog du contexte).")
            elif cats[c]["slug"] in CATEGORIES_EXCLUES:
                erreurs.append("Pas de catégorie « Non classé » : choisis une vraie catégorie.")
        envoi["categories"] = d["categories"]
    if d.get("image_une"):
        controler_image(d["image_une"], "bandeau", erreurs, avert)
        envoi["featured_media"] = int(d["image_une"])
    if d.get("description_seo"):
        seo = typo(d["description_seo"].strip(), "Description SEO", avert)
        if len(seo) > 200:
            erreurs.append("La description SEO dépasse 200 caractères.")
        elif not 110 <= len(seo) <= 165:
            avert.append(f"Description SEO de {len(seo)} caractères : vise 140 à 160.")
        envoi["excerpt"] = seo  # Rank Math reprend l'extrait comme description Google des articles.
    elif not numero:
        avert.append("Pas de description SEO : Google prendra un morceau de l'article.")
    if d.get("contenu"):
        c = typo(d["contenu"], "Contenu", avert)
        if "<!-- wp:" not in c:
            erreurs.append("Le contenu doit être écrit en blocs Gutenberg (references/article.md).")
        else:
            if not re.match(r'\s*<!-- wp:paragraph \{[^}\n]*"className":"greedy-chapeau"[^}\n]*\} -->', c):
                erreurs.append("Le premier bloc doit être le chapeau : paragraphe de classe greedy-chapeau.")
            if re.search(r'<h1[\s>]|"level":1[,}]', c):
                erreurs.append("Pas de titre h1 dans le contenu : le titre de l'article l'est déjà.")
            if len(re.findall(r"<h2[\s>]", c)) < 2:
                erreurs.append("Il faut au moins 2 intertitres h2.")
            ouverts = Counter(re.findall(r"<!-- wp:([a-z0-9/-]+)(?: \{[^\n]*?\})? -->", c))
            fermes = Counter(re.findall(r"<!-- /wp:([a-z0-9/-]+) -->", c))
            for nom in sorted(set(ouverts) | set(fermes)):
                if ouverts[nom] != fermes[nom]:
                    erreurs.append(f"Bloc {nom} : {ouverts[nom]} ouverture(s) pour {fermes[nom]} fermeture(s).")
            for numero_image in re.findall(r'<!-- wp:image \{[^\n]*?"id":(\d+)', c):
                controler_image(numero_image, "contenu", erreurs, avert)
            if "greedy-appel" not in c:
                avert.append("Pas d'appel final (paragraphe greedy-appel) qui invite à écrire à Thomas.")
            categories = d.get("categories") or (actuel or {}).get("categories") or []
            if site.categorie_fiches() in categories:
                titres = [normal(texte(t)) for t in re.findall(r"<h2[^>]*>(.*?)</h2>", c, re.S)]
                for attendu in ("La fiche en bref", "Bon à savoir", "Questions rapides"):
                    if not any(normal(attendu) in t for t in titres):
                        avert.append(f"Fiche d'entretien sans partie « {attendu} ».")
            controler_liens(site, c, True, "Contenu", erreurs, avert)
        envoi["content"] = c
    refuser_si(erreurs, avert)
    return envoi


def preparer_produit(site, d, avert):
    erreurs, envoi, actuel = [], {}, None
    numero = d.get("id")
    if numero:
        actuel = verifier_existant(f"/wc/v3/products/{int(numero)}", numero, "produit")
        if actuel.get("type") != "simple":
            raise Refus("Ce produit a plusieurs tailles (produit variable) : c'est pour Betty.")
    else:
        manque = [k for k in ("nom", "prix", "stock", "classe_livraison", "categories", "description",
                              "description_courte", "attributs", "images") if d.get(k) in (None, "", [])]
        if manque:
            erreurs.append("Champs obligatoires pour un nouveau produit : " + ", ".join(manque) + ".")
        envoi.update(type="simple", status="draft", manage_stock=True, backorders="no")
    if d.get("nom"):
        nom = typo(d["nom"].strip(), "Nom", avert)
        if not 3 <= len(nom) <= 120:
            erreurs.append("Le nom doit faire entre 3 et 120 caractères.")
        if any(p["name"].strip().lower() == nom.lower() and p["id"] != numero for p in site.produits()):
            avert.append(f"Un produit s'appelle déjà « {nom} » : vérifie qu'il ne s'agit pas d'un doublon.")
        envoi["name"] = nom
    if "prix" in d:
        prix = str(d["prix"]).strip()
        if not re.fullmatch(r"[0-9]+(?:[.,][0-9]{1,2})?", prix) or float(prix.replace(",", ".")) <= 0:
            erreurs.append("Prix invalide : un nombre comme 35 ou 12,50.")
        envoi["regular_price"] = prix.replace(",", ".")
    if "stock" in d:
        if not isinstance(d["stock"], int) or not 0 <= d["stock"] <= 999:
            erreurs.append("Stock invalide : un nombre entier entre 0 et 999.")
        envoi.update(manage_stock=True, stock_quantity=d["stock"])
    if d.get("classe_livraison"):
        if d["classe_livraison"] not in site.classes():
            erreurs.append("Classe de livraison inconnue : " + ", ".join(site.classes()) + ".")
        envoi["shipping_class"] = d["classe_livraison"]
    if "categories" in d:
        cats = site.categories_produits()
        for c in d["categories"]:
            if c not in cats:
                erreurs.append(f"Catégorie de produits n° {c} inconnue (voir categories_produits du contexte).")
            elif cats[c]["slug"] in CATEGORIES_EXCLUES:
                erreurs.append("Pas de catégorie « Non classé » : choisis une vraie catégorie.")
        envoi["categories"] = [{"id": c} for c in d["categories"]]
    if d.get("description"):
        desc = typo(d["description"], "Description", avert)
        if "<!-- wp:" in desc:
            erreurs.append("La description d'un produit est du HTML simple, sans blocs Gutenberg.")
        for classe in CLASSES_DESCRIPTION:
            if not re.search(rf'class="[^"]*\b{classe}\b', desc):
                erreurs.append(f"Description : il manque la partie de classe {classe} (references/fiche-produit.md).")
        for classe, balise in (("greedy-atouts", "ul"), ("greedy-etapes", "ol")):
            m = re.search(rf'<{balise}[^>]*class="[^"]*\b{classe}\b[^"]*"[^>]*>(.*?)</{balise}>', desc, re.S)
            if m and len(re.findall(r"<li[\s>]", m.group(1))) != 3:
                avert.append(f"Description : {classe} doit compter 3 éléments.")
        url = lien_fiche(desc)
        if url:
            info = site.index().get(cle_url(url))
            if not info or info["type"] != "article" or site.categorie_fiches() not in info.get("categories", []):
                erreurs.append(f"Le lien de l'encadré ({url}) ne mène pas à une fiche d'entretien (catégorie Fiches techniques)."
                               " Prends l'adresse dans fiches_techniques du contexte, ou écris la fiche d'abord.")
            elif info["statut"] != "publish":
                avert.append(f"La fiche d'entretien « {info['titre']} » est en brouillon : Thomas la publie avant le produit.")
        else:
            avert.append("Pas de lien vers la fiche d'entretien (paragraphe greedy-lien-fiche dans l'encadré).")
        controler_liens(site, desc, False, "Description", erreurs, avert)
        envoi["description"] = desc
    if d.get("description_courte"):
        courte = typo(d["description_courte"], "Description courte", avert)
        if "<!-- wp:" in courte:
            erreurs.append("La description courte est du HTML simple, sans blocs Gutenberg.")
        if len(texte(courte)) > 400:
            avert.append("Description courte de plus de 400 caractères : 2 ou 3 phrases suffisent.")
        envoi["short_description"] = courte
    if "attributs" in d:
        attributs = d["attributs"]
        if not isinstance(attributs, list) or len(attributs) < 2:
            erreurs.append("Il faut au moins les attributs « Taille » et « Toxicité ».")
        else:
            noms = [str(a.get("nom") or "").strip() for a in attributs]
            if noms[0] != "Taille":
                erreurs.append("Le premier attribut doit être « Taille » (il s'affiche près du bouton d'achat).")
            if noms[-1] != "Toxicité":
                erreurs.append("Le dernier attribut doit être « Toxicité ».")
            if len({n.lower() for n in noms}) != len(noms):
                erreurs.append("Deux attributs portent le même nom.")
            propres = []
            for position, (nom, a) in enumerate(zip(noms, attributs)):
                valeurs = a.get("valeurs")
                if not nom or not isinstance(valeurs, list) or not valeurs or not all(isinstance(v, str) and v.strip() for v in valeurs):
                    erreurs.append(f"Attribut « {nom or '?'} » : nom ou valeurs manquants.")
                    continue
                valeurs = [typo(v.strip(), f"Attribut {nom}", avert) for v in valeurs]
                if nom == "Toxicité" and (len(valeurs) != 1 or valeurs[0] not in TOXICITE):
                    erreurs.append("Toxicité : une seule valeur, exactement l'une de : " + " / ".join(f"« {t} »" for t in TOXICITE) + ".")
                propres.append({"name": nom, "options": valeurs, "visible": True, "variation": False, "position": position})
            manquants = [n for n in ATTRIBUTS_CONSEILLES if n not in noms]
            if manquants:
                avert.append("Fiche botanique sans : " + ", ".join(manquants) + ".")
            envoi["attributes"] = propres
    if "classe_livraison" in d or "attributs" in d:
        classe = d.get("classe_livraison") or (actuel or {}).get("shipping_class")
        if isinstance(d.get("attributs"), list):
            taille = next((a.get("valeurs") for a in d["attributs"] if isinstance(a, dict) and str(a.get("nom") or "").strip() == "Taille"), None)
        else:
            taille = next((a["options"] for a in (actuel or {}).get("attributes", []) if a.get("name") == "Taille"), None)
        controler_classe(classe, taille, erreurs, avert)
    if "images" in d:
        images = d["images"]
        if not isinstance(images, list) or not 1 <= len(images) <= 8:
            erreurs.append("De 1 à 8 photos par produit.")
        else:
            for rang, numero_image in enumerate(images):
                controler_image(numero_image, "produit" if rang == 0 else "galerie", erreurs, avert)
            if len(images) < 2:
                avert.append("Une seule photo : la 2e (gros plan) apparaît au survol de la carte dans la boutique.")
            envoi["images"] = [{"id": int(i)} for i in images]
    if d.get("description_seo"):
        seo = typo(d["description_seo"].strip(), "Description SEO", avert)
        if len(seo) > 200:
            erreurs.append("La description SEO dépasse 200 caractères.")
        elif not 110 <= len(seo) <= 165:
            avert.append(f"Description SEO de {len(seo)} caractères : vise 140 à 160.")
        envoi["meta_data"] = [{"key": "rank_math_description", "value": seo}]
    elif not numero:
        avert.append("Pas de description SEO : Google prendra un morceau de la page.")
    refuser_si(erreurs, avert)
    return envoi


# Commandes -------------------------------------------------------------------------------

def contexte():
    site = Site()
    fiches = site.categorie_fiches()
    articles = [{"id": a["id"], "titre": a["title"]["raw"], "statut": a["status"], "adresse": adresse_article(a),
                 "categories": a["categories"]} for a in site.articles()]
    return {
        "rappels": RAPPELS,
        "categories_blog": [{"id": c["id"], "nom": html.unescape(c["name"]), "slug": c["slug"]}
                            for c in site.categories_blog().values() if c["slug"] not in CATEGORIES_EXCLUES],
        "categorie_fiches": fiches,
        "categories_produits": [{"id": c["id"], "nom": html.unescape(c["name"]), "slug": c["slug"]}
                                for c in site.categories_produits().values() if c["slug"] not in CATEGORIES_EXCLUES],
        "classes_livraison": [{"slug": s, "nom": c["name"], "regle": REGLES_CLASSES.get(s, "")} for s, c in site.classes().items()],
        "toxicite_formules": TOXICITE,
        "fiches_techniques": [a for a in articles if fiches in a["categories"]],
        "articles": [a for a in articles if fiches not in a["categories"]],
        "produits": [{"id": p["id"], "nom": p["name"], "statut": p["status"], "stock": p["stock_quantity"],
                      "classe_livraison": p["shipping_class"], "adresse": p["permalink"], "lien_fiche": lien_fiche(p["description"])}
                     for p in site.produits()],
    }


def medias(nombre=12, recherche=None):
    params = {"media_type": "image", "per_page": max(1, min(int(nombre), 50)), "orderby": "date", "context": "edit",
              "_fields": "id,date,title,mime_type,alt_text,media_details,source_url"}
    if recherche:
        params["search"] = recherche
    liste, _ = api("GET", "/wp/v2/media", **params)
    resultat = []
    for m in liste:
        d = m.get("media_details") or {}
        largeur, hauteur, ko = d.get("width") or 0, d.get("height") or 0, (d.get("filesize") or 0) // 1024
        alertes = []
        if not (m.get("alt_text") or "").strip():
            alertes.append("pas de texte alternatif")
        if ko > 300:
            alertes.append(f"{ko} Ko, lourd")
        if largeur and largeur < 1000:
            alertes.append("petite (moins de 1000 px de large)")
        resultat.append({"id": m["id"], "date": m["date"], "titre": m["title"]["raw"], "alt": m.get("alt_text") or "",
                         "format": format_media(m), "largeur": largeur, "hauteur": hauteur, "poids_ko": ko, "adresse": m["source_url"],
                         "vignette": ((d.get("sizes") or {}).get("medium") or {}).get("source_url", m["source_url"]),
                         "alertes": alertes})
    return resultat


def lire(numero):
    numero = int(numero)
    try:
        a, _ = api("GET", f"/wp/v2/posts/{numero}", context="edit")
        return {"type": "article", "id": a["id"], "statut": a["status"], "titre": a["title"]["raw"], "slug": a["slug"],
                "adresse": adresse_article(a), "categories": a["categories"], "image_une": a["featured_media"],
                "description_seo": a["excerpt"]["raw"], "contenu": a["content"]["raw"]}
    except Introuvable:
        pass
    try:
        p, _ = api("GET", f"/wc/v3/products/{numero}", context="edit")
    except Introuvable:
        raise Refus(f"Le n° {numero} n'est ni un article ni un produit.")
    seo = next((m["value"] for m in p.get("meta_data", []) if m["key"] == "rank_math_description"), "")
    return {"type": "produit", "id": p["id"], "statut": p["status"], "type_produit": p["type"], "nom": p["name"],
            "adresse": p["permalink"], "prix": p["regular_price"], "stock": p["stock_quantity"],
            "classe_livraison": p["shipping_class"], "categories": [c["id"] for c in p["categories"]],
            "images": [i["id"] for i in p["images"]],
            "attributs": [{"nom": a["name"], "valeurs": a["options"]} for a in sorted(p["attributes"], key=lambda a: a["position"])],
            "description": p["description"], "description_courte": p["short_description"], "description_seo": seo}


def charger(fichier):
    source = sys.stdin.read() if fichier == "-" else open(fichier, encoding="utf-8").read()
    try:
        d = json.loads(source)
    except ValueError as e:
        raise Refus(f"Fichier JSON illisible : {e}")
    dossier = os.path.dirname(os.path.abspath(fichier)) if fichier != "-" else os.getcwd()
    for cle in [k for k in d if k.endswith("_fichier")]:
        chemin = os.path.join(dossier, d.pop(cle))
        with open(chemin, encoding="utf-8") as f:
            d[cle[: -len("_fichier")]] = f.read()
    return d


def envoyer(genre, fichier, mode):
    d = charger(fichier)
    site, avert = Site(), []
    envoi = (preparer_article if genre == "article" else preparer_produit)(site, d, avert)
    if mode == "verifier":
        return {"verdict": "accepté", "avertissements": avert}
    if mode == "essai":
        return {"verdict": "accepté (rien n'a été envoyé)", "avertissements": avert, "envoi": envoi}
    numero = d.get("id")
    if genre == "article":
        resultat, _ = api("POST", f"/wp/v2/posts/{int(numero)}" if numero else "/wp/v2/posts", envoi)
        relu, _ = api("GET", f"/wp/v2/posts/{resultat['id']}", context="edit", _fields="id,status,title,content,featured_media")
        titre, contenu_relu = relu["title"]["raw"], {"content": relu["content"]["raw"]}
        apercu = f"{SITE}/?p={relu['id']}&preview=true"
        a_faire = ["Ouvrir l'aperçu et relire (bandeau, intertitres, liens, conseils).", "Publier depuis l'admin."]
        if not relu.get("featured_media"):
            a_faire.insert(0, "Ajouter le bandeau (photo en paysage, « Image mise en avant ») : ne pas publier sans.")
    else:
        resultat, _ = api("POST", f"/wc/v3/products/{int(numero)}" if numero else "/wc/v3/products", envoi)
        relu, _ = api("GET", f"/wc/v3/products/{resultat['id']}", context="edit",
                      _fields="id,status,name,description,short_description")
        titre = relu["name"]
        contenu_relu = {"description": relu["description"], "short_description": relu["short_description"]}
        apercu = f"{SITE}/?post_type=product&p={relu['id']}&preview=true"
        a_faire = ["Ouvrir l'aperçu : photos, taille près du bouton, fiche botanique, prix, stock.",
                   "Si la fiche d'entretien est en brouillon, la publier d'abord.", "Publier depuis l'admin."]
    for champ, valeur in contenu_relu.items():
        if champ in envoi and valeur.strip() != envoi[champ].strip():
            avert.append(f"Le site a modifié « {champ} » en l'enregistrant (filtre de sécurité de WordPress) : vérifie l'aperçu.")
    return {"id": relu["id"], "statut": relu["status"], "titre": titre, "apercu": apercu,
            "modifier": f"{SITE}/wp-admin/post.php?post={relu['id']}&action=edit",
            "avertissements": avert, "a_faire_par_thomas": a_faire}


def alt(numero, texte_alt, remplacer):
    m, _ = api("GET", f"/wp/v2/media/{int(numero)}", context="edit", _fields="id,media_type,alt_text")
    if m.get("media_type") != "image":
        raise Refus(f"Le média n° {numero} n'est pas une image.")
    ancien = (m.get("alt_text") or "").strip()
    if ancien and not remplacer:
        raise Refus(f"La photo a déjà un texte alternatif : « {ancien} ». Ajoute --remplacer pour le changer.")
    texte_alt = typographie(texte_alt.strip())
    if not 5 <= len(texte_alt) <= 200:
        raise Refus("Le texte alternatif fait entre 5 et 200 caractères.")
    resultat, _ = api("POST", f"/wp/v2/media/{int(numero)}", {"alt_text": texte_alt})
    return {"id": resultat["id"], "alt": resultat.get("alt_text")}


# Photos ------------------------------------------------------------------------------------
# Le site garde l'original de chaque photo envoyée (à côté de la version WebP qu'il en tire) :
# une position GPS laissée dans le fichier y resterait lisible. On n'envoie donc qu'une copie
# nettoyée : seules restent l'image, son profil de couleur et son orientation.

GARDER_PNG = {b"IHDR", b"PLTE", b"IDAT", b"IEND", b"tRNS", b"gAMA", b"cHRM", b"sRGB", b"iCCP", b"sBIT",
              b"pHYs", b"bKGD", b"cICP", b"acTL", b"fcTL", b"fdAT"}
GARDER_WEBP = {b"VP8 ", b"VP8L", b"VP8X", b"ALPH", b"ANIM", b"ANMF", b"ICCP"}


def format_image(o):
    if o[:3] == b"\xff\xd8\xff":
        return "jpeg"
    if o[:8] == b"\x89PNG\r\n\x1a\n":
        return "png"
    if o[:4] == b"RIFF" and o[8:12] == b"WEBP":
        return "webp"
    if o[4:8] == b"ftyp":
        return "avif" if o[8:12] in (b"avif", b"avis") else "heic"
    return None


def orientation_exif(tiff):
    """Orientation (1 à 8) lue dans le premier répertoire d'un bloc EXIF ; 1 par défaut."""
    try:
        ordre = {b"II": "<", b"MM": ">"}[tiff[:2]]
        (ifd,) = struct.unpack(ordre + "I", tiff[4:8])
        (n,) = struct.unpack(ordre + "H", tiff[ifd:ifd + 2])
        for i in range(n):
            e = ifd + 2 + 12 * i
            tag, typ = struct.unpack(ordre + "HH", tiff[e:e + 4])
            if tag == 0x0112 and typ == 3:
                (v,) = struct.unpack(ordre + "H", tiff[e + 8:e + 10])
                return v if 1 <= v <= 8 else 1
    except (KeyError, struct.error):
        pass
    return 1


def nettoyer_jpeg(o):
    """Garde l'image, le profil ICC et l'orientation ; retire EXIF (GPS compris), XMP, IPTC,
    commentaires et images ajoutées après la fin (carte de gain HDR des iPhone)."""
    sortie, i, orientation = [b"\xff\xd8"], 2, 1
    while True:
        if i + 1 >= len(o) or o[i] != 0xFF:
            raise Refus("JPEG illisible ou tronqué.")
        marqueur = o[i + 1]
        if marqueur == 0xFF:
            i += 1
            continue
        if marqueur == 0xD9:
            sortie.append(b"\xff\xd9")
            break
        if 0xD0 <= marqueur <= 0xD7 or marqueur == 0x01:
            sortie.append(o[i:i + 2])
            i += 2
            continue
        (longueur,) = struct.unpack(">H", o[i + 2:i + 4])
        segment, donnees = o[i:i + 2 + longueur], o[i + 4:i + 2 + longueur]
        if marqueur == 0xE1 and donnees.startswith(b"Exif\x00\x00"):
            orientation = orientation_exif(donnees[6:])
        if marqueur in (0xE0, 0xEE) or (marqueur == 0xE2 and donnees.startswith(b"ICC_PROFILE\x00")) \
                or not (0xE1 <= marqueur <= 0xEF or marqueur == 0xFE):
            sortie.append(segment)
        i += 2 + longueur
        if marqueur == 0xDA:  # données compressées jusqu'au prochain vrai marqueur
            j = i
            while True:
                j = o.find(b"\xff", j)
                if j < 0 or j + 1 >= len(o):
                    raise Refus("JPEG tronqué.")
                if o[j + 1] == 0x00 or 0xD0 <= o[j + 1] <= 0xD7:
                    j += 2
                    continue
                break
            sortie.append(o[i:j])
            i = j
    if orientation != 1:
        tiff = b"MM\x00\x2a" + struct.pack(">IH", 8, 1) + struct.pack(">HHIHH", 0x0112, 3, 1, orientation, 0) + struct.pack(">I", 0)
        charge = b"Exif\x00\x00" + tiff
        app1 = b"\xff\xe1" + struct.pack(">H", len(charge) + 2) + charge
        sortie.insert(2 if sortie[1][:2] == b"\xff\xe0" else 1, app1)
    return b"".join(sortie)


def nettoyer_png(o):
    sortie, i = [o[:8]], 8
    while i + 8 <= len(o):
        (n,) = struct.unpack(">I", o[i:i + 4])
        nom, fin = o[i + 4:i + 8], i + 12 + n
        if fin > len(o):
            raise Refus("PNG tronqué.")
        if nom in GARDER_PNG:
            sortie.append(o[i:fin])
        i = fin
        if nom == b"IEND":
            break
    return b"".join(sortie)


def nettoyer_webp(o):
    morceaux, i = [], 12
    while i + 8 <= len(o):
        nom = o[i:i + 4]
        (n,) = struct.unpack("<I", o[i + 4:i + 8])
        fin = i + 8 + n + (n & 1)
        if nom in GARDER_WEBP:
            m = bytearray(o[i:fin])
            if nom == b"VP8X":
                m[8] &= 0xF3  # plus d'EXIF ni de XMP annoncés
            morceaux.append(bytes(m))
        i = fin
    corps = b"WEBP" + b"".join(morceaux)
    return b"RIFF" + struct.pack("<I", len(corps)) + corps


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def photo(fichier, nom, texte_alt=None, essai=False):
    if not os.path.isfile(fichier):
        raise Refus(f"Fichier introuvable : {fichier}")
    with open(fichier, "rb") as f:
        o = f.read()
    genre = format_image(o)
    if genre in ("heic", "avif"):
        raise Refus(f"Photo en {genre.upper()} : enregistre-la d'abord en JPEG (iPhone : Réglages > Appareil photo > Formats >"
                    " « Le plus compatible » ; sur ordinateur, ouvre-la et exporte-la en JPEG), puis redonne-la.")
    if genre is None:
        raise Refus("Ce fichier n'est pas une photo JPEG, PNG ou WebP.")
    if len(o) > 20 * 1024 * 1024:
        raise Refus(f"Photo de {len(o) // 1048576} Mo : trop lourde pour le site (20 Mo au plus).")
    base = slug(nom)
    if not base:
        raise Refus("Donne un nom de fichier parlant, il compte pour Google : « baobab-africain-vue-ensemble ».")
    propre = {"jpeg": nettoyer_jpeg, "png": nettoyer_png, "webp": nettoyer_webp}[genre](o)
    extension = {"jpeg": "jpg", "png": "png", "webp": "webp"}[genre]
    champs = {}
    if texte_alt:
        texte_alt = typographie(texte_alt.strip())
        if not 5 <= len(texte_alt) <= 200:
            raise Refus("Le texte alternatif fait entre 5 et 200 caractères.")
        champs["alt_text"] = texte_alt
    dossier = tempfile.mkdtemp()
    try:
        chemin = os.path.join(dossier, f"{base}.{extension}")
        with open(chemin, "wb") as f:
            f.write(propre)
        if essai:
            return {"verdict": "accepté (rien n'a été envoyé)", "fichier": f"{base}.{extension}",
                    "poids_ko": len(propre) // 1024, "metadonnees_retirees_ko": (len(o) - len(propre)) // 1024}
        m, _ = api("POST", "/wp/v2/media", fichier=(chemin, f"image/{genre}"), champs=champs)
    finally:
        shutil.rmtree(dossier, ignore_errors=True)
    d = m.get("media_details") or {}
    largeur, hauteur, ko = d.get("width") or 0, d.get("height") or 0, (d.get("filesize") or 0) // 1024
    alertes = []
    if format_media(m) != "webp":
        alertes.append(f"Enregistrée en {format_media(m).upper()} : le site ne l'a pas convertie en WebP. Préviens Betty.")
    if largeur and largeur < 1000:
        alertes.append(f"{largeur} px de large seulement : moins nette qu'attendu.")
    if not texte_alt:
        alertes.append("Pas de texte alternatif : regarde la photo, puis commande alt.")
    return {"id": m["id"], "fichier": os.path.basename(m.get("source_url", "")), "format": format_media(m),
            "largeur": largeur, "hauteur": hauteur, "poids_ko": ko, "alt": m.get("alt_text") or "",
            "adresse": m.get("source_url"), "alertes": alertes}


def main(argv):
    for flux in (sys.stdout, sys.stderr, sys.stdin):  # accents et espaces fines lisibles sur PC
        try:
            flux.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    commande, args = argv[0], argv[1:]
    try:
        if commande == "contexte":
            resultat = contexte()
        elif commande == "medias":
            resultat = medias(*(args[:2] or [12]))
        elif commande == "lire" and len(args) == 1:
            resultat = lire(args[0])
        elif commande in ("verifier", "envoyer") and len(args) >= 2 and args[0] in ("article", "produit"):
            mode = "verifier" if commande == "verifier" else ("essai" if "--essai" in args else "envoi")
            resultat = envoyer(args[0], args[1], mode)
        elif commande == "photo" and len(args) >= 2:
            texte_alt = args[args.index("--alt") + 1] if "--alt" in args[:-1] else None
            resultat = photo(args[0], args[1], texte_alt, "--essai" in args)
        elif commande == "alt" and len(args) >= 2:
            resultat = alt(args[0], args[1], "--remplacer" in args)
        else:
            print(__doc__, file=sys.stderr)
            return 1
    except Refus as e:
        print("Refusé :\n" + str(e), file=sys.stderr)
        return 1
    print(json.dumps(resultat, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
