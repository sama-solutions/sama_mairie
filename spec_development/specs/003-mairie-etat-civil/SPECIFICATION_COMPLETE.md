# 📋 SPÉCIFICATION COMPLÈTE - MODULE MAIRIE_ETAT_CIVIL

## 🎯 INFORMATIONS GÉNÉRALES

**Module** : mairie_etat_civil  
**Version** : 18.0.1.0.0  
**Catégorie** : Public Administration  
**Priorité** : Haute (Module fondamental)  
**Date de création** : $(date)

---

## 📖 DESCRIPTION GÉNÉRALE

Le module **mairie_etat_civil** permet la gestion complète des services d'état civil selon la réglementation sénégalaise. Il couvre tous les actes d'état civil (naissances, mariages, décès) ainsi que la délivrance d'extraits et certificats.

### 🎯 Objectifs Principaux

1. **Digitaliser** la gestion des actes d'état civil
2. **Respecter** la réglementation sénégalaise
3. **Faciliter** les démarches des citoyens
4. **Sécuriser** les registres et archives
5. **Optimiser** les processus administratifs

### 🇸🇳 Conformité Réglementaire

- **Code de la Famille** sénégalais
- **Code de l'État Civil** 
- **Décrets d'application** sur l'état civil
- **Circulaires ministérielles**
- **Normes d'archivage** légales

---

## 🏗️ ARCHITECTURE TECHNIQUE

### 📊 Modèles de Données (10 modèles)

#### 1. **etat_civil.acte** (Modèle principal)
```python
class EtatCivilActe(models.Model):
    _name = 'etat_civil.acte'
    _description = 'Acte d\'État Civil'
    
    # Identification
    name = fields.Char(string='Numéro d\'Acte', required=True)
    type_acte = fields.Selection([
        ('naissance', 'Naissance'),
        ('mariage', 'Mariage'),
        ('deces', 'Décès'),
        ('reconnaissance', 'Reconnaissance'),
        ('adoption', 'Adoption'),
        ('divorce', 'Divorce'),
    ], required=True)
    
    # Dates importantes
    date_acte = fields.Date(string='Date de l\'Acte', required=True)
    date_declaration = fields.Date(string='Date de Déclaration')
    date_enregistrement = fields.Date(string='Date d\'Enregistrement', default=fields.Date.today)
    
    # Registre
    registre_id = fields.Many2one('etat_civil.registre', string='Registre')
    numero_registre = fields.Integer(string='Numéro dans le Registre')
    
    # Statut
    state = fields.Selection([
        ('brouillon', 'Brouillon'),
        ('valide', 'Validé'),
        ('transcrit', 'Transcrit'),
        ('annule', 'Annulé'),
    ], default='brouillon')
    
    # Relations
    personne_principale_id = fields.Many2one('res.partner', string='Personne Principale')
    declarant_id = fields.Many2one('res.partner', string='Déclarant')
    officier_id = fields.Many2one('res.users', string='Officier d\'État Civil')
    
    # Informations complémentaires
    lieu_acte = fields.Char(string='Lieu de l\'Acte')
    observations = fields.Text(string='Observations')
    
    # Mentions marginales
    mention_ids = fields.One2many('etat_civil.mention', 'acte_id', string='Mentions Marginales')
    
    # Délivrances
    delivrance_ids = fields.One2many('etat_civil.delivrance', 'acte_id', string='Délivrances')
```

#### 2. **etat_civil.registre** (Registres annuels)
```python
class EtatCivilRegistre(models.Model):
    _name = 'etat_civil.registre'
    _description = 'Registre d\'État Civil'
    
    name = fields.Char(string='Nom du Registre', required=True)
    type_acte = fields.Selection([...], required=True)
    annee = fields.Integer(string='Année', required=True)
    numero_registre = fields.Integer(string='Numéro du Registre')
    
    # Numérotation
    numero_debut = fields.Integer(string='Numéro de Début', default=1)
    numero_fin = fields.Integer(string='Numéro de Fin')
    numero_courant = fields.Integer(string='Numéro Courant', default=1)
    
    # Statut
    state = fields.Selection([
        ('ouvert', 'Ouvert'),
        ('clos', 'Clos'),
        ('archive', 'Archivé'),
    ], default='ouvert')
    
    # Relations
    acte_ids = fields.One2many('etat_civil.acte', 'registre_id', string='Actes')
    
    # Statistiques
    nb_actes = fields.Integer(string='Nombre d\'Actes', compute='_compute_nb_actes')
```

