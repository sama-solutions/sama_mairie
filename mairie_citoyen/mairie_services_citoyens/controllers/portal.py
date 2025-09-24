# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal, pager as portal_pager

class ServicesCitoyensPortal(CustomerPortal):

    def _prepare_home_portal_values(self, counters):
        values = super()._prepare_home_portal_values(counters)
        if request.env.user.share:
            return values
        count = request.env['mairie.services_citoyens.request'].sudo().search_count([
            ('partner_id', '=', request.env.user.partner_id.id)
        ])
        values['services_requests_count'] = count
        return values

    @http.route(['/my/requests', '/my/requests/page/<int:page>'], type='http', auth='user', website=True)
    def portal_my_requests(self, page=1, **kw):
        values = self._prepare_portal_layout_values()
        partner = request.env.user.partner_id
        Request = request.env['mairie.services_citoyens.request']

        domain = [('partner_id', '=', partner.id)]
        # Filtres GET
        type_id = int(kw.get('type_id') or 0)
        state = kw.get('state') or ''
        if type_id:
            domain.append(('type_id', '=', type_id))
        if state:
            domain.append(('state', '=', state))

        searchbar_sortings = {
            'date': {'label': 'Date', 'order': 'create_date desc'},
            'name': {'label': 'Référence', 'order': 'name'},
            'state': {'label': 'Statut', 'order': 'state'},
        }
        sortby = kw.get('sortby', 'date')
        order = searchbar_sortings.get(sortby, searchbar_sortings['date'])['order']

        total = Request.search_count(domain)
        pager = portal_pager(url="/my/requests", total=total, page=page, step=self._items_per_page, url_args={'type_id': type_id or None, 'state': state or None, 'sortby': sortby})
        records = Request.search(domain, order=order, limit=self._items_per_page, offset=pager['offset'])

        types = request.env['mairie.services_citoyens.item'].sudo().search([])

        values.update({
            'requests': records,
            'pager': pager,
            'page_name': 'services_requests',
            'default_url': '/my/requests',
            'searchbar_sortings': searchbar_sortings,
            'sortby': sortby,
            'types': types,
            'selected_type_id': type_id,
            'selected_state': state,
        })
        return request.render('mairie_services_citoyens.portal_requests', values)

    @http.route(['/my/requests/<int:req_id>'], type='http', auth='user', website=True)
    def portal_my_request_detail(self, req_id, **kw):
        req = request.env['mairie.services_citoyens.request'].sudo().browse(req_id)
        if not req.exists() or req.partner_id != request.env.user.partner_id:
            return request.redirect('/my/requests')
        values = self._prepare_portal_layout_values()
        # Messages (fil d'activités simplifié): uniquement commentaires récents
        messages = request.env['mail.message'].sudo().search([
            ('model', '=', 'mairie.services_citoyens.request'),
            ('res_id', '=', req.id),
            ('message_type', '=', 'comment'),
        ], order='date desc', limit=15)
        values.update({'request': req, 'messages': messages, 'page_name': 'services_request_detail'})
        return request.render('mairie_services_citoyens.portal_request_detail', values)
