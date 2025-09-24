# 📋 SPÉCIFICATION COMPLÈTE - MODULE MAIRIE_RESSOURCES_HUMAINES

## 🎯 INFORMATIONS GÉNÉRALES

**Module** : mairie_ressources_humaines  
**Version** : 1.0.0  
**Plateforme** : Odoo 18 Community Edition  
**Auteur** : SAMA MAIRIE Development Team  
**Date** : 2024  
**Statut** : Phase 1 - Spécification

---

## 🏛️ CONTEXTE ET OBJECTIFS

### 🎯 Objectif Principal
Développer un module complet de gestion des ressources humaines spécialement conçu pour les municipalités sénégalaises, intégrant les spécificités du statut de la fonction publique territoriale et les réglementations locales.

### 🇸🇳 Contexte Sénégalais
- **Statut** : Fonction publique territoriale sénégalaise
- **Réglementation** : Code du travail sénégalais et statuts municipaux
- **Grilles** : Grilles salariales de la fonction publique
- **Avantages** : Spécificités des collectivités locales
- **Formations** : Centre de perfectionnement des collectivités locales

### 🎯 Objectifs Spécifiques
1. **Gestion complète** du personnel municipal
2. **Conformité** réglementaire sénégalaise
3. **Automatisation** des processus RH
4. **Suivi** des carrières et formations
5. **Gestion** de la paie et avantages
6. **Évaluation** des performances
7. **Planification** des effectifs

---

## 🏗️ ARCHITECTURE FONCTIONNELLE

### 📊 Modules Principaux

#### 1. **GESTION DU PERSONNEL** 👥
- **Dossiers employés** complets
- **Statuts** et catégories
- **Affectations** et postes
- **Historique** professionnel

#### 2. **GESTION DES CARRIÈRES** 📈
- **Avancements** et promotions
- **Mutations** internes
- **Détachements** et mises à disposition
- **Retraites** et fins de carrière

#### 3. **GESTION DE LA PAIE** 💰
- **Bulletins** de paie
- **Grilles** salariales
- **Primes** et indemnités
- **Charges** sociales

#### 4. **TEMPS ET PRÉSENCE** ⏰
- **Pointage** et horaires
- **Congés** et absences
- **Heures supplémentaires**
- **Planning** de service

#### 5. **FORMATION ET DÉVELOPPEMENT** 🎓
- **Plans** de formation
- **Formations** continues
- **Évaluations** de compétences
- **Certifications**

#### 6. **ÉVALUATION ET PERFORMANCE** 📊
- **Entretiens** annuels
- **Objectifs** et résultats
- **Notation** administrative
- **Plans** d'amélioration

#### 7. **RECRUTEMENT** 🎯
- **Postes** à pourvoir
- **Candidatures**
- **Processus** de sélection
- **Intégration**

#### 8. **DISCIPLINE ET CONTENTIEUX** ⚖️
- **Sanctions** disciplinaires
- **Procédures** contentieuses
- **Commissions** disciplinaires
- **Recours**

---

## 📋 SPÉCIFICATIONS DÉTAILLÉES

### 👥 1. GESTION DU PERSONNEL

#### 📄 Dossier Employé
**Informations Personnelles :**
- État civil complet
- Adresse et contacts
- Situation familiale
- Personnes à contacter
- Pièces d'identité

**Informations Professionnelles :**
- Matricule unique
- Date d'entrée en service
- Statut (titulaire, contractuel, stagiaire)
- Catégorie (A, B, C, D)
- Grade et échelon
- Indice de traitement
- Poste occupé
- Service d'affectation

**Documents Administratifs :**
- Acte de nomination
- Contrat de travail
- Diplômes et certifications
- Certificats médicaux
- Casier judiciaire

#### 🏢 Structure Organisationnelle
**Services et Départements :**
- Hiérarchie administrative
- Organigramme dynamique
- Responsables de service
- Effectifs par service

