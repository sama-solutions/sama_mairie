# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class HrCompetence(models.Model):
    """Référentiel des compétences municipales"""
    
    _name = 'hr.competence'
    _description = 'Compétence'
    _order = 'categorie_id, sequence, name'
    
    name = fields.Char(
        string='Nom de la Compétence',
        required=True,
        translate=True
    )
    
    code = fields.Char(
        string='Code',
        required=True,
        size=10,
        help="Code unique de la compétence"
    )
    
    description = fields.Text(
        string='Description',
        translate=True
    )
    
    categorie_id = fields.Many2one(
        'hr.competence.categorie',
        string='Catégorie',
        required=True
    )
    
    type_competence = fields.Selection([
        ('technique', 'Technique'),
        ('comportementale', 'Comportementale'),
        ('manageriale', 'Managériale'),
        ('linguistique', 'Linguistique'),
        ('informatique', 'Informatique'),
    ], string='Type', required=True)
    
    niveau_requis_min = fields.Selection([
        ('1', 'Débutant'),
        ('2', 'Intermédiaire'),
        ('3', 'Confirmé'),
        ('4', 'Expert'),
        ('5', 'Maître'),
    ], string='Niveau Minimum Requis', default='2')
    
    sequence = fields.Integer(string='Séquence', default=10)
    active = fields.Boolean(string='Actif', default=True)
    
    # Relations
    poste_ids = fields.Many2many(
        'hr.job',
        'job_competence_rel',
        'competence_id',
        'job_id',
        string='Postes Concernés'
    )
    
    formation_ids = fields.Many2many(
        'hr.formation.type',
        'formation_competence_rel',
        'competence_id',
        'formation_id',
        string='Formations Associées'
    )
    
    @api.constrains('code')
    def _check_code_unique(self):
        """Vérifie l'unicité du code"""
        for record in self:
            if self.search_count([('code', '=', record.code), ('id', '!=', record.id)]) > 0:
                raise ValidationError(_("Le code de compétence doit être unique."))


class HrCompetenceCategorie(models.Model):
    """Catégories de compétences"""
    
    _name = 'hr.competence.categorie'
    _description = 'Catégorie de Compétence'
    _order = 'sequence, name'
    
    name = fields.Char(
        string='Nom de la Catégorie',
        required=True,
        translate=True
    )
    
    description = fields.Text(
        string='Description',
        translate=True
    )
    
    sequence = fields.Integer(string='Séquence', default=10)
    active = fields.Boolean(string='Actif', default=True)
    
    competence_ids = fields.One2many(
        'hr.competence',
        'categorie_id',
        string='Compétences'
    )


class HrEmployeeCompetence(models.Model):
    """Compétences des employés avec niveaux"""
    
    _name = 'hr.employee.competence'
    _description = 'Compétence Employé'
    _order = 'employee_id, competence_id'
    
    employee_id = fields.Many2one(
        'hr.employee',
        string='Employé',
        required=True,
        ondelete='cascade'
    )
    
    competence_id = fields.Many2one(
        'hr.competence',
        string='Compétence',
        required=True
    )
    
    niveau_actuel = fields.Selection([
        ('1', 'Débutant'),
        ('2', 'Intermédiaire'),
        ('3', 'Confirmé'),
        ('4', 'Expert'),
        ('5', 'Maître'),
    ], string='Niveau Actuel', required=True)
    
    niveau_requis = fields.Selection([
        ('1', 'Débutant'),
        ('2', 'Intermédiaire'),
        ('3', 'Confirmé'),
        ('4', 'Expert'),
        ('5', 'Maître'),
    ], string='Niveau Requis', related='competence_id.niveau_requis_min', readonly=True)
    
    ecart_niveau = fields.Integer(
        string='Écart de Niveau',
        compute='_compute_ecart_niveau',
        store=True,
        help="Différence entre niveau requis et niveau actuel"
    )
    
    date_evaluation = fields.Date(
        string='Date d\'Évaluation',
        default=fields.Date.today
    )
    
    evaluateur_id = fields.Many2one(
        'hr.employee',
        string='Évaluateur'
    )
    
    mode_acquisition = fields.Selection([
        ('formation', 'Formation'),
        ('experience', 'Expérience'),
        ('autoformation', 'Auto-formation'),
        ('certification', 'Certification'),
    ], string='Mode d\'Acquisition')
    
    date_acquisition = fields.Date(
        string='Date d\'Acquisition'
    )
    
    certification = fields.Char(
        string='Certification',
        help="Nom de la certification obtenue"
    )
    
    date_expiration = fields.Date(
        string='Date d\'Expiration',
        help="Date d'expiration de la certification"
    )
    
    notes = fields.Text(
        string='Notes'
    )
    
    # Champs calculés
    is_competence_acquise = fields.Boolean(
        string='Compétence Acquise',
        compute='_compute_competence_acquise',
        help="Indique si le niveau requis est atteint"
    )
    
    is_certification_expiree = fields.Boolean(
        string='Certification Expirée',
        compute='_compute_certification_expiree'
    )
    
    @api.depends('niveau_actuel', 'niveau_requis')
    def _compute_ecart_niveau(self):
        """Calcule l'écart de niveau"""
        for record in self:
            if record.niveau_actuel and record.niveau_requis:
                record.ecart_niveau = int(record.niveau_requis) - int(record.niveau_actuel)
            else:
                record.ecart_niveau = 0
    
    @api.depends('ecart_niveau')
    def _compute_competence_acquise(self):
        """Détermine si la compétence est acquise"""
        for record in self:
            record.is_competence_acquise = record.ecart_niveau <= 0
    
    @api.depends('date_expiration')
    def _compute_certification_expiree(self):
        """Vérifie si la certification est expirée"""
        for record in self:
            if record.date_expiration:
                record.is_certification_expiree = record.date_expiration < fields.Date.today()
            else:
                record.is_certification_expiree = False
    
    @api.constrains('employee_id', 'competence_id')
    def _check_competence_unique(self):
        """Vérifie l'unicité de la compétence par employé"""
        for record in self:
            if self.search_count([
                ('employee_id', '=', record.employee_id.id),
                ('competence_id', '=', record.competence_id.id),
                ('id', '!=', record.id)
            ]) > 0:
                raise ValidationError(_(
                    "Cette compétence est déjà définie pour cet employé."
                ))


