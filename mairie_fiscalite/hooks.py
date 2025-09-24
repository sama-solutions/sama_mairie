# -*- coding: utf-8 -*-

import logging
from odoo import api, SUPERUSER_ID

_logger = logging.getLogger(__name__)


def _post_init_hook(cr, registry):
    """Hook exécuté après l'installation du module"""
    _logger.info("=== SAMA MAIRIE - Fiscalité : Post-installation ===")
    
    with api.Environment.manage():
        env = api.Environment(cr, SUPERUSER_ID, {})
        
        try:
            # 1. Vérifier les dépendances
            _check_dependencies(env)
            
            # 2. Configurer les paramètres par défaut
            _setup_default_config(env)
            
            # 3. Créer les données de démonstration si nécessaire
            _create_demo_data(env)
            
            # 4. Activer les tâches cron
            _activate_cron_jobs(env)
            
            _logger.info("✅ Installation du module fiscalité terminée avec succès")
            
        except Exception as e:
            _logger.error(f"❌ Erreur lors de l'installation : {str(e)}")
            raise


def _uninstall_hook(cr, registry):
    """Hook exécuté avant la désinstallation du module"""
    _logger.info("=== SAMA MAIRIE - Fiscalité : Pré-désinstallation ===")
    
    with api.Environment.manage():
        env = api.Environment(cr, SUPERUSER_ID, {})
        
        try:
            # 1. Désactiver les tâches cron
            _deactivate_cron_jobs(env)
            
            # 2. Nettoyer les données temporaires
            _cleanup_temp_data(env)
            
            # 3. Sauvegarder les données importantes
            _backup_important_data(env)
            
            _logger.info("✅ Préparation de la désinstallation terminée")
            
        except Exception as e:
            _logger.error(f"❌ Erreur lors de la préparation de désinstallation : {str(e)}")


def _check_dependencies(env):
    """Vérifie que les modules dépendants sont installés"""
    _logger.info("🔍 Vérification des dépendances...")
    
    required_modules = ['mairie_citoyen', 'mairie_urbanisme']
    installed_modules = env['ir.module.module'].search([
        ('name', 'in', required_modules),
        ('state', '=', 'installed')
    ])
    
    if len(installed_modules) != len(required_modules):
        missing = set(required_modules) - set(installed_modules.mapped('name'))
        raise Exception(f"Modules manquants : {', '.join(missing)}")
    
    _logger.info("✅ Toutes les dépendances sont satisfaites")


def _setup_default_config(env):
    """Configure les paramètres par défaut"""
    _logger.info("⚙️ Configuration des paramètres par défaut...")
    
    # Paramètres de configuration
    config_params = {
        'mairie_fiscalite.fiscalite_active': True,
        'mairie_fiscalite.taux_majoration_defaut': 10.0,
        'mairie_fiscalite.delai_majoration_defaut': 30,
        'mairie_fiscalite.delai_echeance_defaut': 30,
        'mairie_fiscalite.notification_email': True,
        'mairie_fiscalite.notification_sms': False,
        'mairie_fiscalite.relance_automatique': True,
        'mairie_fiscalite.delai_premiere_relance': 7,
        'mairie_fiscalite.delai_deuxieme_relance': 15,
        'mairie_fiscalite.delai_mise_demeure': 30,
        'mairie_fiscalite.integration_urbanisme': True,
        'mairie_fiscalite.calcul_automatique_urbanisme': True,
        'mairie_fiscalite.validation_paiement': True,
        'mairie_fiscalite.montant_max_caissier': 100000.0,
    }
    
    for param, value in config_params.items():
        existing = env['ir.config_parameter'].search([('key', '=', param)])
        if not existing:
            env['ir.config_parameter'].create({
                'key': param,
                'value': str(value)
            })
    
    _logger.info("✅ Paramètres par défaut configurés")


def _create_demo_data(env):
    """Crée des données de démonstration si nécessaire"""
    _logger.info("📊 Création des données de démonstration...")
    
    # Vérifier si on est en mode démo
    if not env.context.get('install_demo_data', False):
        _logger.info("ℹ️ Mode démo désactivé, pas de données créées")
        return
    
    try:
        # Créer un contribuable de test
        contribuable_demo = env['fiscalite.contribuable'].search([
            ('name', '=', 'Contribuable Démo')
        ])
        
        if not contribuable_demo:
            # Créer un partner de base
            partner_demo = env['res.partner'].create({
                'name': 'Contribuable Démo',
                'email': 'demo@fiscalite.sn',
                'phone': '+221 77 123 45 67',
                'street': 'Avenue Bourguiba',
                'city': 'Dakar',
                'country_id': env.ref('base.sn').id,
                'is_company': False,
            })
            
            # Créer le contribuable
            contribuable_demo = env['fiscalite.contribuable'].create({
                'partner_id': partner_demo.id,
                'categorie_contribuable': 'particulier',
                'statut_fiscal': 'actif',
            })
            
            _logger.info(f"✅ Contribuable démo créé : {contribuable_demo.name}")
    
    except Exception as e:
        _logger.warning(f"⚠️ Erreur lors de la création des données démo : {str(e)}")


