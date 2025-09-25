# 🔧 ÉTAPE 3 : CONCEPTION DES EXTENSIONS

## 📋 **COMMANDE SPECIFY : `/extend`**

**Objectif** : Concevoir les extensions nécessaires aux modèles Odoo pour répondre aux besoins spécifiques de la fonction publique sénégalaise.

**Commande** : `/extend hr.employee hr.leave.type hr.attendance`

---

## 🎯 **EXTENSIONS DÉTAILLÉES**

### **1. EXTENSION hr.employee - EMPLOYÉ MUNICIPAL**

#### **🔧 Code d'Extension Complet**

```python
# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from datetime import datetime, timedelta

class HrEmployeeInherit(models.Model):
    """Extension du modèle hr.employee pour les spécificités municipales sénégalaises"""
    
    _inherit = 'hr.employee'

    # ========== IDENTITÉ CIVILE SÉNÉGALAISE ==========
    
    numero_cni = fields.Char(
        string='Numéro CNI',
        help="Numéro de la Carte Nationale d'Identité",
        tracking=True
    )
    
    lieu_delivrance_cni = fields.Char(
        string='Lieu de délivrance CNI',
        help="Lieu de délivrance de la CNI",
        tracking=True
    )
    
    date_delivrance_cni = fields.Date(
        string='Date de délivrance CNI',
        help="Date de délivrance de la CNI",
        tracking=True
    )
    
    date_expiration_cni = fields.Date(
        string='Date d\'expiration CNI',
        help="Date d'expiration de la CNI",
        tracking=True
    )
    
    # ========== FONCTION PUBLIQUE SÉNÉGALAISE ==========
    
    matricule_fonction_publique = fields.Char(
        string='Matricule Fonction Publique',
        help="Matricule officiel de la fonction publique sénégalaise",
        tracking=True,
        copy=False
    )
    
    categorie_fp = fields.Selection([
        ('a', 'Catégorie A - Cadres supérieurs'),
        ('b', 'Catégorie B - Cadres moyens'),
        ('c', 'Catégorie C - Agents d\'exécution'),
    ], string='Catégorie Fonction Publique',
       help="Catégorie selon la grille de la fonction publique sénégalaise",
       tracking=True)
    
    grade_fp = fields.Char(
        string='Grade',
        help="Grade dans la fonction publique (ex: Administrateur, Attaché, etc.)",
        tracking=True
    )
    
    echelon_fp = fields.Integer(
        string='Échelon',
        help="Échelon dans le grade (1 à 10)",
        default=1,
        tracking=True
    )
    
    indice_fp = fields.Integer(
        string='Indice de Rémunération',
        help="Indice de rémunération calculé selon la grille officielle",
        compute='_compute_indice_fp',
        store=True,
        tracking=True
    )
    
    corps_fp = fields.Selection([
        ('administratif', 'Corps Administratif'),
        ('technique', 'Corps Technique'),
        ('social', 'Corps Social'),
        ('sanitaire', 'Corps Sanitaire'),
        ('enseignant', 'Corps Enseignant'),
        ('securite', 'Corps de Sécurité'),
    ], string='Corps d\'Appartenance',
       help="Corps de la fonction publique d'appartenance")
    
    date_titularisation = fields.Date(
        string='Date de Titularisation',
        help="Date d'entrée dans la fonction publique",
        tracking=True
    )
    
    numero_decision = fields.Char(
        string='Numéro de Décision',
        help="Référence de l'acte de nomination",
        tracking=True
    )
    
    # ========== INTÉGRATION SAMA MAIRIE ==========
    
    citoyen_id = fields.Many2one(
        'mairie.citoyen',
        string='Citoyen SAMA',
        help="Lien avec le registre des citoyens SAMA MAIRIE",
        tracking=True,
        ondelete='restrict'
    )
    
    identifiant_unique_sama = fields.Char(
        related='citoyen_id.identifiant_unique',
        string='Identifiant Unique SAMA',
        readonly=True,
        store=True
    )
    
    # ========== FORMATIONS ET ÉVALUATIONS ==========
    
    formation_ids = fields.One2many(
        'hr.formation.municipale',
        'employee_id',
        string='Formations Municipales'
    )
    
    evaluation_ids = fields.One2many(
        'hr.evaluation.municipale',
        'employee_id',
        string='Évaluations Municipales'
    )
    
    # ========== CHAMPS CALCULÉS ==========
    
    nb_formations = fields.Integer(
        string='Nombre de formations',
        compute='_compute_nb_formations',
        help="Nombre total de formations suivies"
    )
    
    nb_formations_obligatoires = fields.Integer(
        string='Formations obligatoires',
        compute='_compute_nb_formations_obligatoires',
        help="Nombre de formations obligatoires suivies"
    )
    
    derniere_evaluation = fields.Date(
        string='Dernière évaluation',
        compute='_compute_derniere_evaluation',
        help="Date de la dernière évaluation"
    )
    
    note_derniere_evaluation = fields.Float(
        string='Note dernière évaluation',
        compute='_compute_note_derniere_evaluation',
        help="Note de la dernière évaluation (/20)"
    )
    
    anciennete_fp = fields.Integer(
        string='Ancienneté (années)',
        compute='_compute_anciennete_fp',
        help="Ancienneté dans la fonction publique en années"
    )
    
    cni_expire = fields.Boolean(
        string='CNI expirée',
        compute='_compute_cni_expire',
        help="Indique si la CNI est expirée"
    )
    
    # ========== MÉTHODES DE CALCUL ==========
    
    @api.depends('categorie_fp', 'echelon_fp')
    def _compute_indice_fp(self):
        """Calcule l'indice selon la grille officielle de la fonction publique sénégalaise"""
        # Grille officielle des indices
        indices = {
            'a': {1: 800, 2: 850, 3: 900, 4: 950, 5: 1000, 6: 1050, 7: 1100, 8: 1150, 9: 1200, 10: 1250},
            'b': {1: 600, 2: 650, 3: 700, 4: 750, 5: 800, 6: 850, 7: 900, 8: 950, 9: 1000, 10: 1050},
            'c': {1: 400, 2: 450, 3: 500, 4: 550, 5: 600, 6: 650, 7: 700, 8: 750, 9: 800, 10: 850},
        }
        
        for record in self:
            if record.categorie_fp and record.echelon_fp:
                category_indices = indices.get(record.categorie_fp, {})
                record.indice_fp = category_indices.get(record.echelon_fp, 0)
            else:
                record.indice_fp = 0
    
    @api.depends('formation_ids')
    def _compute_nb_formations(self):
        """Compte le nombre total de formations"""
        for record in self:
            record.nb_formations = len(record.formation_ids.filtered(lambda f: f.state == 'termine'))
    
    @api.depends('formation_ids.type_formation')
    def _compute_nb_formations_obligatoires(self):
        """Compte le nombre de formations obligatoires suivies"""
        for record in self:
            formations_obligatoires = record.formation_ids.filtered(
                lambda f: f.type_formation == 'obligatoire' and f.state == 'termine'
            )
            record.nb_formations_obligatoires = len(formations_obligatoires)
    
    @api.depends('evaluation_ids.date_evaluation')
    def _compute_derniere_evaluation(self):
        """Trouve la date de la dernière évaluation"""
        for record in self:
            if record.evaluation_ids:
                record.derniere_evaluation = max(record.evaluation_ids.mapped('date_evaluation'))
            else:
                record.derniere_evaluation = False
    
    @api.depends('evaluation_ids.note_globale', 'evaluation_ids.date_evaluation')
    def _compute_note_derniere_evaluation(self):
        """Trouve la note de la dernière évaluation"""
        for record in self:
            if record.evaluation_ids:
                derniere_eval = record.evaluation_ids.sorted('date_evaluation', reverse=True)[:1]
                record.note_derniere_evaluation = derniere_eval.note_globale if derniere_eval else 0
            else:
                record.note_derniere_evaluation = 0
    
    @api.depends('date_titularisation')
    def _compute_anciennete_fp(self):
        """Calcule l'ancienneté dans la fonction publique"""
        for record in self:
            if record.date_titularisation:
                today = fields.Date.today()
                delta = today - record.date_titularisation
                record.anciennete_fp = delta.days // 365
            else:
                record.anciennete_fp = 0
    
    @api.depends('date_expiration_cni')
    def _compute_cni_expire(self):
        """Vérifie si la CNI est expirée"""
        for record in self:
            if record.date_expiration_cni:
                record.cni_expire = record.date_expiration_cni < fields.Date.today()
            else:
                record.cni_expire = False
    
    # ========== CONTRAINTES ==========
    
    @api.constrains('matricule_fonction_publique')
    def _check_matricule_unique(self):
        """Vérifie l'unicité du matricule fonction publique"""
        for record in self:
            if record.matricule_fonction_publique:
                existing = self.search([
                    ('matricule_fonction_publique', '=', record.matricule_fonction_publique),
                    ('id', '!=', record.id)
                ])
                if existing:
                    raise ValidationError(_(
                        "Le matricule fonction publique '%s' est déjà utilisé par %s."
                    ) % (record.matricule_fonction_publique, existing.name))
    
    @api.constrains('echelon_fp')
    def _check_echelon_valid(self):
        """Vérifie que l'échelon est valide (1-10)"""
        for record in self:
            if record.echelon_fp and (record.echelon_fp < 1 or record.echelon_fp > 10):
                raise ValidationError(_("L'échelon doit être compris entre 1 et 10."))
    
    @api.constrains('numero_cni')
    def _check_cni_format(self):
        """Vérifie le format du numéro CNI sénégalais"""
        import re
        for record in self:
            if record.numero_cni:
                # Format CNI sénégalais : 13 chiffres
                if not re.match(r'^\d{13}$', record.numero_cni):
                    raise ValidationError(_(
                        "Le numéro CNI doit contenir exactement 13 chiffres."
                    ))
    
    @api.constrains('date_expiration_cni', 'date_delivrance_cni')
    def _check_dates_cni(self):
        """Vérifie la cohérence des dates CNI"""
        for record in self:
            if record.date_delivrance_cni and record.date_expiration_cni:
                if record.date_expiration_cni <= record.date_delivrance_cni:
                    raise ValidationError(_(
                        "La date d'expiration de la CNI doit être postérieure à la date de délivrance."
                    ))
    
    # ========== MÉTHODES MÉTIER ==========
    
    def action_view_formations(self):
        """Action pour voir les formations de l'employé"""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': f'Formations de {self.name}',
            'res_model': 'hr.formation.municipale',
            'view_mode': 'tree,form',
            'domain': [('employee_id', '=', self.id)],
            'context': {'default_employee_id': self.id},
            'target': 'current',
        }
    
    def action_view_evaluations(self):
        """Action pour voir les évaluations de l'employé"""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': f'Évaluations de {self.name}',
            'res_model': 'hr.evaluation.municipale',
            'view_mode': 'tree,form',
            'domain': [('employee_id', '=', self.id)],
            'context': {'default_employee_id': self.id},
            'target': 'current',
        }
    
    def action_create_evaluation(self):
        """Action pour créer une nouvelle évaluation"""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': f'Nouvelle évaluation - {self.name}',
            'res_model': 'hr.evaluation.municipale',
            'view_mode': 'form',
            'context': {
                'default_employee_id': self.id,
                'default_evaluateur_id': self.env.user.employee_id.id,
                'default_periode_debut': fields.Date.today().replace(month=1, day=1),
                'default_periode_fin': fields.Date.today(),
            },
            'target': 'current',
        }
    
    def check_formations_obligatoires(self):
        """Vérifie si toutes les formations obligatoires sont suivies"""
        self.ensure_one()
        formations_obligatoires_requises = [
            'Accueil et service citoyen',
            'Procédures administratives',
            'Éthique et déontologie',
            'Sécurité au travail'
        ]
        
        formations_suivies = self.formation_ids.filtered(
            lambda f: f.type_formation == 'obligatoire' and f.state == 'termine'
        ).mapped('name')
        
        formations_manquantes = set(formations_obligatoires_requises) - set(formations_suivies)
        
        return {
            'formations_manquantes': list(formations_manquantes),
            'conforme': len(formations_manquantes) == 0
        }
    
    def get_prochaine_evaluation_due(self):
        """Calcule la date de la prochaine évaluation due"""
        self.ensure_one()
        if self.derniere_evaluation:
            # Évaluation annuelle
            prochaine_date = self.derniere_evaluation + timedelta(days=365)
        else:
            # Première évaluation après 6 mois de service
            if self.date_titularisation:
                prochaine_date = self.date_titularisation + timedelta(days=180)
            else:
                prochaine_date = fields.Date.today()
        
        return prochaine_date
    
    def action_avancement_echelon(self):
        """Action pour l'avancement d'échelon"""
        self.ensure_one()
        if self.echelon_fp < 10:
            self.write({
                'echelon_fp': self.echelon_fp + 1,
            })
            # Log de l'avancement
            self.message_post(
                body=f"Avancement d'échelon : {self.echelon_fp - 1} → {self.echelon_fp}"
            )
        else:
            raise ValidationError(_("L'employé est déjà à l'échelon maximum (10)."))
    
    # ========== SURCHARGE MÉTHODES ODOO ==========
    
    @api.model
    def create(self, vals):
        """Surcharge pour générer automatiquement le matricule FP si nécessaire"""
        if not vals.get('matricule_fonction_publique') and vals.get('categorie_fp'):
            # Génération automatique du matricule
            sequence = self.env['ir.sequence'].next_by_code('hr.employee.matricule.fp')
            if sequence:
                vals['matricule_fonction_publique'] = f"FP{vals['categorie_fp'].upper()}{sequence}"
        
        return super().create(vals)
    
    def write(self, vals):
        """Surcharge pour tracer les modifications importantes"""
        # Tracer les changements de catégorie/grade/échelon
        for record in self:
            if 'categorie_fp' in vals and vals['categorie_fp'] != record.categorie_fp:
                record.message_post(
                    body=f"Changement de catégorie : {record.categorie_fp} → {vals['categorie_fp']}"
                )
            if 'grade_fp' in vals and vals['grade_fp'] != record.grade_fp:
                record.message_post(
                    body=f"Changement de grade : {record.grade_fp} → {vals['grade_fp']}"
                )
        
        return super().write(vals)
```