#### 3. **etat_civil.naissance** (Spécialisation naissance)
```python
class EtatCivilNaissance(models.Model):
    _name = 'etat_civil.naissance'
    _description = 'Acte de Naissance'
    
    acte_id = fields.Many2one('etat_civil.acte', string='Acte', required=True)
    
    # Enfant
    nom_enfant = fields.Char(string='Nom de l\'Enfant', required=True)
    prenoms_enfant = fields.Char(string='Prénoms de l\'Enfant', required=True)
    sexe = fields.Selection([('M', 'Masculin'), ('F', 'Féminin')], required=True)
    date_naissance = fields.Datetime(string='Date et Heure de Naissance', required=True)
    lieu_naissance = fields.Char(string='Lieu de Naissance', required=True)
    
    # Parents
    pere_id = fields.Many2one('res.partner', string='Père')
    mere_id = fields.Many2one('res.partner', string='Mère')
    
    # Déclarant
    declarant_id = fields.Many2one('res.partner', string='Déclarant', required=True)
    qualite_declarant = fields.Selection([
        ('pere', 'Père'),
        ('mere', 'Mère'),
        ('medecin', 'Médecin'),
        ('sage_femme', 'Sage-femme'),
        ('autre', 'Autre'),
    ], required=True)
    
    # Témoins
    temoin1_id = fields.Many2one('res.partner', string='Premier Témoin')
    temoin2_id = fields.Many2one('res.partner', string='Deuxième Témoin')
```

#### 4. **etat_civil.mariage** (Spécialisation mariage)
```python
class EtatCivilMariage(models.Model):
    _name = 'etat_civil.mariage'
    _description = 'Acte de Mariage'
    
    acte_id = fields.Many2one('etat_civil.acte', string='Acte', required=True)
    
    # Époux
    epoux_id = fields.Many2one('res.partner', string='Époux', required=True)
    epouse_id = fields.Many2one('res.partner', string='Épouse', required=True)
    
    # Cérémonie
    date_mariage = fields.Datetime(string='Date et Heure du Mariage', required=True)
    lieu_mariage = fields.Char(string='Lieu du Mariage', required=True)
    
    # Régime matrimonial
    regime_matrimonial = fields.Selection([
        ('communaute', 'Communauté de biens'),
        ('separation', 'Séparation de biens'),
        ('participation', 'Participation aux acquêts'),
    ], default='communaute')
    
    # Publications
    publication_ids = fields.One2many('etat_civil.publication', 'mariage_id', string='Publications')
    
    # Témoins
    temoin_epoux_1_id = fields.Many2one('res.partner', string='Témoin Époux 1')
    temoin_epoux_2_id = fields.Many2one('res.partner', string='Témoin Époux 2')
    temoin_epouse_1_id = fields.Many2one('res.partner', string='Témoin Épouse 1')
    temoin_epouse_2_id = fields.Many2one('res.partner', string='Témoin Épouse 2')
```

