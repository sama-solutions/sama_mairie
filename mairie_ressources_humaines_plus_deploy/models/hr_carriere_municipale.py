# -*- coding: utf-8 -*-

from datetime import datetime, timedelta
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError

class HrCarriereMunicipale(models.Model):
    """Gestion de la carrière et des mouvements des employés municipaux"""
    
    _name = 'hr.carriere.municipale'
    _description = 'Carrière Municipale'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date_mouvement desc'
    _rec_name = 'name'
    
    name = fields.Char(
        string='Référence mouvement',
        required=True,
        copy=False,
        readonly=True,
        default='/',
        tracking=True
    )
    
    employee_id = fields.Many2one(
        'hr.employee',
        string='Employé',
        required=True,
        ondelete='cascade',
        tracking=True
    )
    
    type_mouvement = fields.Selection([
        ('recrutement', 'Recrutement'),
        ('titularisation', 'Titularisation'),
        ('avancement_echelon', 'Avancement d\'Échelon'),
        ('promotion_grade', 'Promotion de Grade'),
        ('mutation', 'Mutation'),
        ('detachement', 'Détachement'),
        ('disponibilite', 'Mise en Disponibilité'),
        ('reintegration', 'Réintégration'),
        ('retraite', 'Départ à la Retraite'),
        ('demission', 'Démission'),
        ('licenciement', 'Licenciement'),
        ('deces', 'Décès'),
    ], string='Type de Mouvement', required=True, tracking=True)
    
    date_mouvement = fields.Date(
        string='Date du Mouvement',
        required=True,
        default=fields.Date.today,
        tracking=True
    )
    
    date_effet = fields.Date(
        string='Date d\'Effet',
        required=True,
        tracking=True,
        help="Date à partir de laquelle le mouvement prend effet"
    )
    
    # Informations avant mouvement
    ancien_poste_id = fields.Many2one(
        'hr.job',
        string='Ancien Poste',
        tracking=True
    )
    
    ancien_departement_id = fields.Many2one(
        'hr.department',
        string='Ancien Département',
        tracking=True
    )
    
    ancienne_categorie_fp = fields.Selection([
        ('a', 'Catégorie A'),
        ('b', 'Catégorie B'),
        ('c', 'Catégorie C'),
    ], string='Ancienne Catégorie FP', tracking=True)
    
    ancien_grade_fp = fields.Char(
        string='Ancien Grade',
        tracking=True
    )
    
    ancien_echelon_fp = fields.Integer(
        string='Ancien Échelon',
        tracking=True
    )
    
    ancien_indice_fp = fields.Integer(
        string='Ancien Indice',
        tracking=True
    )
    
    # Informations après mouvement
    nouveau_poste_id = fields.Many2one(
        'hr.job',
        string='Nouveau Poste',
        tracking=True
    )
    
    nouveau_departement_id = fields.Many2one(
        'hr.department',
        string='Nouveau Département',
        tracking=True
    )
    
    nouvelle_categorie_fp = fields.Selection([
        ('a', 'Catégorie A'),
        ('b', 'Catégorie B'),
        ('c', 'Catégorie C'),
    ], string='Nouvelle Catégorie FP', tracking=True)
    
    nouveau_grade_fp = fields.Char(
        string='Nouveau Grade',
        tracking=True
    )
    
    nouvel_echelon_fp = fields.Integer(
        string='Nouvel Échelon',
        tracking=True
    )
    
    nouvel_indice_fp = fields.Integer(
        string='Nouvel Indice',
        tracking=True
    )
    
    # Documents et références
    numero_decision = fields.Char(
        string='Numéro de Décision',
        required=True,
        tracking=True,
        help="Référence de l'acte administratif"
    )
    
    autorite_decision = fields.Selection([
        ('maire', 'Maire'),
        ('prefet', 'Préfet'),
        ('gouverneur', 'Gouverneur'),
        ('ministre', 'Ministre'),
        ('president', 'Président de la République'),
    ], string='Autorité de Décision', required=True)
    
    motif_mouvement = fields.Text(
        string='Motif du Mouvement',
        required=True,
        tracking=True
    )
    
    observations = fields.Text(
        string='Observations'
    )
    
    # Workflow
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('propose', 'Proposé'),
        ('valide', 'Validé'),
        ('execute', 'Exécuté'),
        ('annule', 'Annulé'),
    ], string='État', default='draft', tracking=True)
    
    # Champs calculés
    duree_depuis_mouvement = fields.Integer(
        string='Jours depuis mouvement',
        compute='_compute_duree_depuis_mouvement',
        help="Nombre de jours depuis ce mouvement"
    )
    
    impact_indice = fields.Integer(
        string='Impact sur l\'indice',
        compute='_compute_impact_indice',
        help="Différence d'indice due au mouvement"
    )
    
    is_promotion = fields.Boolean(
        string='Est une promotion',
        compute='_compute_is_promotion',
        help="Indique si le mouvement constitue une promotion"
    )
    
    # Pièces jointes
    document_ids = fields.Many2many(
        'ir.attachment',
        'carriere_document_rel',
        'carriere_id',
        'attachment_id',
        string='Documents'
    )
    
    @api.depends('date_mouvement')
    def _compute_duree_depuis_mouvement(self):
        """Calcule la durée depuis le mouvement"""
        for record in self:
            if record.date_mouvement:
                delta = fields.Date.today() - record.date_mouvement
                record.duree_depuis_mouvement = delta.days
            else:
                record.duree_depuis_mouvement = 0
    
    @api.depends('ancien_indice_fp', 'nouvel_indice_fp')
    def _compute_impact_indice(self):
        """Calcule l'impact sur l'indice"""
        for record in self:
            if record.ancien_indice_fp and record.nouvel_indice_fp:
                record.impact_indice = record.nouvel_indice_fp - record.ancien_indice_fp
            else:
                record.impact_indice = 0
    
    @api.depends('type_mouvement', 'impact_indice', 'ancienne_categorie_fp', 'nouvelle_categorie_fp')
    def _compute_is_promotion(self):
        """Détermine si c'est une promotion"""
        for record in self:
            promotion_types = ['avancement_echelon', 'promotion_grade']
            
            if record.type_mouvement in promotion_types:
                record.is_promotion = True
            elif record.impact_indice > 0:
                record.is_promotion = True
            elif (record.ancienne_categorie_fp and record.nouvelle_categorie_fp and
                  record.ancienne_categorie_fp > record.nouvelle_categorie_fp):
                record.is_promotion = True
            else:
                record.is_promotion = False
    
    @api.model
    def create(self, vals):
        """Génère automatiquement la référence"""
        if vals.get('name', '/') == '/':
            vals['name'] = self.env['ir.sequence'].next_by_code('hr.carriere.municipale') or '/'
        
        # Capturer les informations actuelles de l'employé
        if vals.get('employee_id'):
            employee = self.env['hr.employee'].browse(vals['employee_id'])
            if not vals.get('ancien_poste_id'):
                vals['ancien_poste_id'] = employee.job_id.id
            if not vals.get('ancien_departement_id'):
                vals['ancien_departement_id'] = employee.department_id.id
            if not vals.get('ancienne_categorie_fp'):
                vals['ancienne_categorie_fp'] = employee.categorie_fp
            if not vals.get('ancien_grade_fp'):
                vals['ancien_grade_fp'] = employee.grade_fp
            if not vals.get('ancien_echelon_fp'):
                vals['ancien_echelon_fp'] = employee.echelon_fp
            if not vals.get('ancien_indice_fp'):
                vals['ancien_indice_fp'] = employee.indice_fp
        
        return super().create(vals)
    
    def action_proposer(self):
        """Proposer le mouvement"""
        for record in self:
            if record.state != 'draft':
                raise UserError(_("Seuls les mouvements en brouillon peuvent être proposés."))
            
            record.state = 'propose'
            record.message_post(body=_("Mouvement proposé"))
    
    def action_valider(self):
        """Valider le mouvement"""
        for record in self:
            if record.state != 'propose':
                raise UserError(_("Seuls les mouvements proposés peuvent être validés."))
            
            record.state = 'valide'
            record.message_post(body=_("Mouvement validé"))
    
    def action_executer(self):
        """Exécuter le mouvement"""
        for record in self:
            if record.state != 'valide':
                raise UserError(_("Seuls les mouvements validés peuvent être exécutés."))
            
            # Appliquer les changements à l'employé
            record._appliquer_mouvement()
            
            record.state = 'execute'
            record.message_post(body=_("Mouvement exécuté"))
    
    def action_annuler(self):
        """Annuler le mouvement"""
        for record in self:
            if record.state == 'execute':
                raise UserError(_("Un mouvement exécuté ne peut pas être annulé."))
            
            record.state = 'annule'
            record.message_post(body=_("Mouvement annulé"))
    
    def _appliquer_mouvement(self):
        """Applique le mouvement à l'employé"""
        self.ensure_one()
        
        employee_vals = {}
        
        # Appliquer les changements selon le type de mouvement
        if self.type_mouvement == 'recrutement':
            employee_vals.update({
                'job_id': self.nouveau_poste_id.id,
                'department_id': self.nouveau_departement_id.id,
                'categorie_fp': self.nouvelle_categorie_fp,
                'grade_fp': self.nouveau_grade_fp,
                'echelon_fp': self.nouvel_echelon_fp,
                'date_titularisation': self.date_effet,
            })
        
        elif self.type_mouvement == 'titularisation':
            employee_vals.update({
                'date_titularisation': self.date_effet,
            })
        
        elif self.type_mouvement == 'avancement_echelon':
            employee_vals.update({
                'echelon_fp': self.nouvel_echelon_fp,
            })
        
        elif self.type_mouvement == 'promotion_grade':
            employee_vals.update({
                'categorie_fp': self.nouvelle_categorie_fp,
                'grade_fp': self.nouveau_grade_fp,
                'echelon_fp': self.nouvel_echelon_fp,
            })
        
        elif self.type_mouvement == 'mutation':
            employee_vals.update({
                'job_id': self.nouveau_poste_id.id,
                'department_id': self.nouveau_departement_id.id,
            })
        
        elif self.type_mouvement == 'detachement':
            employee_vals.update({
                'position_speciale': 'detachement',
            })
        
        elif self.type_mouvement == 'disponibilite':
            employee_vals.update({
                'position_speciale': 'disponibilite',
            })
        
        elif self.type_mouvement == 'reintegration':
            employee_vals.update({
                'position_speciale': 'activite',
                'job_id': self.nouveau_poste_id.id,
                'department_id': self.nouveau_departement_id.id,
            })
        
        elif self.type_mouvement in ['retraite', 'demission', 'licenciement', 'deces']:
            employee_vals.update({
                'active': False,
            })
        
        # Appliquer les changements
        if employee_vals:
            self.employee_id.with_context(skip_carriere_tracking=True).write(employee_vals)
        
        # Créer l'historique d'indice si nécessaire
        if self.impact_indice != 0:
            self.env['hr.employee.indice.history'].create({
                'employee_id': self.employee_id.id,
                'date_changement': self.date_effet,
                'ancien_indice': self.ancien_indice_fp,
                'nouvel_indice': self.nouvel_indice_fp,
                'motif_changement': self._get_motif_indice(),
                'numero_decision': self.numero_decision,
                'notes': f"Mouvement de carrière: {self.name}",
            })
    
    def _get_motif_indice(self):
        """Détermine le motif de changement d'indice"""
        motif_mapping = {
            'avancement_echelon': 'avancement',
            'promotion_grade': 'promotion',
            'recrutement': 'regularisation',
            'titularisation': 'regularisation',
        }
        return motif_mapping.get(self.type_mouvement, 'regularisation')
    
    @api.constrains('date_mouvement', 'date_effet')
    def _check_dates_coherentes(self):
        """Vérifie la cohérence des dates"""
        for record in self:
            if record.date_effet < record.date_mouvement:
                raise ValidationError(_(
                    "La date d'effet ne peut pas être antérieure à la date du mouvement."
                ))
    
    @api.constrains('ancien_echelon_fp', 'nouvel_echelon_fp')
    def _check_echelons_valides(self):
        """Vérifie que les échelons sont valides"""
        for record in self:
            if record.ancien_echelon_fp and (record.ancien_echelon_fp < 1 or record.ancien_echelon_fp > 10):
                raise ValidationError(_("L'ancien échelon doit être compris entre 1 et 10."))
            if record.nouvel_echelon_fp and (record.nouvel_echelon_fp < 1 or record.nouvel_echelon_fp > 10):
                raise ValidationError(_("Le nouvel échelon doit être compris entre 1 et 10."))
    
    @api.model
    def get_mouvements_en_attente(self):
        """Retourne les mouvements en attente de validation"""
        return self.search([('state', 'in', ['draft', 'propose'])])
    
    @api.model
    def get_statistiques_mouvements(self, date_debut=None, date_fin=None):
        """Retourne les statistiques de mouvements sur une période"""
        domain = [('state', '=', 'execute')]
        if date_debut:
            domain.append(('date_mouvement', '>=', date_debut))
        if date_fin:
            domain.append(('date_mouvement', '<=', date_fin))
        
        mouvements = self.search(domain)
        
        return {
            'total_mouvements': len(mouvements),
            'recrutements': len(mouvements.filtered(lambda m: m.type_mouvement == 'recrutement')),
            'promotions': len(mouvements.filtered(lambda m: m.is_promotion)),
            'mutations': len(mouvements.filtered(lambda m: m.type_mouvement == 'mutation')),
            'departs': len(mouvements.filtered(lambda m: m.type_mouvement in ['retraite', 'demission', 'licenciement'])),
        }