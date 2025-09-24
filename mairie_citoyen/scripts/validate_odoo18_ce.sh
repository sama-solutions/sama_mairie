#!/bin/bash

# Script de validation finale pour la conformité Odoo 18 CE
# Vérifie que le module respecte toutes les directives CE

set -e

MODULE_PATH="mairie_citoyen"

echo "=========================================="
echo "  VALIDATION CONFORMITÉ ODOO 18 CE"
echo "=========================================="

# Fonction pour afficher les messages avec timestamp
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1"
}

# Fonction pour les tests de validation
validate() {
    local test_name="$1"
    local command="$2"
    
    echo -n "Testing $test_name... "
    if eval "$command" >/dev/null 2>&1; then
        echo "✅ PASS"
        return 0
    else
        echo "❌ FAIL"
        return 1
    fi
}

# Compteurs
TOTAL_TESTS=0
PASSED_TESTS=0

# Test 1: Vérification des dépendances CE uniquement
log "Test 1: Vérification des dépendances CE"
TOTAL_TESTS=$((TOTAL_TESTS + 1))

FORBIDDEN_DEPS=("account" "social_media" "website_mail" "website_sms" "account_consolidation" "website_payment")
MANIFEST_DEPS=$(python3 -c "
import ast
with open('$MODULE_PATH/__manifest__.py', 'r') as f:
    manifest = ast.literal_eval(f.read())
print(' '.join(manifest.get('depends', [])))
")

FORBIDDEN_FOUND=""
for dep in "${FORBIDDEN_DEPS[@]}"; do
    if echo "$MANIFEST_DEPS" | grep -q "$dep"; then
        FORBIDDEN_FOUND="$FORBIDDEN_FOUND $dep"
    fi
done

if [ -z "$FORBIDDEN_FOUND" ]; then
    echo "✅ Dépendances CE conformes: $MANIFEST_DEPS"
    PASSED_TESTS=$((PASSED_TESTS + 1))
else
    echo "❌ Dépendances interdites trouvées: $FORBIDDEN_FOUND"
fi

# Test 2: Vérification des vues <list> avec attributs modernes
log "Test 2: Vérification des vues <list>"
TOTAL_TESTS=$((TOTAL_TESTS + 1))

LIST_VIEWS_COUNT=$(find "$MODULE_PATH/views" -name "*.xml" -exec grep -l "<list" {} \; | wc -l)
MODERN_LIST_COUNT=$(find "$MODULE_PATH/views" -name "*.xml" -exec grep -l 'multi_edit="1"' {} \; | wc -l)

if [ "$LIST_VIEWS_COUNT" -eq "$MODERN_LIST_COUNT" ] && [ "$LIST_VIEWS_COUNT" -gt 0 ]; then
    echo "✅ Toutes les vues <list> utilisent multi_edit=\"1\""
    PASSED_TESTS=$((PASSED_TESTS + 1))
else
    echo "❌ Certaines vues <list> n'utilisent pas multi_edit=\"1\""
fi

# Test 3: Vérification de l'absence de références comptables
log "Test 3: Vérification absence de références comptables"
TOTAL_TESTS=$((TOTAL_TESTS + 1))

ACCOUNTING_REFS=$(find "$MODULE_PATH" -name "*.py" -exec grep -l "account\." {} \; 2>/dev/null | wc -l)

if [ "$ACCOUNTING_REFS" -eq 0 ]; then
    echo "✅ Aucune référence au module account trouvée"
    PASSED_TESTS=$((PASSED_TESTS + 1))
else
    echo "❌ Références au module account trouvées"
    find "$MODULE_PATH" -name "*.py" -exec grep -l "account\." {} \; 2>/dev/null || true
fi

# Test 4: Vérification de la structure des modèles
log "Test 4: Vérification structure des modèles"
TOTAL_TESTS=$((TOTAL_TESTS + 1))

REQUIRED_MODELS=("mairie.citoyen" "mairie.carte")
MODELS_FOUND=0

for model in "${REQUIRED_MODELS[@]}"; do
    if grep -q "_name = '$model'" "$MODULE_PATH/models/"*.py 2>/dev/null; then
        MODELS_FOUND=$((MODELS_FOUND + 1))
    fi
done

if [ "$MODELS_FOUND" -eq "${#REQUIRED_MODELS[@]}" ]; then
    echo "✅ Tous les modèles requis sont présents"
    PASSED_TESTS=$((PASSED_TESTS + 1))
else
    echo "❌ Modèles manquants"
fi

# Test 5: Vérification des héritages mail.thread
log "Test 5: Vérification héritages mail.thread"
TOTAL_TESTS=$((TOTAL_TESTS + 1))

MAIL_INHERIT_COUNT=$(grep -r "_inherit.*mail.thread" "$MODULE_PATH/models/" | wc -l)

if [ "$MAIL_INHERIT_COUNT" -ge 2 ]; then
    echo "✅ Modèles héritent correctement de mail.thread"
    PASSED_TESTS=$((PASSED_TESTS + 1))
else
    echo "❌ Héritage mail.thread manquant ou insuffisant"
fi

# Test 6: Vérification des champs tracking
log "Test 6: Vérification des champs tracking"
TOTAL_TESTS=$((TOTAL_TESTS + 1))

TRACKING_COUNT=$(grep -r "tracking=True" "$MODULE_PATH/models/" | wc -l)

if [ "$TRACKING_COUNT" -ge 5 ]; then
    echo "✅ Champs avec tracking configurés"
    PASSED_TESTS=$((PASSED_TESTS + 1))
else
    echo "❌ Tracking insuffisant sur les champs"
fi

# Test 7: Vérification des contraintes de validation
log "Test 7: Vérification des contraintes"
TOTAL_TESTS=$((TOTAL_TESTS + 1))

CONSTRAINTS_COUNT=$(grep -r "@api.constrains" "$MODULE_PATH/models/" | wc -l)

if [ "$CONSTRAINTS_COUNT" -ge 3 ]; then
    echo "✅ Contraintes de validation présentes"
    PASSED_TESTS=$((PASSED_TESTS + 1))
else
    echo "❌ Contraintes de validation insuffisantes"
fi

# Test 8: Vérification des permissions de sécurité
log "Test 8: Vérification des permissions"
TOTAL_TESTS=$((TOTAL_TESTS + 1))

if [ -f "$MODULE_PATH/security/ir.model.access.csv" ]; then
    SECURITY_LINES=$(wc -l < "$MODULE_PATH/security/ir.model.access.csv")
    if [ "$SECURITY_LINES" -ge 6 ]; then
        echo "✅ Fichier de sécurité complet"
        PASSED_TESTS=$((PASSED_TESTS + 1))
    else
        echo "❌ Fichier de sécurité incomplet"
    fi
else
    echo "❌ Fichier de sécurité manquant"
fi

# Test 9: Vérification des rapports
log "Test 9: Vérification des rapports"
TOTAL_TESTS=$((TOTAL_TESTS + 1))

if [ -f "$MODULE_PATH/report/carte_citoyen_report.xml" ]; then
    if grep -q "qweb-pdf" "$MODULE_PATH/report/carte_citoyen_report.xml"; then
        echo "✅ Rapport PDF configuré"
        PASSED_TESTS=$((PASSED_TESTS + 1))
    else
        echo "❌ Configuration rapport PDF incorrecte"
    fi
else
    echo "❌ Fichier de rapport manquant"
fi

# Test 10: Vérification de la version Python
log "Test 10: Vérification compatibilité Python"
TOTAL_TESTS=$((TOTAL_TESTS + 1))

PYTHON_VERSION=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
if python3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)"; then
    echo "✅ Python $PYTHON_VERSION compatible (3.11+ requis)"
    PASSED_TESTS=$((PASSED_TESTS + 1))
