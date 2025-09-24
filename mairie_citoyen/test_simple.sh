#!/bin/bash

# Test simple pour identifier le problème

set -e

# Configuration
ODOO_PATH="/var/odoo/odoo18"
VENV_PATH="/home/grand-as/odoo-venv"
DB_NAME="mairie_test_simple"
DB_USER="odoo"
DB_PASSWORD="odoo"

echo "=== Test Simple Odoo ==="

# 1. Activer l'environnement virtuel
echo "Activation de l'environnement virtuel..."
source "$VENV_PATH/bin/activate"

# 2. Supprimer et recréer la base
echo "Suppression/création de la base de données..."
PGPASSWORD=$DB_PASSWORD dropdb -h localhost -U $DB_USER --if-exists $DB_NAME
PGPASSWORD=$DB_PASSWORD createdb -h localhost -U $DB_USER $DB_NAME

# 3. Test d'initialisation de base seulement
echo "Test d'initialisation de base..."
cd "$ODOO_PATH"

python3 odoo-bin \
    --addons-path="/var/odoo/odoo18/addons" \
    --database="$DB_NAME" \
    --db_user="$DB_USER" \
    --db_password="$DB_PASSWORD" \
    --init="base" \
    --stop-after-init \
    --log-level=info

echo "Test terminé avec succès !"