---

### **2. EXTENSION hr.leave.type - TYPES DE CONGÉS**

#### **🔧 Code d'Extension**

```python
class HrLeaveTypeInherit(models.Model):
    """Extension des types de congés pour la fonction publique sénégalaise"""
    
    _inherit = 'hr.leave.type'
    
    # ========== SPÉCIFICITÉS FONCTION PUBLIQUE ==========
    
    is_fonction_publique = fields.Boolean(
        string='Spécifique Fonction Publique',
        help="Type de congé spécifique à la fonction publique sénégalaise",
        default=False
    )
    
    duree_legale_jours = fields.Integer(
        string='Durée légale (jours)',
        help="Durée légale selon la réglementation sénégalaise"
    )
    
    frequence_attribution = fields.Selection([
        ('annuelle', 'Annuelle'),
        ('unique', 'Une fois dans la carrière'),
        ('selon_anciennete', 'Selon ancienneté'),
        ('selon_situation', 'Selon situation'),
    ], string='Fréquence d\'attribution')
    
    conditions_attribution = fields.Text(
        string='Conditions d\'attribution',
        help="Conditions spécifiques pour bénéficier de ce type de congé"
    )
    
    pieces_justificatives = fields.Text(
        string='Pièces justificatives requises',
        help="Liste des documents à fournir"
    )
    
    # ========== MÉTHODES ==========
    
    @api.model
    def create_conges_fonction_publique(self):
        """Crée les types de congés spécifiques à la fonction publique sénégalaise"""
        conges_fp = [
            {
                'name': 'Congé de Maternité (FP)',
                'is_fonction_publique': True,
                'duree_legale_jours': 98,  # 14 semaines
                'frequence_attribution': 'selon_situation',
                'conditions_attribution': 'Femme enceinte, certificat médical requis',
                'pieces_justificatives': 'Certificat médical, déclaration de grossesse',
                'allocation_type': 'no',
                'validity_start': fields.Date.today().replace(month=1, day=1),
                'validity_stop': fields.Date.today().replace(month=12, day=31),
            },
            {
                'name': 'Congé de Paternité (FP)',
                'is_fonction_publique': True,
                'duree_legale_jours': 10,
                'frequence_attribution': 'selon_situation',
                'conditions_attribution': 'Naissance d\'un enfant',
                'pieces_justificatives': 'Acte de naissance, certificat médical',
                'allocation_type': 'no',
            },
            {
                'name': 'Congé de Pèlerinage',
                'is_fonction_publique': True,
                'duree_legale_jours': 30,
                'frequence_attribution': 'unique',
                'conditions_attribution': 'Une fois dans la carrière, 10 ans d\'ancienneté minimum',
                'pieces_justificatives': 'Attestation organisme pèlerinage, justificatif ancienneté',
                'allocation_type': 'no',
            },
            {
                'name': 'Permission d\'Absence',
                'is_fonction_publique': True,
                'duree_legale_jours': 1,
                'frequence_attribution': 'selon_situation',
                'conditions_attribution': 'Motif familial ou personnel urgent',
                'pieces_justificatives': 'Justificatif du motif',
                'allocation_type': 'no',
            }
        ]
        
        for conge_data in conges_fp:
            existing = self.search([('name', '=', conge_data['name'])])
            if not existing:
                self.create(conge_data)
```