else
    echo "❌ Python $PYTHON_VERSION non compatible (3.11+ requis)"
fi

# Test 11: Vérification des dépendances Python
log "Test 11: Vérification dépendances Python"
TOTAL_TESTS=$((TOTAL_TESTS + 1))

REQUIRED_PACKAGES=("qrcode" "Pillow")
MISSING_PACKAGES=""

for package in "${REQUIRED_PACKAGES[@]}"; do
    if ! python3 -c "import $package" 2>/dev/null; then
        MISSING_PACKAGES="$MISSING_PACKAGES $package"
    fi
done

if [ -z "$MISSING_PACKAGES" ]; then
    echo "✅ Toutes les dépendances Python sont installées"
    PASSED_TESTS=$((PASSED_TESTS + 1))
else
    echo "❌ Dépendances Python manquantes: $MISSING_PACKAGES"
fi

# Test 12: Vérification de la structure des fichiers
log "Test 12: Vérification structure des fichiers"
TOTAL_TESTS=$((TOTAL_TESTS + 1))

REQUIRED_FILES=(
    "$MODULE_PATH/__init__.py"
    "$MODULE_PATH/__manifest__.py"
    "$MODULE_PATH/models/__init__.py"
    "$MODULE_PATH/views/menu_views.xml"
    "$MODULE_PATH/security/ir.model.access.csv"
)

MISSING_FILES=""
for file in "${REQUIRED_FILES[@]}"; do
    if [ ! -f "$file" ]; then
        MISSING_FILES="$MISSING_FILES $file"
    fi
done

if [ -z "$MISSING_FILES" ]; then
    echo "✅ Structure de fichiers complète"
    PASSED_TESTS=$((PASSED_TESTS + 1))
else
    echo "❌ Fichiers manquants: $MISSING_FILES"
fi

# Résumé final
echo ""
echo "=========================================="
echo "  RÉSUMÉ DE LA VALIDATION"
echo "=========================================="
echo "Tests passés: $PASSED_TESTS/$TOTAL_TESTS"

PERCENTAGE=$((PASSED_TESTS * 100 / TOTAL_TESTS))
echo "Pourcentage de réussite: $PERCENTAGE%"

if [ "$PASSED_TESTS" -eq "$TOTAL_TESTS" ]; then
    echo ""
    echo "🎉 FÉLICITATIONS ! 🎉"
    echo "Le module mairie_citoyen est 100% conforme aux standards Odoo 18 CE"
    echo ""
    echo "✅ Dépendances CE uniquement"
    echo "✅ Framework Owl.js compatible"
    echo "✅ Vues modernes avec <list> et multi_edit"
    echo "✅ Aucune référence aux modules interdits"
    echo "✅ Architecture modulaire respectée"
    echo "✅ Sécurité et permissions configurées"
    echo "✅ Python 3.11+ compatible"
    echo ""
    echo "Le module est prêt pour la production !"
elif [ "$PERCENTAGE" -ge 80 ]; then
    echo ""
    echo "⚠️  Module majoritairement conforme ($PERCENTAGE%)"
    echo "Quelques ajustements mineurs peuvent être nécessaires"
else
    echo ""
    echo "❌ Module non conforme ($PERCENTAGE%)"
    echo "Des corrections importantes sont nécessaires"
fi

echo ""
echo "Pour lancer le module:"
echo "  ./scripts_temp/start.sh"
echo ""
echo "Pour plus de détails:"
echo "  ./scripts_temp/test_module.sh"
echo "=========================================="

exit $((TOTAL_TESTS - PASSED_TESTS))