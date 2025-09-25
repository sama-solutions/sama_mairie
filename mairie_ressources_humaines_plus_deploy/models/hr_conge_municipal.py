# -*- coding: utf-8 -*-

from datetime import datetime, timedelta
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError

class HrLeaveInheritMunicipal(models.Model):
    """Extension des congés pour les spécificités municipales"""
    
    _inherit = 'hr.leave'
    
    # Spécificités fonction publique sénégalaise
    is_conge_fp = fields.Boolean(
        string='Congé Fonction Publique',
        related='holiday_status_id.is_fonction_publique',
        readonly=True
    )
    
    numero_autorisation = fields.Char(
        string='Numéro d\'Autorisation',
        help="Numéro de l'autorisation administrative"
    )
    
    autorite_autorisation = fields.Selection([
        ('chef_service', 'Chef de Service'),
        ('directeur_rh', 'Directeur RH'),
        ('secretaire_general', 'Secrétaire Général'),
        ('maire', 'Maire'),
        ('prefet', 'Préfet'),
    ], string='Autorité d\'Autorisation')
    
    motif_detaille = fields.Text(
        string='Motif Détaillé',
        help="Motif détaillé du congé selon la réglementation"
    )
    
    pieces_justificatives = fields.Text(
        string='Pièces Justificatives',
        help="Liste des pièces justificatives fournies"
    )
    
    date_reprise_effective = fields.Date(
        string='Date de Reprise Effective',
        help="Date effective de reprise du travail"
    )
    
    prolongation_ids = fields.One2many(
        'hr.conge.prolongation',
        'conge_id',
        string='Prolongations'
    )
    
    interruption_ids = fields.One2many(
        'hr.conge.interruption',
        'conge_id',
        string='Interruptions'
    )
    
    # Champs calculés
    duree_effective = fields.Integer(
        string='Durée Effective (jours)',
        compute='_compute_duree_effective',
        help="Durée effective en tenant compte des prolongations et interruptions"
    )
    
    is_prolonge = fields.Boolean(
        string='Congé Prolongé',
        compute='_compute_is_prolonge'
    )
    
    is_interrompu = fields.Boolean(
        string='Congé Interrompu',
        compute='_compute_is_interrompu'
    )
    
    solde_avant_conge = fields.Float(
        string='Solde Avant Congé',
        help="Solde de congés avant ce congé"
    )
    
    solde_apres_conge = fields.Float(
        string='Solde Après Congé',
        compute='_compute_solde_apres_conge'
    )
    
    @api.depends('number_of_days', 'prolongation_ids.duree_jours', 'interruption_ids.duree_jours')
    def _compute_duree_effective(self):
        """Calcule la durée effective du congé"""
        for record in self:
            duree_base = record.number_of_days or 0
            duree_prolongations = sum(record.prolongation_ids.mapped('duree_jours'))
            duree_interruptions = sum(record.interruption_ids.mapped('duree_jours'))
            
            record.duree_effective = duree_base + duree_prolongations - duree_interruptions
    
    @api.depends('prolongation_ids')
    def _compute_is_prolonge(self):
        """Détermine si le congé est prolongé"""
        for record in self:
            record.is_prolonge = bool(record.prolongation_ids)
    
    @api.depends('interruption_ids')
    def _compute_is_interrompu(self):
        """Détermine si le congé est interrompu"""
        for record in self:
            record.is_interrompu = bool(record.interruption_ids)
    
    @api.depends('solde_avant_conge', 'duree_effective')
    def _compute_solde_apres_conge(self):
        """Calcule le solde après congé"""
        for record in self:
            if record.holiday_status_id.requires_allocation == 'yes':
                record.solde_apres_conge = record.solde_avant_conge - record.duree_effective
            else:
                record.solde_apres_conge = record.solde_avant_conge
    
    def action_prolonger_conge(self):
        """Action pour prolonger le congé"""
        self.ensure_one()
        
        return {
            'type': 'ir.actions.act_window',
            'name': 'Prolonger le Congé',
            'res_model': 'hr.conge.prolongation',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_conge_id': self.id,
                'default_date_debut': self.date_to + timedelta(days=1),
            },
        }
    
    def action_interrompre_conge(self):
        """Action pour interrompre le congé"""
        self.ensure_one()
        
        return {
            'type': 'ir.actions.act_window',
            'name': 'Interrompre le Congé',
            'res_model': 'hr.conge.interruption',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_conge_id': self.id,
            },
        }
    
    @api.model
    def create(self, vals):
        """Capture le solde avant congé"""
        if vals.get('employee_id') and vals.get('holiday_status_id'):
            employee = self.env['hr.employee'].browse(vals['employee_id'])
            leave_type = self.env['hr.leave.type'].browse(vals['holiday_status_id'])
            
            if leave_type.requires_allocation == 'yes':
                # Calculer le solde actuel
                allocations = self.env['hr.leave.allocation'].search([
                    ('employee_id', '=', employee.id),
                    ('holiday_status_id', '=', leave_type.id),
                    ('state', '=', 'validate')
                ])
                
                leaves = self.env['hr.leave'].search([
                    ('employee_id', '=', employee.id),
                    ('holiday_status_id', '=', leave_type.id),
                    ('state', '=', 'validate')
                ])
                
                total_allocated = sum(allocations.mapped('number_of_days'))
                total_taken = sum(leaves.mapped('number_of_days'))
                
                vals['solde_avant_conge'] = total_allocated - total_taken
        
        return super().create(vals)


