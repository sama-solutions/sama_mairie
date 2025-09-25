#!/bin/bash

# ===== SCRIPT DÉPLOIEMENT SAMA MAIRIE SERVICES TECHNIQUES =====
# Version: 1.0.0
# Auteur: SAMA Solutions
# Description: Script automatisé de déploiement production

set -e  # Arrêt en cas d'erreur

# ===== CONFIGURATION =====
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
LOG_FILE="/var/log/sama_mairie_deploy.log"
BACKUP_DIR="/var/backups/sama_mairie"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")

# Couleurs pour affichage
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# ===== FONCTIONS UTILITAIRES =====

log() {
    echo -e "${BLUE}[$(date '+%Y-%m-%d %H:%M:%S')]${NC} $1" | tee -a "$LOG_FILE"
}

log_success() {
    echo -e "${GREEN}[$(date '+%Y-%m-%d %H:%M:%S')] ✓${NC} $1" | tee -a "$LOG_FILE"
}

log_warning() {
    echo -e "${YELLOW}[$(date '+%Y-%m-%d %H:%M:%S')] ⚠${NC} $1" | tee -a "$LOG_FILE"
}

log_error() {
    echo -e "${RED}[$(date '+%Y-%m-%d %H:%M:%S')] ✗${NC} $1" | tee -a "$LOG_FILE"
}

check_prerequisites() {
    log "Vérification des prérequis..."
    
    # Vérification utilisateur
    if [[ $EUID -eq 0 ]]; then
        log_error "Ce script ne doit pas être exécuté en tant que root"
        exit 1
    fi
    
    # Vérification Python
    if ! command -v python3 &> /dev/null; then
        log_error "Python 3 n'est pas installé"
        exit 1
    fi
    
    # Vérification PostgreSQL
    if ! command -v psql &> /dev/null; then
        log_error "PostgreSQL client n'est pas installé"
        exit 1
    fi
    
    # Vérification Git
    if ! command -v git &> /dev/null; then
        log_error "Git n'est pas installé"
        exit 1
    fi
    
    # Vérification espace disque (minimum 5GB)
    AVAILABLE_SPACE=$(df / | awk 'NR==2 {print $4}')
    REQUIRED_SPACE=5242880  # 5GB en KB
    
    if [[ $AVAILABLE_SPACE -lt $REQUIRED_SPACE ]]; then
        log_error "Espace disque insuffisant. Requis: 5GB, Disponible: $((AVAILABLE_SPACE/1024/1024))GB"
        exit 1
    fi
    
    log_success "Prérequis validés"
}

create_directories() {
    log "Création des répertoires..."
    
    # Répertoires système
    sudo mkdir -p /var/log/sama_mairie
    sudo mkdir -p /var/lib/sama_mairie
    sudo mkdir -p /etc/sama_mairie
    sudo mkdir -p "$BACKUP_DIR"
    
    # Permissions
    sudo chown -R $USER:$USER /var/log/sama_mairie
    sudo chown -R $USER:$USER /var/lib/sama_mairie
    sudo chown -R $USER:$USER "$BACKUP_DIR"
    
    log_success "Répertoires créés"
}

backup_existing_installation() {
    log "Sauvegarde installation existante..."
    
    BACKUP_FILE="$BACKUP_DIR/sama_mairie_backup_$TIMESTAMP.tar.gz"
    
    # Sauvegarde base de données
    if sudo -u postgres psql -lqt | cut -d \| -f 1 | grep -qw sama_mairie; then
        log "Sauvegarde base de données..."
        sudo -u postgres pg_dump sama_mairie > "$BACKUP_DIR/sama_mairie_db_$TIMESTAMP.sql"
        log_success "Base de données sauvegardée"
    fi
    
    # Sauvegarde fichiers configuration
    if [[ -d "/etc/sama_mairie" ]]; then
        tar -czf "$BACKUP_FILE" -C /etc sama_mairie
        log_success "Configuration sauvegardée: $BACKUP_FILE"
    fi
    
    # Sauvegarde logs
    if [[ -d "/var/log/sama_mairie" ]]; then
        tar -czf "$BACKUP_DIR/logs_$TIMESTAMP.tar.gz" -C /var/log sama_mairie
        log_success "Logs sauvegardés"
    fi
}

install_python_dependencies() {
    log "Installation dépendances Python..."
    
    # Création environnement virtuel si nécessaire
    if [[ ! -d "$PROJECT_ROOT/venv" ]]; then
        python3 -m venv "$PROJECT_ROOT/venv"
        log_success "Environnement virtuel créé"
    fi
    
    # Activation environnement virtuel
    source "$PROJECT_ROOT/venv/bin/activate"
    
    # Mise à jour pip
    pip install --upgrade pip
    
    # Installation dépendances
    if [[ -f "$PROJECT_ROOT/requirements.txt" ]]; then
        pip install -r "$PROJECT_ROOT/requirements.txt"
        log_success "Dépendances Python installées"
    fi
    
    # Dépendances spécifiques géolocalisation
    pip install geopy shapely
    
    log_success "Dépendances Python configurées"
}

