# 🚨 FICHE DE NON-CONFORMITÉ #NC-003

## Informations générales
- **Module**: mairie_urbanisme
- **Domaine**: Urbanisme - Procédure d'affichage public
- **Date**: 24 septembre 2024
- **Auditeur**: Assistant IA Qodo
- **Criticité**: 🟡 Important

---

## Détails de la non-conformité

### **Exigence réglementaire**
Affichage public obligatoire des demandes d'autorisation d'urbanisme

### **Référence légale**
- **Code de l'Urbanisme Art. 48** - Affichage public des demandes
- **Décret 2015-789 Art. 12** - Modalités d'affichage
- **Circulaire Urbanisme 2018-02** - Procédures de publicité

### **Fichier concerné**
- **Fichier principal**: models/urbanisme_dossier.py
- **Workflow impacté**: Processus d'instruction des dossiers
- **Fonctionnalité manquante**: Module d'affichage public

---

## Description du problème

### **Situation actuelle**
Le système implémente un workflow complet d'instruction avec les fonctionnalités suivantes :
- ✅ Dépôt et validation des dossiers
- ✅ Instruction par les agents
- ✅ Validation hiérarchique
- ✅ Génération des autorisations
- ❌ **Procédure d'affichage public manquante**

### **Exigence légale non respectée**
Selon le Code de l'Urbanisme Art. 48 :
- Affichage obligatoire pendant 15 jours
- Affichage en mairie et sur le terrain
- Délai de recours de 2 mois après affichage
- Certificat d'affichage requis

---

## Impact

### **Risque légal**
- 🔴 **Critique** : Autorisations délivrées sans respect de la procédure
- ⚖️ **Juridique** : Possible annulation des autorisations par recours
- 📋 **Administratif** : Non-conformité aux textes d'urbanisme

### **Risque opérationnel**
- 🏗️ **Projets** : Risque d'arrêt de chantiers pour vice de procédure
- 👥 **Citoyens** : Absence de droit d'information et de recours
- 🏛️ **Réputation** : Crédibilité du service d'urbanisme

---

## Recommandation

### **Solution technique proposée**

#### **1. Nouveau modèle d'affichage public**
Créer un modèle urbanisme.affichage avec :
- Dates de début/fin d'affichage (15 jours minimum)
- Lieux d'affichage (mairie, terrain, journal)
- Certificat d'affichage obligatoire
- Gestion des observations du public

#### **2. Modification du workflow**
Ajouter un état "affichage_public" entre "en_cours" et "consultation" :
```
Soumis → En cours → AFFICHAGE PUBLIC → Consultation → Validé
```

#### **3. Fonctionnalités requises**
- Génération automatique des affiches
- Blocage du workflow sans certificat d'affichage
- Interface de saisie des observations publiques
- Notifications automatiques de fin d'affichage

---

## Effort estimé

### **Développement**
- **Nouveaux modèles** : 2 jours
- **Modification workflow** : 2 jours
- **Vues et interfaces** : 2 jours
- **Rapports et documents** : 1 jour
- **Tests** : 1 jour

### **Total estimé** : 8 jours

---

## Suivi

### **Statut actuel**
- **État** : 🟡 En attente de développement
- **Priorité** : 🟡 Important (conformité réglementaire)
- **Assigné à** : Équipe développement + Expert urbanisme

### **Échéances proposées**
- **Développement** : 2 semaines
- **Tests et formation** : 1 semaine
- **Mise en production** : 3 semaines

---

*Fiche créée le 24 septembre 2024*