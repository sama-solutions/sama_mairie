#!/bin/bash

# SAMA MAIRIE - Script de vérification documentation
# Version 1.0.0

echo "🔍 SAMA MAIRIE - Vérification Documentation Complète"
echo "=================================================="

# Couleurs
GREEN='\033[0;32m'
RED='\033[0;31m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Compteurs
total_files=0
missing_files=0
total_lines=0

echo ""
echo "📁 Structure Documentation:"
echo "=========================="

# Vérifier fichiers principaux
main_files=("index.html" "css/main.css" "js/main.js" "sitemap.xml" "sw.js")
echo ""
echo "🏠 Fichiers Principaux:"
for file in "${main_files[@]}"; do
    if [ -f "$file" ]; then
        lines=$(wc -l < "$file")
        total_lines=$((total_lines + lines))
        echo -e "${GREEN}✅ $file${NC} ($lines lignes)"
        total_files=$((total_files + 1))
    else
        echo -e "${RED}❌ $file${NC}"
        missing_files=$((missing_files + 1))
    fi
done

# Vérifier pages modules
module_files=(
    "modules/citoyen.html"
    "modules/services-citoyens.html" 
    "modules/etat-civil.html"
    "modules/fiscalite.html"
    "modules/urbanisme.html"
    "modules/services-techniques.html"
    "modules/environnement.html"
    "modules/rh-plus.html"
    "modules/rh-deploy.html"
)

echo ""
echo "📚 Pages Modules:"
for file in "${module_files[@]}"; do
    if [ -f "$file" ]; then
        lines=$(wc -l < "$file")
        total_lines=$((total_lines + lines))
        echo -e "${GREEN}✅ $file${NC} ($lines lignes)"
        total_files=$((total_files + 1))
    else
        echo -e "${RED}❌ $file${NC}"
        missing_files=$((missing_files + 1))
    fi
done

# Vérifier fichiers support
support_files=("README.md" "DEPLOYMENT_GUIDE.md" "config.json" "deploy.sh")
echo ""
echo "📋 Fichiers Support:"
for file in "${support_files[@]}"; do
    if [ -f "$file" ]; then
        lines=$(wc -l < "$file")
        total_lines=$((total_lines + lines))
        echo -e "${GREEN}✅ $file${NC} ($lines lignes)"
        total_files=$((total_files + 1))
    else
        echo -e "${RED}❌ $file${NC}"
        missing_files=$((missing_files + 1))
    fi
done

# Statistiques
echo ""
echo "📊 Statistiques Documentation:"
echo "=============================="
echo -e "${BLUE}📁 Fichiers présents:${NC} $total_files"
echo -e "${BLUE}📄 Total lignes:${NC} $total_lines"

if [ $missing_files -eq 0 ]; then
    echo -e "${GREEN}✅ Documentation 100% complète !${NC}"
else
    echo -e "${RED}❌ $missing_files fichier(s) manquant(s)${NC}"
fi

# Vérification liens
echo ""
echo "🔗 Vérification Liens:"
echo "====================="

# Vérifier liens dans index.html
if [ -f "index.html" ]; then
    broken_links=0
    echo "Vérification liens modules dans index.html..."
    
    for file in "${module_files[@]}"; do
        if grep -q "href=\"$file\"" index.html; then
            if [ -f "$file" ]; then
                echo -e "${GREEN}✅ Lien vers $file${NC}"
            else
                echo -e "${RED}❌ Lien cassé vers $file${NC}"
                broken_links=$((broken_links + 1))
            fi
        else
            echo -e "${YELLOW}⚠️  Lien manquant vers $file${NC}"
        fi
    done
    
    if [ $broken_links -eq 0 ]; then
        echo -e "${GREEN}✅ Tous les liens sont valides${NC}"
    else
        echo -e "${RED}❌ $broken_links lien(s) cassé(s)${NC}"
    fi
fi

# Vérification responsive
echo ""
echo "📱 Vérification Responsive:"
echo "=========================="

if [ -f "css/main.css" ]; then
    if grep -q "@media" css/main.css; then
        echo -e "${GREEN}✅ CSS responsive présent${NC}"
    else
        echo -e "${RED}❌ CSS responsive manquant${NC}"
    fi
fi

# Vérification JavaScript
echo ""
echo "📱 Vérification JavaScript:"
echo "=========================="

if [ -f "js/main.js" ]; then
    if grep -q "addEventListener" js/main.js; then
        echo -e "${GREEN}✅ JavaScript interactif présent${NC}"
    else
        echo -e "${YELLOW}⚠️  JavaScript basique${NC}"
    fi
fi

# Résumé final
echo ""
echo "🎉 RÉSUMÉ FINAL:"
echo "==============="

if [ $missing_files -eq 0 ] && [ $broken_links -eq 0 ]; then
    echo -e "${GREEN}🎯 DOCUMENTATION PARFAITE !${NC}"
    echo ""
    echo "✅ Tous les fichiers présents"
    echo "✅ Tous les liens fonctionnels"
    echo "✅ Structure complète"
    echo "✅ Prêt pour déploiement"
    echo ""
    echo -e "${BLUE}📊 Total: $total_files fichiers, $total_lines lignes${NC}"
    echo ""
    echo "🚀 Commandes de déploiement:"
    echo "   ./deploy.sh                    # Déploiement automatique"
    echo "   python3 -m http.server 8000   # Test local"
    echo ""
else
    echo -e "${RED}❌ DOCUMENTATION INCOMPLÈTE${NC}"
    echo ""
    echo "Problèmes détectés:"
    [ $missing_files -gt 0 ] && echo "  - $missing_files fichier(s) manquant(s)"
    [ $broken_links -gt 0 ] && echo "  - $broken_links lien(s) cassé(s)"
    echo ""
    echo "Veuillez corriger ces problèmes avant déploiement."
fi

echo ""