setup_database() {
    log "Configuration base de données..."
    
    # Vérification PostgreSQL actif
    if ! sudo systemctl is-active --quiet postgresql; then
        sudo systemctl start postgresql
        log_success "PostgreSQL démarré"
    fi
    
    # Création base de données si nécessaire
    if ! sudo -u postgres psql -lqt | cut -d \| -f 1 | grep -qw sama_mairie; then
        log "Création base de données sama_mairie..."
        sudo -u postgres createdb sama_mairie
        sudo -u postgres psql sama_mairie -c "CREATE EXTENSION IF NOT EXISTS postgis;"
        log_success "Base de données créée avec PostGIS"
    else
        log_warning "Base de données sama_mairie existe déjà"
    fi
    
    # Création utilisateur Odoo si nécessaire
    if ! sudo -u postgres psql -t -c "SELECT 1 FROM pg_roles WHERE rolname='odoo'" | grep -q 1; then
        log "Création utilisateur odoo..."
        sudo -u postgres createuser -s odoo
        log_success "Utilisateur odoo créé"
    fi
}

install_odoo() {
    log "Installation/Mise à jour Odoo..."
    
    ODOO_DIR="/opt/odoo"
    
    # Clonage/Mise à jour Odoo
    if [[ ! -d "$ODOO_DIR" ]]; then
        log "Clonage Odoo 18.0..."
        sudo git clone --depth 1 --branch 18.0 https://github.com/odoo/odoo.git "$ODOO_DIR"
        sudo chown -R $USER:$USER "$ODOO_DIR"
        log_success "Odoo cloné"
    else
        log "Mise à jour Odoo..."
        cd "$ODOO_DIR"
        git pull origin 18.0
        log_success "Odoo mis à jour"
    fi
    
    # Installation dépendances Odoo
    if [[ -f "$ODOO_DIR/requirements.txt" ]]; then
        source "$PROJECT_ROOT/venv/bin/activate"
        pip install -r "$ODOO_DIR/requirements.txt"
        log_success "Dépendances Odoo installées"
    fi
}

deploy_sama_mairie_module() {
    log "Déploiement module SAMA MAIRIE Services Techniques..."
    
    ADDONS_DIR="/opt/odoo/addons"
    MODULE_DIR="$ADDONS_DIR/mairie_services_techniques"
    
    # Création répertoire addons personnalisés
    sudo mkdir -p "$ADDONS_DIR"
    
    # Copie module
    if [[ -d "$MODULE_DIR" ]]; then
        log "Sauvegarde module existant..."
        sudo mv "$MODULE_DIR" "$MODULE_DIR.backup.$TIMESTAMP"
    fi
    
    sudo cp -r "$PROJECT_ROOT" "$MODULE_DIR"
    sudo chown -R $USER:$USER "$MODULE_DIR"
    
    log_success "Module SAMA MAIRIE déployé"
}

configure_odoo() {
    log "Configuration Odoo..."
    
    # Création fichier configuration
    ODOO_CONF="/etc/odoo/odoo.conf"
    sudo mkdir -p /etc/odoo
    
    cat << EOF | sudo tee "$ODOO_CONF"
[options]
; Base de données
db_host = localhost
db_port = 5432
db_user = odoo
db_password = 
admin_passwd = admin

; Serveur
http_port = 8069
workers = 4
max_cron_threads = 2

; Limites
limit_memory_hard = 2684354560
limit_memory_soft = 2147483648
limit_request = 8192
limit_time_cpu = 600
limit_time_real = 1200

; Addons
addons_path = /opt/odoo/addons,/opt/odoo/odoo/addons

; Logs
log_level = info
logfile = /var/log/odoo/odoo.log

; Données
data_dir = /var/lib/odoo

; Sécurité
list_db = False
proxy_mode = True
EOF
    
    # Création répertoires Odoo
    sudo mkdir -p /var/log/odoo
    sudo mkdir -p /var/lib/odoo
    sudo chown -R $USER:$USER /var/log/odoo
    sudo chown -R $USER:$USER /var/lib/odoo
    
    log_success "Configuration Odoo créée"
}

