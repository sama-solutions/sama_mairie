
# INSTRUCTIONS D'INSTALLATION - MAIRIE_RESSOURCES_HUMAINES_PLUS

## Prérequis
- Odoo 18.0 Community ou Enterprise
- Module 'mairie_citoyen' installé (dépendance)
- Droits d'administration Odoo

## Installation

### 1. Copier le module
Copiez le dossier 'mairie_ressources_humaines_plus' dans le répertoire addons d'Odoo :
```bash
cp -r mairie_ressources_humaines_plus /path/to/odoo/addons/
```

### 2. Redémarrer Odoo
Redémarrez le service Odoo pour détecter le nouveau module :
```bash
sudo systemctl restart odoo
```

### 3. Mettre à jour la liste des modules
Dans Odoo, allez dans Apps > Mettre à jour la liste des Apps

### 4. Installer le module
Recherchez 'mairie_ressources_humaines_plus' et cliquez sur 'Installer'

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
Module: mairie_ressources_humaines_plus v18.0.1.0.0
Date: 25/09/2025
Développé avec la méthodologie Specify