**Postes de Travail :**
- Fiches de poste détaillées
- Compétences requises
- Missions et responsabilités
- Conditions d'exercice

### 📈 2. GESTION DES CARRIÈRES

#### 🎯 Avancements et Promotions
**Avancement d'Échelon :**
- Calcul automatique ancienneté
- Conditions réglementaires
- Propositions d'avancement
- Arrêtés d'avancement

**Promotion de Grade :**
- Conditions d'éligibilité
- Examens professionnels
- Concours internes
- Tableaux d'avancement

**Reclassements :**
- Changements de catégorie
- Intégrations directes
- Équivalences de diplômes
- Reconstitutions de carrière

#### 🔄 Mobilité
**Mutations Internes :**
- Demandes de mutation
- Affectations temporaires
- Permutations
- Mobilité géographique

**Détachements :**
- Détachements sortants
- Détachements entrants
- Mises à disposition
- Positions statutaires

### 💰 3. GESTION DE LA PAIE

#### 💵 Éléments de Rémunération
**Traitement de Base :**
- Grilles indiciaires
- Indices de traitement
- Calculs automatiques
- Évolutions réglementaires

**Primes et Indemnités :**
- Prime de fonction
- Indemnité de logement
- Prime de transport
- Indemnités spécifiques
- Heures supplémentaires

**Retenues et Charges :**
- Cotisations sociales
- Impôts sur le revenu
- Retenues diverses
- Avances et acomptes

#### 📊 Bulletins de Paie
**Génération Automatique :**
- Calculs conformes
- Édition mensuelle
- Historique complet
- Exports comptables

**Déclarations Sociales :**
- CNSS (Caisse Nationale de Sécurité Sociale)
- IPRES (Institution de Prévoyance Retraite du Sénégal)
- Déclarations fiscales
- Statistiques sociales

### ⏰ 4. TEMPS ET PRÉSENCE

#### 🕐 Gestion des Horaires
**Temps de Travail :**
- Horaires réglementaires
- Plannings de service
- Aménagements d'horaires
- Temps partiel

**Pointage :**
- Système de pointage
- Contrôle des présences
- Retards et absences
- Récupérations

#### 🏖️ Congés et Absences
**Types de Congés :**
- Congés annuels
- Congés de maladie
- Congés de maternité/paternité
- Congés sans solde
- Permissions exceptionnelles

**Gestion des Demandes :**
- Workflow de validation
- Planification des congés
- Remplacements
- Soldes de congés

### 🎓 5. FORMATION ET DÉVELOPPEMENT

#### 📚 Plans de Formation
**Besoins en Formation :**
- Identification des besoins
- Plans annuels
- Budgets formation
- Priorités stratégiques

**Catalogue de Formations :**
- Formations internes
- Formations externes
- E-learning
- Formations diplômantes

#### 🏆 Suivi des Compétences
**Référentiel de Compétences :**
- Compétences métier
- Compétences transversales
- Niveaux de maîtrise
- Évolutions requises

**Évaluations :**
- Tests de compétences
- Certifications
- Validations d'acquis
- Plans de développement

### 📊 6. ÉVALUATION ET PERFORMANCE

#### 📝 Entretiens d'Évaluation
**Entretiens Annuels :**
- Grilles d'évaluation
- Objectifs individuels
- Bilan de l'année
- Perspectives d'évolution

**Notation Administrative :**
- Critères d'évaluation
- Échelles de notation
- Recours et contestations
- Impact sur la carrière

#### 🎯 Gestion des Objectifs
**Fixation d'Objectifs :**
- Objectifs SMART
- Indicateurs de performance
- Suivi périodique
- Ajustements

**Tableaux de Bord :**
- Performance individuelle
- Performance collective
- Indicateurs RH
- Analyses prédictives

### 🎯 7. RECRUTEMENT

#### 📢 Gestion des Postes
**Postes Vacants :**
- Identification des besoins
- Fiches de poste
- Profils recherchés
- Budgets disponibles

