# 🔍 AUDIT NOMENCLATURE - Remplacement "Dashboard"

## 📊 **ANALYSE COMPLÈTE DES USAGES**

### **1. MODULE PRINCIPAL**
- **Actuel** : `mairie_dashboard/`
- **Nouveau** : `mairie_citoyen_public/`
- **Impact** : Renommage complet du répertoire

### **2. FICHIERS PYTHON**

#### **2.1 Contrôleurs**
- **Actuel** : `mairie_dashboard/controllers/dashboard.py`
- **Nouveau** : `mairie_citoyen_public/controllers/public_interface.py`
- **Classes** : `MairieDashboard` → `MairieCitoyenPublic`

#### **2.2 Modèles**
- **Actuel** : `models/mairie_dashboard.py`
- **Nouveau** : `models/mairie_citoyen_public.py`
- **Modèle** : `mairie.dashboard` → `mairie.citoyen.public`

### **3. FICHIERS XML**

#### **3.1 Templates**
- **Actuel** : `views/dashboard_templates.xml`
- **Nouveau** : `views/public_interface_templates.xml`
- **Templates** :
  - `main_dashboard_template` → `main_public_interface_template`
  - `competences_municipales_template` → `competences_municipales_public_template`
  - `competences_transferees_template` → `competences_transferees_public_template`

#### **3.2 Menus**
- **Actuel** : `views/dashboard_menus.xml`
- **Nouveau** : `views/public_interface_menus.xml`
- **Actions** :
  - `action_mairie_dashboard` → `action_mairie_citoyen_public`

### **4. ASSETS STATIQUES**

#### **4.1 CSS**
- **Actuel** : `static/src/css/dashboard.css`
- **Nouveau** : `static/src/css/public_interface.css`
- **Classes CSS** :
  - `.mairie-dashboard-container` → `.mairie-citoyen-public-container`
  - `.dashboard-header` → `.public-interface-header`
  - `.dashboard-card-level1` → `.public-interface-card-level1`
  - `.dashboard-grid-level1` → `.public-interface-grid-level1`

#### **4.2 JavaScript**
- **Actuel** : `static/src/js/dashboard_action.js`
- **Nouveau** : `static/src/js/public_interface_action.js`
- **Classes JS** :
  - `MairieDashboard` → `MairieCitoyenPublic`
  - `mairie_dashboard.dashboard_action` → `mairie_citoyen_public.public_interface_action`

### **5. ROUTES HTTP**
- **Actuel** : `/mairie/dashboard`
- **Nouveau** : `/mairie/public` ou `/mairie/citoyen`
- **Sous-routes** :
  - `/mairie/dashboard/competences-municipales` → `/mairie/public/competences-municipales`
  - `/mairie/dashboard/competences-transferees` → `/mairie/public/competences-transferees`

### **6. DONNÉES ET CONFIGURATION**

#### **6.1 Données**
- **Actuel** : `data/dashboard_data.xml`
- **Nouveau** : `data/public_interface_data.xml`

#### **6.2 Manifest**
- **Actuel** : Références à `mairie_dashboard`
- **Nouveau** : Références à `mairie_citoyen_public`

### **7. DOCUMENTATION**
- **README.md** : Toutes les références "dashboard"
- **ROADMAP.md** : Terminologie mise à jour
- **Plans d'amélioration** : Nouvelle nomenclature

## 🎯 **PLAN DE REFACTORING SYSTÉMATIQUE**

### **PHASE 1 : PRÉPARATION (15 min)**
1. **Sauvegarde** complète du module actuel
2. **Test** de l'état actuel
3. **Validation** des dépendances

### **PHASE 2 : RENOMMAGE MODULE (30 min)**
1. **Créer** nouveau répertoire `mairie_citoyen_public/`
2. **Copier** tous les fichiers
3. **Renommer** fichiers internes
4. **Mettre à jour** les imports

### **PHASE 3 : REFACTORING CONTENU (45 min)**
1. **Python** : Classes, méthodes, variables
2. **XML** : Templates, actions, menus
3. **CSS** : Classes et sélecteurs
4. **JavaScript** : Classes et registres

### **PHASE 4 : MISE À JOUR RÉFÉRENCES (30 min)**
1. **Manifest principal** : Dépendances
2. **Autres modules** : Imports et références
3. **Documentation** : Terminologie
4. **Scripts** : Chemins et noms

### **PHASE 5 : TESTS ET VALIDATION (30 min)**
1. **Installation** sans erreurs
2. **Navigation** fonctionnelle
3. **Styles** appliqués correctement
4. **Routes** accessibles

## 📋 **CHECKLIST DE VALIDATION**

### ✅ **Fichiers à Renommer**
- [ ] `mairie_dashboard/` → `mairie_citoyen_public/`
- [ ] `dashboard.py` → `public_interface.py`
- [ ] `dashboard_templates.xml` → `public_interface_templates.xml`
- [ ] `dashboard_menus.xml` → `public_interface_menus.xml`
- [ ] `dashboard.css` → `public_interface.css`
- [ ] `dashboard_action.js` → `public_interface_action.js`

### ✅ **Contenu à Modifier**
- [ ] Classes Python
- [ ] Modèles Odoo
- [ ] Templates XML
- [ ] Actions et menus
- [ ] Classes CSS
- [ ] Composants JavaScript
- [ ] Routes HTTP
- [ ] Documentation

### ✅ **Tests à Effectuer**
- [ ] Installation module
- [ ] Navigation interface
- [ ] Styles CSS
- [ ] Actions JavaScript
- [ ] Routes HTTP
- [ ] Intégration autres modules

## 🚀 **PROCHAINES ÉTAPES**

1. **Validation** du plan par l'équipe
2. **Exécution** du refactoring
3. **Tests** complets
4. **Documentation** mise à jour
5. **Déploiement** en environnement de test

## 💡 **AVANTAGES DE LA NOUVELLE NOMENCLATURE**

### ✅ **Clarté**
- Nom explicite : `mairie_citoyen_public`
- Fonction évidente : Interface publique
- Pas de confusion avec d'autres "dashboards"

### ✅ **Cohérence**
- Aligné avec `mairie_citoyen`
- Terminologie municipale appropriée
- Structure logique des modules

### ✅ **Maintenabilité**
- Code plus lisible
- Documentation claire
- Évolution facilitée

### ✅ **Évolutivité**
- Possibilité d'ajouter `mairie_citoyen_admin`
- Structure modulaire claire
- Séparation des responsabilités