class HrCongeProlongation(models.Model):
    """Prolongations de congés"""
    
    _name = 'hr.conge.prolongation'
    _description = 'Prolongation de Congé'
    _order = 'date_debut desc'
    
    conge_id = fields.Many2one(
        'hr.leave',
        string='Congé',
        required=True,
        ondelete='cascade'
    )
    
    date_debut = fields.Date(
        string='Date de Début',
        required=True
    )
    
    date_fin = fields.Date(
        string='Date de Fin',
        required=True
    )
    
    duree_jours = fields.Integer(
        string='Durée (jours)',
        compute='_compute_duree_jours',
        store=True
    )
    
    motif = fields.Text(
        string='Motif de la Prolongation',
        required=True
    )
    
    numero_autorisation = fields.Char(
        string='Numéro d\'Autorisation',
        required=True
    )
    
    autorite_autorisation = fields.Selection([
        ('chef_service', 'Chef de Service'),
        ('directeur_rh', 'Directeur RH'),
        ('secretaire_general', 'Secrétaire Général'),
        ('maire', 'Maire'),
        ('prefet', 'Préfet'),
    ], string='Autorité d\'Autorisation', required=True)
    
    pieces_justificatives = fields.Text(
        string='Pièces Justificatives'
    )
    
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('demande', 'Demandée'),
        ('approuve', 'Approuvée'),
        ('refuse', 'Refusée'),
    ], string='État', default='draft')
    
    @api.depends('date_debut', 'date_fin')
    def _compute_duree_jours(self):
        """Calcule la durée en jours"""
        for record in self:
            if record.date_debut and record.date_fin:
                delta = record.date_fin - record.date_debut
                record.duree_jours = delta.days + 1
            else:
                record.duree_jours = 0
    
    @api.constrains('date_debut', 'date_fin')
    def _check_dates_coherentes(self):
        """Vérifie la cohérence des dates"""
        for record in self:
            if record.date_fin <= record.date_debut:
                raise ValidationError(_(
                    "La date de fin doit être postérieure à la date de début."
                ))
    
    @api.constrains('date_debut', 'conge_id')
    def _check_date_debut_coherente(self):
        """Vérifie que la prolongation commence après le congé"""
        for record in self:
            if record.conge_id and record.date_debut <= record.conge_id.date_to:
                raise ValidationError(_(
                    "La prolongation doit commencer après la fin du congé initial."
                ))


