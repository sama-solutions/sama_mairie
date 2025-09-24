#!/bin/bash

# ========================================
# INSTALLATION MODULES AVEC CHEMIN CORRECT
# ========================================

echo "=== INSTALLATION MODULES MAIRIE CITOYEN ==="
echo "Port : 8084"
echo "Modules : mairie_citoyen_public + mairie_etat_civil"
echo ""

# Configuration
DB_NAME="mairie_citoyen_test_8084"
PORT="8084"
# Chemin correct : le dossier parent contient tous les modules
ADDONS_PATH="/var/odoo/odoo18/addons,/home/grand-as/psagsn/custom_addons"
ODOO_BIN="/var/odoo/odoo18/odoo-bin"
VENV_PATH="/home/grand-as/odoo-venv"

# Activation environnement virtuel
echo "1. Activation de l'environnement virtuel..."
source $VENV_PATH/bin/activate

# Arrêt du serveur actuel
echo "2. Arrêt du serveur actuel..."
pkill -f "odoo-bin.*$PORT" 2>/dev/null || true
sleep 5

# Installation des modules
echo "3. Installation des modules..."

echo "   - Installation de mairie_citoyen_public..."
timeout 120 python3 $ODOO_BIN \
    --addons-path=$ADDONS_PATH \
    --database=$DB_NAME \
    --db_user=odoo \
    --db_password=odoo \
    --init=mairie_citoyen_public \
    --stop-after-init \
    --log-level=warn \
    --no-http

if [ $? -eq 0 ]; then
    echo "   ✅ mairie_citoyen_public installé"
else
    echo "   ❌ Erreur installation mairie_citoyen_public"
fi

echo "   - Installation de mairie_etat_civil..."
timeout 120 python3 $ODOO_BIN \
    --addons-path=$ADDONS_PATH \
    --database=$DB_NAME \
    --db_user=odoo \
    --db_password=odoo \
    --init=mairie_etat_civil \
    --stop-after-init \
    --log-level=warn \
    --no-http

if [ $? -eq 0 ]; then
    echo "   ✅ mairie_etat_civil installé"
else
    echo "   ❌ Erreur installation mairie_etat_civil"
fi

# Redémarrage du serveur
echo "4. Redémarrage du serveur..."
python3 $ODOO_BIN \
    --addons-path=$ADDONS_PATH \
    --database=$DB_NAME \
    --db_user=odoo \
    --db_password=odoo \
    --http-port=$PORT \
    --log-level=info \
    --logfile=/home/grand-as/psagsn/custom_addons/mairie_citoyen/scripts_temp/logs/odoo_runtime.log \
    --dev=reload,qweb,werkzeug,xml &

SERVER_PID=$!
echo "Serveur redémarré (PID: $SERVER_PID)"

# Attente démarrage
echo "5. Attente du démarrage..."
sleep 15

# Test des routes
echo "6. Test des routes..."

# Test interface publique
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:$PORT/mairie/public 2>/dev/null)
if [ "$HTTP_CODE" = "200" ] || [ "$HTTP_CODE" = "303" ] || [ "$HTTP_CODE" = "302" ]; then
    echo "   ✅ Interface publique accessible (HTTP $HTTP_CODE)"
else
    echo "   ⚠️  Interface publique : HTTP $HTTP_CODE"
fi

# Test favicon
HTTP_CODE_FAVICON=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:$PORT/favicon.ico 2>/dev/null)
if [ "$HTTP_CODE_FAVICON" = "200" ]; then
    echo "   ✅ Favicon accessible (HTTP $HTTP_CODE_FAVICON)"
else
    echo "   ⚠️  Favicon : HTTP $HTTP_CODE_FAVICON"
fi

echo ""
echo "========================================="
echo "INSTALLATION TERMINÉE"
echo "========================================="
echo ""
echo "🌐 Accès :"
echo "   Interface publique : http://localhost:$PORT/mairie/public"
echo "   Administration : http://localhost:$PORT/web"
echo ""
echo "📊 Statut :"
echo "   Serveur PID : $SERVER_PID"
echo "   Base de données : $DB_NAME"
echo "   Port : $PORT"
echo ""
echo "🔧 Commandes utiles :"
echo "   Arrêter : pkill -f 'odoo-bin.*$PORT'"
echo "   Logs : tail -f scripts_temp/logs/odoo_runtime.log"
echo ""