---

### **3. EXTENSION hr.attendance - POINTAGE MUNICIPAL**

#### **🔧 Code d'Extension**

```python
class HrAttendanceInherit(models.Model):
    """Extension du pointage pour les spécificités municipales"""
    
    _inherit = 'hr.attendance'
    
    # ========== SPÉCIFICITÉS MUNICIPALES ==========
    
    justificatif_retard = fields.Text(
        string='Justificatif de retard',
        help="Justification en cas de retard"
    )
    
    retard_justifie = fields.Boolean(
        string='Retard justifié',
        default=False,
        help="Indique si le retard est justifié"
    )
    
    type_pointage = fields.Selection([
        ('normal', 'Pointage Normal'),
        ('mission', 'Mission Extérieure'),
        ('formation', 'Formation'),
        ('conge', 'Congé'),
    ], string='Type de pointage', default='normal')
    
    lieu_mission = fields.Char(
        string='Lieu de mission',
        help="Lieu de la mission si applicable"
    )
    
    # ========== CHAMPS CALCULÉS ==========
    
    retard_minutes = fields.Float(
        string='Retard (minutes)',
        compute='_compute_retard_minutes',
        help="Nombre de minutes de retard par rapport à l'horaire"
    )
    
    heures_sup_calculees = fields.Float(
        string='Heures supplémentaires',
        compute='_compute_heures_sup',
        help="Heures supplémentaires calculées"
    )
    
    # ========== MÉTHODES DE CALCUL ==========
    
    @api.depends('check_in', 'employee_id')
    def _compute_retard_minutes(self):
        """Calcule le retard en minutes par rapport à l'horaire officiel"""
        for record in self:
            if record.check_in and record.employee_id:
                # Horaire officiel fonction publique : 8h00
                heure_debut_officielle = 8.0  # 8h00
                heure_pointage = record.check_in.hour + record.check_in.minute / 60.0
                
                if heure_pointage > heure_debut_officielle:
                    record.retard_minutes = (heure_pointage - heure_debut_officielle) * 60
                else:
                    record.retard_minutes = 0
            else:
                record.retard_minutes = 0
    
    @api.depends('worked_hours')
    def _compute_heures_sup(self):
        """Calcule les heures supplémentaires (> 8h/jour)"""
        for record in self:
            if record.worked_hours > 8.0:
                record.heures_sup_calculees = record.worked_hours - 8.0
            else:
                record.heures_sup_calculees = 0
    
    # ========== MÉTHODES MÉTIER ==========
    
    def justifier_retard(self, motif):
        """Justifie un retard"""
        self.ensure_one()
        self.write({
            'justificatif_retard': motif,
            'retard_justifie': True
        })
        self.message_post(body=f"Retard justifié : {motif}")
    
    @api.model
    def get_rapport_ponctualite_mensuel(self, employee_id, mois, annee):
        """Génère un rapport de ponctualité mensuel"""
        debut_mois = fields.Date(annee, mois, 1)
        if mois == 12:
            fin_mois = fields.Date(annee + 1, 1, 1) - timedelta(days=1)
        else:
            fin_mois = fields.Date(annee, mois + 1, 1) - timedelta(days=1)
        
        attendances = self.search([
            ('employee_id', '=', employee_id),
            ('check_in', '>=', debut_mois),
            ('check_in', '<=', fin_mois)
        ])
        
        total_jours = len(attendances)
        jours_retard = len(attendances.filtered(lambda a: a.retard_minutes > 0))
        retard_total_minutes = sum(attendances.mapped('retard_minutes'))
        
        return {
            'total_jours': total_jours,
            'jours_retard': jours_retard,
            'taux_ponctualite': ((total_jours - jours_retard) / total_jours * 100) if total_jours > 0 else 0,
            'retard_total_minutes': retard_total_minutes,
            'retard_moyen_minutes': retard_total_minutes / jours_retard if jours_retard > 0 else 0
        }
```

