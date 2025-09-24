# -*- coding: utf-8 -*-

from odoo import http
from odoo.http import request

class InasaniDashboard(http.Controller):

    @http.route('/inasani/dashboard', type='http', auth='user')
    def main_dashboard(self, **kw):
        """Page principale du tableau de bord INASANI"""
        return request.render('inasani_dashboard.main_dashboard_template', {})

    @http.route('/inasani/dashboard/amm', type='http', auth='user')
    def amm_submenu(self, **kw):
        """Sous-menu AMM (Autorisations de Mise sur le Marché)"""
        return request.render('inasani_dashboard.amm_dashboard_template', {})

    @http.route('/inasani/dashboard/pv', type='http', auth='user')
    def pv_submenu(self, **kw):
        """Sous-menu Pharmacovigilance"""
        return request.render('inasani_dashboard.pv_dashboard_template', {})

    @http.route('/inasani/dashboard/medicaments', type='http', auth='user')
    def medicaments_submenu(self, **kw):
        """Sous-menu Médicaments"""
        return request.render('inasani_dashboard.medicaments_dashboard_template', {})

    @http.route('/inasani/dashboard/rama', type='http', auth='user')
    def rama_submenu(self, **kw):
        """Sous-menu RAMA (Registre National du Médicament)"""
        return request.render('inasani_dashboard.rama_dashboard_template', {})

    @http.route('/inasani/dashboard/config', type='http', auth='user')
    def config_submenu(self, **kw):
        """Sous-menu Configuration"""
        return request.render('inasani_dashboard.config_dashboard_template', {})