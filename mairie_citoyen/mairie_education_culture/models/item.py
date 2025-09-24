# -*- coding: utf-8 -*-
from odoo import models, fields

class EducationCultureItem(models.Model):
    _name = 'mairie.education_culture.item'
    _description = 'Élément éducation & culture'
    _order = 'sequence, name'

    name = fields.Char(string='Nom', required=True)
    description = fields.Text(string='Description')
    sequence = fields.Integer(string='Ordre', default=10)
    active = fields.Boolean(default=True, string='Actif')
