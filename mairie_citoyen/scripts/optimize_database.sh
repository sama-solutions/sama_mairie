#!/bin/bash

# Script d'optimisation de la base de données pour démarrage rapide

set -e

DB_NAME="mairie_production"
DB_USER="odoo"
DB_PASSWORD="odoo"

echo "=========================================="
echo "  OPTIMISATION BASE DE DONNÉES"
echo "=========================================="

export PGPASSWORD="$DB_PASSWORD"

log() {
    echo "[$(date '+%H:%M:%S')] $1"
}

log "🔧 Optimisation de la base de données $DB_NAME..."

# 1. Analyse et mise à jour des statistiques
log "📊 Mise à jour des statistiques..."
psql -h localhost -U "$DB_USER" -d "$DB_NAME" -c "ANALYZE;" >/dev/null 2>&1

# 2. Nettoyage des sessions expirées
log "🧹 Nettoyage des sessions..."
psql -h localhost -U "$DB_USER" -d "$DB_NAME" -c "
DELETE FROM ir_sessions WHERE (now() at time zone 'UTC') - write_date > interval '7 days';
" >/dev/null 2>&1

# 3. Nettoyage des logs anciens
log "📝 Nettoyage des logs..."
psql -h localhost -U "$DB_USER" -d "$DB_NAME" -c "
DELETE FROM ir_logging WHERE create_date < (now() - interval '3 days');
" >/dev/null 2>&1

# 4. Nettoyage du cache
log "💾 Nettoyage du cache..."
psql -h localhost -U "$DB_USER" -d "$DB_NAME" -c "
DELETE FROM ir_attachment WHERE res_model = 'ir.ui.view' AND name LIKE '%assets_%';
" >/dev/null 2>&1

# 5. Optimisation des index
log "🔍 Optimisation des index..."
psql -h localhost -U "$DB_USER" -d "$DB_NAME" -c "REINDEX DATABASE $DB_NAME;" >/dev/null 2>&1

# 6. Vacuum pour récupérer l'espace
log "🗑️ Nettoyage de l'espace disque..."
psql -h localhost -U "$DB_USER" -d "$DB_NAME" -c "VACUUM;" >/dev/null 2>&1

# 7. Configuration PostgreSQL pour performance
log "⚡ Configuration performance PostgreSQL..."
psql -h localhost -U "$DB_USER" -d "$DB_NAME" -c "
-- Optimisations pour démarrage rapide
SET shared_preload_libraries = '';
SET max_connections = 100;
SET shared_buffers = '256MB';
SET effective_cache_size = '1GB';
SET maintenance_work_mem = '64MB';
SET checkpoint_completion_target = 0.9;
SET wal_buffers = '16MB';
SET default_statistics_target = 100;
SET random_page_cost = 1.1;
SET effective_io_concurrency = 200;
" >/dev/null 2>&1

log "✅ Optimisation terminée !"

# 8. Affichage des statistiques
log "📈 Statistiques de la base :"
SIZE=$(psql -h localhost -U "$DB_USER" -d "$DB_NAME" -t -c "
SELECT pg_size_pretty(pg_database_size('$DB_NAME'));
" | xargs)

TABLES=$(psql -h localhost -U "$DB_USER" -d "$DB_NAME" -t -c "
SELECT count(*) FROM information_schema.tables WHERE table_schema = 'public';
" | xargs)

echo "   📊 Taille: $SIZE"
echo "   📋 Tables: $TABLES"

echo "=========================================="
echo "✅ BASE DE DONNÉES OPTIMISÉE"
echo "=========================================="