#### 5. **etat_civil.deces** (Spécialisation décès)
```python
class EtatCivilDeces(models.Model):
    _name = 'etat_civil.deces'
    _description = 'Acte de Décès'
    
    acte_id = fields.Many2one('etat_civil.acte', string='Acte', required=True)
    
    # Défunt
    defunt_id = fields.Many2one('res.partner', string='Défunt', required=True)
    date_deces = fields.Datetime(string='Date et Heure du Décès', required=True)
    lieu_deces = fields.Char(string='Lieu du Décès', required=True)
    cause_deces = fields.Text(string='Cause du Décès')
    
    # Déclarant
    declarant_id = fields.Many2one('res.partner', string='Déclarant', required=True)
    qualite_declarant = fields.Selection([
        ('conjoint', 'Conjoint'),
        ('enfant', 'Enfant'),
        ('parent', 'Parent'),
        ('medecin', 'Médecin'),
        ('autorite', 'Autorité'),
        ('autre', 'Autre'),
    ], required=True)
    
    # Sépulture
    lieu_sepulture = fields.Char(string='Lieu de Sépulture')
    date_sepulture = fields.Date(string='Date de Sépulture')
    
    # Certificat médical
    certificat_medical = fields.Binary(string='Certificat Médical')
    medecin_certificateur = fields.Char(string='Médecin Certificateur')
```

#### 6. **etat_civil.delivrance** (Délivrances)
```python
class EtatCivilDelivrance(models.Model):
    _name = 'etat_civil.delivrance'
    _description = 'Délivrance d\'Acte'
    
    name = fields.Char(string='Numéro de Délivrance', required=True)
    acte_id = fields.Many2one('etat_civil.acte', string='Acte', required=True)
    
    # Type de délivrance
    type_delivrance = fields.Selection([
        ('extrait', 'Extrait d\'Acte'),
        ('copie_integrale', 'Copie Intégrale'),
        ('certificat', 'Certificat'),
        ('attestation', 'Attestation'),
    ], required=True)
    
    # Demandeur
    demandeur_id = fields.Many2one('res.partner', string='Demandeur', required=True)
    qualite_demandeur = fields.Selection([
        ('interesse', 'Intéressé'),
        ('conjoint', 'Conjoint'),
        ('ascendant', 'Ascendant'),
        ('descendant', 'Descendant'),
        ('mandataire', 'Mandataire'),
        ('autorite', 'Autorité'),
    ], required=True)
    
    # Délivrance
    date_demande = fields.Date(string='Date de Demande', default=fields.Date.today)
    date_delivrance = fields.Date(string='Date de Délivrance')
    motif_demande = fields.Text(string='Motif de la Demande')
    
    # Statut
    state = fields.Selection([
        ('demande', 'Demandé'),
        ('en_cours', 'En Cours'),
        ('pret', 'Prêt'),
        ('delivre', 'Délivré'),
        ('refuse', 'Refusé'),
    ], default='demande')
    
    # Taxes
    montant_taxe = fields.Monetary(string='Montant de la Taxe', currency_field='currency_id')
    paiement_id = fields.Many2one('fiscalite.paiement', string='Paiement')
    
    # Agent
    agent_delivrance_id = fields.Many2one('res.users', string='Agent de Délivrance')
```

#### 7. **etat_civil.mention** (Mentions marginales)
```python
class EtatCivilMention(models.Model):
    _name = 'etat_civil.mention'
    _description = 'Mention Marginale'
    
    acte_id = fields.Many2one('etat_civil.acte', string='Acte', required=True)
    
    type_mention = fields.Selection([
        ('mariage', 'Mariage'),
        ('divorce', 'Divorce'),
        ('deces', 'Décès'),
        ('adoption', 'Adoption'),
        ('reconnaissance', 'Reconnaissance'),
        ('rectification', 'Rectification'),
        ('autre', 'Autre'),
    ], required=True)
    
    date_mention = fields.Date(string='Date de la Mention', default=fields.Date.today)
    contenu = fields.Text(string='Contenu de la Mention', required=True)
    
    # Référence
    acte_reference_id = fields.Many2one('etat_civil.acte', string='Acte de Référence')
    reference_externe = fields.Char(string='Référence Externe')
    
    # Agent
    agent_id = fields.Many2one('res.users', string='Agent', default=lambda self: self.env.user)
```