class HrEmployeeInheritCompetences(models.Model):
    """Extension du modèle employé pour les compétences"""
    
    _inherit = 'hr.employee'
    
    competence_ids = fields.One2many(
        'hr.employee.competence',
        'employee_id',
        string='Compétences'
    )
    
    nb_competences_acquises = fields.Integer(
        string='Compétences Acquises',
        compute='_compute_competences_stats'
    )
    
    nb_competences_manquantes = fields.Integer(
        string='Compétences Manquantes',
        compute='_compute_competences_stats'
    )
    
    taux_competences_acquises = fields.Float(
        string='Taux de Compétences Acquises (%)',
        compute='_compute_competences_stats'
    )
    
    competences_conformes = fields.Boolean(
        string='Compétences Conformes',
        compute='_compute_competences_stats',
        help="Toutes les compétences requises sont acquises"
    )
    
    @api.depends('competence_ids.is_competence_acquise')
    def _compute_competences_stats(self):
        """Calcule les statistiques de compétences"""
        for record in self:
            competences = record.competence_ids
            acquises = competences.filtered('is_competence_acquise')
            
            record.nb_competences_acquises = len(acquises)
            record.nb_competences_manquantes = len(competences) - len(acquises)
            
            if competences:
                record.taux_competences_acquises = (len(acquises) / len(competences)) * 100
                record.competences_conformes = len(acquises) == len(competences)
            else:
                record.taux_competences_acquises = 0
                record.competences_conformes = True
    
    def action_evaluer_competences(self):
        """Action pour évaluer les compétences"""
        self.ensure_one()
        
        # Créer les compétences requises pour le poste si elles n'existent pas
        if self.job_id:
            competences_requises = self.job_id.competence_ids
            competences_existantes = self.competence_ids.mapped('competence_id')
            
            for competence in competences_requises:
                if competence not in competences_existantes:
                    self.env['hr.employee.competence'].create({
                        'employee_id': self.id,
                        'competence_id': competence.id,
                        'niveau_actuel': '1',  # Débutant par défaut
                        'evaluateur_id': self.env.user.employee_id.id,
                    })
        
        return {
            'type': 'ir.actions.act_window',
            'name': f'Compétences de {self.name}',
            'res_model': 'hr.employee.competence',
            'view_mode': 'tree,form',
            'domain': [('employee_id', '=', self.id)],
            'context': {'default_employee_id': self.id},
        }
    
    def action_plan_formation_competences(self):
        """Planifier des formations selon les compétences manquantes"""
        self.ensure_one()
        
        competences_manquantes = self.competence_ids.filtered(
            lambda c: not c.is_competence_acquise
        )
        
        formations_suggerees = []
        for competence in competences_manquantes:
            formations = competence.competence_id.formation_ids
            formations_suggerees.extend(formations.ids)
        
        if formations_suggerees:
            return {
                'type': 'ir.actions.act_window',
                'name': 'Formations Suggérées',
                'res_model': 'hr.formation.type',
                'view_mode': 'tree,form',
                'domain': [('id', 'in', formations_suggerees)],
            }
        else:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Aucune formation suggérée',
                    'message': 'Aucune formation n\'est associée aux compétences manquantes.',
                    'type': 'info',
                }
            }


class HrJobInheritCompetences(models.Model):
    """Extension du modèle poste pour les compétences"""
    
    _inherit = 'hr.job'
    
    competence_ids = fields.Many2many(
        'hr.competence',
        'job_competence_rel',
        'job_id',
        'competence_id',
        string='Compétences Requises'
    )
    
    def action_analyser_competences_equipe(self):
        """Analyser les compétences de l'équipe sur ce poste"""
        self.ensure_one()
        
        employees = self.env['hr.employee'].search([
            ('job_id', '=', self.id),
            ('active', '=', True)
        ])
        
        if not employees:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Aucun employé',
                    'message': 'Aucun employé n\'occupe actuellement ce poste.',
                    'type': 'info',
                }
            }
        
        return {
            'type': 'ir.actions.act_window',
            'name': f'Compétences - {self.name}',
            'res_model': 'hr.employee.competence',
            'view_mode': 'tree,form',
            'domain': [('employee_id', 'in', employees.ids)],
            'context': {
                'group_by': ['employee_id', 'competence_id'],
                'search_default_competences_manquantes': 1,
            },
        }