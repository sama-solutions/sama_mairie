# -*- coding: utf-8 -*-

from odoo import http
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal, pager as portal_pager

class MairieCitoyenPortal(CustomerPortal):

    def _prepare_home_portal_values(self, counters):
        values = super()._prepare_home_portal_values(counters)
        citoyen_count = request.env['mairie.citoyen'].search_count([
            ('partner_id', '=', request.env.user.partner_id.id)
        ])
        values['citoyen_count'] = citoyen_count
        return values

    @http.route(['/my/citizens', '/my/citizens/page/<int:page>'], type='http', auth="user", website=True)
    def portal_my_citizens(self, page=1, date_begin=None, date_end=None, sortby=None, **kw):
        values = self._prepare_portal_layout_values()
        partner = request.env.user.partner_id
        Citoyen = request.env['mairie.citoyen']

        domain = [('partner_id', '=', partner.id)]

        searchbar_sortings = {
            'date': {'label': 'Date de Naissance', 'order': 'date_naissance desc'},
            'name': {'label': 'Nom', 'order': 'name'},
        }
        if not sortby:
            sortby = 'date'
        sort_order = searchbar_sortings[sortby]['order']

        citoyen_count = Citoyen.search_count(domain)

        pager = portal_pager(
            url="/my/citizens",
            total=citoyen_count,
            page=page,
            step=self._items_per_page
        )

        citoyens = Citoyen.search(domain, order=sort_order, limit=self._items_per_page, offset=pager['offset'])

        values.update({
            'citoyens': citoyens,
            'page_name': 'citizen',
            'pager': pager,
            'default_url': '/my/citizens',
            'searchbar_sortings': searchbar_sortings,
            'sortby': sortby,
        })
        return request.render("mairie_citoyen.portal_my_citizens", values)

    @http.route(['/my/citizens/<int:citoyen_id>'], type='http', auth="user", website=True)
    def portal_my_citizen_detail(self, citoyen_id, **kw):
        citoyen = request.env['mairie.citoyen'].browse(citoyen_id)
        if not citoyen.exists() or citoyen.partner_id != request.env.user.partner_id:
            return request.redirect('/my')

        values = {
            'citoyen': citoyen,
            'page_name': 'citizen_detail',
        }
        return request.render("mairie_citoyen.portal_citizen_page", values)

    @http.route(['/my/mairie'], type='http', auth='user', website=True)
    def portal_mairie(self, **kwargs):
        # Préparer le contexte standard du portail
        values = self._prepare_portal_layout_values()
        partner = request.env.user.partner_id

        Citoyen = request.env['mairie.citoyen']
        Carte = request.env['mairie.carte']

        # Citoyens liés au partenaire
        citoyens_domain = [('partner_id', '=', partner.id)]
        citoyens = Citoyen.search(citoyens_domain, limit=5)
        citoyens_count = Citoyen.search_count(citoyens_domain)

        # Cartes actives liées à ces citoyens
        cards_active_domain = [
            ('citoyen_id.partner_id', '=', partner.id),
            ('state', '=', 'active'),
        ]
        cards_active_count = Carte.search_count(cards_active_domain)

        # Cartes expirant dans les 30 jours
        today = request.env['ir.config_parameter'].sudo()
        # Utiliser fields.Date via env
        from odoo.fields import Date as OdooDate
        now = OdooDate.context_today(request.env.user)
        warning_date = now and (now + OdooDate.delta(days=30)) if hasattr(OdooDate, 'delta') else None
        # Fallback si delta indisponible
        if not warning_date:
            from datetime import timedelta
            warning_date = now + timedelta(days=30)

        cards_expiring_domain = [
            ('citoyen_id.partner_id', '=', partner.id),
            ('state', '=', 'active'),
            ('date_expiration', '>=', now),
            ('date_expiration', '<=', warning_date),
        ]
        cartes_expirantes = Carte.search(cards_expiring_domain, order='date_expiration asc', limit=5)
        cards_expiring_count = Carte.search_count(cards_expiring_domain)

        values.update({
            'page_name': 'mairie',
            'breadcrumbs': [('/my', 'Mon Compte'), ('/my/mairie', 'Ma Mairie et Moi')],
            'citoyens': citoyens,
            'citoyens_count': citoyens_count,
            'cards_active_count': cards_active_count,
            'cartes_expirantes': cartes_expirantes,
            'cards_expiring_count': cards_expiring_count,
            # Placeholders pour modules à venir
            'requests_count': 0,
            'invoices_count': 0,
        })
        return request.render("mairie_citoyen.portal_mairie_template", values)

    @http.route(['/my/mairie/request/new'], type='http', auth='user', website=True)
    def portal_request_new(self, **kwargs):
        values = self._prepare_portal_layout_values()
        values.update({
            'page_name': 'request_new',
            'breadcrumbs': [('/my', 'Mon Compte'), ('/my/mairie', 'Ma Mairie et Moi'), ('/my/mairie/request/new', 'Créer une demande')],
        })
        return request.render("mairie_citoyen.portal_request_new", values)

    @http.route(['/my/mairie/complaint/new'], type='http', auth='user', website=True)
    def portal_complaint_new(self, **kwargs):
        values = self._prepare_portal_layout_values()
        values.update({
            'page_name': 'complaint_new',
            'breadcrumbs': [('/my', 'Mon Compte'), ('/my/mairie', 'Ma Mairie et Moi'), ('/my/mairie/complaint/new', 'Déposer une plainte')],
        })
        return request.render("mairie_citoyen.portal_complaint_new", values)
