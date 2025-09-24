#!/bin/bash

# Script de configuration de la base de données PostgreSQL pour Odoo
# Crée l'utilisateur et la base de données si nécessaire

set -e

# Configuration
DB_USER="odoo"
DB_PASSWORD="odoo"
DB_NAME="mairie_test"
DB_HOST="localhost"
DB_PORT="5432"

echo "=========================================="
echo "  CONFIGURATION BASE DE DONNÉES POSTGRESQL"
echo "=========================================="

# Fonction pour afficher les messages avec timestamp
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1"
}

# Vérifier que PostgreSQL est en cours d'exécution
log "Vérification du statut PostgreSQL..."
if ! sudo systemctl is-active --quiet postgresql; then
    log "Démarrage de PostgreSQL..."
    sudo systemctl start postgresql
    sleep 3
fi

if sudo systemctl is-active --quiet postgresql; then
    log "✓ PostgreSQL est en cours d'exécution"
else
    log "✗ Impossible de démarrer PostgreSQL"
    exit 1
fi

# Vérifier si l'utilisateur odoo existe
log "Vérification de l'utilisateur PostgreSQL '$DB_USER'..."
if sudo -u postgres psql -tAc "SELECT 1 FROM pg_roles WHERE rolname='$DB_USER'" | grep -q 1; then
    log "✓ L'utilisateur '$DB_USER' existe déjà"
else
    log "Création de l'utilisateur '$DB_USER'..."
    sudo -u postgres psql -c "CREATE USER $DB_USER WITH CREATEDB PASSWORD '$DB_PASSWORD';"
    log "✓ Utilisateur '$DB_USER' créé avec succès"
fi

# Vérifier si la base de données existe
log "Vérification de la base de données '$DB_NAME'..."
if sudo -u postgres psql -lqt | cut -d \| -f 1 | grep -qw $DB_NAME; then
    log "✓ La base de données '$DB_NAME' existe déjà"
    
    # Demander si on veut la recréer
    read -p "Voulez-vous recréer la base de données '$DB_NAME' ? (y/N): " -n 1 -r
    echo ""
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        log "Suppression de la base de données existante..."
        sudo -u postgres dropdb $DB_NAME
        log "Création d'une nouvelle base de données '$DB_NAME'..."
        sudo -u postgres createdb -O $DB_USER $DB_NAME
        log "✓ Base de données '$DB_NAME' recréée"
    fi
else
    log "Création de la base de données '$DB_NAME'..."
    sudo -u postgres createdb -O $DB_USER $DB_NAME
    log "✓ Base de données '$DB_NAME' créée avec succès"
fi

# Test de connexion avec les nouveaux identifiants
log "Test de connexion avec l'utilisateur '$DB_USER'..."
export PGPASSWORD="$DB_PASSWORD"
if psql -h $DB_HOST -p $DB_PORT -U $DB_USER -d $DB_NAME -c "SELECT version();" >/dev/null 2>&1; then
    log "✓ Connexion réussie à la base de données '$DB_NAME'"
else
    log "✗ Échec de connexion à la base de données"
    exit 1
fi

# Afficher les informations de connexion
echo ""
echo "=========================================="
echo "  CONFIGURATION TERMINÉE"
echo "=========================================="
echo "Utilisateur PostgreSQL: $DB_USER"
echo "Mot de passe: $DB_PASSWORD"
echo "Base de données: $DB_NAME"
echo "Host: $DB_HOST"
echo "Port: $DB_PORT"
echo ""
echo "Vous pouvez maintenant lancer:"
echo "  ./scripts_temp/run_dev.sh"
echo "=========================================="