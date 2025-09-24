# -*- coding: utf-8 -*-
from odoo import models, fields

class DomaineForetsItem(models.Model):
    _name = 'mairie.domaine_forets.item'
    _description = 'Élément domaines & forêts'
    _order = 'sequence, name'

    name = fields.Char(string='Nom', required=True)
    description = fields.Text(string='Description')
    sequence = fields.Integer(string='Ordre', default=10)
    active = fields.Boolean(default=True, string='Actif')
