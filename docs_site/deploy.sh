#!/bin/bash

# SAMA MAIRIE - Script de déploiement documentation
# Version 1.0.0

set -e

echo "🚀 SAMA MAIRIE - Déploiement Documentation"
echo "=========================================="

# Configuration
SITE_NAME="SAMA MAIRIE Documentation"
BUILD_DIR="docs_site"
DEPLOY_DIR="dist"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")

# Couleurs pour les messages
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Fonctions utilitaires
log_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

log_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

log_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

log_error() {
    echo -e "${RED}❌ $1${NC}"
}

# Vérification des prérequis
check_prerequisites() {
    log_info "Vérification des prérequis..."
    
    # Vérifier que nous sommes dans le bon répertoire
    if [ ! -f "index.html" ]; then
        log_error "Fichier index.html non trouvé. Exécutez ce script depuis le répertoire docs_site/"
        exit 1
    fi
    
    # Vérifier la structure des fichiers
    required_files=("css/main.css" "js/main.js" "modules/environnement.html")
    for file in "${required_files[@]}"; do
        if [ ! -f "$file" ]; then
            log_error "Fichier requis manquant: $file"
            exit 1
        fi
    done
    
    log_success "Prérequis vérifiés"
}

# Nettoyage et préparation
prepare_build() {
    log_info "Préparation du build..."
    
    # Créer le répertoire de build
    if [ -d "$DEPLOY_DIR" ]; then
        rm -rf "$DEPLOY_DIR"
    fi
    mkdir -p "$DEPLOY_DIR"
    
    log_success "Répertoire de build préparé"
}

# Copie des fichiers
copy_files() {
    log_info "Copie des fichiers..."
    
    # Copier tous les fichiers
    cp -r * "$DEPLOY_DIR/" 2>/dev/null || true
    
    # Exclure les fichiers de développement
    rm -f "$DEPLOY_DIR/deploy.sh"
    rm -f "$DEPLOY_DIR/generate_module_pages.py"
    rm -f "$DEPLOY_DIR/README.md"
    
    log_success "Fichiers copiés"
}

# Optimisation des fichiers
optimize_files() {
    log_info "Optimisation des fichiers..."
    
    # Minification CSS (basique)
    if command -v csso &> /dev/null; then
        csso "$DEPLOY_DIR/css/main.css" --output "$DEPLOY_DIR/css/main.min.css"
        mv "$DEPLOY_DIR/css/main.min.css" "$DEPLOY_DIR/css/main.css"
        log_success "CSS minifié"
    else
        log_warning "csso non installé, minification CSS ignorée"
    fi
    
    # Minification JS (basique)
    if command -v uglifyjs &> /dev/null; then
        uglifyjs "$DEPLOY_DIR/js/main.js" --output "$DEPLOY_DIR/js/main.min.js"
        mv "$DEPLOY_DIR/js/main.min.js" "$DEPLOY_DIR/js/main.js"
        log_success "JavaScript minifié"
    else
        log_warning "uglifyjs non installé, minification JS ignorée"
    fi
}

# Génération des métadonnées
generate_metadata() {
    log_info "Génération des métadonnées..."
    
    # Créer un fichier de version
    cat > "$DEPLOY_DIR/version.json" << EOF
{
    "version": "1.0.0",
    "build_date": "$(date -u +"%Y-%m-%dT%H:%M:%SZ")",
    "build_timestamp": "$TIMESTAMP",
    "site_name": "$SITE_NAME",
    "modules_count": 9,
    "total_lines_of_code": 105600
}
EOF
    
    # Créer robots.txt
    cat > "$DEPLOY_DIR/robots.txt" << EOF
User-agent: *
Allow: /

Sitemap: https://docs.sama-mairie.com/sitemap.xml
EOF
    
    log_success "Métadonnées générées"
}

# Validation du build
validate_build() {
    log_info "Validation du build..."
    
    # Vérifier les fichiers essentiels
    essential_files=("index.html" "css/main.css" "js/main.js" "sitemap.xml")
    for file in "${essential_files[@]}"; do
        if [ ! -f "$DEPLOY_DIR/$file" ]; then
            log_error "Fichier essentiel manquant dans le build: $file"
            exit 1
        fi
    done
    
    # Vérifier les pages modules
    module_pages=("modules/environnement.html" "modules/services-citoyens.html" "modules/citoyen.html")
    for page in "${module_pages[@]}"; do
        if [ ! -f "$DEPLOY_DIR/$page" ]; then
            log_error "Page module manquante: $page"
            exit 1
        fi
    done
    
    log_success "Build validé"
}

# Statistiques du build
show_stats() {
    log_info "Statistiques du build..."
    
    total_files=$(find "$DEPLOY_DIR" -type f | wc -l)
    total_size=$(du -sh "$DEPLOY_DIR" | cut -f1)
    html_files=$(find "$DEPLOY_DIR" -name "*.html" | wc -l)
    css_files=$(find "$DEPLOY_DIR" -name "*.css" | wc -l)
    js_files=$(find "$DEPLOY_DIR" -name "*.js" | wc -l)
    
    echo ""
    echo "📊 Statistiques du Build"
    echo "========================"
    echo "📁 Fichiers totaux: $total_files"
    echo "💾 Taille totale: $total_size"
    echo "📄 Pages HTML: $html_files"
    echo "🎨 Fichiers CSS: $css_files"
    echo "📱 Fichiers JS: $js_files"
    echo "🕐 Build timestamp: $TIMESTAMP"
    echo ""
}

# Instructions de déploiement
show_deployment_instructions() {
    log_info "Instructions de déploiement..."
    
    echo ""
    echo "🌐 Options de Déploiement"
    echo "========================="
    echo ""
    echo "1️⃣  GitHub Pages:"
    echo "   git add $DEPLOY_DIR/"
    echo "   git commit -m 'Deploy documentation $TIMESTAMP'"
    echo "   git push origin main"
    echo ""
    echo "2️⃣  Netlify:"
    echo "   Drag & drop le dossier '$DEPLOY_DIR' sur netlify.com"
    echo ""
    echo "3️⃣  Vercel:"
    echo "   vercel --prod $DEPLOY_DIR"
    echo ""
    echo "4️⃣  Serveur Web:"
    echo "   rsync -av $DEPLOY_DIR/ user@server:/var/www/docs/"
    echo ""
    echo "5️⃣  Test Local:"
    echo "   cd $DEPLOY_DIR && python -m http.server 8000"
    echo "   Puis ouvrir: http://localhost:8000"
    echo ""
}

# Fonction principale
main() {
    echo "🏛️  Déploiement: $SITE_NAME"
    echo "📅 Date: $(date)"
    echo ""
    
    check_prerequisites
    prepare_build
    copy_files
    optimize_files
    generate_metadata
    validate_build
    show_stats
    show_deployment_instructions
    
    log_success "Build terminé avec succès!"
    log_info "Répertoire de déploiement: $DEPLOY_DIR/"
}

# Gestion des erreurs
trap 'log_error "Erreur durant le build. Arrêt du script."; exit 1' ERR

# Exécution
main "$@"