create_systemd_service() {
    log "Création service systemd..."
    
    cat << EOF | sudo tee /etc/systemd/system/sama-mairie.service
[Unit]
Description=SAMA MAIRIE Services Techniques
Documentation=https://docs.sama-solutions.sn
After=network.target postgresql.service
Wants=postgresql.service

[Service]
Type=simple
User=$USER
Group=$USER
ExecStart=/opt/odoo/odoo-bin -c /etc/odoo/odoo.conf
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

# Sécurité
NoNewPrivileges=yes
PrivateTmp=yes
ProtectSystem=strict
ProtectHome=yes
ReadWritePaths=/var/lib/odoo /var/log/odoo /tmp

# Limites ressources
LimitNOFILE=65535
LimitNPROC=8192

[Install]
WantedBy=multi-user.target
EOF
    
    # Rechargement systemd
    sudo systemctl daemon-reload
    sudo systemctl enable sama-mairie.service
    
    log_success "Service systemd créé"
}

install_nginx() {
    log "Configuration Nginx..."
    
    # Installation Nginx si nécessaire
    if ! command -v nginx &> /dev/null; then
        sudo apt update
        sudo apt install -y nginx
        log_success "Nginx installé"
    fi
    
    # Configuration site SAMA MAIRIE
    cat << EOF | sudo tee /etc/nginx/sites-available/sama-mairie
upstream odoo {
    server 127.0.0.1:8069;
}

upstream odoochat {
    server 127.0.0.1:8072;
}

map \$http_upgrade \$connection_upgrade {
    default upgrade;
    ''      close;
}

server {
    listen 80;
    server_name sama-mairie.local;
    
    # Redirection HTTPS (optionnel)
    # return 301 https://\$server_name\$request_uri;
    
    # Logs
    access_log /var/log/nginx/sama-mairie.access.log;
    error_log /var/log/nginx/sama-mairie.error.log;
    
    # Gzip compression
    gzip on;
    gzip_types text/css text/scss text/plain text/xml application/xml application/json application/javascript;
    gzip_min_length 1000;
    
    # Proxy headers
    proxy_set_header Host \$host;
    proxy_set_header X-Real-IP \$remote_addr;
    proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto \$scheme;
    
    # Longpolling
    location /longpolling {
        proxy_pass http://odoochat;
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection \$connection_upgrade;
        proxy_timeout 600s;
        proxy_read_timeout 600s;
    }
    
    # Static files
    location ~* /web/static/ {
        proxy_cache_valid 200 90m;
        proxy_buffering on;
        expires 864000;
        proxy_pass http://odoo;
    }
    
    # Main application
    location / {
        proxy_pass http://odoo;
        proxy_timeout 300s;
        proxy_read_timeout 300s;
        client_max_body_size 100M;
    }
}
EOF
    
    # Activation site
    sudo ln -sf /etc/nginx/sites-available/sama-mairie /etc/nginx/sites-enabled/
    sudo rm -f /etc/nginx/sites-enabled/default
    
    # Test configuration
    sudo nginx -t
    
    # Redémarrage Nginx
    sudo systemctl restart nginx
    sudo systemctl enable nginx
    
    log_success "Nginx configuré"
}

setup_ssl_certificate() {
    log "Configuration certificat SSL (optionnel)..."
    
    # Installation Certbot si disponible
    if command -v certbot &> /dev/null; then
        log "Certbot disponible pour SSL automatique"
        log "Exécutez: sudo certbot --nginx -d votre-domaine.com"
    else
        log_warning "Certbot non installé. SSL manuel requis pour production."
    fi
}

initialize_database() {
    log "Initialisation base de données..."
    
    # Démarrage temporaire Odoo pour initialisation
    cd /opt/odoo
    
    # Installation module base
    ./odoo-bin -d sama_mairie -i base --stop-after-init --log-level=warn
    
    # Installation module SAMA MAIRIE
    ./odoo-bin -d sama_mairie -i mairie_services_techniques --stop-after-init --log-level=warn
    
    log_success "Base de données initialisée"
}

start_services() {
    log "Démarrage des services..."
    
    # Démarrage PostgreSQL
    sudo systemctl start postgresql
    sudo systemctl enable postgresql
    
    # Démarrage SAMA MAIRIE
    sudo systemctl start sama-mairie
    
    # Vérification statut
    sleep 10
    if sudo systemctl is-active --quiet sama-mairie; then
        log_success "Service SAMA MAIRIE démarré"
    else
        log_error "Échec démarrage service SAMA MAIRIE"
        sudo journalctl -u sama-mairie --no-pager -n 20
        exit 1
    fi
    
    # Démarrage Nginx
    sudo systemctl start nginx
    
    log_success "Tous les services démarrés"
}

