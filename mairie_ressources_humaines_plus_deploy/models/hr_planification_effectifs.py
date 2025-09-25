# -*- coding: utf-8 -*-

from datetime import datetime, timedelta
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError

class HrPlanificationEffectifs(models.Model):
    """Planification et prévision des effectifs municipaux"""
    
    _name = 'hr.planification.effectifs'
    _description = 'Planification des Effectifs'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'annee desc, departement_id'
    _rec_name = 'name'
    
    name = fields.Char(
        string='Nom du Plan',
        compute='_compute_name',
        store=True
    )
    
    annee = fields.Integer(
        string='Année de Planification',
        required=True,
        default=lambda self: datetime.now().year + 1,
        tracking=True
    )
    
    departement_id = fields.Many2one(
        'hr.department',
        string='Département',
        required=True,
        tracking=True
    )
    
    responsable_id = fields.Many2one(
        'hr.employee',
        string='Responsable Planification',
        default=lambda self: self.env.user.employee_id,
        tracking=True
    )
    
    date_creation = fields.Date(
        string='Date de Création',
        default=fields.Date.today,
        readonly=True
    )
    
    date_validation = fields.Date(
        string='Date de Validation',
        readonly=True
    )
    
    # Effectifs actuels
    effectif_actuel_a = fields.Integer(
        string='Effectif Actuel Cat. A',
        compute='_compute_effectifs_actuels',
        store=True
    )
    
    effectif_actuel_b = fields.Integer(
        string='Effectif Actuel Cat. B',
        compute='_compute_effectifs_actuels',
        store=True
    )
    
    effectif_actuel_c = fields.Integer(
        string='Effectif Actuel Cat. C',
        compute='_compute_effectifs_actuels',
        store=True
    )
    
    effectif_actuel_total = fields.Integer(
        string='Effectif Actuel Total',
        compute='_compute_effectifs_totaux',
        store=True
    )
    
    # Effectifs prévisionnels
    effectif_previsionnel_a = fields.Integer(
        string='Effectif Prévisionnel Cat. A',
        tracking=True
    )
    
    effectif_previsionnel_b = fields.Integer(
        string='Effectif Prévisionnel Cat. B',
        tracking=True
    )
    
    effectif_previsionnel_c = fields.Integer(
        string='Effectif Prévisionnel Cat. C',
        tracking=True
    )
    
    effectif_previsionnel_total = fields.Integer(
        string='Effectif Prévisionnel Total',
        compute='_compute_effectifs_totaux',
        store=True
    )
    
    # Écarts
    ecart_a = fields.Integer(
        string='Écart Cat. A',
        compute='_compute_ecarts',
        store=True
    )
    
    ecart_b = fields.Integer(
        string='Écart Cat. B',
        compute='_compute_ecarts',
        store=True
    )
    
    ecart_c = fields.Integer(
        string='Écart Cat. C',
        compute='_compute_ecarts',
        store=True
    )
    
    ecart_total = fields.Integer(
        string='Écart Total',
        compute='_compute_ecarts',
        store=True
    )
    
    # Prévisions de mouvements
    departs_retraite_prevus = fields.Integer(
        string='Départs Retraite Prévus',
        help="Nombre de départs à la retraite prévus dans l'année"
    )
    
    autres_departs_prevus = fields.Integer(
        string='Autres Départs Prévus',
        help="Démissions, mutations sortantes, etc."
    )
    
    recrutements_prevus = fields.Integer(
        string='Recrutements Prévus',
        help="Nombre de recrutements planifiés"
    )
    
    promotions_prevues = fields.Integer(
        string='Promotions Prévues',
        help="Nombre de promotions internes prévues"
    )
    
    # Budget
    budget_masse_salariale = fields.Float(
        string='Budget Masse Salariale',
        help="Budget prévisionnel pour la masse salariale"
    )
    
    budget_recrutement = fields.Float(
        string='Budget Recrutement',
        help="Budget alloué aux nouveaux recrutements"
    )
    
    budget_formation = fields.Float(
        string='Budget Formation',
        help="Budget formation pour le département"
    )
    
    # Justifications
    justification_ecarts = fields.Text(
        string='Justification des Écarts',
        help="Justification des écarts entre effectifs actuels et prévisionnels"
    )
    
    objectifs_departement = fields.Text(
        string='Objectifs du Département',
        help="Objectifs stratégiques du département pour l'année"
    )
    
    contraintes_budgetaires = fields.Text(
        string='Contraintes Budgétaires',
        help="Contraintes budgétaires identifiées"
    )
    
    # Workflow
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('en_cours', 'En Cours'),
        ('valide_departement', 'Validé Département'),
        ('valide_rh', 'Validé RH'),
        ('valide_direction', 'Validé Direction'),
        ('approuve', 'Approuvé'),
        ('rejete', 'Rejeté'),
    ], string='État', default='draft', tracking=True)
    
    # Relations
    ligne_ids = fields.One2many(
        'hr.planification.effectifs.ligne',
        'planification_id',
        string='Lignes de Planification'
    )
    
    @api.depends('annee', 'departement_id')
    def _compute_name(self):
        """Génère le nom du plan"""
        for record in self:
            if record.annee and record.departement_id:
                record.name = f"Plan Effectifs {record.annee} - {record.departement_id.name}"
            else:
                record.name = "Nouveau Plan"
    
    @api.depends('departement_id')
    def _compute_effectifs_actuels(self):
        """Calcule les effectifs actuels du département"""
        for record in self:
            if record.departement_id:
                employees = self.env['hr.employee'].search([
                    ('department_id', '=', record.departement_id.id),
                    ('active', '=', True)
                ])
                
                record.effectif_actuel_a = len(employees.filtered(lambda e: e.categorie_fp == 'a'))
                record.effectif_actuel_b = len(employees.filtered(lambda e: e.categorie_fp == 'b'))
                record.effectif_actuel_c = len(employees.filtered(lambda e: e.categorie_fp == 'c'))
            else:
                record.effectif_actuel_a = 0
                record.effectif_actuel_b = 0
                record.effectif_actuel_c = 0
    
    @api.depends('effectif_actuel_a', 'effectif_actuel_b', 'effectif_actuel_c',
                 'effectif_previsionnel_a', 'effectif_previsionnel_b', 'effectif_previsionnel_c')
    def _compute_effectifs_totaux(self):
        """Calcule les totaux d'effectifs"""
        for record in self:
            record.effectif_actuel_total = (record.effectif_actuel_a + 
                                          record.effectif_actuel_b + 
                                          record.effectif_actuel_c)
            record.effectif_previsionnel_total = (record.effectif_previsionnel_a + 
                                                record.effectif_previsionnel_b + 
                                                record.effectif_previsionnel_c)
    
    @api.depends('effectif_actuel_a', 'effectif_actuel_b', 'effectif_actuel_c',
                 'effectif_previsionnel_a', 'effectif_previsionnel_b', 'effectif_previsionnel_c')
    def _compute_ecarts(self):
        """Calcule les écarts entre effectifs actuels et prévisionnels"""
        for record in self:
            record.ecart_a = record.effectif_previsionnel_a - record.effectif_actuel_a
            record.ecart_b = record.effectif_previsionnel_b - record.effectif_actuel_b
            record.ecart_c = record.effectif_previsionnel_c - record.effectif_actuel_c
            record.ecart_total = record.effectif_previsionnel_total - record.effectif_actuel_total
    
    def action_commencer_planification(self):
        """Commencer la planification"""
        for record in self:
            if record.state != 'draft':
                raise UserError(_("Seuls les plans en brouillon peuvent être commencés."))
            
            record.state = 'en_cours'
            record.message_post(body=_("Planification commencée"))
    
    def action_valider_departement(self):
        """Validation par le département"""
        for record in self:
            if record.state != 'en_cours':
                raise UserError(_("Seuls les plans en cours peuvent être validés par le département."))
            
            record.state = 'valide_departement'
            record.message_post(body=_("Plan validé par le département"))
    
    def action_valider_rh(self):
        """Validation par les RH"""
        for record in self:
            if record.state != 'valide_departement':
                raise UserError(_("Le plan doit être validé par le département d'abord."))
            
            record.state = 'valide_rh'
            record.message_post(body=_("Plan validé par les RH"))
    
    def action_valider_direction(self):
        """Validation par la direction"""
        for record in self:
            if record.state != 'valide_rh':
                raise UserError(_("Le plan doit être validé par les RH d'abord."))
            
            record.state = 'valide_direction'
            record.message_post(body=_("Plan validé par la direction"))
    
    def action_approuver(self):
        """Approbation finale"""
        for record in self:
            if record.state != 'valide_direction':
                raise UserError(_("Le plan doit être validé par la direction d'abord."))
            
            record.state = 'approuve'
            record.date_validation = fields.Date.today()
            record.message_post(body=_("Plan approuvé"))
    
    def action_rejeter(self):
        """Rejeter le plan"""
        for record in self:
            if record.state in ['approuve']:
                raise UserError(_("Un plan approuvé ne peut pas être rejeté."))
            
            record.state = 'rejete'
            record.message_post(body=_("Plan rejeté"))
    
    def action_remettre_en_cours(self):
        """Remettre en cours"""
        for record in self:
            if record.state not in ['rejete', 'valide_departement', 'valide_rh', 'valide_direction']:
                raise UserError(_("Ce plan ne peut pas être remis en cours."))
            
            record.state = 'en_cours'
            record.message_post(body=_("Plan remis en cours"))
    
    def action_generer_lignes_postes(self):
        """Génère automatiquement les lignes par poste"""
        self.ensure_one()
        
        # Supprimer les lignes existantes
        self.ligne_ids.unlink()
        
        # Créer une ligne par poste du département
        postes = self.env['hr.job'].search([
            ('department_id', '=', self.departement_id.id)
        ])
        
        for poste in postes:
            # Compter les employés actuels sur ce poste
            effectif_actuel = len(self.env['hr.employee'].search([
                ('job_id', '=', poste.id),
                ('active', '=', True)
            ]))
            
            self.env['hr.planification.effectifs.ligne'].create({
                'planification_id': self.id,
                'poste_id': poste.id,
                'effectif_actuel': effectif_actuel,
                'effectif_previsionnel': effectif_actuel,  # Par défaut, même effectif
            })
    
    @api.constrains('annee')
    def _check_annee_valide(self):
        """Vérifie que l'année est valide"""
        for record in self:
            current_year = datetime.now().year
            if record.annee < current_year:
                raise ValidationError(_("L'année de planification ne peut pas être dans le passé."))
            if record.annee > current_year + 5:
                raise ValidationError(_("L'année de planification ne peut pas être à plus de 5 ans."))
    
    @api.constrains('departement_id', 'annee')
    def _check_unicite_plan(self):
        """Vérifie l'unicité du plan par département et année"""
        for record in self:
            existing = self.search([
                ('departement_id', '=', record.departement_id.id),
                ('annee', '=', record.annee),
                ('id', '!=', record.id),
                ('state', '!=', 'rejete')
            ])
            if existing:
                raise ValidationError(_(
                    "Un plan d'effectifs existe déjà pour ce département et cette année."
                ))


