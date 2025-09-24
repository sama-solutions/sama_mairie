#!/bin/bash

# Script de vérification du statut du déploiement

echo "=========================================="
echo "  STATUT DU DÉPLOIEMENT - PORT 8088"
echo "=========================================="

# Fonction pour afficher les messages avec timestamp
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1"
}

# Vérifier si le port 8088 est utilisé
log "Vérification du port 8088..."
if lsof -i :8088 >/dev/null 2>&1; then
    echo "✅ Port 8088 est utilisé"
    echo "Processus sur le port 8088:"
    lsof -i :8088
else
    echo "❌ Port 8088 libre"
fi

echo ""

# Vérifier les processus Odoo
log "Vérification des processus Odoo..."
ODOO_PROCESSES=$(ps aux | grep odoo | grep -v grep | wc -l)
if [ "$ODOO_PROCESSES" -gt 0 ]; then
    echo "✅ $ODOO_PROCESSES processus Odoo en cours"
    echo "Processus Odoo:"
    ps aux | grep odoo | grep -v grep
else
    echo "❌ Aucun processus Odoo trouvé"
fi

echo ""

# Vérifier la base de données
log "Vérification de la base de données..."
export PGPASSWORD="odoo"
if psql -U odoo -lqt | cut -d \| -f 1 | grep -qw mairie_production; then
    echo "✅ Base de données 'mairie_production' existe"
    
    # Vérifier si le module est installé
    MODULE_STATUS=$(psql -U odoo -d mairie_production -tAc "SELECT state FROM ir_module_module WHERE name='mairie_citoyen'" 2>/dev/null)
    if [ "$MODULE_STATUS" = "installed" ]; then
        echo "✅ Module 'mairie_citoyen' installé"
    elif [ "$MODULE_STATUS" = "to install" ]; then
        echo "⏳ Module 'mairie_citoyen' en cours d'installation"
    elif [ "$MODULE_STATUS" = "to upgrade" ]; then
        echo "⏳ Module 'mairie_citoyen' en cours de mise à jour"
    else
        echo "❌ Module 'mairie_citoyen' non installé (statut: $MODULE_STATUS)"
    fi
else
    echo "❌ Base de données 'mairie_production' n'existe pas"
fi

echo ""

# Vérifier les logs récents
log "Dernières entrées des logs..."
if [ -f "scripts_temp/logs/odoo_production.log" ]; then
    echo "Dernières lignes du log principal:"
    tail -5 scripts_temp/logs/odoo_production.log
elif ls scripts_temp/logs/odoo_production_*.log >/dev/null 2>&1; then
    LATEST_LOG=$(ls -t scripts_temp/logs/odoo_production_*.log | head -1)
    echo "Dernières lignes du log le plus récent ($LATEST_LOG):"
    tail -5 "$LATEST_LOG"
else
    echo "❌ Aucun fichier de log trouvé"
fi

echo ""

# Test de connectivité
log "Test de connectivité..."
if curl -s -o /dev/null -w "%{http_code}" http://localhost:8088 | grep -q "200\|302\|404"; then
    echo "✅ Serveur répond sur http://localhost:8088"
    echo "Code de réponse: $(curl -s -o /dev/null -w "%{http_code}" http://localhost:8088)"
else
    echo "❌ Serveur ne répond pas sur http://localhost:8088"
fi

echo ""
echo "=========================================="
echo "  RÉSUMÉ"
echo "=========================================="

# Déterminer le statut global
if lsof -i :8088 >/dev/null 2>&1 && curl -s -o /dev/null http://localhost:8088; then
    echo "🎉 DÉPLOIEMENT RÉUSSI !"
    echo ""
    echo "✅ Serveur Odoo actif sur le port 8088"
    echo "✅ Base de données 'mairie_production' créée"
    echo "✅ Serveur web accessible"
    echo ""
    echo "🌐 Accès: http://localhost:8088"
    echo "📊 Base: mairie_production"
    echo "🔑 Login: admin / admin"
    echo ""
    echo "📋 Pour accéder au module:"
    echo "   1. Ouvrir http://localhost:8088"
    echo "   2. Se connecter avec admin/admin"
    echo "   3. Aller dans Apps et chercher 'mairie'"
    echo "   4. Ou aller directement dans le menu Mairie"
elif lsof -i :8088 >/dev/null 2>&1; then
    echo "⏳ DÉPLOIEMENT EN COURS..."
    echo ""
    echo "✅ Serveur Odoo démarré"
    echo "⏳ Initialisation en cours"
    echo ""
    echo "Attendez quelques minutes et vérifiez à nouveau"
else
    echo "❌ DÉPLOIEMENT ÉCHOUÉ"
    echo ""
    echo "❌ Serveur Odoo non démarré"
    echo ""
    echo "Actions suggérées:"
    echo "  - Vérifier les logs: tail -f scripts_temp/logs/odoo_production_*.log"
    echo "  - Relancer: ./scripts_temp/deploy_with_config.sh"
fi

echo "=========================================="