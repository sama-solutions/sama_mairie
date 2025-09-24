# -*- coding: utf-8 -*-
from odoo import models, fields

class EquipementsItem(models.Model):
    _name = 'mairie.equipements.item'
    _description = 'Élément équipements'
    _order = 'sequence, name'

    name = fields.Char(string='Nom', required=True)
    description = fields.Text(string='Description')
    sequence = fields.Integer(string='Ordre', default=10)
    active = fields.Boolean(default=True, string='Actif')