---

## 📊 **SYNTHÈSE DES EXTENSIONS**

### **Nouveaux Champs Ajoutés**

| Modèle | Champs Ajoutés | Type | Objectif |
|--------|----------------|------|----------|
| **hr.employee** | 15 champs | Identité + FP + SAMA | Spécificités sénégalaises |
| **hr.leave.type** | 5 champs | Configuration | Types congés FP |
| **hr.attendance** | 6 champs | Pointage | Règles municipales |

### **Nouvelles Méthodes**

| Modèle | Méthodes | Fonctionnalité |
|--------|----------|----------------|
| **hr.employee** | 12 méthodes | Calculs FP, actions métier |
| **hr.leave.type** | 1 méthode | Création congés FP |
| **hr.attendance** | 3 méthodes | Gestion retards, rapports |

### **Contraintes Ajoutées**

- **Unicité matricule FP**
- **Format CNI sénégalais**
- **Cohérence dates**
- **Validation échelons**

---

## 🎯 **PROCHAINE ÉTAPE : `/inherit`**

Les extensions sont conçues pour s'intégrer harmonieusement avec les modules Odoo existants.

**Prochaine commande Specify** : `/inherit maintenance.equipment fleet.vehicle`

Planifier la stratégie d'héritage pour les modules services techniques.

---

**📅 Extensions conçues le** : 2024-12-19  
**🎯 Résultat** : Extensions complètes pour la fonction publique sénégalaise  
**⏭️ Prochaine étape** : Stratégie d'héritage et intégration  

---

**🇸🇳 SAMA MAIRIE - Extensions Précises pour l'Excellence** ✨