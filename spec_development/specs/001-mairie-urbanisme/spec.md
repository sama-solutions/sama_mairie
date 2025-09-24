# Spécification: Module MAIRIE URBANISME

## Vue d'ensemble

Le module `mairie_urbanisme` implémente la gestion complète des compétences d'urbanisme transférées aux collectivités locales sénégalaises, conformément au Code de l'urbanisme du Sénégal et aux bonnes pratiques administratives.

## Objectifs

### Objectif Principal
Fournir un système complet de gestion de l'urbanisme municipal permettant aux mairies sénégalaises de traiter efficacement les autorisations d'urbanisme, de contrôler les constructions et de planifier le développement urbain.

### Objectifs Spécifiques
1. **Dématérialiser** les procédures d'autorisation d'urbanisme
2. **Automatiser** les workflows de traitement des dossiers
3. **Assurer la conformité** avec la réglementation sénégalaise
4. **Optimiser** les délais de traitement
5. **Faciliter** le suivi et le contrôle des constructions
6. **Améliorer** la planification urbaine

## Contexte Réglementaire

### Textes de Référence
- **Code de l'urbanisme du Sénégal** (Loi n° 2008-43 du 20 août 2008)
- **Décret n° 2009-1450** du 30 décembre 2009 portant application du Code de l'urbanisme
- **Loi n° 2013-10** du 28 décembre 2013 portant Code général des collectivités locales
- **Décret n° 96-1134** du 27 décembre 1996 portant application de la loi sur le domaine national

### Compétences Transférées
1. **Planification urbaine**: Élaboration des documents d'urbanisme (PDU, PUD)
2. **Autorisations**: Délivrance des permis de construire et certificats d'urbanisme
3. **Contrôle**: Vérification de la conformité des constructions
4. **Aménagement**: Création et gestion des lotissements
5. **Voirie**: Gestion de la voirie communale

## User Stories

### US1: Gestion des Dossiers d'Urbanisme
**En tant qu'** agent d'urbanisme  
**Je veux** créer et gérer les dossiers d'urbanisme  
**Afin de** traiter efficacement les demandes des citoyens

**Critères d'acceptation:**
- Création de dossiers avec numérotation automatique
- Saisie des informations du demandeur (lien avec mairie_citoyen)
- Upload des pièces justificatives
- Suivi du statut du dossier
- Historique des actions

### US2: Workflow des Autorisations
**En tant qu'** instructeur  
**Je veux** suivre un workflow structuré pour traiter les demandes  
**Afin de** respecter les procédures réglementaires

**Critères d'acceptation:**
- Workflow configurable par type d'autorisation
- Étapes de validation hiérarchique
- Délais réglementaires avec alertes
- Notifications automatiques
- Traçabilité complète

### US3: Certificats d'Urbanisme
**En tant qu'** agent d'urbanisme  
**Je veux** traiter les demandes de certificats d'urbanisme  
**Afin de** informer les citoyens sur les règles applicables

**Critères d'acceptation:**
- Distinction CUI (information) / CUO (opérationnel)
- Vérification automatique des règles d'urbanisme
- Génération automatique des certificats
- Archivage numérique

### US4: Permis de Construire
**En tant qu'** instructeur  
**Je veux** instruire les demandes de permis de construire  
**Afin de** autoriser ou refuser les projets de construction

**Critères d'acceptation:**
- Contrôle de conformité aux règles d'urbanisme
- Consultation des services techniques
- Calcul automatique des taxes
- Génération des arrêtés
- Gestion des recours

### US5: Contrôle des Constructions
**En tant qu'** contrôleur  
**Je veux** planifier et effectuer les inspections de chantier  
**Afin de** vérifier la conformité des constructions

**Critères d'acceptation:**
- Planification des visites de contrôle
- Rapports d'inspection standardisés
- Suivi des non-conformités
- Procédures de mise en demeure
- Sanctions administratives

### US6: Gestion des Lotissements
**En tant qu'** responsable aménagement  
**Je veux** gérer les projets de lotissement  
**Afin de** contrôler le développement urbain

**Critères d'acceptation:**
- Création et validation des lotissements
- Gestion des équipements collectifs
- Attribution des parcelles
- Suivi des paiements
- Mise à jour du cadastre

### US7: Documents d'Urbanisme
**En tant qu'** chef de service  
**Je veux** gérer les documents d'urbanisme  
**Afin de** planifier le développement urbain

**Critères d'acceptation:**
- Gestion des PDU et PUD
- Versioning des documents
- Procédures d'approbation
- Publication et diffusion
- Archivage numérique

### US8: Tableaux de Bord et Reporting
**En tant que** maire  
**Je veux** visualiser les indicateurs d'activité  
**Afin de** piloter le service d'urbanisme

**Critères d'acceptation:**
- Dashboard avec métriques clés
- Graphiques d'évolution
- Rapports d'activité
- Indicateurs de performance
- Alertes sur les retards