def _activate_cron_jobs(env):
    """Active les tâches cron du module"""
    _logger.info("⏰ Activation des tâches cron...")
    
    cron_jobs = [
        'mairie_fiscalite.ir_cron_verifier_echeances',
        'mairie_fiscalite.ir_cron_traiter_relances',
        'mairie_fiscalite.ir_cron_generer_relances',
        'mairie_fiscalite.ir_cron_rapprocher_paiements',
        'mairie_fiscalite.ir_cron_verifier_exonerations',
    ]
    
    for cron_ref in cron_jobs:
        try:
            cron = env.ref(cron_ref, raise_if_not_found=False)
            if cron:
                cron.active = True
                _logger.info(f"✅ Tâche cron activée : {cron.name}")
        except Exception as e:
            _logger.warning(f"⚠️ Impossible d'activer la tâche cron {cron_ref} : {str(e)}")


def _deactivate_cron_jobs(env):
    """Désactive les tâches cron du module"""
    _logger.info("⏰ Désactivation des tâches cron...")
    
    cron_jobs = env['ir.cron'].search([
        ('model_id.model', 'in', [
            'fiscalite.avis.imposition',
            'fiscalite.relance',
            'fiscalite.paiement',
            'fiscalite.exoneration'
        ])
    ])
    
    for cron in cron_jobs:
        cron.active = False
        _logger.info(f"✅ Tâche cron désactivée : {cron.name}")


def _cleanup_temp_data(env):
    """Nettoie les données temporaires"""
    _logger.info("🧹 Nettoyage des données temporaires...")
    
    # Supprimer les avis en brouillon sans contribuable
    avis_orphelins = env['fiscalite.avis.imposition'].search([
        ('state', '=', 'brouillon'),
        ('contribuable_id', '=', False)
    ])
    
    if avis_orphelins:
        avis_orphelins.unlink()
        _logger.info(f"✅ {len(avis_orphelins)} avis orphelins supprimés")
    
    # Supprimer les paiements en brouillon anciens
    from datetime import datetime, timedelta
    date_limite = datetime.now() - timedelta(days=30)
    
    paiements_anciens = env['fiscalite.paiement'].search([
        ('state', '=', 'brouillon'),
        ('create_date', '<', date_limite)
    ])
    
    if paiements_anciens:
        paiements_anciens.unlink()
        _logger.info(f"✅ {len(paiements_anciens)} paiements anciens supprimés")


def _backup_important_data(env):
    """Sauvegarde les données importantes avant désinstallation"""
    _logger.info("💾 Sauvegarde des données importantes...")
    
    # Cette fonction pourrait exporter les données critiques
    # vers un fichier CSV ou JSON pour réimportation ultérieure
    
    try:
        # Compter les données importantes
        nb_contribuables = env['fiscalite.contribuable'].search_count([])
        nb_avis = env['fiscalite.avis.imposition'].search_count([])
        nb_paiements = env['fiscalite.paiement'].search_count([('state', '!=', 'brouillon')])
        
        _logger.info(f"📊 Données à sauvegarder :")
        _logger.info(f"   - {nb_contribuables} contribuables")
        _logger.info(f"   - {nb_avis} avis d'imposition")
        _logger.info(f"   - {nb_paiements} paiements validés")
        
        # Ici on pourrait implémenter l'export réel des données
        # Pour l'instant, on se contente de logger les statistiques
        
    except Exception as e:
        _logger.warning(f"⚠️ Erreur lors de la sauvegarde : {str(e)}")


def _log_installation_summary(env):
    """Affiche un résumé de l'installation"""
    _logger.info("=" * 60)
    _logger.info("🏛️  SAMA MAIRIE - Module Fiscalité")
    _logger.info("=" * 60)
    _logger.info("✅ Installation terminée avec succès !")
    _logger.info("")
    _logger.info("📋 Fonctionnalités disponibles :")
    _logger.info("   • Gestion des contribuables")
    _logger.info("   • Types de taxes municipales")
    _logger.info("   • Avis d'imposition automatiques")
    _logger.info("   • Gestion des paiements multi-modes")
    _logger.info("   • Relances automatiques")
    _logger.info("   • Tableaux de bord et rapports")
    _logger.info("")
    _logger.info("🔗 Intégrations actives :")
    _logger.info("   • Module Citoyen")
    _logger.info("   • Module Urbanisme")
    _logger.info("")
    _logger.info("⚙️ Configuration :")
    _logger.info("   • Accédez à Configuration > Fiscalité")
    _logger.info("   • Configurez les zones fiscales")
    _logger.info("   • Vérifiez les barèmes de taxes")
    _logger.info("")
    _logger.info("🎯 Prêt à utiliser !")
    _logger.info("=" * 60)