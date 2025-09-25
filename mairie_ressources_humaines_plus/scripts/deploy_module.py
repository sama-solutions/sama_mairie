#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Script de déploiement pour le module mairie_ressources_humaines_plus
Facilite l'installation et la configuration du module
"""

import os
import sys
import shutil
import subprocess
from datetime import datetime

def deploy_module():
    """Script de déploiement du module"""
    print("🚀 DÉPLOIEMENT MODULE MAIRIE_RESSOURCES_HUMAINES_PLUS")
    print("=" * 70)
    
    # Configuration
    module_name = "mairie_ressources_humaines_plus"
    current_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    print(f"📁 Chemin du module: {current_path}")
    print(f"📦 Nom du module: {module_name}")
    print(f"📅 Date de déploiement: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    
    # Étape 1: Vérification de la structure
    print("\n🔍 ÉTAPE 1: VÉRIFICATION DE LA STRUCTURE")
    print("-" * 50)
    
    required_dirs = ['models', 'views', 'data', 'security', 'static', 'scripts']
    required_files = ['__manifest__.py', '__init__.py']
    
    structure_ok = True
    
    for directory in required_dirs:
        dir_path = os.path.join(current_path, directory)
        if os.path.exists(dir_path):
            print(f"  ✅ Dossier {directory}")
        else:
            print(f"  ❌ Dossier {directory} manquant")
            structure_ok = False
    
    for file in required_files:
        file_path = os.path.join(current_path, file)
        if os.path.exists(file_path):
            print(f"  ✅ Fichier {file}")
        else:
            print(f"  ❌ Fichier {file} manquant")
            structure_ok = False
    
    if not structure_ok:
        print("❌ Structure du module incomplète. Arrêt du déploiement.")
        return False
    
    # Étape 2: Validation des fichiers critiques
    print("\n🔍 ÉTAPE 2: VALIDATION DES FICHIERS")
    print("-" * 50)
    
    # Vérifier le manifest
    manifest_path = os.path.join(current_path, '__manifest__.py')
    try:
        with open(manifest_path, 'r', encoding='utf-8') as f:
            manifest_content = f.read()
        
        if "'installable': True" in manifest_content:
            print("  ✅ Manifest - Module installable")
        else:
            print("  ❌ Manifest - Module non installable")
            return False
            
    except Exception as e:
        print(f"  ❌ Erreur lecture manifest: {e}")
        return False
    
    # Vérifier les modèles Python
    models_path = os.path.join(current_path, 'models')
    python_files = [f for f in os.listdir(models_path) if f.endswith('.py')]
    
    print(f"  ✅ Modèles Python - {len(python_files)} fichiers trouvés")
    
    # Vérifier les vues XML
    views_path = os.path.join(current_path, 'views')
    if os.path.exists(views_path):
        xml_files = [f for f in os.listdir(views_path) if f.endswith('.xml')]
        print(f"  ✅ Vues XML - {xml_files.__len__()} fichiers trouvés")
    
    # Étape 3: Génération du package
    print("\n📦 ÉTAPE 3: GÉNÉRATION DU PACKAGE")
    print("-" * 50)
    
    # Créer un dossier de déploiement
    deploy_dir = os.path.join(os.path.dirname(current_path), f"{module_name}_deploy")
    
    if os.path.exists(deploy_dir):
        shutil.rmtree(deploy_dir)
    
    try:
        shutil.copytree(current_path, deploy_dir)
        print(f"  ✅ Package créé dans: {deploy_dir}")
    except Exception as e:
        print(f"  ❌ Erreur création package: {e}")
        return False
    
    # Étape 4: Nettoyage des fichiers temporaires
    print("\n🧹 ÉTAPE 4: NETTOYAGE")
    print("-" * 50)
    
    # Supprimer les fichiers de cache Python
    for root, dirs, files in os.walk(deploy_dir):
        for file in files:
            if file.endswith('.pyc') or file.endswith('.pyo'):
                os.remove(os.path.join(root, file))
        
        # Supprimer les dossiers __pycache__
        if '__pycache__' in dirs:
            shutil.rmtree(os.path.join(root, '__pycache__'))
    
    print("  ✅ Fichiers temporaires supprimés")
    
    # Étape 5: Génération des instructions d'installation
    print("\n📋 ÉTAPE 5: INSTRUCTIONS D'INSTALLATION")
    print("-" * 50)
    
    instructions = f"""
# INSTRUCTIONS D'INSTALLATION - {module_name.upper()}

## Prérequis
- Odoo 18.0 Community ou Enterprise
- Module 'mairie_citoyen' installé (dépendance)
- Droits d'administration Odoo

## Installation

### 1. Copier le module
Copiez le dossier '{module_name}' dans le répertoire addons d'Odoo :
```bash
cp -r {module_name} /path/to/odoo/addons/
```

### 2. Redémarrer Odoo
Redémarrez le service Odoo pour détecter le nouveau module :
```bash
sudo systemctl restart odoo
```

### 3. Mettre à jour la liste des modules
Dans Odoo, allez dans Apps > Mettre à jour la liste des Apps