**Processus de Recrutement :**
- Publication des postes
- Réception candidatures
- Présélection
- Entretiens et tests

#### 👤 Candidatures
**Gestion des Candidats :**
- Base de données candidats
- CV et lettres de motivation
- Évaluations
- Historique des candidatures

**Intégration :**
- Procédures d'accueil
- Formation d'intégration
- Période d'essai
- Suivi d'intégration

### ⚖️ 8. DISCIPLINE ET CONTENTIEUX

#### 📋 Procédures Disciplinaires
**Types de Sanctions :**
- Avertissement
- Blâme
- Exclusion temporaire
- Révocation

**Processus :**
- Instruction disciplinaire
- Commissions disciplinaires
- Droits de la défense
- Notifications

#### 🏛️ Contentieux
**Recours Administratifs :**
- Recours gracieux
- Recours hiérarchiques
- Médiations
- Arbitrages

**Suivi Juridique :**
- Dossiers contentieux
- Procédures judiciaires
- Jurisprudence
- Conseils juridiques

---

## 🔧 SPÉCIFICATIONS TECHNIQUES

### 🏗️ Architecture du Module

#### 📊 Modèles de Données Principaux

**1. hr.employee.municipal** (Employé Municipal)
- Hérite de hr.employee
- Champs spécifiques municipalité
- Statut fonction publique
- Grille salariale

**2. hr.grade** (Grade)
- Catégories A, B, C, D
- Échelons par grade
- Indices de traitement
- Conditions d'accès

**3. hr.career** (Carrière)
- Historique des postes
- Avancements
- Promotions
- Mutations

**4. hr.payroll.municipal** (Paie Municipale)
- Éléments de paie
- Calculs spécifiques
- Charges sociales
- Déclarations

**5. hr.training.plan** (Plan de Formation)
- Besoins formation
- Programmes
- Budgets
- Évaluations

**6. hr.evaluation** (Évaluation)
- Entretiens annuels
- Objectifs
- Notations
- Commentaires

**7. hr.recruitment.municipal** (Recrutement)
- Postes à pourvoir
- Candidatures
- Processus sélection
- Intégrations

**8. hr.discipline** (Discipline)
- Sanctions
- Procédures
- Commissions
- Recours

#### 🔗 Intégrations

**Modules Odoo Standard :**
- hr (Ressources Humaines)
- hr_payroll (Paie)
- hr_holidays (Congés)
- hr_attendance (Présence)
- hr_recruitment (Recrutement)

**Modules SAMA MAIRIE :**
- mairie_citoyen (Données citoyens)
- mairie_fiscalite (Comptabilité)
- mairie_etat_civil (État civil employés)

**Systèmes Externes :**
- CNSS (Sécurité Sociale)
- IPRES (Retraite)
- Direction Générale des Impôts
- Trésor Public

### 🎨 Interface Utilisateur

#### 📱 Vues Principales

**1. Dashboard RH**
- Effectifs par service
- Indicateurs clés
- Alertes et notifications
- Graphiques de performance

**2. Dossier Employé**
- Fiche complète
- Onglets thématiques
- Documents joints
- Historique

**3. Gestion de la Paie**
- Bulletins de paie
- Éléments variables
- Simulations
- Éditions

**4. Planning et Présence**
- Calendriers
- Pointages
- Congés
- Remplacements

**5. Formation**
- Catalogues
- Inscriptions
- Évaluations
- Certifications

#### 🧙‍♂️ Assistants (Wizards)

**1. Assistant Recrutement**
- Création de poste
- Processus de sélection
- Intégration

**2. Assistant Avancement**
- Calcul ancienneté
- Propositions
- Arrêtés

**3. Assistant Paie**
- Éléments variables
- Calculs
- Éditions

**4. Assistant Formation**
- Plans de formation
- Inscriptions
- Évaluations

**5. Assistant Évaluation**
- Entretiens annuels
- Objectifs
- Notations

### 📊 Rapports et Analyses

#### 📈 Tableaux de Bord

