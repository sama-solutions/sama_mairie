#!/bin/bash

# Script d'installation des dépendances Python pour le module mairie_citoyen

set -e

VENV_PATH="/home/grand-as/odoo-venv"

echo "=========================================="
echo "  INSTALLATION DÉPENDANCES PYTHON"
echo "=========================================="

# Fonction pour afficher les messages avec timestamp
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1"
}

# Vérifier que l'environnement virtuel existe
if [ ! -d "$VENV_PATH" ]; then
    log "ERREUR: L'environnement virtuel $VENV_PATH n'existe pas"
    exit 1
fi

# Activation de l'environnement virtuel
log "Activation de l'environnement virtuel..."
source "$VENV_PATH/bin/activate"

# Vérifier pip
log "Vérification de pip..."
pip --version

# Mettre à jour pip
log "Mise à jour de pip..."
pip install --upgrade pip

# Installer les dépendances requises
log "Installation des dépendances pour le module mairie_citoyen..."

DEPENDENCIES=(
    "qrcode[pil]"
    "Pillow"
    "psycopg2-binary"
)

for dep in "${DEPENDENCIES[@]}"; do
    log "Installation de $dep..."
    pip install "$dep"
done

# Vérifier les installations
log "Vérification des installations..."
echo ""

for dep in "qrcode" "PIL" "psycopg2"; do
    if python -c "import $dep" 2>/dev/null; then
        echo "✅ $dep installé avec succès"
    else
        echo "❌ $dep non installé"
    fi
done

echo ""
log "Installation terminée !"
log "Vous pouvez maintenant lancer: ./scripts_temp/validate_odoo18_ce.sh"

echo ""
echo "=========================================="
echo "  DÉPENDANCES INSTALLÉES"
echo "=========================================="
pip list | grep -E "(qrcode|Pillow|psycopg2)"
echo "=========================================="