class HrPlanificationEffectifsLigne(models.Model):
    """Ligne de planification par poste"""
    
    _name = 'hr.planification.effectifs.ligne'
    _description = 'Ligne Planification Effectifs'
    _order = 'poste_id'
    
    planification_id = fields.Many2one(
        'hr.planification.effectifs',
        string='Planification',
        required=True,
        ondelete='cascade'
    )
    
    poste_id = fields.Many2one(
        'hr.job',
        string='Poste',
        required=True
    )
    
    effectif_actuel = fields.Integer(
        string='Effectif Actuel',
        readonly=True
    )
    
    effectif_previsionnel = fields.Integer(
        string='Effectif Prévisionnel',
        required=True
    )
    
    ecart = fields.Integer(
        string='Écart',
        compute='_compute_ecart',
        store=True
    )
    
    justification = fields.Text(
        string='Justification',
        help="Justification de l'écart"
    )
    
    priorite = fields.Selection([
        ('1', 'Très Haute'),
        ('2', 'Haute'),
        ('3', 'Moyenne'),
        ('4', 'Basse'),
        ('5', 'Très Basse'),
    ], string='Priorité', default='3')
    
    @api.depends('effectif_actuel', 'effectif_previsionnel')
    def _compute_ecart(self):
        """Calcule l'écart"""
        for record in self:
            record.ecart = record.effectif_previsionnel - record.effectif_actuel