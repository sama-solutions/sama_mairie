# 🚀 GUIDE DE DÉMARRAGE RAPIDE - MODULE MAIRIE_ETAT_CIVIL

## 🎯 INTRODUCTION

Le module **mairie_etat_civil** est une solution complète pour la gestion de l'état civil dans les municipalités sénégalaises, développée pour Odoo 18 Community Edition.

---

## ⚡ INSTALLATION RAPIDE

### 1. Prérequis
- Odoo 18 Community Edition installé
- PostgreSQL configuré
- Python 3.8+ avec dépendances Odoo

### 2. Installation Automatique
```bash
# Exécuter le script de déploiement
cd /home/grand-as/psagsn/custom_addons/sama_mairie/mairie_etat_civil/scripts/
sudo ./deploy_module.sh
```

### 3. Installation Manuelle
```bash
# Démarrer Odoo avec le module
python3 /var/odoo/odoo18/odoo-bin \
    --addons-path=/var/odoo/odoo18/addons,/home/grand-as/psagsn/custom_addons/sama_mairie \
    --database=sama_mairie_prod \
    --install=mairie_etat_civil
```

---

## 🎨 PREMIÈRE UTILISATION

### 1. Connexion à Odoo
- URL: http://localhost:8084
- Créer une base de données ou utiliser une existante
- Installer le module "État Civil"

### 2. Configuration Initiale

#### **Créer les Utilisateurs**
1. Aller dans **Paramètres > Utilisateurs**
2. Créer des utilisateurs avec les groupes appropriés :
   - **Agent État Civil** : Saisie et traitement
   - **Officier État Civil** : Validation et signatures
   - **Manager État Civil** : Administration complète

#### **Créer les Registres**
1. Aller dans **État Civil > Configuration > Registres**
2. Créer les registres pour l'année courante :
   - Registre Naissances 2024
   - Registre Mariages 2024
   - Registre Décès 2024

### 3. Navigation Principale

Le module ajoute un menu principal **"État Civil"** avec :

#### **📋 Actes**
- **Tous les Actes** : Vue d'ensemble
- **Actes de Naissance** : Gestion des naissances
- **Actes de Mariage** : Gestion des mariages
- **Actes de Décès** : Gestion des décès

#### **📚 Registres**
- **Tous les Registres** : Gestion des registres
- **Registres Ouverts** : Registres en cours

#### **📄 Délivrances**
- **Toutes les Délivrances** : Suivi des demandes
- **En Attente** : Demandes à traiter
- **Prêtes** : Documents prêts

#### **🔍 Recherches**
- **Recherches Avancées** : Recherches dans les registres
- **Historique** : Recherches effectuées

#### **📊 Statistiques**
- **Dashboard** : Vue d'ensemble avec KPI
- **Analyses Démographiques** : Statistiques détaillées

#### **🧙‍♂️ Assistants**
- **Création d'Acte** : Assistant guidé
- **Délivrance Rapide** : Recherche et création rapide
- **Recherche Avancée** : Recherche sophistiquée
- **Générer Statistiques** : Analyses automatiques
- **Import de Registre** : Import en masse

---

## 📝 UTILISATION COURANTE

### 1. Créer un Acte de Naissance

#### **Méthode 1 : Assistant Guidé**
1. **État Civil > Assistants > Création d'Acte**
2. Sélectionner "Naissance"
3. Suivre les 6 étapes guidées
4. Valider et créer l'acte

#### **Méthode 2 : Création Directe**
1. **État Civil > Actes > Actes de Naissance**
2. Cliquer "Créer"
3. Remplir les informations
4. Sauvegarder

### 2. Traiter une Délivrance

#### **Délivrance Rapide**
1. **État Civil > Assistants > Délivrance Rapide**
2. Rechercher l'acte (nom, numéro, date)
3. Sélectionner le type de délivrance
4. Renseigner le demandeur
5. Créer la délivrance

#### **Workflow de Traitement**
1. **Demande** → **En cours** → **Prêt** → **Délivré** → **Retiré**
2. Utiliser les boutons d'action pour changer d'état

### 3. Générer des Statistiques

