# 📋 PRÉPARATION MODULE MARCHÉS PUBLICS - SPEC-KIT

## 🎯 **CONTEXTE ET JUSTIFICATION**

### **🏆 Choix Stratégique Validé**
Le module **MAIRIE_MARCHES_PUBLICS** a été sélectionné comme priorité absolue pour :
- **Conformité légale** critique (ARMP)
- **Impact financier** majeur (60-80% budgets municipaux)
- **Spécificité totale** (100% réglementaire sénégalaise)
- **Complémentarité parfaite** avec Services Techniques

### **📊 Analyse Préliminaire**
- **Score priorité** : 29/30 (EXCELLENT)
- **Complexité** : Élevée (processus juridiques)
- **ROI attendu** : 200% en 12 mois
- **Différenciation** : Avantage concurrentiel unique

---

## 📋 **SPÉCIFICATION PRÉLIMINAIRE**

### **🎯 Objectif Principal**
Créer le premier système complet de gestion des marchés publics municipaux au Sénégal, conforme à la réglementation ARMP et intégré à l'écosystème SAMA MAIRIE.

### **👥 Utilisateurs Cibles**

#### **🏛️ Côté Municipal**
1. **Secrétaire Général** - Supervision générale
2. **Responsable Marchés** - Gestion opérationnelle
3. **Commission d'Ouverture** - Évaluation offres
4. **Comptable Municipal** - Suivi financier
5. **Maire/Adjoint** - Validation politique

#### **🏢 Côté Fournisseurs**
1. **Entreprises BTP** - Marchés travaux
2. **Fournisseurs Services** - Prestations
3. **Consultants** - Études techniques
4. **PME Locales** - Marchés réservés

#### **🔍 Côté Contrôle**
1. **ARMP** - Autorité régulation
2. **Cour des Comptes** - Audit
3. **Citoyens** - Transparence
4. **Médias** - Information publique

### **⚖️ Cadre Réglementaire Sénégalais**

#### **📜 Textes de Référence**
- **Code des Marchés Publics** (Décret 2014-1212)
- **Loi ARMP** (Loi 2021-15)
- **Directives UEMOA** (Directive 04/2005/CM)
- **Code des Collectivités Locales**
- **Loi sur la Transparence** (Loi 2012-22)

#### **🏛️ Autorités de Contrôle**
- **ARMP** : Autorité de Régulation des Marchés Publics
- **CENTIF** : Cellule Nationale de Traitement des Informations Financières
- **Cour des Comptes** : Contrôle supérieur
- **OFNAC** : Office National de Lutte contre la Fraude et la Corruption

---

## 🔧 **ARCHITECTURE TECHNIQUE PRÉVUE**

### **🏗️ Structure Modulaire**
```
mairie_marches_publics/
├── 📋 models/                    # Modèles métier
│   ├── mp_appel_offres.py       # Appels d'offres
│   ├── mp_soumission.py         # Soumissions fournisseurs
│   ├── mp_evaluation.py         # Évaluation offres
│   ├── mp_attribution.py        # Attribution marchés
│   ├── mp_contrat.py            # Gestion contractuelle
│   ├── mp_execution.py          # Suivi exécution
│   ├── mp_paiement.py           # Gestion paiements
│   ├── mp_fournisseur.py        # Base fournisseurs
│   ├── mp_commission.py         # Commissions évaluation
│   ├── mp_document.py           # Gestion documentaire
│   ├── mp_workflow.py           # Workflows approbation
│   └── mp_reporting.py          # Rapports ARMP
├── 🌐 controllers/               # APIs et portails
│   ├── mp_api_armp.py           # Intégration ARMP
│   ├── mp_portail_fournisseur.py # Portail soumissions
│   ├── mp_api_public.py         # Transparence publique
│   └── mp_webhooks.py           # Notifications temps réel
├── 🎨 views/                     # Interfaces utilisateur
│   ├── mp_dashboard_views.xml   # Tableaux de bord
│   ├── mp_appel_offres_views.xml # Gestion AO
│   ├── mp_evaluation_views.xml  # Évaluation
│   ├── mp_execution_views.xml   # Suivi exécution
│   └── mp_reporting_views.xml   # Rapports
├── 📊 data/                      # Données référence
│   ├── mp_types_marches.xml     # Types marchés
│   ├── mp_procedures.xml        # Procédures ARMP
│   └── mp_seuils_reglementaires.xml # Seuils légaux
├── 🔒 security/                  # Sécurité renforcée
│   ├── mp_security_groups.xml   # Groupes utilisateurs
│   └── mp_security_rules.xml    # Règles d'accès
└── 🧪 tests/                     # Tests conformité
    ├── test_workflow_armp.py     # Tests workflows
    ├── test_conformite.py        # Tests réglementaires
    └── test_integration_st.py    # Tests intégration ST
```

