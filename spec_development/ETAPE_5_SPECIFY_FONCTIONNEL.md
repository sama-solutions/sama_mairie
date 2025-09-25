# 📝 ÉTAPE 5 : SPÉCIFICATION FONCTIONNELLE

## 📋 **COMMANDE SPECIFY : `/specify`**

**Objectif** : Créer la spécification fonctionnelle complète du module mairie_ressources_humaines_plus basée sur l'extension des modules Odoo HR.

**Commande** : `/specify mairie_ressources_humaines_plus`

---

## 🎯 **SPÉCIFICATION FONCTIONNELLE COMPLÈTE**

### **Module** : mairie_ressources_humaines_plus
### **Version** : 18.0.1.0.0
### **Type** : Extension des modules Odoo HR pour les municipalités sénégalaises

---

## 📋 **VUE D'ENSEMBLE**

### **Objectif Principal**
Étendre les modules Odoo HR (hr, hr_attendance, hr_holidays, hr_expense) pour répondre aux besoins spécifiques de la gestion des ressources humaines dans les municipalités sénégalaises, en intégrant les spécificités de la fonction publique locale.

### **Modules Odoo Étendus**
- **hr** : Gestion des employés et structure hiérarchique
- **hr_attendance** : Pointage et gestion de la présence
- **hr_holidays** : Gestion des congés et absences
- **hr_expense** : Gestion des notes de frais

### **Intégration SAMA MAIRIE**
- **mairie_citoyen** : Lien avec le registre des citoyens
- **Modules futurs** : Préparation pour intégration avec autres modules municipaux

---

## 👥 **UTILISATEURS CIBLES**

### **Utilisateurs Principaux**

#### **1. Responsable RH Municipal**
- **Rôle** : Gestion complète des ressources humaines
- **Besoins** :
  - Vue d'ensemble de tous les employés municipaux
  - Gestion des carrières et avancements
  - Planification des formations obligatoires
  - Suivi des évaluations annuelles
  - Rapports RH pour la hiérarchie

#### **2. Agent RH**
- **Rôle** : Gestion quotidienne des dossiers employés
- **Besoins** :
  - Saisie et mise à jour des dossiers employés
  - Traitement des demandes de congés
  - Gestion du pointage et des absences
  - Préparation des documents administratifs

#### **3. Chef de Service**
- **Rôle** : Gestion de son équipe
- **Besoins** :
  - Vue sur les employés de son service
  - Validation des demandes de congés
  - Suivi de la présence de son équipe
  - Évaluation de ses collaborateurs

#### **4. Employé Municipal**
- **Rôle** : Consultation de ses informations personnelles
- **Besoins** :
  - Consultation de sa fiche employé
  - Demande de congés
  - Consultation de ses formations
  - Accès à ses évaluations

#### **5. Maire/Adjoint**
- **Rôle** : Pilotage stratégique RH
- **Besoins** :
  - Tableaux de bord RH
  - Indicateurs de performance
  - Rapports d'activité
  - Vue d'ensemble des effectifs

---

## 🎯 **FONCTIONNALITÉS DÉTAILLÉES**

### **1. GESTION DES EMPLOYÉS MUNICIPAUX**

#### **1.1 Fiche Employé Étendue**

**Base Odoo Réutilisée** :
- Informations personnelles (nom, prénom, date naissance, etc.)
- Coordonnées (adresse, téléphone, email)
- Photo et documents
- Structure hiérarchique (manager, département)

**Extensions SAMA Ajoutées** :

##### **Identité Civile Sénégalaise**
- **Numéro CNI** : Carte Nationale d'Identité (format 13 chiffres)
- **Lieu de délivrance CNI** : Préfecture/Sous-préfecture
- **Date de délivrance CNI** : Date d'émission
- **Date d'expiration CNI** : Date d'expiration avec alerte
- **Validation** : Contrôle du format CNI sénégalais

