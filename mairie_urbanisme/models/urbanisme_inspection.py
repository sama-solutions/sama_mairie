# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import datetime, timedelta
import logging

_logger = logging.getLogger(__name__)


class UrbanismeInspection(models.Model):
    """Modèle pour les inspections d'urbanisme"""
    
    _name = 'urbanisme.inspection'
    _description = 'Inspection d\'Urbanisme'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date_prevue desc'
    _rec_name = 'name'

    # ========== CHAMPS PRINCIPAUX ==========
    
    name = fields.Char(
        string='Référence inspection',
        required=True,
        copy=False,
        readonly=True,
        default='/',
        tracking=True,
        help="Référence unique de l'inspection"
    )
    
    dossier_id = fields.Many2one(
        'urbanisme.dossier',
        string='Dossier',
        required=True,
        ondelete='cascade',
        tracking=True,
        help="Dossier d'urbanisme concerné"
    )
    
    type_inspection = fields.Selection([
        ('ouverture_chantier', 'Ouverture de chantier'),
        ('controle_conformite', 'Contrôle de conformité'),
        ('achevement_travaux', 'Achèvement des travaux'),
        ('controle_routine', 'Contrôle de routine'),
        ('suite_plainte', 'Suite à plainte'),
        ('controle_securite', 'Contrôle de sécurité'),
        ('verification_prescriptions', 'Vérification des prescriptions'),
    ], string='Type d\'inspection', required=True, tracking=True,
       help="Type d'inspection à réaliser")
    
    # ========== PLANIFICATION ==========
    
    date_prevue = fields.Datetime(
        string='Date prévue',
        required=True,
        tracking=True,
        help="Date et heure prévues pour l'inspection"
    )
    
    date_realisee = fields.Datetime(
        string='Date réalisée',
        tracking=True,
        help="Date et heure effectives de l'inspection"
    )
    
    # ========== INTERVENANTS ==========
    
    inspecteur_id = fields.Many2one(
        'res.users',
        string='Inspecteur principal',
        required=True,
        tracking=True,
        help="Agent responsable de l'inspection"
    )
    
    # ========== STATUT ==========
    
    state = fields.Selection([
        ('planifiee', 'Planifiée'),
        ('en_cours', 'En cours'),
        ('terminee', 'Terminée'),
        ('reportee', 'Reportée'),
        ('annulee', 'Annulée'),
    ], string='Statut', default='planifiee', tracking=True,
       help="Statut de l'inspection")
    
    # ========== RÉSULTATS ==========
    
    conforme = fields.Boolean(
        string='Conforme',
        help="Indique si la construction est conforme"
    )
    
    observations = fields.Text(
        string='Observations',
        help="Observations détaillées de l'inspection"
    )
    
    # ========== MÉTHODES CRUD ==========
    
    @api.model
    def create(self, vals):
        """Génère automatiquement la référence d'inspection"""
        if vals.get('name', '/') == '/':
            vals['name'] = self.env['ir.sequence'].next_by_code('urbanisme.inspection') or '/'
        
        return super().create(vals)
    
    # ========== ACTIONS MÉTIER ==========
    
    def action_commencer(self):
        """Commence l'inspection"""
        for record in self:
            if record.state != 'planifiee':
                raise UserError(_("Seules les inspections planifiées peuvent être commencées."))
            
            record.write({
                'state': 'en_cours',
                'date_realisee': fields.Datetime.now()
            })
    
    def action_terminer(self):
        """Termine l'inspection"""
        for record in self:
            if record.state != 'en_cours':
                raise UserError(_("L'inspection doit être en cours pour être terminée."))
            
            record.state = 'terminee'