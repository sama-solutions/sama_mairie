# -*- coding: utf-8 -*-

from odoo import models, fields, api, _


class UrbanismeInfraction(models.Model):
    """Modèle pour les infractions d'urbanisme"""
    
    _name = 'urbanisme.infraction'
    _description = 'Infraction d\'Urbanisme'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date_constat desc'
    _rec_name = 'name'

    name = fields.Char(
        string='Référence infraction',
        required=True,
        copy=False,
        readonly=True,
        default='/',
        tracking=True
    )
    
    dossier_id = fields.Many2one(
        'urbanisme.dossier',
        string='Dossier',
        help="Dossier d'urbanisme concerné"
    )
    
    inspection_id = fields.Many2one(
        'urbanisme.inspection',
        string='Inspection',
        help="Inspection ayant révélé l'infraction"
    )
    
    type_infraction = fields.Selection([
        ('construction_sans_permis', 'Construction sans permis'),
        ('non_conformite', 'Non-conformité aux plans'),
        ('depassement_emprise', 'Dépassement d\'emprise'),
        ('autre', 'Autre'),
    ], string='Type d\'infraction', required=True, tracking=True)
    
    date_constat = fields.Date(
        string='Date de constat',
        default=fields.Date.today,
        required=True
    )
    
    description = fields.Text(
        string='Description',
        required=True
    )
    
    state = fields.Selection([
        ('constatee', 'Constatée'),
        ('notifiee', 'Notifiée'),
        ('regularisee', 'Régularisée'),
    ], string='Statut', default='constatee', tracking=True)
    
    @api.model
    def create(self, vals):
        if vals.get('name', '/') == '/':
            vals['name'] = self.env['ir.sequence'].next_by_code('urbanisme.infraction') or '/'
        return super().create(vals)