**1. Dashboard Direction**
- Effectifs globaux
- Masse salariale
- Indicateurs performance
- Alertes stratégiques

**2. Dashboard RH**
- Gestion quotidienne
- Tâches en cours
- Échéances importantes
- Statistiques détaillées

**3. Dashboard Manager**
- Équipe sous responsabilité
- Évaluations
- Formations
- Objectifs

#### 📋 Rapports Standards

**1. Rapports Réglementaires**
- Bilan social annuel
- Déclarations CNSS
- Statistiques emploi
- Rapports formation

**2. Rapports de Gestion**
- Effectifs par service
- Évolution masse salariale
- Absentéisme
- Turnover

**3. Rapports Individuels**
- Bulletins de paie
- Certificats de travail
- Attestations diverses
- Historiques carrière

### 🔐 Sécurité et Droits d'Accès

#### 👥 Groupes d'Utilisateurs

**1. DRH (Directeur RH)**
- Accès complet
- Validation finale
- Rapports stratégiques
- Configuration

**2. Gestionnaire RH**
- Gestion quotidienne
- Saisies et modifications
- Rapports opérationnels
- Suivi dossiers

**3. Manager/Chef de Service**
- Équipe sous responsabilité
- Évaluations
- Demandes congés
- Objectifs

**4. Employé**
- Dossier personnel
- Demandes
- Consultations
- Auto-évaluations

**5. Comptable/Paie**
- Éléments de paie
- Bulletins
- Déclarations
- Charges sociales

#### 🔒 Règles de Sécurité

**Confidentialité :**
- Données personnelles protégées
- Accès selon profil
- Traçabilité des actions
- Chiffrement sensible

**Conformité RGPD :**
- Consentements
- Droits des personnes
- Durées de conservation
- Sécurité des données

---

## 🇸🇳 CONFORMITÉ RÉGLEMENTAIRE SÉNÉGALAISE

### 📜 Textes de Référence

#### 🏛️ Fonction Publique Territoriale
- **Loi 96-07** du 22 mars 1996 portant transfert de compétences
- **Décret 96-1134** du 27 décembre 1996 portant statut du personnel
- **Code des collectivités locales**
- **Statuts particuliers** des corps de métiers

#### 💼 Droit du Travail
- **Code du travail** sénégalais
- **Convention collective** des collectivités locales
- **Réglementations CNSS**
- **Dispositions IPRES**

### 📊 Grilles et Barèmes

#### 💰 Grilles Salariales
**Catégorie A :**
- Indices 350 à 1000
- Échelons 1 à 7
- Durées d'avancement
- Bonifications

**Catégorie B :**
- Indices 300 à 600
- Échelons 1 à 6
- Conditions promotion
- Passerelles

**Catégorie C :**
- Indices 250 à 450
- Échelons 1 à 5
- Formations requises
- Évolutions

**Catégorie D :**
- Indices 200 à 350
- Échelons 1 à 4
- Conditions d'accès
- Améliorations

#### 🎁 Primes et Indemnités
**Primes Obligatoires :**
- Prime de fonction (10-25% traitement)
- Indemnité de logement (selon zone)
- Prime de transport (forfaitaire)
- Indemnité de sujétion (selon poste)

**Primes Facultatives :**
- Prime de rendement
- Prime de risque
- Indemnités spéciales
- Gratifications

### ⏰ Temps de Travail

#### 🕐 Durées Légales
- **40 heures** par semaine
- **8 heures** par jour maximum
- **Repos hebdomadaire** obligatoire
- **Heures supplémentaires** limitées

#### 🏖️ Congés Réglementaires
- **Congés annuels** : 2,5 jours par mois
- **Congés de maladie** : selon ancienneté
- **Congés de maternité** : 14 semaines
- **Congés exceptionnels** : événements familiaux

---

## 🎯 FONCTIONNALITÉS AVANCÉES

### 🤖 Automatisations

