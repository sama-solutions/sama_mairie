#!/bin/bash
# Test rapide d’un module sur la base 8084
# Usage: ./scripts/test_module_8084.sh <module_name>
set -euo pipefail
MODULE_NAME="${1:?Usage: $0 <module_name>}"
MODULE_PATH="/home/grand-as/psagsn/custom_addons/mairie_citoyen"
LOG_DIR="$MODULE_PATH/scripts_temp/logs"
PORT=8084

# checks HTTP endpoints de base
sleep 2
LOGIN=$(curl -s -o /dev/null -w "%{http_code}" -L http://localhost:$PORT/web/login)
MY=$(curl -s -o /dev/null -w "%{http_code}" -L http://localhost:$PORT/my)
MAIRIE=$(curl -s -o /dev/null -w "%{http_code}" -L http://localhost:$PORT/my/mairie)
REQS=$(curl -s -o /dev/null -w "%{http_code}" -L http://localhost:$PORT/my/requests)
NEW=$(curl -s -o /dev/null -w "%{http_code}" -L http://localhost:$PORT/my/requests/new)

printf "[TEST %s] LOGIN:%s MY:%s MAIRIE:%s REQS:%s NEW:%s\n" "$MODULE_NAME" "$LOGIN" "$MY" "$MAIRIE" "$REQS" "$NEW"

echo "--- Last runtime logs ---"
[ -f "$LOG_DIR/odoo_runtime_8084.log" ] && tail -n 60 "$LOG_DIR/odoo_runtime_8084.log" || echo "No runtime log yet"
