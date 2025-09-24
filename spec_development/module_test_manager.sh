#!/bin/bash

# Module Test Manager pour SAMA MAIRIE
# Script de gestion des tests des micro-modules Odoo

set -e

# Configuration
ODOO_PORT=8084
ODOO_PATH="/var/odoo/odoo18"
ADDONS_PATH="/home/grand-as/psagsn/custom_addons"
VENV_PATH="/home/grand-as/psagsn/odoo18-venv"
DB_PREFIX="sama_test"
LOG_DIR="/tmp/sama_mairie_logs"

# Couleurs pour l'affichage
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Fonction d'affichage avec couleurs
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Fonction pour arrêter les processus sur le port 8084
stop_port_processes() {
    log_info "Arrêt des processus sur le port $ODOO_PORT..."
    
    # Trouver et tuer les processus utilisant le port 8084
    PIDS=$(lsof -ti:$ODOO_PORT 2>/dev/null || true)
    
    if [ -n "$PIDS" ]; then
        log_warning "Processus trouvés sur le port $ODOO_PORT: $PIDS"
        for PID in $PIDS; do
            log_info "Arrêt du processus $PID..."
            kill -TERM $PID 2>/dev/null || true
            sleep 2
            # Force kill si nécessaire
            if kill -0 $PID 2>/dev/null; then
                log_warning "Force kill du processus $PID"
                kill -KILL $PID 2>/dev/null || true
            fi
        done
        sleep 3
    else
        log_success "Aucun processus trouvé sur le port $ODOO_PORT"
    fi
}

# Fonction pour créer une base de données de test
create_test_database() {
    local module_name=$1
    local db_name="${DB_PREFIX}_${module_name}"
    
    log_info "Création de la base de données de test: $db_name"
    
    # Supprimer la base si elle existe
    dropdb --if-exists $db_name 2>/dev/null || true
    
    # Créer la nouvelle base
    createdb $db_name
    
    log_success "Base de données $db_name créée"
    echo $db_name
}

# Fonction pour démarrer Odoo avec un module spécifique
start_odoo_with_module() {
    local module_name=$1
    local db_name=$2
    
    log_info "Démarrage d'Odoo avec le module $module_name..."
    
    # Créer le répertoire de logs
    mkdir -p $LOG_DIR
    
    # Fichier de log spécifique au module
    local log_file="$LOG_DIR/${module_name}_$(date +%Y%m%d_%H%M%S).log"
    
    # Activer le venv et démarrer Odoo en arrière-plan
    cd $ODOO_PATH
    source $VENV_PATH/bin/activate
    python3 odoo-bin \
        --addons-path=$ADDONS_PATH \
        --database=$db_name \
        --http-port=$ODOO_PORT \
        --init=$module_name \
        --stop-after-init \
        --log-level=info \
        --logfile=$log_file &
    
    local odoo_pid=$!
    
    log_info "Odoo démarré avec PID: $odoo_pid"
    log_info "Logs disponibles dans: $log_file"
    
    # Attendre que l'initialisation soit terminée
    wait $odoo_pid
    
    local exit_code=$?
    
    if [ $exit_code -eq 0 ]; then
        log_success "Module $module_name installé avec succès"
    else
        log_error "Erreur lors de l'installation du module $module_name (code: $exit_code)"
        log_error "Consultez les logs: $log_file"
        return $exit_code
    fi
    
    # Redémarrer Odoo en mode normal pour les tests
    log_info "Redémarrage d'Odoo en mode test..."
    source $VENV_PATH/bin/activate
    python3 odoo-bin \
        --addons-path=$ADDONS_PATH \
        --database=$db_name \
        --http-port=$ODOO_PORT \
        --log-level=info \
        --logfile=$log_file &
    
    local test_pid=$!
    echo $test_pid > /tmp/odoo_test_${module_name}.pid
    
    log_success "Odoo démarré en mode test (PID: $test_pid)"
    log_info "URL de test: http://localhost:$ODOO_PORT"
    log_info "Base de données: $db_name"
    
    return 0
}

