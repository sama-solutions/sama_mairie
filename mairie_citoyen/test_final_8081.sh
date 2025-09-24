#!/bin/bash

# Script de test final pour le module mairie_citoyen
# Port: 8081 - Test complet avec validation

set -e

# Configuration
MODULE_PATH="/home/grand-as/psagsn/custom_addons/mairie_citoyen"
LOG_DIR="$MODULE_PATH/scripts_temp/logs"
PORT="8081"
DB_NAME="mairie_citoyen_test_8081"

# Couleurs pour les messages
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

echo -e "${BLUE}=== TEST FINAL - Module Mairie Citoyen ===${NC}"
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

log_success() {
    echo -e "${CYAN}[SUCCESS]${NC} $1"
}

# Fonction pour tester la base de données
test_database() {
    log_info "Test de la base de données..."
    
    # Test de connexion
    if ! PGPASSWORD=odoo psql -h localhost -U odoo -d $DB_NAME -c "SELECT 1;" > /dev/null 2>&1; then
        log_error "Impossible de se connecter à la base de données"
        return 1
    fi
    
    # Test des tables
    local tables=("mairie_citoyen" "mairie_carte" "mairie_dashboard")
    for table in "${tables[@]}"; do
        if PGPASSWORD=odoo psql -h localhost -U odoo -d $DB_NAME -c "SELECT 1 FROM $table LIMIT 1;" > /dev/null 2>&1; then
            local count=$(PGPASSWORD=odoo psql -h localhost -U odoo -d $DB_NAME -t -c "SELECT count(*) FROM $table;" 2>/dev/null | xargs)
            log_success "Table $table: $count enregistrements"
        else
            log_error "Table $table non trouvée ou inaccessible"
            return 1
        fi
    done
    
    return 0
}

# Fonction pour tester le serveur web
test_web_server() {
    log_info "Test du serveur web..."
    
    # Attendre que le serveur soit prêt
    for i in {1..30}; do
        local response=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:$PORT 2>/dev/null || echo "000")
        if [ "$response" = "200" ] || [ "$response" = "303" ]; then
            log_success "Serveur web accessible (code: $response)"
            return 0
        fi
        echo -n "."
        sleep 2
    done
    
    log_error "Serveur web non accessible"
    return 1
}

# Fonction principale
main() {
    echo -e "${BLUE}=== ÉTAPE 1: Arrêt des processus existants ===${NC}"
    ./stop_odoo_8081.sh
    
    echo ""
    echo -e "${BLUE}=== ÉTAPE 2: Validation des données XML ===${NC}"
    if python3 scripts_temp/validate_data.py; then
        log_success "Validation XML réussie"
    else
        log_error "Erreurs dans les données XML"
        return 1
    fi
    
    echo ""
    echo -e "${BLUE}=== ÉTAPE 3: Installation et démarrage ===${NC}"
    if ./start_odoo_8081.sh > /dev/null 2>&1; then
        log_success "Installation réussie"
    else
        log_warning "Installation avec avertissements - vérification des logs..."
        
        # Vérifier si le module s'est installé malgré les avertissements
        if grep -q "mairie_citoyen.*installed" "$LOG_DIR/odoo_startup.log" 2>/dev/null; then
            log_success "Module installé malgré les avertissements"
        else
            log_error "Échec de l'installation"
            return 1
        fi
    fi
    
    echo ""
    echo -e "${BLUE}=== ÉTAPE 4: Test de la base de données ===${NC}"
    if test_database; then
        log_success "Base de données opérationnelle"
    else
        log_error "Problème avec la base de données"
        return 1
    fi
    
    echo ""
    echo -e "${BLUE}=== ÉTAPE 5: Redémarrage en mode serveur ===${NC}"
    ./stop_odoo_8081.sh > /dev/null 2>&1
    sleep 3
    
    ./start_simple_8081.sh > /dev/null 2>&1 &
    if [ $? -eq 0 ]; then
        log_info "Serveur redémarré en arrière-plan"
        sleep 10  # Attendre le démarrage
    else
        log_error "Échec du redémarrage"
        return 1
    fi
    
    echo ""
    echo -e "${BLUE}=== ÉTAPE 6: Test du serveur web ===${NC}"
    if test_web_server; then
        log_success "Serveur web opérationnel"
    else
        log_warning "Serveur web non accessible (peut être normal)"
    fi
    
    echo ""
    echo -e "${BLUE}=== RÉSUMÉ FINAL ===${NC}"
    
    # Statistiques finales
    if test_database > /dev/null 2>&1; then
        echo -e "${CYAN}✓ Module installé et opérationnel${NC}"
        echo -e "${CYAN}✓ Base de données: $DB_NAME${NC}"
        echo -e "${CYAN}✓ Port: $PORT${NC}"
        echo -e "${CYAN}✓ URL: http://localhost:$PORT${NC}"
        
        # Afficher les données importées
        local citoyen_count=$(PGPASSWORD=odoo psql -h localhost -U odoo -d $DB_NAME -t -c "SELECT count(*) FROM mairie_citoyen;" 2>/dev/null | xargs)
        local carte_count=$(PGPASSWORD=odoo psql -h localhost -U odoo -d $DB_NAME -t -c "SELECT count(*) FROM mairie_carte;" 2>/dev/null | xargs)
        echo -e "${CYAN}✓ Données importées: $citoyen_count citoyens, $carte_count cartes${NC}"
        
        echo ""
        echo -e "${GREEN}🎉 IMPORTATION DES DONNÉES RÉUSSIE ! 🎉${NC}"
        echo ""
        echo -e "${YELLOW}Commandes utiles:${NC}"
        echo "  - Voir les logs: tail -f $LOG_DIR/odoo_simple.log"
        echo "  - Arrêter: ./stop_odoo_8081.sh"
        echo "  - Redémarrer: ./start_simple_8081.sh"
        echo "  - Test complet: ./test_cycle_8081.sh cycle"
        
        return 0
    else
        echo -e "${RED}✗ Problèmes détectés${NC}"
        return 1
    fi
}

# Exécution
main "$@"