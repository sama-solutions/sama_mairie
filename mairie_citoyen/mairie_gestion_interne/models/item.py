# -*- coding: utf-8 -*-
from odoo import models, fields

class GestionInterneItem(models.Model):
    _name = 'mairie.gestion_interne.item'
    _description = 'Élément gestion interne'
    _order = 'sequence, name'

    name = fields.Char(string='Nom', required=True)
    description = fields.Text(string='Description')
    sequence = fields.Integer(string='Ordre', default=10)
    active = fields.Boolean(default=True, string='Actif')
