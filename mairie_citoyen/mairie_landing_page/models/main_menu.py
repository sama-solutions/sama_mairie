# -*- coding: utf-8 -*-

from odoo import models, fields

class MainMenu(models.Model):
    _name = 'mairie.main.menu'
    _description = 'Landing Page Interne de la Mairie'

    name = fields.Char(string='Nom', required=True)
