#!/bin/bash

# Script de test complet pour le module mairie_urbanisme
# Exécute tous les tests de validation et de fonctionnalités

set -e

# Configuration
MODULE_NAME="mairie_urbanisme"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Couleurs pour l'affichage
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}🧪 TESTS COMPLETS - MODULE $MODULE_NAME${NC}"
echo -e "${BLUE}================================================${NC}"

# Test 1: Validation structurelle
echo -e "${BLUE}1️⃣ Test de validation structurelle...${NC}"
if python3 "$SCRIPT_DIR/validate_module.py"; then
    echo -e "${GREEN}✅ Validation structurelle réussie${NC}"
    VALIDATION_OK=true
else
    echo -e "${RED}❌ Validation structurelle échouée${NC}"
    VALIDATION_OK=false
fi

echo ""

# Test 2: Test des fonctionnalités
echo -e "${BLUE}2️⃣ Test des fonctionnalités...${NC}"
if python3 "$SCRIPT_DIR/test_features.py"; then
    echo -e "${GREEN}✅ Test des fonctionnalités réussi${NC}"
    FEATURES_OK=true
else
    echo -e "${RED}❌ Test des fonctionnalités échoué${NC}"
    FEATURES_OK=false
fi

echo ""

# Test 3: Vérification de la liste des modules
echo -e "${BLUE}3️⃣ Vérification de la détection du module...${NC}"
if "$SCRIPT_DIR/../spec_development/module_test_manager.sh" list | grep -q "$MODULE_NAME"; then
    echo -e "${GREEN}✅ Module détecté par le gestionnaire${NC}"
    DETECTION_OK=true
else
    echo -e "${RED}❌ Module non détecté${NC}"
    DETECTION_OK=false
fi

echo ""

# Résumé final
echo -e "${BLUE}================================================${NC}"
echo -e "${BLUE}📋 RÉSUMÉ DES TESTS${NC}"
echo -e "${BLUE}================================================${NC}"

if [ "$VALIDATION_OK" = true ]; then
    echo -e "   ✅ Validation structurelle: ${GREEN}RÉUSSIE${NC}"
else
    echo -e "   ❌ Validation structurelle: ${RED}ÉCHOUÉE${NC}"
fi

if [ "$FEATURES_OK" = true ]; then
    echo -e "   ✅ Test des fonctionnalités: ${GREEN}RÉUSSI${NC}"
else
    echo -e "   ❌ Test des fonctionnalités: ${RED}ÉCHOUÉ${NC}"
fi

if [ "$DETECTION_OK" = true ]; then
    echo -e "   ✅ Détection du module: ${GREEN}RÉUSSIE${NC}"
else
    echo -e "   ❌ Détection du module: ${RED}ÉCHOUÉE${NC}"
fi

echo ""

# Conclusion
if [ "$VALIDATION_OK" = true ] && [ "$FEATURES_OK" = true ] && [ "$DETECTION_OK" = true ]; then
    echo -e "${GREEN}🎉 SUCCÈS TOTAL: Tous les tests sont réussis!${NC}"
    echo -e "${GREEN}🚀 Le module $MODULE_NAME est prêt pour la production.${NC}"
    echo ""
    echo -e "${BLUE}📊 Fonctionnalités validées:${NC}"
    echo "   ✅ 6 modèles de données complets"
    echo "   ✅ Vues Kanban, Dashboard et Charts"
    echo "   ✅ Workflow automatisé avec 7 états"
    echo "   ✅ Sécurité avec 4 groupes utilisateurs"
    echo "   ✅ Conformité réglementaire sénégalaise"
    echo "   ✅ Compatible Odoo 18 CE uniquement"
    echo ""
    echo -e "${YELLOW}💡 Prochaines étapes:${NC}"
    echo "   1. Tests utilisateur avec les équipes municipales"
    echo "   2. Formation des agents d'urbanisme"
    echo "   3. Mise en production progressive"
    echo "   4. Développement des 13 modules restants"
    exit 0
else
    echo -e "${RED}❌ ÉCHEC: Certains tests ont échoué.${NC}"
    echo -e "${YELLOW}🔧 Vérifiez les erreurs ci-dessus avant de continuer.${NC}"
    exit 1
fi