#!/bin/bash

# Script pour charger les données de démonstration

set -e

# Configuration
ODOO_PATH="/var/odoo/odoo18"
VENV_PATH="/home/grand-as/odoo-venv"
DB_NAME="mairie_production"
DB_USER="odoo"
DB_PASSWORD="odoo"
MODULE_NAME="mairie_citoyen"

echo "=========================================="
echo "  CHARGEMENT DONNÉES DE DÉMONSTRATION"
echo "=========================================="

# Fonction pour afficher les messages avec timestamp
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1"
}

# Activation de l'environnement virtuel
log "Activation de l'environnement virtuel..."
source "$VENV_PATH/bin/activate"

# Configuration PostgreSQL
export PGPASSWORD="$DB_PASSWORD"

# Aller dans le répertoire des custom_addons
cd "/home/grand-as/psagsn/custom_addons"

# Définir le chemin des addons
ADDONS_PATH="$ODOO_PATH/addons,$ODOO_PATH/odoo/addons,/home/grand-as/psagsn/custom_addons"

log "Chargement des données de démonstration pour $MODULE_NAME..."

# Charger les données de démonstration
python "$ODOO_PATH/odoo-bin" \
    --database="$DB_NAME" \
    --addons-path="$ADDONS_PATH" \
    --update="$MODULE_NAME" \
    --stop-after-init \
    --without-demo=False \
    --log-level=info \
    --workers=0 \
    --max-cron-threads=0 \
    --db_user="$DB_USER" \
    --db_password="$DB_PASSWORD"

if [ $? -eq 0 ]; then
    log "✅ Données de démonstration chargées avec succès"
else
    log "❌ Erreur lors du chargement des données de démonstration"
    exit 1
fi

echo "=========================================="
echo "  CHARGEMENT TERMINÉ"
echo "=========================================="
echo "🎉 Les données de démonstration ont été chargées !"
echo "📊 12 citoyens de démonstration ajoutés"
echo "🌐 Accédez à http://localhost:8088 pour voir les données"
echo "=========================================="