### **💾 Modèles de Données Principaux**

#### **📋 mp.appel.offres (Cœur Système)**
```python
class MpAppelOffres(models.Model):
    _name = 'mp.appel.offres'
    _description = 'Appel d\'Offres Municipal'
    
    # Identification
    reference = fields.Char(auto-généré ARMP)
    objet = fields.Text(required=True)
    commune_id = fields.Many2one('mairie.commune')
    
    # Classification ARMP
    type_marche = fields.Selection([
        ('travaux', 'Travaux'),
        ('fournitures', 'Fournitures'),
        ('services', 'Services'),
        ('prestations_intellectuelles', 'Prestations Intellectuelles')
    ])
    
    procedure = fields.Selection([
        ('appel_offres_ouvert', 'Appel d\'Offres Ouvert'),
        ('appel_offres_restreint', 'Appel d\'Offres Restreint'),
        ('demande_cotation', 'Demande de Cotation'),
        ('entente_directe', 'Entente Directe')
    ])
    
    # Calendrier réglementaire
    date_publication = fields.Datetime()
    date_limite_depot = fields.Datetime()
    date_ouverture = fields.Datetime()
    delai_execution = fields.Integer() # jours
    
    # Financier
    budget_previsionnel = fields.Monetary()
    montant_cautionnement = fields.Monetary()
    
    # Documents
    cahier_charges_id = fields.Many2one('ir.attachment')
    plans_ids = fields.One2many('ir.attachment')
    
    # Workflow
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('valide_technique', 'Validé Technique'),
        ('valide_financier', 'Validé Financier'),
        ('publie', 'Publié'),
        ('cloture', 'Clôturé'),
        ('attribue', 'Attribué'),
        ('annule', 'Annulé')
    ])
```

#### **📥 mp.soumission (Offres Fournisseurs)**
```python
class MpSoumission(models.Model):
    _name = 'mp.soumission'
    _description = 'Soumission Fournisseur'
    
    # Référence
    appel_offres_id = fields.Many2one('mp.appel.offres')
    fournisseur_id = fields.Many2one('res.partner')
    
    # Offre technique
    offre_technique_id = fields.Many2one('ir.attachment')
    delai_execution_propose = fields.Integer()
    
    # Offre financière
    montant_ht = fields.Monetary()
    montant_ttc = fields.Monetary()
    
    # Conformité
    conforme_administratif = fields.Boolean()
    conforme_technique = fields.Boolean()
    conforme_financier = fields.Boolean()
    
    # Évaluation
    note_technique = fields.Float()
    note_financiere = fields.Float()
    score_total = fields.Float(computed=True)
    
    # Statut
    state = fields.Selection([
        ('depose', 'Déposée'),
        ('recevable', 'Recevable'),
        ('non_recevable', 'Non Recevable'),
        ('retenue', 'Retenue'),
        ('non_retenue', 'Non Retenue')
    ])
```

#### **⚖️ mp.evaluation (Évaluation Offres)**
```python
class MpEvaluation(models.Model):
    _name = 'mp.evaluation'
    _description = 'Évaluation Commission'
    
    # Commission
    appel_offres_id = fields.Many2one('mp.appel.offres')
    commission_id = fields.Many2one('mp.commission')
    
    # Critères évaluation
    criteres_techniques = fields.Text()
    ponderation_technique = fields.Float()
    ponderation_financiere = fields.Float()
    
    # Résultats
    soumissions_evaluees = fields.One2many('mp.soumission.evaluation')
    soumission_retenue_id = fields.Many2one('mp.soumission')
    
    # Procès-verbal
    pv_evaluation_id = fields.Many2one('ir.attachment')
    date_deliberation = fields.Datetime()
    
    # Validation
    valide_commission = fields.Boolean()
    valide_autorite = fields.Boolean()
```

### **🌐 Intégrations Spécialisées**

#### **🏛️ Intégration ARMP**
```python
class MpArmpConnector(models.Model):
    _name = 'mp.armp.connector'
    
    def publier_appel_offres(self, appel_offres_id):
        """Publication automatique sur portail ARMP"""
        
    def synchroniser_fournisseurs(self):
        """Sync base fournisseurs ARMP"""
        
    def generer_rapport_trimestriel(self):
        """Rapport automatique ARMP"""
```