### 4. Installer le module
Recherchez '{module_name}' et cliquez sur 'Installer'

## Configuration Post-Installation

### 1. Groupes utilisateur
Assignez les utilisateurs aux groupes appropriés :
- Administrateur RH Municipal
- Gestionnaire RH Municipal  
- Manager Département
- Responsable Formation
- Responsable Évaluation
- Employé Municipal

### 2. Données de base
Les données de base sénégalaises sont automatiquement installées :
- Départements du Sénégal
- Postes fonction publique
- Grille indices FP
- Types de congés FP
- Compétences municipales

### 3. Configuration
Allez dans Paramètres > RH Municipal pour configurer :
- Paramètres généraux
- Seuils et alertes
- Notifications automatiques

## Fonctionnalités Principales

✅ Gestion employés municipaux avec fonction publique
✅ Formations municipales avec workflow complet
✅ Évaluations fonction publique sénégalaise
✅ Carrière municipale (12 types de mouvements)
✅ Planification des effectifs
✅ Gestion des compétences
✅ Congés spécialisés FP
✅ Notes de frais municipales
✅ Contrats fonction publique
✅ Missions et déplacements

## Support
Pour toute question ou problème :
- Documentation : Voir fichiers .md dans le module
- Support technique : SAMA Solutions

## Version
Module: {module_name} v18.0.1.0.0
Date: {datetime.now().strftime('%d/%m/%Y')}
Développé avec la méthodologie Specify
"""
    
    instructions_file = os.path.join(deploy_dir, 'INSTALLATION.md')
    with open(instructions_file, 'w', encoding='utf-8') as f:
        f.write(instructions)
    
    print(f"  ✅ Instructions créées: {instructions_file}")
    
    # Étape 6: Création d'un script d'installation automatique
    print("\n🔧 ÉTAPE 6: SCRIPT D'INSTALLATION")
    print("-" * 50)
    
    install_script = f"""#!/bin/bash

# Script d'installation automatique pour {module_name}
# Usage: ./install.sh [chemin_odoo_addons]

echo "🚀 Installation {module_name}"
echo "================================"

# Vérifier les arguments
if [ $# -eq 0 ]; then
    echo "Usage: $0 <chemin_addons_odoo>"
    echo "Exemple: $0 /opt/odoo/addons"
    exit 1
fi

ODOO_ADDONS_PATH=$1
MODULE_NAME="{module_name}"

# Vérifier que le chemin existe
if [ ! -d "$ODOO_ADDONS_PATH" ]; then
    echo "❌ Erreur: Le chemin $ODOO_ADDONS_PATH n'existe pas"
    exit 1
fi

# Copier le module
echo "📁 Copie du module vers $ODOO_ADDONS_PATH..."
cp -r "$MODULE_NAME" "$ODOO_ADDONS_PATH/"

if [ $? -eq 0 ]; then
    echo "✅ Module copié avec succès"
else
    echo "❌ Erreur lors de la copie"
    exit 1
fi

# Définir les permissions
echo "🔒 Configuration des permissions..."
chown -R odoo:odoo "$ODOO_ADDONS_PATH/$MODULE_NAME"
chmod -R 755 "$ODOO_ADDONS_PATH/$MODULE_NAME"

echo "✅ Installation terminée"
echo ""
echo "📋 Prochaines étapes:"
echo "1. Redémarrer Odoo"
echo "2. Mettre à jour la liste des modules"
echo "3. Installer le module depuis l'interface Odoo"
echo ""
echo "📖 Voir INSTALLATION.md pour plus de détails"
"""
    
    install_script_file = os.path.join(deploy_dir, 'install.sh')
    with open(install_script_file, 'w', encoding='utf-8') as f:
        f.write(install_script)
    
    # Rendre le script exécutable
    os.chmod(install_script_file, 0o755)
    
    print(f"  ✅ Script d'installation créé: {install_script_file}")
    
    # Étape 7: Résumé final
    print("\n🎉 DÉPLOIEMENT TERMINÉ AVEC SUCCÈS")
    print("=" * 70)
    
    print(f"📦 Package de déploiement: {deploy_dir}")
    print(f"📋 Instructions: {instructions_file}")
    print(f"🔧 Script installation: {install_script_file}")
    print("")
    print("📋 Contenu du package:")
    
    for root, dirs, files in os.walk(deploy_dir):
        level = root.replace(deploy_dir, '').count(os.sep)
        indent = ' ' * 2 * level
        print(f"{indent}{os.path.basename(root)}/")
        subindent = ' ' * 2 * (level + 1)
        for file in files[:5]:  # Limiter l'affichage
            print(f"{subindent}{file}")
        if len(files) > 5:
            print(f"{subindent}... et {len(files) - 5} autres fichiers")
    
    print("\n🚀 Le module est prêt pour le déploiement !")
    print("📖 Consultez INSTALLATION.md pour les instructions détaillées")
    
    return True

if __name__ == "__main__":
    success = deploy_module()
    sys.exit(0 if success else 1)