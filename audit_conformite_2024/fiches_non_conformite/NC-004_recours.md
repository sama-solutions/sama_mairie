# 🚨 FICHE DE NON-CONFORMITÉ #NC-004

## Informations générales
- **Module**: mairie_urbanisme
- **Domaine**: Urbanisme - Recours administratifs
- **Date**: 24 septembre 2024
- **Auditeur**: Assistant IA Qodo
- **Criticité**: 🟡 Important

---

## Détails de la non-conformité

### **Exigence réglementaire**
Gestion des délais de recours administratifs contre les décisions d'urbanisme

### **Référence légale**
- **Code de l'Urbanisme Art. 52** - Délais de recours
- **Code de Procédure Administrative** - Recours gracieux et contentieux
- **Décret 2016-1456** - Procédures de recours

### **Fichier concerné**
- **Fichier principal**: models/urbanisme_autorisation.py
- **Fonctionnalité manquante**: Gestion automatique des délais de recours
- **Impact**: Suivi manuel des recours

---

## Description du problème

### **Situation actuelle**
Le système gère les autorisations avec :
- ✅ Génération automatique des autorisations
- ✅ Notification aux demandeurs
- ✅ Gestion des validités et expirations
- ❌ **Délais de recours non gérés automatiquement**

### **Exigence légale non respectée**
Selon le Code de l'Urbanisme Art. 52 :
- Délai de recours gracieux : 2 mois
- Délai de recours contentieux : 2 mois
- Calcul à partir de la notification
- Information obligatoire des délais

---

## Impact

### **Risque légal**
- ⚖️ **Juridique** : Recours tardifs non détectés
- 📋 **Administratif** : Défaut d'information des citoyens
- 🕐 **Procédural** : Délais non respectés

### **Risque opérationnel**
- 📊 **Suivi** : Gestion manuelle des recours
- 👥 **Citoyens** : Information incomplète sur leurs droits
- 🏛️ **Administration** : Charge de travail supplémentaire

---

## Recommandation

### **Solution technique proposée**

#### **1. Nouveau modèle de recours**
Créer un modèle urbanisme.recours avec :
- Types de recours (gracieux, contentieux)
- Calcul automatique des délais (2 mois)
- Suivi des états et décisions
- Notifications automatiques

#### **2. Calcul automatique des délais**
- Date limite = Date notification + 60 jours
- Alertes 15 jours avant expiration
- Marquage automatique "hors délai"

#### **3. Interface de gestion**
- Tableau de bord des recours
- Formulaires de saisie
- Rapports de suivi

---

## Effort estimé

### **Développement**
- **Nouveau modèle** : 1 jour
- **Calculs délais** : 1 jour
- **Interfaces** : 1 jour
- **Tests** : 0.5 jour

### **Total estimé** : 3.5 jours

---

## Suivi

### **Statut actuel**
- **État** : 🟡 En attente
- **Priorité** : 🟡 Important
- **Assigné à** : Équipe développement

### **Échéances** : 1 semaine

---

*Fiche créée le 24 septembre 2024*