#### 8. **etat_civil.publication** (Publications de bans)
```python
class EtatCivilPublication(models.Model):
    _name = 'etat_civil.publication'
    _description = 'Publication de Bans'
    
    mariage_id = fields.Many2one('etat_civil.mariage', string='Mariage', required=True)
    
    numero_publication = fields.Integer(string='Numéro de Publication', required=True)
    date_publication = fields.Date(string='Date de Publication', required=True)
    lieu_publication = fields.Char(string='Lieu de Publication', required=True)
    
    # Statut
    state = fields.Selection([
        ('programmee', 'Programmée'),
        ('publiee', 'Publiée'),
        ('opposition', 'Opposition'),
    ], default='programmee')
    
    # Opposition
    opposition_date = fields.Date(string='Date d\'Opposition')
    opposition_motif = fields.Text(string='Motif d\'Opposition')
    opposition_auteur = fields.Char(string='Auteur de l\'Opposition')
```

#### 9. **etat_civil.recherche** (Recherches dans les registres)
```python
class EtatCivilRecherche(models.Model):
    _name = 'etat_civil.recherche'
    _description = 'Recherche dans les Registres'
    
    name = fields.Char(string='Référence de Recherche', required=True)
    
    # Critères de recherche
    nom = fields.Char(string='Nom')
    prenoms = fields.Char(string='Prénoms')
    date_debut = fields.Date(string='Date de Début')
    date_fin = fields.Date(string='Date de Fin')
    type_acte = fields.Selection([...], string='Type d\'Acte')
    lieu = fields.Char(string='Lieu')
    
    # Demandeur
    demandeur_id = fields.Many2one('res.partner', string='Demandeur', required=True)
    motif_recherche = fields.Text(string='Motif de la Recherche')
    
    # Résultats
    resultat_ids = fields.Many2many('etat_civil.acte', string='Actes Trouvés')
    nb_resultats = fields.Integer(string='Nombre de Résultats', compute='_compute_nb_resultats')
    
    # Statut
    state = fields.Selection([
        ('demande', 'Demandée'),
        ('en_cours', 'En Cours'),
        ('terminee', 'Terminée'),
    ], default='demande')
    
    # Dates
    date_demande = fields.Date(string='Date de Demande', default=fields.Date.today)
    date_traitement = fields.Date(string='Date de Traitement')
    
    # Agent
    agent_id = fields.Many2one('res.users', string='Agent Traitant')
```

#### 10. **etat_civil.statistique** (Statistiques)
```python
class EtatCivilStatistique(models.Model):
    _name = 'etat_civil.statistique'
    _description = 'Statistiques État Civil'
    
    name = fields.Char(string='Période', required=True)
    date_debut = fields.Date(string='Date de Début', required=True)
    date_fin = fields.Date(string='Date de Fin', required=True)
    
    # Statistiques par type
    nb_naissances = fields.Integer(string='Naissances', compute='_compute_statistiques')
    nb_mariages = fields.Integer(string='Mariages', compute='_compute_statistiques')
    nb_deces = fields.Integer(string='Décès', compute='_compute_statistiques')
    nb_delivrances = fields.Integer(string='Délivrances', compute='_compute_statistiques')
    
    # Ratios
    taux_natalite = fields.Float(string='Taux de Natalité (‰)', compute='_compute_taux')
    taux_mortalite = fields.Float(string='Taux de Mortalité (‰)', compute='_compute_taux')
    taux_nuptialite = fields.Float(string='Taux de Nuptialité (‰)', compute='_compute_taux')
    
    # Population de référence
    population_reference = fields.Integer(string='Population de Référence')
```

---

## 🔗 INTÉGRATIONS

### ✅ Avec mairie_citoyen
- **Liens automatiques** avec les citoyens enregistrés
- **Mise à jour** des informations personnelles
- **Historique** des actes par citoyen
- **Notifications** automatiques

### ✅ Avec mairie_fiscalite
- **Taxes** sur les délivrances d'actes
- **Timbres** et droits d'enregistrement
- **Paiements** intégrés
- **Quittances** automatiques