##### **Fonction Publique Sénégalaise**
- **Matricule Fonction Publique** : Matricule officiel unique
- **Catégorie FP** : A (Cadres sup.), B (Cadres moy.), C (Agents exec.)
- **Grade** : Grade dans la fonction publique
- **Échelon** : Échelon dans le grade (1-10)
- **Indice de rémunération** : Calculé automatiquement selon grille officielle
- **Corps d'appartenance** : Corps de la fonction publique
- **Date de titularisation** : Date d'entrée dans la FP
- **Numéro de décision** : Référence acte de nomination

##### **Intégration SAMA MAIRIE**
- **Lien Citoyen SAMA** : Connexion avec mairie_citoyen
- **Identifiant Unique SAMA** : Récupération automatique
- **Synchronisation** : Mise à jour automatique des données

#### **1.2 Calculs Automatiques**

##### **Indice de Rémunération**
```
Grille Officielle Fonction Publique Sénégalaise :
- Catégorie A : Échelon 1-10 → Indices 800-1250
- Catégorie B : Échelon 1-10 → Indices 600-1050  
- Catégorie C : Échelon 1-10 → Indices 400-850
```

##### **Ancienneté**
- Calcul automatique depuis la date de titularisation
- Affichage en années et mois
- Utilisation pour les avancements

##### **Indicateurs de Performance**
- Nombre de formations suivies
- Note de la dernière évaluation
- Taux de présence
- Nombre de retards

#### **1.3 Actions Métier**

##### **Gestion de Carrière**
- **Avancement d'échelon** : Action automatisée avec validation
- **Changement de grade** : Workflow avec justification
- **Mutation interne** : Changement de service/département
- **Historique carrière** : Traçabilité complète

##### **Documents Administratifs**
- **Génération automatique** : Attestations, certificats
- **Templates personnalisables** : Selon besoins municipaux
- **Signature électronique** : Validation hiérarchique
- **Archivage numérique** : Stockage sécurisé

---

### **2. FORMATIONS MUNICIPALES**

#### **2.1 Nouveau Modèle : hr.formation.municipale**

##### **Informations de Base**
- **Nom de la formation** : Titre complet
- **Type de formation** : Obligatoire, Continue, Spécialisation, Recyclage
- **Date de formation** : Date de réalisation
- **Durée en heures** : Durée totale
- **Organisme formateur** : Prestataire ou interne

##### **Suivi et Validation**
- **État** : Planifiée, En cours, Terminée, Annulée
- **Certificat obtenu** : Validation réussite
- **Notes et observations** : Commentaires libres
- **Pièces jointes** : Certificats, supports

#### **2.2 Formations Obligatoires**

##### **Formations à l'Embauche**
1. **Accueil et service citoyen** (16h)
   - Relation avec les citoyens
   - Procédures d'accueil
   - Gestion des réclamations

2. **Procédures administratives** (24h)
   - Circuits administratifs
   - Réglementation municipale
   - Outils informatiques

##### **Formations Périodiques**
1. **Éthique et déontologie** (8h/an)
   - Code de déontologie
   - Prévention corruption
   - Conflits d'intérêts

2. **Sécurité au travail** (4h/an)
   - Règles de sécurité
   - Gestes de premiers secours
   - Équipements de protection

#### **2.3 Planification et Suivi**

##### **Planification Automatique**
- **Détection besoins** : Formations obligatoires manquantes
- **Alertes automatiques** : Échéances de recyclage
- **Planification annuelle** : Programme de formation
- **Budget formation** : Suivi des coûts

##### **Rapports de Formation**
- **Taux de formation** par service
- **Conformité réglementaire** : Formations obligatoires
- **Efficacité formation** : Évaluations post-formation
- **Coûts formation** : Analyse budgétaire

---

### **3. ÉVALUATIONS MUNICIPALES**

#### **3.1 Nouveau Modèle : hr.evaluation.municipale**

##### **Informations de Base**
- **Référence évaluation** : Numérotation automatique
- **Employé évalué** : Lien vers hr.employee
- **Évaluateur** : Manager ou RH
- **Période évaluée** : Début et fin de période
- **Date d'évaluation** : Date de réalisation

