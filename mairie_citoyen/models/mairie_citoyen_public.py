# -*- coding: utf-8 -*-

from odoo import models, fields, api
from datetime import datetime, timedelta


class MairieCitoyenPublic(models.Model):
    _name = 'mairie.citoyen.public'
    _description = 'Statistiques Interface Publique (optionnel)'

    name = fields.Char(string='Intitulé', default='Statistiques Interface Publique')
    
    # Statistiques citoyens
    total_citoyens = fields.Integer(
        string='Total Citoyens',
        compute='_compute_stats_citoyens'
    )
    
    citoyens_avec_carte = fields.Integer(
        string='Citoyens avec carte',
        compute='_compute_stats_citoyens'
    )
    
    citoyens_sans_carte = fields.Integer(
        string='Citoyens sans carte',
        compute='_compute_stats_citoyens'
    )
    
    # Statistiques cartes
    total_cartes = fields.Integer(
        string='Total Cartes',
        compute='_compute_stats_cartes'
    )
    
    cartes_actives = fields.Integer(
        string='Cartes Actives',
        compute='_compute_stats_cartes'
    )
    
    cartes_expirees = fields.Integer(
        string='Cartes Expirées',
        compute='_compute_stats_cartes'
    )
    
    cartes_expire_bientot = fields.Integer(
        string='Cartes expirant bientôt',
        compute='_compute_stats_cartes'
    )
    
    # Statistiques par âge
    citoyens_jeunes = fields.Integer(
        string='Citoyens jeunes (18-30 ans)',
        compute='_compute_stats_age'
    )
    
    citoyens_adultes = fields.Integer(
        string='Citoyens adultes (31-60 ans)',
        compute='_compute_stats_age'
    )
    
    citoyens_seniors = fields.Integer(
        string='Citoyens seniors (60+ ans)',
        compute='_compute_stats_age'
    )

    @api.depends()
    def _compute_stats_citoyens(self):
        for record in self:
            citoyens = self.env['mairie.citoyen'].search([])
            record.total_citoyens = len(citoyens)
            record.citoyens_avec_carte = len(citoyens.filtered('carte_active_id'))
            record.citoyens_sans_carte = record.total_citoyens - record.citoyens_avec_carte

    @api.depends()
    def _compute_stats_cartes(self):
        for record in self:
            cartes = self.env['mairie.carte'].search([])
            record.total_cartes = len(cartes)
            record.cartes_actives = len(cartes.filtered(lambda c: c.state == 'active'))
            record.cartes_expirees = len(cartes.filtered('is_expired'))
            
            # Cartes expirant dans les 30 prochains jours
            today = fields.Date.today()
            expire_limit = today + timedelta(days=30)
            record.cartes_expire_bientot = len(cartes.filtered(
                lambda c: c.date_expiration and 
                         c.date_expiration <= expire_limit and 
                         c.date_expiration > today
            ))

    @api.depends()
    def _compute_stats_age(self):
        for record in self:
            citoyens = self.env['mairie.citoyen'].search([])
            record.citoyens_jeunes = len(citoyens.filtered(lambda c: 18 <= c.age <= 30))
            record.citoyens_adultes = len(citoyens.filtered(lambda c: 31 <= c.age <= 60))
            record.citoyens_seniors = len(citoyens.filtered(lambda c: c.age > 60))

    def action_view_citoyens(self):
        """Action pour voir tous les citoyens"""
        return {
            'type': 'ir.actions.act_window',
            'name': 'Citoyens',
            'res_model': 'mairie.citoyen',
            'view_mode': 'kanban,list,form',
            'target': 'current',
        }

    def action_view_cartes_actives(self):
        """Action pour voir les cartes actives"""
        return {
            'type': 'ir.actions.act_window',
            'name': 'Cartes Actives',
            'res_model': 'mairie.carte',
            'view_mode': 'list,form',
            'domain': [('state', '=', 'active')],
            'target': 'current',
        }

    def action_view_cartes_expire_bientot(self):
        """Action pour voir les cartes qui expirent bientôt"""
        today = fields.Date.today()
        expire_limit = today + timedelta(days=30)
        return {
            'type': 'ir.actions.act_window',
            'name': 'Cartes Expirant Bientôt',
            'res_model': 'mairie.carte',
            'view_mode': 'list,form',
            'domain': [
                ('date_expiration', '<=', expire_limit),
                ('date_expiration', '>', today),
                ('state', '=', 'active')
            ],
            'target': 'current',
        }

    def action_view_citoyens_sans_carte(self):
        """Action pour voir les citoyens sans carte"""
        return {
            'type': 'ir.actions.act_window',
            'name': 'Citoyens sans Carte',
            'res_model': 'mairie.citoyen',
            'view_mode': 'list,form',
            'domain': [('carte_active_id', '=', False)],
            'target': 'current',
        }