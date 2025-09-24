#!/bin/bash

# Script d'installation complet pour le module mairie_citoyen
# Port: 8081

set -e

# Configuration
ODOO_PATH="/var/odoo/odoo18"
VENV_PATH="/home/grand-as/odoo-venv"
MODULE_PATH="/home/grand-as/psagsn/custom_addons/mairie_citoyen"
DB_NAME="mairie_citoyen_test_8081"
DB_USER="odoo"
DB_PASSWORD="odoo"
PORT="8081"
LOG_DIR="$MODULE_PATH/scripts_temp/logs"

# Couleurs pour les messages
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}=== Installation Complète - Module Mairie Citoyen ===${NC}"
echo -e "${BLUE}Port: $PORT | Base: $DB_NAME${NC}"
echo ""

# Fonction pour afficher les messages
log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 1. Arrêter les processus existants
log_info "Arrêt des processus Odoo sur le port $PORT..."
pkill -f "odoo.*--http-port=$PORT" || true
sleep 3

# 2. Nettoyer les logs
log_info "Nettoyage des logs..."
rm -f "$LOG_DIR"/*.log
rm -f "$LOG_DIR"/*.pid
rm -f "$LOG_DIR"/*.conf

# 3. Activer l'environnement virtuel
log_info "Activation de l'environnement virtuel..."
source "$VENV_PATH/bin/activate"

# 4. Installer les dépendances Python
log_info "Installation des dépendances Python..."
pip install qrcode[pil] pillow phonenumbers > /dev/null 2>&1 || log_warning "Impossible d'installer les dépendances"

# 5. Supprimer et recréer la base de données
log_info "Suppression et recréation de la base de données..."
PGPASSWORD=$DB_PASSWORD dropdb -h localhost -U $DB_USER --if-exists $DB_NAME
PGPASSWORD=$DB_PASSWORD createdb -h localhost -U $DB_USER $DB_NAME

# 6. Démarrer Odoo et installer le module
log_info "Démarrage d'Odoo et installation du module..."
cd "$ODOO_PATH"

python3 odoo-bin \
    --addons-path="$ODOO_PATH/addons,$MODULE_PATH/../" \
    --database="$DB_NAME" \
    --db_user="$DB_USER" \
    --db_password="$DB_PASSWORD" \
    --http-port="$PORT" \
    --init="mairie_citoyen" \
    --log-level=info \
    --logfile="$LOG_DIR/odoo_install.log" \
    --stop-after-init

# 7. Vérifier l'installation
if grep -q "mairie_citoyen.*installed" "$LOG_DIR/odoo_install.log" 2>/dev/null; then
    log_info "Module mairie_citoyen installé avec succès"
else
    log_error "Échec de l'installation du module"
    tail -n 50 "$LOG_DIR/odoo_install.log"
    exit 1
fi

# 8. Démarrer Odoo en mode serveur
log_info "Démarrage d'Odoo en mode serveur..."

python3 odoo-bin \
    --addons-path="$ODOO_PATH/addons,$MODULE_PATH/../" \
    --database="$DB_NAME" \
    --db_user="$DB_USER" \
    --db_password="$DB_PASSWORD" \
    --http-port="$PORT" \
    --log-level=info \
    --logfile="$LOG_DIR/odoo_server.log" &

ODOO_PID=$!
echo $ODOO_PID > "$LOG_DIR/odoo.pid"

log_info "Odoo démarré avec PID: $ODOO_PID"
log_info "URL d'accès: http://localhost:$PORT"

echo ""
echo -e "${GREEN}🎉 Installation et démarrage réussis ! 🎉${NC}"
