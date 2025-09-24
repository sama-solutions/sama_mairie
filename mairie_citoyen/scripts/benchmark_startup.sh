#!/bin/bash

# Script de benchmark pour comparer les temps de démarrage

set -e

PORT="8088"
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m'

log() {
    echo -e "[$(date '+%H:%M:%S')] $1"
}

stop_server() {
    log "${YELLOW}Arrêt du serveur...${NC}"
    fuser -k ${PORT}/tcp 2>/dev/null || true
    sleep 2
}

test_startup() {
    local script_name="$1"
    local description="$2"
    
    echo ""
    echo "=========================================="
    echo "  TEST: $description"
    echo "=========================================="
    
    stop_server
    
    log "${BLUE}Démarrage avec $script_name...${NC}"
    
    # Mesure du temps de démarrage
    start_time=$(date +%s.%N)
    
    if ./"$script_name" >/dev/null 2>&1; then
        # Attendre que le serveur réponde
        for i in {1..30}; do
            if curl -s --connect-timeout 1 "http://localhost:$PORT" >/dev/null 2>&1; then
                end_time=$(date +%s.%N)
                duration=$(echo "$end_time - $start_time" | bc)
                log "${GREEN}✅ Serveur prêt en ${duration}s${NC}"
                return 0
            fi
            sleep 1
        done
        log "${RED}❌ Timeout après 30s${NC}"
        return 1
    else
        log "${RED}❌ Échec du démarrage${NC}"
        return 1
    fi
}

echo "=========================================="
echo "  BENCHMARK TEMPS DE DÉMARRAGE"
echo "=========================================="

# Test 1: Démarrage standard
if [ -f "start_background.sh" ]; then
    test_startup "start_background.sh" "Démarrage Standard"
fi

# Test 2: Démarrage optimisé
if [ -f "start_optimized.sh" ]; then
    test_startup "start_optimized.sh" "Démarrage Optimisé"
fi

# Test 3: Démarrage ultra-rapide
if [ -f "start_fast.sh" ]; then
    test_startup "start_fast.sh" "Démarrage Ultra-Rapide"
fi

echo ""
echo "=========================================="
echo "  RÉSULTATS DU BENCHMARK"
echo "=========================================="
echo -e "${GREEN}✅ Tests terminés${NC}"
echo -e "${BLUE}Le serveur est actuellement actif sur http://localhost:$PORT${NC}"
echo "=========================================="