class HrCongeInterruption(models.Model):
    """Interruptions de congés"""
    
    _name = 'hr.conge.interruption'
    _description = 'Interruption de Congé'
    _order = 'date_debut desc'
    
    conge_id = fields.Many2one(
        'hr.leave',
        string='Congé',
        required=True,
        ondelete='cascade'
    )
    
    date_debut = fields.Date(
        string='Date de Début Interruption',
        required=True
    )
    
    date_fin = fields.Date(
        string='Date de Fin Interruption',
        required=True
    )
    
    duree_jours = fields.Integer(
        string='Durée (jours)',
        compute='_compute_duree_jours',
        store=True
    )
    
    motif = fields.Selection([
        ('rappel_service', 'Rappel de Service'),
        ('urgence_familiale', 'Urgence Familiale'),
        ('maladie', 'Maladie'),
        ('convocation_administrative', 'Convocation Administrative'),
        ('autre', 'Autre'),
    ], string='Motif', required=True)
    
    motif_autre = fields.Char(
        string='Autre Motif',
        help="Préciser si motif = Autre"
    )
    
    numero_decision = fields.Char(
        string='Numéro de Décision'
    )
    
    observations = fields.Text(
        string='Observations'
    )
    
    @api.depends('date_debut', 'date_fin')
    def _compute_duree_jours(self):
        """Calcule la durée en jours"""
        for record in self:
            if record.date_debut and record.date_fin:
                delta = record.date_fin - record.date_debut
                record.duree_jours = delta.days + 1
            else:
                record.duree_jours = 0
    
    @api.constrains('date_debut', 'date_fin')
    def _check_dates_coherentes(self):
        """Vérifie la cohérence des dates"""
        for record in self:
            if record.date_fin <= record.date_debut:
                raise ValidationError(_(
                    "La date de fin doit être postérieure à la date de début."
                ))
    
    @api.constrains('date_debut', 'date_fin', 'conge_id')
    def _check_interruption_dans_conge(self):
        """Vérifie que l'interruption est dans la période du congé"""
        for record in self:
            if record.conge_id:
                if (record.date_debut < record.conge_id.date_from or 
                    record.date_fin > record.conge_id.date_to):
                    raise ValidationError(_(
                        "L'interruption doit être comprise dans la période du congé."
                    ))


class HrCongeStatistiques(models.Model):
    """Statistiques de congés par employé"""
    
    _name = 'hr.conge.statistiques'
    _description = 'Statistiques Congés'
    _auto = False
    _rec_name = 'employee_id'
    
    employee_id = fields.Many2one('hr.employee', string='Employé')
    annee = fields.Integer(string='Année')
    type_conge_id = fields.Many2one('hr.leave.type', string='Type de Congé')
    
    nb_conges = fields.Integer(string='Nombre de Congés')
    total_jours = fields.Float(string='Total Jours')
    moyenne_duree = fields.Float(string='Durée Moyenne')
    
    nb_prolongations = fields.Integer(string='Nombre de Prolongations')
    nb_interruptions = fields.Integer(string='Nombre d\'Interruptions')
    
    def init(self):
        """Créer la vue SQL"""
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute("""
            CREATE OR REPLACE VIEW %s AS (
                SELECT
                    row_number() OVER () AS id,
                    hl.employee_id,
                    EXTRACT(year FROM hl.date_from) AS annee,
                    hl.holiday_status_id AS type_conge_id,
                    COUNT(hl.id) AS nb_conges,
                    SUM(hl.number_of_days) AS total_jours,
                    AVG(hl.number_of_days) AS moyenne_duree,
                    COUNT(hp.id) AS nb_prolongations,
                    COUNT(hi.id) AS nb_interruptions
                FROM hr_leave hl
                LEFT JOIN hr_conge_prolongation hp ON hp.conge_id = hl.id
                LEFT JOIN hr_conge_interruption hi ON hi.conge_id = hl.id
                WHERE hl.state = 'validate'
                GROUP BY hl.employee_id, EXTRACT(year FROM hl.date_from), hl.holiday_status_id
            )
        """ % self._table)