##### **Critères d'Évaluation Fonction Publique**
1. **Compétence technique** (1-5)
   - Maîtrise du poste
   - Qualité du travail
   - Respect des procédures

2. **Qualité du travail** (1-5)
   - Précision et rigueur
   - Respect des délais
   - Initiative et créativité

3. **Ponctualité** (1-5)
   - Respect horaires
   - Assiduité
   - Disponibilité

4. **Esprit d'initiative** (1-5)
   - Proactivité
   - Propositions d'amélioration
   - Adaptabilité

##### **Calculs Automatiques**
- **Note globale sur 20** : Moyenne pondérée des critères
- **Appréciation automatique** : Selon la note obtenue
- **Comparaison historique** : Évolution des performances

#### **3.2 Workflow d'Évaluation**

##### **Planification**
- **Évaluations annuelles** : Programmation automatique
- **Première évaluation** : 6 mois après embauche
- **Évaluations exceptionnelles** : À la demande
- **Rappels automatiques** : Alertes échéances

##### **Processus de Validation**
1. **Préparation** : Auto-évaluation employé (optionnel)
2. **Évaluation** : Entretien avec évaluateur
3. **Validation** : Signature des deux parties
4. **Archivage** : Stockage dans le dossier employé

#### **3.3 Exploitation des Évaluations**

##### **Suivi Individuel**
- **Historique évaluations** : Évolution dans le temps
- **Plans d'amélioration** : Actions correctives
- **Formations recommandées** : Selon points faibles
- **Objectifs futurs** : Définition d'objectifs

##### **Analyses Collectives**
- **Performance par service** : Comparaisons
- **Identification talents** : Hauts potentiels
- **Besoins formation** : Analyse des lacunes
- **Politique RH** : Aide à la décision

---

### **4. POINTAGE ET PRÉSENCE MUNICIPALE**

#### **4.1 Extensions du Pointage Odoo**

##### **Base Odoo Conservée**
- Pointage entrée/sortie
- Calcul heures travaillées
- Heures supplémentaires
- Rapports de présence

##### **Extensions Municipales**
- **Justificatif de retard** : Saisie motif
- **Retard justifié** : Validation hiérarchique
- **Type de pointage** : Normal, Mission, Formation
- **Lieu de mission** : Si applicable

#### **4.2 Règles Fonction Publique**

##### **Horaires Officiels**
- **Horaire standard** : 8h00-16h00 (8h/jour)
- **Pause déjeuner** : 12h00-13h00
- **Horaires flexibles** : Selon services
- **Travail de nuit** : Règles spécifiques

##### **Gestion des Retards**
- **Seuil de tolérance** : 15 minutes
- **Retard significatif** : > 15 minutes
- **Justification obligatoire** : > 30 minutes
- **Sanctions progressives** : Selon règlement

#### **4.3 Rapports de Présence**

##### **Rapports Individuels**
- **Fiche de présence mensuelle** : Détail par jour
- **Taux de ponctualité** : Pourcentage retards
- **Heures supplémentaires** : Récapitulatif
- **Absences justifiées** : Congés, missions

##### **Rapports Collectifs**
- **Présence par service** : Comparaisons
- **Taux d'absentéisme** : Indicateurs globaux
- **Coûts heures sup** : Impact budgétaire
- **Planification effectifs** : Aide à la décision

---

### **5. GESTION DES CONGÉS FONCTION PUBLIQUE**

#### **5.1 Extensions Types de Congés**

##### **Base Odoo Conservée**
- Workflow de demande/validation
- Calcul des soldes
- Calendrier des congés
- Rapports automatiques

##### **Types Congés Fonction Publique Ajoutés**

###### **Congé de Maternité (FP)**
- **Durée** : 14 semaines (98 jours)
- **Conditions** : Certificat médical
- **Pièces** : Déclaration grossesse, certificat
- **Rémunération** : 100% traitement

