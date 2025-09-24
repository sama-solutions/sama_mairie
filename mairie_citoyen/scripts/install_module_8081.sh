#!/bin/bash
# Installe ou met à jour un module sur la base 8081 sans impacter les autres ports
set -e
MODULE_NAME="${1:?Usage: $0 <module_name>}"
ODOO_PATH="/var/odoo/odoo18"
VENV_PATH="/home/grand-as/odoo-venv"
DB_NAME="mairie_citoyen_test_8081"
PORT="8081"

source "$VENV_PATH/bin/activate"
cd "$ODOO_PATH"
python3 odoo-bin \
  --addons-path="/var/odoo/odoo18/addons,/home/grand-as/psagsn/custom_addons/mairie_citoyen,/home/grand-as/psagsn/custom_addons/" \
  --database="$DB_NAME" \
  --db_user=odoo \
  --db_password=odoo \
  --http-port=$PORT \
  -i "$MODULE_NAME" \
  --stop-after-init \
  --log-level=info
