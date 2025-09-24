# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class UrbanismeLotissement(models.Model):
    """Modèle pour les lotissements"""
    
    _name = 'urbanisme.lotissement'
    _description = 'Lotissement'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date_creation desc'
    _rec_name = 'name'

    name = fields.Char(
        string='Nom du lotissement',
        required=True,
        tracking=True,
        help="Nom du projet de lotissement"
    )
    
    dossier_id = fields.Many2one(
        'urbanisme.dossier',
        string='Dossier d\'autorisation',
        help="Dossier d'autorisation de lotir"
    )
    
    promoteur_id = fields.Many2one(
        'res.partner',
        string='Promoteur',
        required=True,
        help="Promoteur du lotissement"
    )
    
    superficie_totale = fields.Float(
        string='Superficie totale (m²)',
        required=True,
        digits=(12, 2),
        help="Superficie totale du lotissement"
    )
    
    nombre_parcelles = fields.Integer(
        string='Nombre de parcelles',
        required=True,
        help="Nombre total de parcelles"
    )
    
    superficie_equipements = fields.Float(
        string='Superficie équipements (m²)',
        digits=(12, 2),
        help="Superficie réservée aux équipements collectifs"
    )
    
    date_creation = fields.Date(
        string='Date de création',
        default=fields.Date.today,
        required=True
    )
    
    state = fields.Selection([
        ('projet', 'Projet'),
        ('autorise', 'Autorisé'),
        ('en_cours', 'En cours de réalisation'),
        ('termine', 'Terminé'),
        ('archive', 'Archivé'),
    ], string='Statut', default='projet', tracking=True)
    
    description = fields.Text(
        string='Description',
        help="Description du projet de lotissement"
    )
    
    @api.constrains('superficie_totale', 'superficie_equipements')
    def _check_superficies(self):
        for record in self:
            if record.superficie_equipements > record.superficie_totale:
                raise ValidationError(_("La superficie des équipements ne peut pas dépasser la superficie totale."))