#### **🔗 Intégration Services Techniques**
```python
class MpStIntegration(models.Model):
    _name = 'mp.st.integration'
    
    def creer_marche_depuis_intervention(self, intervention_id):
        """Création marché depuis intervention ST"""
        
    def lier_execution_intervention(self, marche_id, intervention_id):
        """Liaison exécution marché ↔ intervention"""
```

---

## 📊 **FONCTIONNALITÉS DÉTAILLÉES**

### **📋 1. GESTION APPELS D'OFFRES**

#### **Création et Préparation**
- **Assistant création** : Workflow guidé
- **Templates types** : Travaux, fournitures, services
- **Calcul automatique** : Seuils, délais, cautionnements
- **Validation multi-niveaux** : Technique → Financier → Politique
- **Génération documents** : Cahiers charges automatiques

#### **Publication et Diffusion**
- **Publication ARMP** : Automatique via API
- **Journaux officiels** : Intégration médias
- **Site web municipal** : Publication transparente
- **Notifications** : Fournisseurs ciblés
- **Calendrier réglementaire** : Respect délais automatique

### **📥 2. RÉCEPTION SOUMISSIONS**

#### **Portail Fournisseurs**
- **Interface sécurisée** : Dépôt électronique
- **Vérification temps réel** : Conformité documents
- **Accusé réception** : Automatique horodaté
- **Suivi statut** : Tableau bord fournisseur
- **Support technique** : Chat intégré

#### **Gestion Administrative**
- **Registre dépôts** : Traçabilité complète
- **Vérification conformité** : Automatique + manuelle
- **Ouverture publique** : Procès-verbal automatique
- **Classement sécurisé** : Coffre-fort numérique
- **Audit trail** : Traçabilité totale

### **⚖️ 3. ÉVALUATION ET ATTRIBUTION**

#### **Commission d'Évaluation**
- **Gestion membres** : Rôles et permissions
- **Grilles évaluation** : Configurables par type
- **Notation collaborative** : Interface dédiée
- **Calcul scores** : Automatique pondéré
- **Procès-verbaux** : Génération automatique

#### **Processus Décisionnel**
- **Analyse comparative** : Tableaux synthèse
- **Recommandations IA** : Aide à la décision
- **Validation hiérarchique** : Workflow approbation
- **Décision motivée** : Génération automatique
- **Notification résultats** : Tous soumissionnaires

### **📊 4. SUIVI D'EXÉCUTION**

#### **Gestion Contractuelle**
- **Contrats types** : Templates légaux
- **Avenants** : Workflow modifications
- **Garanties** : Suivi échéances
- **Assurances** : Vérification validité
- **Pénalités** : Calcul automatique

#### **Suivi Opérationnel**
- **Planning exécution** : Gantt intégré
- **Décomptes** : Validation progressive
- **Réceptions** : Provisoire et définitive
- **Paiements** : Workflow validation
- **Litiges** : Gestion contentieux

### **📈 5. REPORTING ET CONFORMITÉ**

#### **Tableaux de Bord**
- **Dashboard temps réel** : Métriques clés
- **Suivi budgétaire** : Consommation enveloppes
- **Performance fournisseurs** : Historique qualité
- **Délais moyens** : Optimisation processus
- **Taux conformité** : Indicateurs ARMP

#### **Rapports Réglementaires**
- **Rapport annuel ARMP** : Automatique
- **Statistiques trimestrielles** : Génération auto
- **Bilans d'exécution** : Par marché/fournisseur
- **Audit trails** : Traçabilité complète
- **Transparence publique** : Publication automatique

---

## 🔒 **SÉCURITÉ ET CONFORMITÉ**

### **🛡️ Sécurité Renforcée**
- **Chiffrement bout-en-bout** : Documents sensibles
- **Authentification forte** : Multi-facteurs
- **Signature électronique** : Légalement valide
- **Coffre-fort numérique** : Stockage sécurisé
- **Audit complet** : Traçabilité totale

### **⚖️ Conformité Réglementaire**
- **Code Marchés Publics** : 100% conforme
- **Directives UEMOA** : Respectées
- **Transparence** : Publication obligatoire
- **Délais réglementaires** : Automatiques
- **Procédures ARMP** : Intégrées

---

## 🧪 **STRATÉGIE DE TESTS**

### **📋 Tests Conformité Réglementaire**
- **Workflows ARMP** : Validation complète
- **Calculs seuils** : Précision légale
- **Délais réglementaires** : Respect automatique
- **Documents types** : Conformité modèles
- **Procédures** : Validation juridique