1. **État Civil > Assistants > Générer Statistiques**
2. Choisir la période (mensuel, trimestriel, annuel)
3. Sélectionner les types de statistiques
4. Configurer le niveau de détail
5. Générer le rapport PDF

### 4. Effectuer une Recherche Avancée

1. **État Civil > Assistants > Recherche Avancée**
2. Définir les critères de recherche
3. Configurer les options (phonétique, approximative)
4. Estimer la complexité
5. Lancer la recherche

---

## 🎯 FONCTIONNALITÉS PRINCIPALES

### ✅ Gestion Complète des Actes
- **Naissances** : Filiation, naissances multiples, reconnaissance
- **Mariages** : Publications de bans, régimes matrimoniaux
- **Décès** : Causes, autorisations de sépulture

### ✅ Workflow Automatisé
- **États** : Brouillon → Validé → Transcrit
- **Validation** par officier obligatoire
- **Numérotation** séquentielle automatique

### ✅ Délivrances Professionnelles
- **Types** : Extraits, copies intégrales, certificats
- **Calcul** automatique des taxes
- **Gestion** des priorités et urgences

### ✅ Recherches Sophistiquées
- **Multicritères** avec tolérance
- **Phonétique** et approximative
- **Période étendue** configurable

### ✅ Statistiques Démographiques
- **Analyses** complètes par période
- **Évolution** temporelle
- **Comparaisons** automatiques

### ✅ Rapports Officiels
- **Format** République du Sénégal
- **Conformité** réglementaire
- **Export** PDF professionnel

---

## 🔐 GESTION DES DROITS

### **Utilisateur** (Consultation)
- Voir les actes publics
- Consulter les statistiques

### **Agent État Civil** (Saisie)
- Créer et modifier les actes
- Traiter les délivrances
- Effectuer des recherches

### **Officier État Civil** (Validation)
- Valider et signer les actes
- Clôturer les registres
- Générer les rapports officiels

### **Manager État Civil** (Administration)
- Configuration complète
- Gestion des utilisateurs
- Import/Export de données

---

## 📊 DASHBOARD ET KPI

### **6 KPI Principaux**
1. **Actes du Mois** : Nombre total d'actes
2. **Délivrances en Attente** : À traiter
3. **Recettes du Mois** : Montant des taxes
4. **Délai Moyen** : Temps de traitement
5. **Taux de Conformité** : Respect des délais
6. **Registres Actifs** : Nombre de registres ouverts

### **7 Graphiques d'Analyse**
1. **Évolution Mensuelle** : Actes par mois
2. **Répartition par Type** : Naissances/Mariages/Décès
3. **Délivrances par Statut** : Workflow
4. **Recettes par Type** : Sources de revenus
5. **Délais de Traitement** : Performance
6. **Taux de Remplissage** : Registres
7. **Solde Naturel** : Démographie

---

## 🆘 SUPPORT ET DÉPANNAGE

### **Logs et Diagnostics**
```bash
# Logs Odoo
tail -f /var/log/odoo/odoo.log

# Statut du service
sudo systemctl status odoo18

# Redémarrage
sudo systemctl restart odoo18
```

### **Problèmes Courants**

#### **Module non visible**
- Vérifier le chemin des addons
- Mettre à jour la liste des modules
- Vérifier les droits d'accès

#### **Erreurs de base de données**
- Vérifier la connexion PostgreSQL
- Contrôler les droits utilisateur
- Restaurer depuis la sauvegarde

#### **Performance lente**
- Vérifier les index de base de données
- Optimiser les filtres de recherche
- Augmenter les ressources serveur

### **Contacts Support**
- **Documentation** : Dossier `spec_development/`
- **Tests** : Dossier `tests/`
- **Logs** : `/var/log/odoo/`

---

## 🎉 FÉLICITATIONS !

Vous êtes maintenant prêt à utiliser le module **mairie_etat_civil** pour moderniser la gestion de l'état civil de votre municipalité !

### **Prochaines Étapes**
1. ✅ Former les utilisateurs
2. ✅ Importer les données existantes
3. ✅ Configurer les rapports
4. ✅ Démarrer l'utilisation quotidienne

**🇸🇳 Pour des municipalités sénégalaises modernes et efficaces ! 🇸🇳**