run_post_deployment_tests() {
    log "Tests post-déploiement..."
    
    # Test connexion base de données
    if sudo -u postgres psql sama_mairie -c "SELECT 1;" &> /dev/null; then
        log_success "Connexion base de données OK"
    else
        log_error "Échec connexion base de données"
        exit 1
    fi
    
    # Test service web
    sleep 5
    if curl -s -o /dev/null -w "%{http_code}" http://localhost:8069 | grep -q "200\|302\|303"; then
        log_success "Service web accessible"
    else
        log_error "Service web inaccessible"
        exit 1
    fi
    
    # Test Nginx
    if curl -s -o /dev/null -w "%{http_code}" http://localhost | grep -q "200\|302\|303"; then
        log_success "Nginx proxy OK"
    else
        log_warning "Nginx proxy peut nécessiter configuration"
    fi
    
    log_success "Tests post-déploiement terminés"
}

display_deployment_summary() {
    log_success "=== DÉPLOIEMENT TERMINÉ AVEC SUCCÈS ==="
    echo ""
    echo -e "${GREEN}🎉 SAMA MAIRIE Services Techniques déployé !${NC}"
    echo ""
    echo -e "${BLUE}📋 Informations d'accès:${NC}"
    echo "  • URL: http://localhost (ou votre domaine)"
    echo "  • Base de données: sama_mairie"
    echo "  • Utilisateur admin: admin"
    echo "  • Mot de passe: admin (à changer !)"
    echo ""
    echo -e "${BLUE}📁 Fichiers importants:${NC}"
    echo "  • Configuration: /etc/odoo/odoo.conf"
    echo "  • Logs: /var/log/odoo/odoo.log"
    echo "  • Service: sudo systemctl status sama-mairie"
    echo "  • Sauvegardes: $BACKUP_DIR"
    echo ""
    echo -e "${BLUE}🔧 Commandes utiles:${NC}"
    echo "  • Redémarrer: sudo systemctl restart sama-mairie"
    echo "  • Logs temps réel: sudo journalctl -u sama-mairie -f"
    echo "  • Status: sudo systemctl status sama-mairie"
    echo ""
    echo -e "${YELLOW}⚠️  Actions post-déploiement recommandées:${NC}"
    echo "  1. Changer mot de passe admin"
    echo "  2. Configurer SSL/HTTPS"
    echo "  3. Configurer sauvegardes automatiques"
    echo "  4. Configurer monitoring"
    echo "  5. Former les utilisateurs"
    echo ""
    echo -e "${GREEN}📞 Support: support@sama-solutions.sn${NC}"
    echo ""
}

# ===== FONCTION PRINCIPALE =====

main() {
    echo -e "${BLUE}"
    echo "╔══════════════════════════════════════════════════════════════╗"
    echo "║                    SAMA MAIRIE                               ║"
    echo "║              Services Techniques v1.0.0                     ║"
    echo "║                                                              ║"
    echo "║              Script de Déploiement                          ║"
    echo "║              © 2024 SAMA Solutions                          ║"
    echo "╚══════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
    echo ""
    
    log "Début du déploiement SAMA MAIRIE Services Techniques"
    
    # Étapes de déploiement
    check_prerequisites
    create_directories
    backup_existing_installation
    install_python_dependencies
    setup_database
    install_odoo
    deploy_sama_mairie_module
    configure_odoo
    create_systemd_service
    install_nginx
    setup_ssl_certificate
    initialize_database
    start_services
    run_post_deployment_tests
    display_deployment_summary
    
    log_success "Déploiement terminé avec succès !"
}

# ===== GESTION ERREURS =====

trap 'log_error "Erreur ligne $LINENO. Code sortie: $?"; exit 1' ERR

# ===== EXÉCUTION =====

# Vérification arguments
case "${1:-}" in
    --help|-h)
        echo "Usage: $0 [options]"
        echo ""
        echo "Options:"
        echo "  --help, -h     Afficher cette aide"
        echo "  --dry-run      Simulation sans modifications"
        echo "  --force        Forcer le déploiement"
        echo ""
        echo "Exemple:"
        echo "  $0              # Déploiement normal"
        echo "  $0 --dry-run    # Simulation"
        echo ""
        exit 0
        ;;
    --dry-run)
        log_warning "Mode simulation activé (aucune modification)"
        # TODO: Implémenter mode dry-run
        exit 0
        ;;
    --force)
        log_warning "Mode forcé activé"
        ;;
    "")
        # Déploiement normal
        ;;
    *)
        log_error "Option inconnue: $1"
        echo "Utilisez --help pour l'aide"
        exit 1
        ;;
esac

# Confirmation utilisateur
echo -e "${YELLOW}⚠️  Ce script va déployer SAMA MAIRIE Services Techniques.${NC}"
echo "   Cela peut modifier votre système et base de données."
echo ""
read -p "Continuer ? (y/N): " -n 1 -r
echo ""

if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    log "Déploiement annulé par l'utilisateur"
    exit 0
fi

# Exécution principale
main "$@"