###### **Congé de Paternité (FP)**
- **Durée** : 10 jours ouvrables
- **Conditions** : Naissance enfant
- **Pièces** : Acte naissance, certificat médical
- **Délai** : Dans les 2 mois suivant naissance

###### **Congé de Pèlerinage**
- **Durée** : 30 jours maximum
- **Fréquence** : Une fois dans la carrière
- **Conditions** : 10 ans ancienneté minimum
- **Pièces** : Attestation organisme, justificatif ancienneté

###### **Permission d'Absence**
- **Durée** : 2-4 heures
- **Motifs** : Urgence familiale, démarches administratives
- **Validation** : Chef de service
- **Récupération** : Possible selon règlement

#### **5.2 Workflow Spécialisé**

##### **Demande de Congé**
1. **Saisie employé** : Via interface ou portail
2. **Vérification automatique** : Soldes, conditions
3. **Validation hiérarchique** : Chef service → RH
4. **Notification** : Confirmation automatique

##### **Gestion des Remplacements**
- **Identification remplaçant** : Automatique ou manuel
- **Transfert dossiers** : Procédures définies
- **Suivi charge travail** : Répartition équitable
- **Retour de congé** : Réintégration facilitée

---

### **6. TABLEAUX DE BORD ET RAPPORTS**

#### **6.1 Dashboard RH Municipal**

##### **Indicateurs Clés (KPI)**
- **Effectifs totaux** : Par service, catégorie, grade
- **Taux d'absentéisme** : Mensuel et annuel
- **Formations réalisées** : Conformité réglementaire
- **Évaluations en cours** : Suivi échéances
- **Budget RH** : Consommation vs prévisionnel

##### **Graphiques Interactifs**
- **Pyramide des âges** : Répartition par tranche
- **Répartition par grade** : Évolution dans le temps
- **Taux de formation** : Par service et type
- **Performance globale** : Notes évaluations
- **Évolution effectifs** : Recrutements/départs

#### **6.2 Rapports Automatiques**

##### **Rapports Mensuels**
- **Rapport de présence** : Synthèse mensuelle
- **Suivi formations** : Réalisées et planifiées
- **Indicateurs RH** : Tableaux de bord
- **Alertes** : Échéances et non-conformités

##### **Rapports Annuels**
- **Bilan social** : Indicateurs sociaux
- **Plan de formation** : Bilan et perspectives
- **Évaluations annuelles** : Synthèse globale
- **Évolution carrières** : Avancements et mutations

#### **6.3 Exports et Intégrations**

##### **Formats d'Export**
- **Excel** : Données détaillées
- **PDF** : Rapports formatés
- **CSV** : Données brutes
- **XML** : Échanges avec autres systèmes

##### **Intégrations Externes**
- **Système paie** : Export données RH
- **Ministère Fonction Publique** : Déclarations
- **Organismes formation** : Planification
- **Audit interne** : Données de contrôle

---

## 🔐 **SÉCURITÉ ET DROITS D'ACCÈS**

### **Groupes de Sécurité**

#### **1. RH Manager (Responsable RH)**
- **Accès complet** : Tous les employés et fonctionnalités
- **Gestion carrières** : Avancements, mutations
- **Rapports stratégiques** : Tous les indicateurs
- **Configuration** : Paramètres du module

#### **2. RH User (Agent RH)**
- **Gestion employés** : Création, modification
- **Traitement demandes** : Congés, formations
- **Rapports opérationnels** : Suivi quotidien
- **Pas de suppression** : Protection des données

#### **3. Manager (Chef de Service)**
- **Équipe uniquement** : Employés de son service
- **Validation congés** : Son équipe
- **Évaluations** : Ses collaborateurs
- **Rapports service** : Indicateurs de son service

#### **4. Employee (Employé)**
- **Données personnelles** : Consultation uniquement
- **Demandes** : Congés, formations
- **Historique personnel** : Évaluations, formations
- **Pas d'accès autres** : Confidentialité

### **Règles de Sécurité**