# Fonction pour arrêter le test d'un module
stop_module_test() {
    local module_name=$1
    local pid_file="/tmp/odoo_test_${module_name}.pid"
    
    if [ -f $pid_file ]; then
        local pid=$(cat $pid_file)
        if kill -0 $pid 2>/dev/null; then
            log_info "Arrêt du test du module $module_name (PID: $pid)"
            kill -TERM $pid
            sleep 2
            if kill -0 $pid 2>/dev/null; then
                kill -KILL $pid
            fi
        fi
        rm -f $pid_file
    fi
    
    stop_port_processes
}

# Fonction pour tester un module
test_module() {
    local module_name=$1
    
    if [ -z "$module_name" ]; then
        log_error "Nom du module requis"
        return 1
    fi
    
    local module_path="$ADDONS_PATH/sama_mairie/$module_name"
    
    if [ ! -d "$module_path" ]; then
        log_error "Module $module_name non trouvé dans $module_path"
        return 1
    fi
    
    log_info "=== Test du module $module_name ==="
    
    # Arrêter les processus existants
    stop_port_processes
    
    # Créer la base de données de test
    local db_name=$(create_test_database $module_name)
    
    # Démarrer Odoo avec le module
    if start_odoo_with_module $module_name $db_name; then
        log_success "=== Module $module_name prêt pour les tests ==="
        log_info "Appuyez sur Ctrl+C pour arrêter le test"
        
        # Attendre l'interruption utilisateur
        trap "stop_module_test $module_name; exit 0" INT
        
        # Boucle d'attente
        while true; do
            sleep 1
        done
    else
        log_error "=== Échec du test du module $module_name ==="
        return 1
    fi
}

# Fonction pour lister les modules disponibles
list_modules() {
    log_info "Modules disponibles dans sama_mairie:"
    
    for dir in $ADDONS_PATH/sama_mairie/*/; do
        if [ -d "$dir" ]; then
            local module_name=$(basename "$dir")
            if [ -f "$dir/__manifest__.py" ]; then
                echo -e "  ${GREEN}✓${NC} $module_name"
            else
                echo -e "  ${YELLOW}?${NC} $module_name (pas de manifest)"
            fi
        fi
    done
}

# Fonction pour nettoyer les ressources de test
cleanup() {
    log_info "Nettoyage des ressources de test..."
    
    # Arrêter tous les processus de test
    for pid_file in /tmp/odoo_test_*.pid; do
        if [ -f "$pid_file" ]; then
            local module_name=$(basename "$pid_file" .pid | sed 's/odoo_test_//')
            stop_module_test $module_name
        fi
    done
    
    # Supprimer les bases de données de test
    for db in $(psql -lqt | cut -d \| -f 1 | grep "^${DB_PREFIX}_" | xargs); do
        log_info "Suppression de la base de données: $db"
        dropdb $db 2>/dev/null || true
    done
    
    # Nettoyer les logs anciens (plus de 7 jours)
    if [ -d "$LOG_DIR" ]; then
        find $LOG_DIR -name "*.log" -mtime +7 -delete 2>/dev/null || true
    fi
    
    log_success "Nettoyage terminé"
}

# Fonction d'aide
show_help() {
    echo "Module Test Manager pour SAMA MAIRIE"
    echo ""
    echo "Usage: $0 [COMMAND] [OPTIONS]"
    echo ""
    echo "Commands:"
    echo "  test <module_name>    Tester un module spécifique"
    echo "  list                  Lister les modules disponibles"
    echo "  stop <module_name>    Arrêter le test d'un module"
    echo "  cleanup               Nettoyer les ressources de test"
    echo "  help                  Afficher cette aide"
    echo ""
    echo "Examples:"
    echo "  $0 test mairie_urbanisme"
    echo "  $0 list"
    echo "  $0 cleanup"
}

# Script principal
main() {
    case "${1:-help}" in
        "test")
            test_module "$2"
            ;;
        "list")
            list_modules
            ;;
        "stop")
            stop_module_test "$2"
            ;;
        "cleanup")
            cleanup
            ;;
        "help"|*)
            show_help
            ;;
    esac
}

# Exécution du script
main "$@"