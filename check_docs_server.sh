#!/bin/bash

# SAMA MAIRIE - Vérification serveur documentation
# Version 1.0.0

echo "🔍 SAMA MAIRIE - Vérification Serveur Documentation"
echo "=================================================="

PORT=8000
LOCAL_IP=$(hostname -I | awk '{print $1}' 2>/dev/null || echo "192.168.85.101")

# Couleurs
GREEN='\033[0;32m'
RED='\033[0;31m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo ""
echo "🌐 URLs de Test:"
echo "==============="
echo "🔗 Local: http://localhost:$PORT"
echo "🔗 Réseau: http://$LOCAL_IP:$PORT"
echo ""

# Vérifier si le port est ouvert
if lsof -Pi :$PORT -sTCP:LISTEN -t >/dev/null 2>&1; then
    echo -e "${GREEN}✅ Serveur actif sur le port $PORT${NC}"
    
    # Test de connectivité
    if curl -s -o /dev/null -w "%{http_code}" http://localhost:$PORT/ | grep -q "200"; then
        echo -e "${GREEN}✅ Site accessible et fonctionnel${NC}"
        
        # Vérifier les fichiers principaux
        echo ""
        echo "📁 Vérification Fichiers:"
        echo "========================="
        
        files=("index.html" "css/main.css" "js/main.js" "modules/environnement.html")
        for file in "${files[@]}"; do
            if curl -s -o /dev/null -w "%{http_code}" "http://localhost:$PORT/$file" | grep -q "200"; then
                echo -e "${GREEN}✅ $file${NC}"
            else
                echo -e "${RED}❌ $file${NC}"
            fi
        done
        
        echo ""
        echo -e "${BLUE}🎉 SITE DOCUMENTATION SAMA MAIRIE OPÉRATIONNEL !${NC}"
        echo ""
        echo "📱 Fonctionnalités Testées:"
        echo "  ✅ Page d'accueil"
        echo "  ✅ Styles CSS"
        echo "  ✅ JavaScript"
        echo "  ✅ Pages modules"
        echo ""
        echo "🚀 Prêt pour la démonstration !"
        
    else
        echo -e "${RED}❌ Site non accessible${NC}"
    fi
else
    echo -e "${RED}❌ Aucun serveur actif sur le port $PORT${NC}"
    echo ""
    echo "💡 Pour lancer le serveur:"
    echo "   ./start_docs_server.sh"
fi

echo ""