## Fonctionnalités Détaillées

### Module 1: Gestion des Dossiers
- **Création** de dossiers avec numérotation automatique
- **Saisie** des informations du demandeur
- **Upload** et gestion des pièces justificatives
- **Suivi** du statut et de l'avancement
- **Historique** des actions et modifications

### Module 2: Autorisations d'Urbanisme
- **Certificats d'urbanisme** (CUI/CUO)
- **Permis de construire** résidentiel et commercial
- **Autorisations de lotir**
- **Déclarations préalables**
- **Certificats de conformité**

### Module 3: Contrôle et Inspection
- **Planification** des visites de contrôle
- **Rapports d'inspection** avec photos
- **Suivi des non-conformités**
- **Procédures de régularisation**
- **Sanctions administratives**

### Module 4: Planification Urbaine
- **Documents d'urbanisme** (PDU, PUD)
- **Schémas directeurs**
- **Règlements d'urbanisme**
- **Zonage** et affectation des sols
- **Espaces verts** et équipements

### Module 5: Gestion Foncière
- **Réserves foncières** communales
- **Lotissements** municipaux
- **Acquisitions** et cessions
- **Procédures d'expropriation**
- **Cadastre** et parcellaire

## Interface Utilisateur

### Vues Kanban Obligatoires
- **Dossiers par statut**: Nouveau, En cours, Validé, Refusé
- **Inspections par priorité**: Urgent, Normal, Programmé
- **Projets par phase**: Étude, Instruction, Réalisation

### Dashboards Requis
- **Tableau de bord principal** avec indicateurs clés
- **Métriques de performance** par agent
- **Évolution des activités** (graphiques temporels)
- **Alertes** sur les délais et échéances

### Charts d'Analyse
- **Répartition des autorisations** par type
- **Évolution mensuelle** des demandes
- **Délais moyens** de traitement
- **Taux de conformité** des contrôles

## Intégrations

### Modules SAMA MAIRIE
- **mairie_citoyen**: Données des demandeurs
- **mairie_fiscalite**: Calcul des taxes d'urbanisme
- **mairie_services_citoyens**: Guichet unique
- **mairie_contrats**: Marchés d'aménagement

### Systèmes Externes
- **Cadastre national**: Données parcellaires
- **Services techniques**: Avis et consultations
- **Préfecture**: Transmission des actes
- **SIG**: Cartographie et géolocalisation

## Sécurité et Droits

### Profils Utilisateurs
- **Chef de service**: Accès complet, validation finale
- **Instructeur**: Traitement des dossiers, instruction
- **Agent d'accueil**: Réception, saisie initiale
- **Contrôleur**: Inspections, rapports de contrôle
- **Consultant**: Lecture seule, rapports

### Workflow d'Approbation
- **Validation hiérarchique** obligatoire
- **Traçabilité** complète des actions
- **Archivage sécurisé** des documents
- **Audit trail** pour conformité

## Données et Modèles

### Entités Principales
1. **UrbanismeDossier**: Dossier principal
2. **UrbanismeAutorisation**: Autorisations délivrées
3. **UrbanismeDocument**: Documents d'urbanisme
4. **UrbanismeInspection**: Inspections et contrôles
5. **UrbanismeLotissement**: Projets de lotissement
6. **UrbanismeInfraction**: Infractions constatées

### Relations Clés
- Un dossier peut contenir plusieurs autorisations
- Une autorisation peut faire l'objet de plusieurs inspections
- Un lotissement génère plusieurs autorisations
- Une infraction peut déclencher une procédure

## Critères de Performance

### Délais Réglementaires
- **Certificat d'urbanisme**: 15 jours
- **Permis de construire**: 2 mois (résidentiel), 3 mois (commercial)
- **Autorisation de lotir**: 3 mois
- **Déclaration préalable**: 1 mois

### Indicateurs de Qualité
- **Taux de respect** des délais > 90%
- **Taux de conformité** des contrôles > 95%
- **Satisfaction** des usagers > 80%
- **Temps de traitement** moyen < délai réglementaire

## Contraintes Techniques

### Odoo 18 CE
- **Dépendances**: base, mail, contacts, portal uniquement
- **Pas de module account** (comptabilité)
- **Framework Owl.js** pour le frontend
- **API REST** pour les intégrations

### Performance
- **Temps de réponse** < 2 secondes
- **Disponibilité** > 99%
- **Sauvegarde** quotidienne
- **Archivage** automatique

## Livrables

### Code
- Module Odoo 18 CE fonctionnel
- Tests unitaires et d'intégration
- Documentation technique
- Scripts de déploiement

### Documentation
- Manuel utilisateur par profil
- Procédures administratives
- Guide d'installation
- Formation des utilisateurs

### Formation
- Sessions de formation initiale
- Matériel pédagogique
- Support technique
- Maintenance évolutive

---

*Spécification validée pour le développement du module mairie_urbanisme*