#### **Protection des Données**
- **Chiffrement** : Données sensibles chiffrées
- **Audit trail** : Traçabilité des modifications
- **Sauvegarde** : Automatique et sécurisée
- **Archivage** : Selon réglementation

#### **Contrôles d'Accès**
- **Authentification forte** : Mots de passe complexes
- **Sessions limitées** : Timeout automatique
- **Logs d'accès** : Surveillance des connexions
- **Droits minimaux** : Principe du moindre privilège

---

## 📱 **INTERFACES UTILISATEUR**

### **Vues Kanban Obligatoires**

#### **1. Employés par Statut**
- **Colonnes** : Actif, En congé, En formation, Inactif
- **Cartes** : Photo, nom, service, grade
- **Actions rapides** : Évaluation, formation, congé
- **Filtres** : Service, catégorie, ancienneté

#### **2. Formations par État**
- **Colonnes** : Planifiée, En cours, Terminée, Annulée
- **Cartes** : Nom formation, employé, date, durée
- **Actions** : Validation, report, annulation
- **Indicateurs** : Obligatoire, certifiante

#### **3. Évaluations par Période**
- **Colonnes** : À planifier, En cours, Terminée, En retard
- **Cartes** : Employé, évaluateur, période, note
- **Actions** : Programmer, réaliser, valider
- **Alertes** : Échéances dépassées

### **Dashboards Interactifs**

#### **Dashboard Principal RH**
- **Widgets KPI** : Effectifs, présence, formations
- **Graphiques** : Évolutions temporelles
- **Alertes** : Échéances et non-conformités
- **Actions rapides** : Accès fonctions principales

#### **Dashboard Manager**
- **Vue équipe** : Employés du service
- **Indicateurs service** : Performance, présence
- **Demandes en attente** : Congés à valider
- **Planning** : Congés et formations équipe

### **Charts d'Analyse**

#### **Analyses RH**
- **Pyramide des âges** : Répartition démographique
- **Évolution effectifs** : Tendances temporelles
- **Performance formations** : Taux de réussite
- **Coûts RH** : Analyse budgétaire

#### **Analyses Opérationnelles**
- **Présence par service** : Comparaisons
- **Répartition congés** : Types et périodes
- **Charge formation** : Planification ressources
- **Évaluations** : Distribution des notes

---

## 🔗 **INTÉGRATIONS**

### **Modules SAMA MAIRIE**

#### **mairie_citoyen (Obligatoire)**
- **Lien employé-citoyen** : Connexion bidirectionnelle
- **Synchronisation données** : Automatique
- **Identifiant unique** : Récupération SAMA
- **Cohérence données** : Validation croisée

#### **Modules Futurs**
- **mairie_fiscalite** : Calcul charges sociales
- **mairie_services_citoyens** : Portail employé
- **mairie_gestion_interne** : Projets et missions
- **mairie_contrats** : Contrats de travail

### **Systèmes Externes**

#### **Système de Paie**
- **Export données** : Éléments variables
- **Import résultats** : Bulletins de paie
- **Synchronisation** : Automatique ou manuelle
- **Contrôles cohérence** : Validation données

#### **Ministère Fonction Publique**
- **Déclarations obligatoires** : Effectifs, mouvements
- **Formats officiels** : Respect standards
- **Transmission sécurisée** : Protocoles officiels
- **Accusés réception** : Suivi envois

---

## 📊 **MÉTRIQUES ET PERFORMANCE**

### **Indicateurs de Performance**

#### **Efficacité RH**
- **Temps traitement dossier** : < 2 jours
- **Taux erreur saisie** : < 1%
- **Délai réponse demande** : < 24h
- **Satisfaction utilisateur** : > 4/5

#### **Conformité Réglementaire**
- **Formations obligatoires** : 100% réalisées
- **Évaluations annuelles** : 100% dans les délais
- **Déclarations officielles** : 100% dans les délais
- **Audit conformité** : 0 non-conformité majeure

### **Performance Technique**

