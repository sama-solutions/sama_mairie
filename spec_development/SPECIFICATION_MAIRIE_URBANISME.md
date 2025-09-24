# Spécification Module MAIRIE URBANISME

## Vue d'ensemble

Le module `mairie_urbanisme` gère les compétences transférées en matière d'urbanisme et d'aménagement du territoire pour les collectivités locales sénégalaises, conformément au Code de l'urbanisme du Sénégal.

## Contexte Réglementaire Sénégalais

### Textes de Référence
- **Code de l'urbanisme du Sénégal** (Loi n° 2008-43 du 20 août 2008)
- **Décret n° 2009-1450** du 30 décembre 2009 portant application du Code de l'urbanisme
- **Loi n° 2013-10** du 28 décembre 2013 portant Code général des collectivités locales
- **Décret n° 96-1134** du 27 décembre 1996 portant application de la loi sur le domaine national

### Compétences Transférées
1. **Planification urbaine**: Élaboration et mise en œuvre des documents d'urbanisme
2. **Autorisations d'urbanisme**: Délivrance des permis de construire et certificats d'urbanisme
3. **Contrôle de la construction**: Vérification de la conformité des constructions
4. **Aménagement**: Création et gestion des lotissements
5. **Voirie**: Gestion de la voirie communale et des espaces publics

## Fonctionnalités Principales

### 1. Gestion des Documents d'Urbanisme

#### 1.1 Plan Directeur d'Urbanisme (PDU)
- **Création et modification** des PDU
- **Suivi des procédures** d'approbation
- **Gestion des révisions** et mises à jour
- **Archivage numérique** des versions

#### 1.2 Plan d'Urbanisme de Détail (PUD)
- **Élaboration des PUD** sectoriels
- **Coordination avec le PDU**
- **Validation et approbation**
- **Publication et diffusion**

#### 1.3 Schémas Directeurs
- **Schéma directeur d'aménagement**
- **Schéma de voirie**
- **Schéma d'assainissement**
- **Schéma d'espaces verts**

### 2. Autorisations d'Urbanisme

#### 2.1 Certificats d'Urbanisme
- **Certificat d'urbanisme d'information** (CUI)
- **Certificat d'urbanisme opérationnel** (CUO)
- **Workflow de traitement** des demandes
- **Délais réglementaires** et alertes

#### 2.2 Permis de Construire
- **Dépôt des demandes** avec pièces jointes
- **Instruction technique** des dossiers
- **Consultation des services** techniques
- **Délivrance ou refus** motivé
- **Suivi des recours** et contentieux

#### 2.3 Autorisations de Lotir
- **Demandes de lotissement**
- **Contrôle de conformité** aux règles d'urbanisme
- **Validation des équipements** collectifs
- **Délivrance des autorisations**

### 3. Contrôle et Conformité

#### 3.1 Inspections de Chantier
- **Planification des visites** de contrôle
- **Rapports d'inspection** standardisés
- **Suivi des non-conformités**
- **Procédures de mise en demeure**

#### 3.2 Déclarations d'Achèvement
- **Réception des déclarations**
- **Vérification de conformité**
- **Délivrance des certificats** de conformité
- **Mise à jour du cadastre**

#### 3.3 Infractions d'Urbanisme
- **Constatation des infractions**
- **Procédures de régularisation**
- **Sanctions administratives**
- **Suivi des contentieux**

### 4. Gestion Foncière

#### 4.1 Réserves Foncières
- **Inventaire des terrains** communaux
- **Gestion des acquisitions**
- **Planification des cessions**
- **Suivi des procédures** d'expropriation

#### 4.2 Lotissements Communaux
- **Création de lotissements**
- **Attribution des parcelles**
- **Gestion des équipements** collectifs
- **Suivi des paiements**

### 5. Aménagement et Équipements

#### 5.1 Voirie Communale
- **Inventaire du réseau** routier
- **Planification des travaux**
- **Gestion de l'entretien**
- **Coordination avec les concessionnaires**

#### 5.2 Espaces Publics
- **Gestion des places** et jardins publics
- **Aménagement des espaces** verts
- **Mobilier urbain**
- **Éclairage public**

#### 5.3 Équipements Collectifs
- **Planification des équipements**
- **Suivi des réalisations**
- **Gestion de la maintenance**
- **Coordination inter-services**

## Interface Utilisateur

### Tableaux de Bord
- **Dashboard principal** avec indicateurs clés
- **Métriques de performance** des services
- **Alertes** sur les délais et échéances
- **Graphiques d'évolution** des activités

### Vues Kanban
- **Suivi des dossiers** par statut
- **Workflow visuel** des procédures
- **Affectation des tâches**
- **Priorisation des urgences**

### Rapports et Analyses
- **Statistiques d'activité** mensuelle/annuelle
- **Indicateurs de délais** de traitement
- **Analyse des recettes** et taxes
- **Rapports réglementaires**

## Intégrations

### Modules SAMA MAIRIE
- **mairie_citoyen**: Lien avec les demandeurs
- **mairie_fiscalite**: Calcul des taxes d'urbanisme
- **mairie_services_citoyens**: Guichet unique
- **mairie_contrats**: Gestion des marchés publics

### Systèmes Externes
- **Cadastre national**: Synchronisation des données
- **Services techniques**: Avis et consultations
- **Préfecture**: Transmission des actes
- **Géoportail**: Cartographie et SIG

## Sécurité et Droits d'Accès

### Profils Utilisateurs
- **Chef de service urbanisme**: Accès complet
- **Instructeur**: Traitement des dossiers
- **Agent d'accueil**: Réception des demandes
- **Contrôleur**: Inspections et vérifications

### Workflow d'Approbation
- **Validation hiérarchique** des décisions
- **Traçabilité** des modifications
- **Archivage sécurisé** des documents
- **Audit trail** complet

## Données et Modèles

### Entités Principales
- **Dossier d'urbanisme**
- **Parcelle cadastrale**
- **Document d'urbanisme**
- **Autorisation**
- **Inspection**
- **Infraction**

### Relations
- Un dossier peut contenir plusieurs autorisations
- Une parcelle peut faire l'objet de plusieurs dossiers
- Un document d'urbanisme s'applique à plusieurs parcelles
- Une inspection peut révéler plusieurs infractions

## Performance et Scalabilité

### Optimisations
- **Indexation** des recherches fréquentes
- **Cache** des documents volumineux
- **Pagination** des listes importantes
- **Compression** des fichiers joints

### Monitoring
- **Temps de réponse** des requêtes
- **Utilisation** de l'espace disque
- **Charge** du système
- **Disponibilité** du service

## Formation et Support

### Documentation
- **Manuel utilisateur** par profil
- **Procédures** administratives
- **FAQ** et cas d'usage
- **Tutoriels** vidéo

### Formation
- **Formation initiale** des utilisateurs
- **Sessions de mise à jour**
- **Support technique** continu
- **Hotline** utilisateurs

---

*Spécification établie conformément aux exigences réglementaires sénégalaises et aux bonnes pratiques de gestion municipale*