#!/bin/bash
# Range sur cet ordinateur (Mac, ou PC dans Git Bash) la clé d'application WordPress qui permet à Claude Code d'enregistrer des
# brouillons sur Les Jardins de Greedy.
#
#   bash <(curl -fsSL https://raw.githubusercontent.com/bettybweb/jardins-de-greedy-claude/main/brancher-claude-code.sh)
#
# 1. Demande l'identifiant WordPress et la clé d'application (la clé ne s'affiche pas).
# 2. Vérifie qu'ils ouvrent bien le site.
# 3. Les range dans ~/.config/jardins-de-greedy/identifiants, lisible par toi seul. Les scripts
#    du plugin (greedy.py) la lisent là.
# 4. Vérifie que Python est disponible (python3 sur Mac, python ou py sur PC).
# À relancer si tu changes de clé.
set -euo pipefail

SITE="https://lesjardinsdegreedy.fr"
DOSSIER="$HOME/.config/jardins-de-greedy"

read -r -p "Ton identifiant WordPress (ou ton e-mail) : " UTIL
read -r -s -p "Ta clé d'application (Utilisateurs > Profil > Mots de passe d'application) : " CLE
echo

code="$(printf 'user = "%s:%s"\n' "$UTIL" "$CLE" | curl -sS -o /dev/null -w '%{http_code}' --config - "$SITE/wp-json/wp/v2/users/me")"
if [ "$code" != "200" ]; then
  echo "Le site refuse ces identifiants (code $code). Vérifie l'identifiant et recopie la clé."
  exit 1
fi

mkdir -p "$DOSSIER"
chmod 700 "$DOSSIER"
( umask 077; printf 'WP_USER=%s\nWP_APP_PASSWORD=%s\n' "$UTIL" "$CLE" > "$DOSSIER/identifiants" )
echo "Clé rangée dans $DOSSIER/identifiants (lisible par toi seul)."

PY=""
for p in python3 python py; do
  if "$p" -c 'import json, sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' >/dev/null 2>&1; then
    PY="$p"
    break
  fi
done
if [ -n "$PY" ]; then
  echo "Python est prêt ($PY)."
elif [ "$(uname -s)" = Darwin ]; then
  echo "Python manque : macOS va proposer d'installer les outils de développement (gratuits, sans"
  echo "compte). Accepte, attends la fin de l'installation, puis relance ce script."
  exit 1
else
  echo "Python manque : installe-le depuis https://www.python.org/downloads/ (gratuit, sans compte),"
  echo "en cochant « Add python.exe to PATH » au début de l'installation, puis relance ce script."
  exit 1
fi

if ! command -v claude >/dev/null; then
  echo "Claude Code n'est pas encore installé sur cet ordinateur : https://claude.com/claude-code"
fi
echo "C'est prêt. Installe le plugin dans Claude Code (README, étape 4), puis demande par exemple :"
echo "« Quelles plantes sont en vente sur Les Jardins de Greedy ? »"