#### **Temps de Réponse**
- **Affichage liste employés** : < 2 secondes
- **Génération rapport** : < 10 secondes
- **Calcul automatique** : < 1 seconde
- **Export données** : < 30 secondes

#### **Disponibilité**
- **Disponibilité système** : > 99%
- **Temps récupération** : < 1 heure
- **Sauvegarde** : Quotidienne automatique
- **Tests restauration** : Mensuels

---

## 🎯 **CRITÈRES D'ACCEPTATION**

### **Fonctionnels**

#### **Gestion Employés**
- ✅ Création employé avec données FP complètes
- ✅ Calcul automatique indice rémunération
- ✅ Lien avec mairie_citoyen fonctionnel
- ✅ Validation contraintes (matricule unique, CNI)
- ✅ Actions carrière (avancement, mutation)

#### **Formations**
- ✅ Planification formations obligatoires
- ✅ Suivi réalisation et certification
- ✅ Alertes échéances et non-conformités
- ✅ Rapports conformité réglementaire
- ✅ Intégration planning employé

#### **Évaluations**
- ✅ Workflow évaluation complet
- ✅ Calcul note globale automatique
- ✅ Historique et évolution performance
- ✅ Plans amélioration et objectifs
- ✅ Rapports synthèse par service

#### **Pointage et Congés**
- ✅ Extensions pointage fonctionnelles
- ✅ Types congés FP créés et opérationnels
- ✅ Workflow validation hiérarchique
- ✅ Calculs soldes et reports
- ✅ Rapports présence et absences

### **Techniques**

#### **Performance**
- ✅ Temps réponse < 2 secondes
- ✅ Pas de dégradation vs Odoo standard
- ✅ Gestion 1000+ employés sans ralentissement
- ✅ Exports rapides (< 30 secondes)

#### **Sécurité**
- ✅ Droits d'accès configurés et testés
- ✅ Audit trail fonctionnel
- ✅ Chiffrement données sensibles
- ✅ Sauvegarde et restauration testées

#### **Intégration**
- ✅ Compatibilité modules Odoo préservée
- ✅ Intégration mairie_citoyen validée
- ✅ Pas de conflit avec autres modules
- ✅ Migration données existantes possible

### **Qualité**

#### **Code**
- ✅ Couverture tests > 90%
- ✅ Documentation code complète
- ✅ Respect conventions Odoo
- ✅ Pas de vulnérabilité sécurité

#### **Utilisabilité**
- ✅ Interface intuitive et cohérente
- ✅ Vues Kanban/Dashboard/Charts actives
- ✅ Actions rapides accessibles
- ✅ Messages d'erreur explicites

---

## 📚 **LIVRABLES**

### **Code et Configuration**
- Module Odoo 18 CE complet et fonctionnel
- Données de démonstration représentatives
- Scripts de migration et mise à jour
- Configuration types congés FP

### **Documentation**
- Spécification fonctionnelle (ce document)
- Documentation technique développeur
- Guide utilisateur par profil
- Procédures d'installation et configuration

### **Tests et Validation**
- Suite tests automatisés complète
- Scénarios tests utilisateur
- Rapports tests performance
- Validation conformité réglementaire

### **Formation et Support**
- Matériel formation par profil utilisateur
- Tutoriels vidéo fonctionnalités clés
- FAQ et guide dépannage
- Procédures support technique

---

## 🎯 **PROCHAINE ÉTAPE : `/clarify`**

La spécification fonctionnelle complète est définie avec tous les détails nécessaires.

**Prochaine commande Specify** : `/clarify`

Identifier et clarifier les zones d'ambiguïté ou les points nécessitant des précisions avant la planification technique.

---

**📅 Spécification créée le** : 2024-12-19  
**🎯 Résultat** : Spécification fonctionnelle complète et détaillée  
**⏭️ Prochaine étape** : Clarification des ambiguïtés  

---

**🇸🇳 SAMA MAIRIE - Spécification Précise pour l'Excellence** ✨