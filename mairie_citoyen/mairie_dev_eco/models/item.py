# -*- coding: utf-8 -*-
from odoo import models, fields

class DevEcoItem(models.Model):
    _name = 'mairie.dev_eco.item'
    _description = 'Élément développement économique'
    _order = 'sequence, name'

    name = fields.Char(string='Nom', required=True)
    description = fields.Text(string='Description')
    sequence = fields.Integer(string='Ordre', default=10)
    active = fields.Boolean(default=True, string='Actif')