#### ⚡ Processus Automatisés
**Calculs de Paie :**
- Traitement automatique
- Primes calculées
- Charges déduites
- Bulletins générés

**Avancements :**
- Détection automatique éligibilité
- Propositions générées
- Notifications envoyées
- Arrêtés préparés

**Congés :**
- Soldes calculés
- Droits acquis
- Planifications optimisées
- Remplacements suggérés

#### 📧 Notifications
**Alertes Automatiques :**
- Fins de contrat
- Échéances formation
- Entretiens d'évaluation
- Renouvellements

**Rappels :**
- Tâches en retard
- Validations en attente
- Documents manquants
- Échéances importantes

### 📊 Analytics et BI

#### 📈 Indicateurs Clés (KPI)
**Effectifs :**
- Évolution des effectifs
- Répartition par service
- Pyramide des âges
- Turnover

**Performance :**
- Taux d'absentéisme
- Productivité
- Satisfaction employés
- Coûts RH

**Formation :**
- Heures de formation
- Taux de participation
- ROI formation
- Compétences acquises

#### 🔮 Analyses Prédictives
**Prévisions :**
- Départs en retraite
- Besoins en recrutement
- Évolution masse salariale
- Risques sociaux

**Optimisations :**
- Planification effectifs
- Budgets formation
- Organisations optimales
- Carrières individuelles

### 📱 Mobilité

#### 📲 Application Mobile
**Fonctionnalités Employés :**
- Consultation dossier
- Demandes congés
- Pointage mobile
- Notifications

**Fonctionnalités Managers :**
- Validation demandes
- Suivi équipe
- Évaluations
- Rapports

#### 🌐 Portail Web
**Self-Service Employé :**
- Mise à jour données
- Téléchargement documents
- Formations en ligne
- Communications

**Interface Manager :**
- Gestion équipe
- Tableaux de bord
- Rapports personnalisés
- Outils de pilotage

---

## 🚀 PLAN DE DÉVELOPPEMENT

### 📅 Phases de Développement

#### 🏗️ Phase 1 : Fondations (4 semaines)
**Semaine 1-2 : Modèles de Base**
- Employé municipal
- Grades et échelons
- Structure organisationnelle
- Postes de travail

**Semaine 3-4 : Gestion Carrière**
- Historique professionnel
- Avancements
- Mutations
- Positions statutaires

#### 💰 Phase 2 : Paie et Temps (4 semaines)
**Semaine 5-6 : Paie Municipale**
- Grilles salariales
- Éléments de paie
- Calculs automatiques
- Bulletins

**Semaine 7-8 : Temps et Présence**
- Pointage
- Congés et absences
- Plannings
- Heures supplémentaires

#### 🎓 Phase 3 : Formation et Évaluation (3 semaines)
**Semaine 9-10 : Formation**
- Plans de formation
- Catalogues
- Inscriptions
- Évaluations

**Semaine 11 : Évaluation Performance**
- Entretiens annuels
- Objectifs
- Notations
- Tableaux de bord

#### 🎯 Phase 4 : Recrutement et Discipline (3 semaines)
**Semaine 12-13 : Recrutement**
- Postes vacants
- Candidatures
- Processus sélection
- Intégration

**Semaine 14 : Discipline**
- Sanctions
- Procédures
- Commissions
- Recours

#### 🎨 Phase 5 : Interface et Rapports (2 semaines)
**Semaine 15 : Interface Utilisateur**
- Dashboards
- Vues optimisées
- Assistants
- Navigation

**Semaine 16 : Rapports et Analytics**
- Rapports standards
- Analyses
- Exports
- Intégrations

### 🎯 Livrables par Phase

#### 📦 Phase 1 - Fondations
- ✅ 4 modèles de base
- ✅ Vues CRUD complètes
- ✅ Règles de sécurité
- ✅ Tests unitaires

#### 📦 Phase 2 - Paie et Temps
- ✅ Module paie intégré
- ✅ Gestion temps complet
- ✅ Calculs automatisés
- ✅ Interfaces utilisateur