### ✅ Avec le système central
- **Synchronisation** avec la base nationale (future)
- **Numérotation** unique nationale
- **Échanges** inter-municipalités
- **Statistiques** nationales

---

## 🎨 INTERFACE UTILISATEUR

### 📱 Vues Obligatoires (3 Kanban + Dashboard)

#### 1. **Vue Kanban Actes**
- Groupement par type d'acte
- Statuts visuels colorés
- Actions rapides
- Filtres par période

#### 2. **Vue Kanban Délivrances**
- Workflow de traitement
- Priorités visuelles
- Délais de traitement
- Statuts d'avancement

#### 3. **Vue Kanban Registres**
- Registres par année
- Taux de remplissage
- Statuts (ouvert/clos)
- Statistiques rapides

#### 4. **Dashboard État Civil**
- **6 KPI principaux** :
  1. Actes du mois
  2. Délivrances en attente
  3. Taux de traitement
  4. Recettes du mois
  5. Registres actifs
  6. Recherches en cours

### 📊 Graphiques d'Analyse (7 charts)
1. **Évolution des naissances** (ligne)
2. **Répartition par type d'acte** (secteurs)
3. **Délais de traitement** (barres)
4. **Performance par agent** (barres)
5. **Statistiques démographiques** (ligne)
6. **Recettes par type** (secteurs)
7. **Analyses pivot** multidimensionnelles

---

## 🔐 SÉCURITÉ ET DROITS D'ACCÈS

### 👥 Groupes Utilisateurs (4 niveaux)

#### 1. **État Civil / Utilisateur**
- Consultation des actes publics
- Demande de délivrances
- Suivi des demandes

#### 2. **État Civil / Agent**
- Saisie des actes
- Traitement des délivrances
- Recherches dans les registres
- Mentions marginales

#### 3. **État Civil / Officier**
- Validation des actes
- Signatures officielles
- Gestion des registres
- Statistiques

#### 4. **État Civil / Responsable**
- Tous droits
- Configuration du module
- Gestion des utilisateurs
- Rapports de gestion

### 🛡️ Règles de Sécurité
- **Chiffrement** des données sensibles
- **Audit trail** complet
- **Signatures électroniques**
- **Archivage** sécurisé
- **Accès** tracé et contrôlé

---

## 📋 WORKFLOW MÉTIER

### 🔄 Processus Naissance
1. **Déclaration** (dans les 30 jours)
2. **Vérification** des documents
3. **Saisie** de l'acte
4. **Validation** par l'officier
5. **Enregistrement** au registre
6. **Archivage** et indexation

### 💒 Processus Mariage
1. **Constitution** du dossier
2. **Publications** de bans (3 fois)
3. **Vérification** des oppositions
4. **Célébration** du mariage
5. **Signature** de l'acte
6. **Enregistrement** et archivage

### ⚰️ Processus Décès
1. **Déclaration** obligatoire
2. **Certificat** médical
3. **Vérification** identité
4. **Saisie** de l'acte
5. **Autorisation** de sépulture
6. **Enregistrement** final

### 📄 Processus Délivrance
1. **Demande** du citoyen
2. **Vérification** des droits
3. **Recherche** dans les registres
4. **Calcul** des taxes
5. **Paiement** des droits
6. **Édition** et remise

---

## 🧪 TESTS ET VALIDATION

### ✅ Tests Unitaires (30 tests prévus)
- **Modèles** : Contraintes et calculs (10 tests)
- **Workflow** : Processus métier (10 tests)
- **Intégrations** : Modules liés (10 tests)

### ✅ Tests Fonctionnels
- **Saisie** des actes
- **Délivrances** d'extraits
- **Recherches** dans les registres
- **Calculs** de taxes
- **Génération** de rapports

### ✅ Tests de Performance
- **Recherches** rapides
- **Génération** de documents
- **Archivage** efficace
- **Synchronisation** temps réel

---

