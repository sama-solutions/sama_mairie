#!/bin/bash

# ========================================
# INSTALLATION DU MODULE DASHBOARD
# ========================================

echo "=== INSTALLATION DU MODULE DASHBOARD ==="
echo ""

# Configuration
DB_NAME="mairie_citoyen_test_8084"
PORT="8084"
ADDONS_PATH="/var/odoo/odoo18/addons,/home/grand-as/psagsn/custom_addons"
ODOO_BIN="/var/odoo/odoo18/odoo-bin"
VENV_PATH="/home/grand-as/odoo-venv"

# Activation environnement virtuel
echo "1. Activation de l'environnement virtuel..."
source $VENV_PATH/bin/activate

# Arrêt du serveur actuel
echo "2. Arrêt du serveur actuel..."
pkill -f "odoo-bin.*$PORT" 2>/dev/null || true
sleep 3

# Installation du module
echo "3. Installation du module mairie_dashboard..."
timeout 120 python3 $ODOO_BIN \
    --addons-path=$ADDONS_PATH \
    --database=$DB_NAME \
    --db_user=odoo \
    --db_password=odoo \
    --init=mairie_dashboard \
    --stop-after-init \
    --log-level=warn \
    --no-http

if [ $? -eq 0 ]; then
    echo "   ✅ Module mairie_dashboard installé"
else
    echo "   ❌ Erreur installation mairie_dashboard"
fi

# Redémarrage du serveur
echo "4. Redémarrage du serveur..."
./start_mairie_8084.sh

echo ""
echo "========================================="
echo "INSTALLATION TERMINÉE"
echo "========================================="