### **🔒 Tests Sécurité**
- **Authentification** : Multi-facteurs
- **Chiffrement** : Bout-en-bout
- **Audit trails** : Traçabilité
- **Accès** : Permissions granulaires
- **Intégrité** : Documents signés

### **🔗 Tests Intégration**
- **ARMP API** : Synchronisation
- **Services Techniques** : Workflows liés
- **Portail fournisseurs** : Interface complète
- **Notifications** : Multi-canal
- **Reporting** : Génération automatique

---

## 📅 **PLANNING DÉVELOPPEMENT**

### **🗓️ Phase 1 : Spécification Complète (2 semaines)**
- **Semaine 1** : Analyse réglementaire ARMP approfondie
- **Semaine 2** : Spécification technique détaillée Spec-Kit

### **🗓️ Phase 2 : Développement Core (8 semaines)**
- **Semaines 3-4** : Modèles données et workflows
- **Semaines 5-6** : Interfaces et portail fournisseurs
- **Semaines 7-8** : Intégrations ARMP et APIs
- **Semaines 9-10** : Tests et validation conformité

### **🗓️ Phase 3 : Intégration Écosystème (2 semaines)**
- **Semaine 11** : Intégration Services Techniques
- **Semaine 12** : Tests bout-en-bout et validation

### **🗓️ Phase 4 : Déploiement (2 semaines)**
- **Semaine 13** : Formation utilisateurs et documentation
- **Semaine 14** : Mise en production pilote

---

## 🎯 **CRITÈRES DE SUCCÈS**

### **📊 Métriques Techniques**
- **Conformité ARMP** : 100%
- **Performance** : <2s temps réponse
- **Disponibilité** : 99.9%
- **Sécurité** : Audit réussi
- **Intégration** : APIs fonctionnelles

### **📈 Métriques Fonctionnelles**
- **Processus couverts** : 100% workflow ARMP
- **Automatisation** : 80% tâches manuelles
- **Réduction délais** : 50% processus
- **Satisfaction** : >90% utilisateurs
- **Transparence** : 100% publication

### **💰 Métriques Business**
- **Économies** : 15% coûts marchés
- **Conformité** : 0 sanction ARMP
- **Efficacité** : 50% gain temps
- **ROI** : 200% en 12 mois
- **Différenciation** : Leader marché

---

## 🚀 **COMMANDE SPEC-KIT À EXÉCUTER**

### **📋 Spécification Complète**
```bash
cd /home/grand-as/psagsn/custom_addons/sama_mairie/spec_development

/specify Développer le module mairie_marches_publics pour la gestion complète des marchés publics municipaux au Sénégal incluant appels d'offres, soumissions, évaluations, attributions, suivi d'exécution selon la réglementation ARMP et Code des Marchés Publics sénégalais avec intégration Services Techniques pour marchés de travaux, portail fournisseurs sécurisé, workflows validation multi-niveaux, reporting automatique ARMP, conformité totale directives UEMOA
```

### **🔍 Clarification Attendue**
```bash
/clarify
```

### **📋 Planification Technique**
```bash
/plan Utiliser Odoo 18 CE, Python 3.11+, PostgreSQL 13+, framework Owl.js, intégration API ARMP, portail fournisseurs sécurisé, signature électronique, chiffrement documents, workflows approbation multi-niveaux, génération rapports automatiques, conformité réglementaire totale
```

### **✅ Génération Tâches**
```bash
/tasks
```

### **🚀 Implémentation**
```bash
/implement
```

---

## 🎉 **CONCLUSION PRÉPARATION**

Le module **MAIRIE_MARCHES_PUBLICS** est prêt pour développement avec :

### **✅ PRÉPARATION COMPLÈTE**
- **Analyse réglementaire** : ARMP et Code Marchés
- **Architecture technique** : Définie et validée
- **Fonctionnalités** : Spécifiées en détail
- **Intégrations** : Services Techniques et ARMP
- **Tests** : Stratégie conformité définie

### **🎯 OBJECTIFS CLAIRS**
- **Conformité légale** : 100% ARMP
- **Innovation technique** : Premier au Sénégal
- **Intégration parfaite** : Écosystème SAMA MAIRIE
- **ROI exceptionnel** : 200% en 12 mois

### **🚀 PRÊT POUR SPEC-KIT**
**Toutes les informations nécessaires sont disponibles pour lancer la spécification Spec-Kit complète du module MAIRIE_MARCHES_PUBLICS !**

---

**📅 Préparation finalisée le** : 2024  
**👥 Équipe** : SAMA MAIRIE Development Team  
**🎯 Statut** : ✅ **PRÊT POUR SPÉCIFICATION SPEC-KIT**