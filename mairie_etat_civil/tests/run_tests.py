#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Script de lancement des tests pour le module mairie_etat_civil
"""

import os
import sys
import subprocess
import logging

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
_logger = logging.getLogger(__name__)


def run_odoo_tests():
    """Lance les tests Odoo pour le module mairie_etat_civil"""
    
    _logger.info("=== DÉBUT DES TESTS MODULE MAIRIE_ETAT_CIVIL ===")
    
    # Configuration des chemins
    odoo_path = "/var/odoo/odoo18"
    addons_path = "/home/grand-as/psagsn/custom_addons/sama_mairie"
    
    # Commande de test
    cmd = [
        "python3", f"{odoo_path}/odoo-bin",
        "--test-enable",
        "--test-tags", "mairie_etat_civil",
        "--addons-path", f"{odoo_path}/addons,{addons_path}",
        "--database", "test_mairie_etat_civil",
        "--db_host", "localhost",
        "--db_port", "5432",
        "--db_user", "odoo18",
        "--db_password", "odoo18",
        "--stop-after-init",
        "--log-level", "info"
    ]
    
    try:
        _logger.info("Lancement des tests...")
        _logger.info(f"Commande: {' '.join(cmd)}")
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        
        _logger.info("=== RÉSULTATS DES TESTS ===")
        _logger.info(f"Code de retour: {result.returncode}")
        
        if result.stdout:
            _logger.info("STDOUT:")
            print(result.stdout)
        
        if result.stderr:
            _logger.info("STDERR:")
            print(result.stderr)
        
        if result.returncode == 0:
            _logger.info("✅ TOUS LES TESTS ONT RÉUSSI !")
        else:
            _logger.error("❌ CERTAINS TESTS ONT ÉCHOUÉ")
        
        return result.returncode == 0
        
    except subprocess.TimeoutExpired:
        _logger.error("❌ TIMEOUT - Les tests ont pris trop de temps")
        return False
    except Exception as e:
        _logger.error(f"❌ ERREUR lors de l'exécution des tests: {e}")
        return False
    finally:
        _logger.info("=== FIN DES TESTS ===")


def run_manual_tests():
    """Lance des tests manuels simplifiés"""
    
    _logger.info("=== TESTS MANUELS SIMPLIFIÉS ===")
    
    tests = [
        "Test 1: Vérification structure module",
        "Test 2: Vérification fichiers modèles",
        "Test 3: Vérification fichiers vues",
        "Test 4: Vérification fichiers sécurité",
        "Test 5: Vérification fichiers tests"
    ]
    
    base_path = "/home/grand-as/psagsn/custom_addons/sama_mairie/mairie_etat_civil"
    
    # Test 1: Structure module
    _logger.info("Test 1: Vérification structure module")
    required_files = [
        "__manifest__.py",
        "__init__.py",
        "models/__init__.py",
        "views/etat_civil_menus.xml",
        "security/etat_civil_groups.xml",
        "tests/__init__.py"
    ]
    
    all_files_exist = True
    for file_path in required_files:
        full_path = os.path.join(base_path, file_path)
        if os.path.exists(full_path):
            _logger.info(f"  ✅ {file_path}")
        else:
            _logger.error(f"  ❌ {file_path} - MANQUANT")
            all_files_exist = False
    
    # Test 2: Modèles
    _logger.info("Test 2: Vérification fichiers modèles")
    model_files = [
        "etat_civil_acte.py",
        "etat_civil_registre.py",
        "etat_civil_naissance.py",
        "etat_civil_mariage.py",
        "etat_civil_deces.py",
        "etat_civil_delivrance.py",
        "etat_civil_mention.py",
        "etat_civil_publication.py",
        "etat_civil_recherche.py",
        "etat_civil_statistique.py"
    ]
    
    models_ok = True
    for model_file in model_files:
        full_path = os.path.join(base_path, "models", model_file)
        if os.path.exists(full_path):
            _logger.info(f"  ✅ {model_file}")
        else:
            _logger.error(f"  ❌ {model_file} - MANQUANT")
            models_ok = False
    
    # Test 3: Vues
    _logger.info("Test 3: Vérification fichiers vues")
    view_files = [
        "etat_civil_menus.xml",
        "etat_civil_dashboard.xml",
        "etat_civil_acte_views.xml",
        "etat_civil_registre_views.xml",
        "etat_civil_delivrance_views.xml"
    ]
    
    views_ok = True
    for view_file in view_files:
        full_path = os.path.join(base_path, "views", view_file)
        if os.path.exists(full_path):
            _logger.info(f"  ✅ {view_file}")
        else:
            _logger.error(f"  ❌ {view_file} - MANQUANT")
            views_ok = False
    
    # Résumé
    _logger.info("=== RÉSUMÉ TESTS MANUELS ===")
    if all_files_exist and models_ok and views_ok:
        _logger.info("✅ TOUS LES TESTS MANUELS ONT RÉUSSI !")
        return True
    else:
        _logger.error("❌ CERTAINS TESTS MANUELS ONT ÉCHOUÉ")
        return False


if __name__ == "__main__":
    _logger.info("Démarrage des tests pour mairie_etat_civil")
    
    # Lancer les tests manuels d'abord
    manual_success = run_manual_tests()
    
    if manual_success:
        _logger.info("Tests manuels réussis, structure du module validée")
    else:
        _logger.error("Tests manuels échoués, vérifiez la structure du module")
    
    _logger.info("Tests terminés")