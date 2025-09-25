# -*- coding: utf-8 -*-

from odoo import models, fields, api

class HrFormationType(models.Model):
    """Types de formations avec règles de périodicité"""
    
    _name = 'hr.formation.type'
    _description = 'Type de Formation Municipale'
    _order = 'sequence, name'
    
    name = fields.Char('Nom Formation', required=True)
    sequence = fields.Integer('Séquence', default=10)
    
    type_formation = fields.Selection([
        ('obligatoire', 'Formation Obligatoire'),
        ('continue', 'Formation Continue'),
        ('specialisation', 'Spécialisation'),
        ('recyclage', 'Recyclage'),
    ], string='Type', required=True, default='obligatoire')
    
    is_obligatoire = fields.Boolean(
        'Formation Obligatoire',
        compute='_compute_is_obligatoire',
        store=True
    )
    
    periodicite_mois = fields.Integer(
        'Périodicité (mois)',
        help="Fréquence de recyclage en mois (0 = une seule fois)"
    )
    
    duree_standard_heures = fields.Float(
        'Durée Standard (heures)',
        help="Durée standard de la formation"
    )
    
    description = fields.Text('Description')
    objectifs = fields.Text('Objectifs pédagogiques')
    prerequis = fields.Text('Prérequis')
    public_cible = fields.Text('Public cible')
    active = fields.Boolean('Actif', default=True)
    
    @api.depends('type_formation')
    def _compute_is_obligatoire(self):
        for record in self:
            record.is_obligatoire = record.type_formation == 'obligatoire'