#### 📦 Phase 3 - Formation et Évaluation
- ✅ Système formation
- ✅ Évaluations performance
- ✅ Workflows validation
- ✅ Rapports spécialisés

#### 📦 Phase 4 - Recrutement et Discipline
- ✅ Processus recrutement
- ✅ Gestion discipline
- ✅ Workflows complets
- ✅ Conformité légale

#### 📦 Phase 5 - Interface et Rapports
- ✅ Interface moderne
- ✅ Rapports complets
- ✅ Analytics avancés
- ✅ Documentation utilisateur

---

## 📊 MÉTRIQUES ET INDICATEURS

### 🎯 Objectifs de Performance

#### ⚡ Performance Technique
- **Temps de réponse** < 2 secondes
- **Disponibilité** > 99.5%
- **Capacité** 1000+ employés
- **Concurrent** 100+ utilisateurs

#### 📈 Indicateurs Fonctionnels
- **Automatisation** 80% des processus
- **Réduction erreurs** 90%
- **Gain de temps** 60%
- **Satisfaction utilisateur** > 85%

### 📊 Métriques de Développement

#### 🏗️ Complexité Estimée
- **Modèles** : 15-20 modèles
- **Vues** : 50+ vues XML
- **Rapports** : 20+ rapports
- **Assistants** : 10+ wizards
- **Tests** : 200+ tests

#### ⏱️ Effort Estimé
- **Développement** : 16 semaines
- **Tests** : 4 semaines
- **Documentation** : 2 semaines
- **Déploiement** : 2 semaines
- **Total** : 24 semaines

---

## 🎊 VALEUR AJOUTÉE

### 🏆 Bénéfices pour les Municipalités

#### 💼 Gestion Optimisée
- **Centralisation** des données RH
- **Automatisation** des processus
- **Conformité** réglementaire
- **Traçabilité** complète

#### 💰 Économies Réalisées
- **Réduction** temps de traitement
- **Élimination** erreurs de paie
- **Optimisation** des effectifs
- **Diminution** coûts administratifs

#### 📈 Amélioration Performance
- **Suivi** objectifs individuels
- **Développement** compétences
- **Motivation** des équipes
- **Qualité** du service public

### 🌟 Innovation et Modernité

#### 🚀 Technologies Avancées
- **Intelligence artificielle** pour prédictions
- **Analytics** avancés
- **Mobilité** complète
- **Intégrations** modernes

#### 🎯 Approche Centrée Utilisateur
- **Interface** intuitive
- **Workflows** optimisés
- **Self-service** employé
- **Expérience** utilisateur

---

## 🎯 CONCLUSION

Le module **mairie_ressources_humaines** représente une solution complète et moderne pour la gestion des ressources humaines dans les municipalités sénégalaises. 

### 🏆 Points Forts
- **Conformité** totale à la réglementation sénégalaise
- **Intégration** parfaite avec l'écosystème SAMA MAIRIE
- **Automatisation** poussée des processus
- **Interface** moderne et intuitive
- **Évolutivité** et extensibilité

### 🚀 Impact Attendu
- **Modernisation** de la gestion RH municipale
- **Amélioration** de l'efficacité administrative
- **Professionnalisation** des pratiques RH
- **Satisfaction** accrue des employés
- **Conformité** réglementaire assurée

### 🎯 Prochaines Étapes
1. **Validation** de la spécification
2. **Planification** détaillée du développement
3. **Constitution** de l'équipe projet
4. **Lancement** de la Phase 1

**🇸🇳 Pour des municipalités sénégalaises modernes et efficaces ! 🇸🇳**

---

**📅 Document créé le** : 2024  
**👥 Équipe** : SAMA MAIRIE Development Team  
**📋 Méthodologie** : Spec-Driven Development  
**🎯 Statut** : ✅ **SPÉCIFICATION COMPLÈTE - PRÊTE POUR DÉVELOPPEMENT**