## 📊 ESTIMATION DES RESSOURCES

### ⏱️ Temps de Développement Estimé

#### **Phase 1 : Spécification** (✅ En cours)
- Durée : 1 jour
- Livrables : Spécification complète

#### **Phase 2 : Modèles de Données** 
- Durée : 3-4 jours
- Livrables : 10 modèles Python + sécurité

#### **Phase 3 : Interface Utilisateur**
- Durée : 3-4 jours  
- Livrables : 3 Kanban + Dashboard + 15 vues

#### **Phase 4 : Tests et Validation**
- Durée : 2 jours
- Livrables : 30 tests + validation

#### **Phase 5 : Wizards et Rapports**
- Durée : 3-4 jours
- Livrables : 5 wizards + 5 rapports PDF

**TOTAL ESTIMÉ : 12-15 jours de développement**

### 📈 Complexité
- **Modèles** : Moyenne (10 modèles interconnectés)
- **Logique métier** : Élevée (réglementation stricte)
- **Interface** : Moyenne (vues standards)
- **Intégrations** : Moyenne (2 modules existants)
- **Rapports** : Élevée (documents officiels)

---

## 🎯 CRITÈRES DE SUCCÈS

### ✅ Fonctionnels
- **Tous les types d'actes** gérés
- **Workflow réglementaire** respecté
- **Délivrances** automatisées
- **Recherches** efficaces
- **Statistiques** en temps réel

### ✅ Techniques
- **Performance** optimale
- **Sécurité** renforcée
- **Intégrations** fonctionnelles
- **Tests** 100% réussis
- **Documentation** complète

### ✅ Utilisateur
- **Interface** intuitive
- **Processus** simplifiés
- **Temps de traitement** réduits
- **Erreurs** minimisées
- **Satisfaction** utilisateur élevée

---

## 🚀 ROADMAP DE DÉVELOPPEMENT

### 📅 Planning Prévisionnel

**Semaine 1 :**
- ✅ Phase 1 : Spécification (Jour 1)
- 🔄 Phase 2 : Modèles de données (Jours 2-4)

**Semaine 2 :**
- 🔄 Phase 3 : Interface utilisateur (Jours 5-8)
- 🔄 Phase 4 : Tests et validation (Jours 9-10)

**Semaine 3 :**
- 🔄 Phase 5 : Wizards et rapports (Jours 11-14)
- 🔄 Finalisation et documentation (Jour 15)

### 🎯 Jalons Importants
1. **Spécification validée** ✅
2. **Modèles fonctionnels** 🔄
3. **Interface opérationnelle** 🔄
4. **Tests réussis** 🔄
5. **Module complet** 🔄

---

## 📚 DOCUMENTATION

### 📖 Documentation Technique
- **Architecture** détaillée
- **API** des modèles
- **Guides** d'installation
- **Procédures** de maintenance

### 👥 Documentation Utilisateur
- **Guides** d'utilisation
- **Tutoriels** vidéo
- **FAQ** complète
- **Support** utilisateur

### 🔧 Documentation Admin
- **Configuration** système
- **Gestion** des utilisateurs
- **Sauvegarde** et restauration
- **Monitoring** et logs

---

## 🏆 CONCLUSION

Le module **mairie_etat_civil** représente un **composant fondamental** du système SAMA MAIRIE. Sa réalisation selon cette spécification garantira :

1. **Conformité totale** à la réglementation sénégalaise
2. **Digitalisation complète** des services d'état civil
3. **Amélioration significative** de l'efficacité administrative
4. **Sécurisation** des données et archives
5. **Facilitation** des démarches citoyennes

Cette spécification servira de **référence** pour le développement et assurera la **qualité** et la **cohérence** du module final.

---

**📅 Date de spécification** : $(date)  
**👥 Équipe** : SAMA MAIRIE Development Team  
**📋 Méthodologie** : Spec-Driven Development  
**🎯 Statut** : ✅ **SPÉCIFICATION VALIDÉE**