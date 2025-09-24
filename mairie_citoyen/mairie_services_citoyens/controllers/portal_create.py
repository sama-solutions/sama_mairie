# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal
from odoo.exceptions import ValidationError, AccessError
import logging

_logger = logging.getLogger(__name__)

class ServicesCitoyensPortalCreate(CustomerPortal):

    @http.route(['/my/requests/new'], type='http', auth='user', website=True, methods=['GET', 'POST'])
    def portal_request_create(self, **post):
        values = self._prepare_portal_layout_values()
        values.update({'page_name': 'request_create'})
        # Resolve optional type_code to type_id
        type_code = post.get('type_code') or ''
        type_id = int(post.get('type_id') or 0)
        type_map = {
            'attestation_residence': 'mairie_services_citoyens.services_item_attestation_residence',
            'certificat_vie': 'mairie_services_citoyens.services_item_certificat_vie',
            'collecte_encombrants': 'mairie_services_citoyens.services_item_collecte_encombrants',
        }
        if type_code and not type_id:
            xmlid = type_map.get(type_code)
            if xmlid:
                rec = request.env.ref(xmlid, raise_if_not_found=False)
                type_id = rec.id if rec else 0
        if request.httprequest.method == 'POST':
            try:
                description = post.get('description') or ''
                citoyen_id = int(post.get('citoyen_id') or 0)
                
                # Fallback si non transmis - vérifier si le modèle existe
                if not citoyen_id:
                    try:
                        if 'mairie.citoyen' in request.env:
                            citoyen = request.env['mairie.citoyen'].sudo().search([
                                ('partner_id', '=', request.env.user.partner_id.id)
                            ], limit=1)
                            citoyen_id = citoyen.id if citoyen else 0
                        else:
                            _logger.info("Module mairie.citoyen non installé, citoyen_id ignoré")
                            citoyen_id = 0
                    except Exception as e:
                        _logger.warning(f"Erreur lors de la recherche du citoyen: {e}")
                        citoyen_id = 0
                
                # Préparer les valeurs
                vals = {
                    'partner_id': request.env.user.partner_id.id,
                    'type_id': type_id,
                    'description': description,
                    'state': 'submitted',
                }
                
                # Ajouter citoyen_id seulement s'il est valide
                if citoyen_id:
                    vals['citoyen_id'] = citoyen_id
                
                # Créer la demande
                req = request.env['mairie.services_citoyens.request'].sudo().create(vals)
                return request.redirect('/my/requests/%d' % req.id)
                
            except ValidationError as e:
                _logger.error(f"Erreur de validation lors de la création: {e}")
                # Retourner au formulaire avec erreur
                values = self._prepare_portal_layout_values()
                values.update({
                    'page_name': 'request_create',
                    'error': str(e),
                    'types': request.env['mairie.services_citoyens.item'].sudo().search([]),
                    'selected_type_id': type_id,
                    'type_code': type_code
                })
                return request.render('mairie_services_citoyens.portal_request_create', values)
            
            except Exception as e:
                _logger.error(f"Erreur inattendue lors de la création: {e}")
                return request.redirect('/my/requests?error=creation_failed')
        # GET: afficher le formulaire
        try:
            types = request.env['mairie.services_citoyens.item'].sudo().search([])
            
            # Déterminer un citoyen principal éventuel (si le module existe)
            citoyen = None
            try:
                if 'mairie.citoyen' in request.env:
                    citoyen = request.env['mairie.citoyen'].sudo().search([
                        ('partner_id', '=', request.env.user.partner_id.id)
                    ], limit=1)
            except Exception as e:
                _logger.warning(f"Impossible de récupérer le citoyen: {e}")
            
            values.update({
                'types': types, 
                'citoyen': citoyen, 
                'selected_type_id': type_id, 
                'type_code': type_code
            })
            return request.render('mairie_services_citoyens.portal_request_create', values)
            
        except Exception as e:
            _logger.error(f"Erreur lors de l'affichage du formulaire: {e}")
            return request.redirect('/my/requests?error=form_error')
