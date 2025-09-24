# 📋 MODULE MAIRIE_ETAT_CIVIL

## 🎯 DESCRIPTION

Le module **mairie_etat_civil** permet la gestion complète des services d'état civil selon la réglementation sénégalaise. Il couvre tous les actes d'état civil (naissances, mariages, décès) ainsi que la délivrance d'extraits et certificats.

## 🇸🇳 CONFORMITÉ RÉGLEMENTAIRE

- **Code de la Famille** sénégalais
- **Code de l'État Civil** 
- **Décrets d'application** sur l'état civil
- **Circulaires ministérielles**
- **Normes d'archivage** légales

## 🏗️ ARCHITECTURE

### 📊 Modèles de Données (10 modèles)

1. **etat_civil.acte** - Actes d'état civil principaux
2. **etat_civil.registre** - Registres annuels
3. **etat_civil.naissance** - Spécialisation naissances
4. **etat_civil.mariage** - Spécialisation mariages
5. **etat_civil.deces** - Spécialisation décès
6. **etat_civil.delivrance** - Délivrances d'actes
7. **etat_civil.mention** - Mentions marginales
8. **etat_civil.publication** - Publications de bans
9. **etat_civil.recherche** - Recherches dans registres
10. **etat_civil.statistique** - Statistiques démographiques

### 🎨 Interface Utilisateur

#### Vues Obligatoires (3 Kanban + Dashboard)
- **Vue Kanban Actes** - Groupement par type
- **Vue Kanban Délivrances** - Workflow de traitement
- **Vue Kanban Registres** - Gestion annuelle
- **Dashboard État Civil** - 6 KPI + 7 graphiques

## 🔐 SÉCURITÉ

### 👥 Groupes Utilisateurs (4 niveaux)
1. **État Civil / Utilisateur** - Consultation publique
2. **État Civil / Agent** - Saisie et traitement
3. **État Civil / Officier** - Validation et signatures
4. **État Civil / Responsable** - Administration complète

## 🔗 INTÉGRATIONS

- **mairie_citoyen** : Liens avec citoyens enregistrés
- **mairie_fiscalite** : Taxes sur délivrances
- **Système central** : Base nationale (future)

## 📋 WORKFLOW MÉTIER

### 🔄 Processus Principaux
- **Naissance** : Déclaration → Vérification → Enregistrement
- **Mariage** : Dossier → Publications → Célébration → Acte
- **Décès** : Déclaration → Certificat → Autorisation sépulture
- **Délivrance** : Demande → Recherche → Paiement → Édition

## 🚀 PHASES DE DÉVELOPPEMENT

- ✅ **Phase 1** : Spécification (TERMINÉE)
- 🔄 **Phase 2** : Modèles de données (À venir)
- 🔄 **Phase 3** : Interface utilisateur (À venir)
- 🔄 **Phase 4** : Tests et validation (À venir)
- 🔄 **Phase 5** : Wizards et rapports (À venir)

## 📊 ESTIMATION

**Temps de développement** : 12-15 jours  
**Complexité** : Moyenne à élevée  
**Priorité** : Haute (module fondamental)

## 🎯 OBJECTIFS

1. **Digitaliser** la gestion des actes d'état civil
2. **Respecter** la réglementation sénégalaise
3. **Faciliter** les démarches des citoyens
4. **Sécuriser** les registres et archives
5. **Optimiser** les processus administratifs

---

**📅 Créé le** : $(date)  
**👥 Équipe** : SAMA MAIRIE Development Team  
**📋 Méthodologie** : Spec-Driven Development  
**🎯 Statut** : ✅ **SPÉCIFICATION VALIDÉE**