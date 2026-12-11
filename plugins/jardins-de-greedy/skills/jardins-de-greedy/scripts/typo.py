#!/usr/bin/env python3
"""Typographie française des textes des Jardins de Greedy.

Lit du HTML (ou du texte brut) sur l'entrée standard et écrit le résultat sur la sortie
standard. Ne touche ni aux balises, ni à leurs attributs (adresses des liens comprises), ni
aux commentaires des blocs Gutenberg. Signale sur la sortie d'erreur ce qu'il ne corrige pas.

    python3 typo.py < entree.html > sortie.html

Règles appliquées, comme sur le reste du site :
- espace fine insécable avant ? ! ;
- espace insécable avant :, dans les guillemets « », entre un nombre et son unité ;
- apostrophe courbe, points de suspension en un seul signe, guillemets droits en « ».
Seule la bibliothèque standard de Python est utilisée.
"""

import re
import sys

FINE = " "   # espace fine insécable
INSEC = " "  # espace insécable
ESPACES = "[   ]*"
UNITES = r"(?:cm|mm|m|km|kg|g|l|L|°C|°|%|€|ans?|jours?|semaines?|mois|h|min|Ko|Mo|px)"

# Recopiés tels quels : commentaires (blocs Gutenberg), balises, entités HTML (&amp;) et
# adresses écrites en clair dans le texte.
DECOUPE = re.compile(r"(<!--.*?-->|<[^>]*>|&#?\w+;|https?://[^\s<]+)", re.S)


def corrige(texte):
    t = re.sub(r"(?<=\w)'(?=\w)", "’", texte)
    t = t.replace("...", "…")
    t = re.sub(r'"([^"]+)"', lambda m: "«" + INSEC + m.group(1).strip() + INSEC + "»", t)
    t = re.sub("«" + ESPACES, "«" + INSEC, t)
    t = re.sub(ESPACES + "»", INSEC + "»", t)
    # ? ! ; : jamais en début de texte ni après un autre signe ou une espace.
    t = re.sub(r"(?<=[^\s?!;:(«])" + ESPACES + r"([?!;])", FINE + r"\1", t)
    # Deux-points, sauf heures (18:30) et adresses (https://).
    t = re.sub(r"(?<=[^\s?!;:(«])" + ESPACES + r":(?!//)(?!\d)", INSEC + ":", t)
    t = re.sub(r"(\d)[  ]+(?=" + UNITES + r"(?!\w))", r"\1" + INSEC, t)
    return t


def typographie(source):
    """Corrige le texte sans toucher aux balises, entités et adresses (rangs impairs du découpage)."""
    morceaux = DECOUPE.split(source)
    return "".join(m if i % 2 else corrige(m) for i, m in enumerate(morceaux))


def tirets_longs(source):
    """Nombre de tirets cadratins et demi-cadratins dans le texte (hors balises)."""
    morceaux = DECOUPE.split(source)
    return len(re.findall("[\u2013\u2014]", "".join(m for i, m in enumerate(morceaux) if not i % 2)))


def main():
    source = sys.stdin.read()
    sys.stdout.write(typographie(source))
    tirets = tirets_longs(source)
    if tirets:
        print(
            f"Attention : {tirets} tiret(s) cadratin ou demi-cadratin. Le site n’en utilise "
            "pas : remplace-les par deux-points, une virgule ou « · ».",
            file=sys.stderr,
        )


if __name__ == "__main__":
    main()
