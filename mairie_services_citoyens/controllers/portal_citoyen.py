# -*- coding: utf-8 -*-

import json
import logging
from datetime import datetime, timedelta
from odoo import http, fields, _
from odoo.http import request
from odoo.exceptions import ValidationError, AccessError, UserError
from odoo.addons.portal.controllers.portal import CustomerPortal

_logger = logging.getLogger(__name__)


class PortalCitoyen(CustomerPortal):
    """Portail Citoyen pour SAMA MAIRIE
    
    Task 56: Portail citoyen de base
    - Interface web dédiée aux citoyens
    - Accès sécurisé aux services municipaux
    - Navigation intuitive et responsive
    - Intégration avec l'API multi-commune
    """

    def _prepare_home_values(self, counters):
        """Prépare les valeurs pour la page d'accueil du portail"""
        values = super()._prepare_home_values(counters)
        
        # Ajouter les compteurs spécifiques aux citoyens
        if request.env.user.has_group('base.group_portal'):
            citizen = self._get_current_citizen()
            if citizen:
                values.update({
                    'citizen': citizen,
                    'presences_count': len(citizen.presence_communale_ids),
                    'services_count': len(citizen.service_demande_ids),
                    'active_presences': citizen.presence_communale_ids.filtered(lambda p: p.statut == 'active'),
                    'pending_services': citizen.service_demande_ids.filtered(lambda s: s.statut in ['submitted', 'in_progress'])
                })
        
        return values

    @http.route('/my', type='http', auth="user", website=True)
    def home(self, **kw):
        """Page d'accueil du portail citoyen"""
        values = self._prepare_home_values([])
        
        # Vérifier si l'utilisateur est un citoyen
        citizen = self._get_current_citizen()
        if not citizen:
            # Rediriger vers la création de profil citoyen
            return request.redirect('/my/citizen/create')
        
        return request.render("mairie_services_citoyens.portal_my_home", values)

    @http.route('/my/citizen', type='http', auth="user", website=True)
    def portal_my_citizen(self, **kw):
        """Page de profil du citoyen"""
        citizen = self._get_current_citizen()
        if not citizen:
            return request.redirect('/my/citizen/create')
        
        values = {
            'citizen': citizen,
            'page_name': 'citizen',
            'default_url': '/my/citizen',
        }
        
        return request.render("mairie_services_citoyens.portal_my_citizen", values)

    @http.route('/my/citizen/create', type='http', auth="user", website=True)
    def portal_citizen_create(self, **kw):
        """Page de création de profil citoyen"""
        # Vérifier si l'utilisateur a déjà un profil citoyen
        citizen = self._get_current_citizen()
        if citizen:
            return request.redirect('/my/citizen')
        
        values = {
            'page_name': 'citizen_create',
            'default_url': '/my/citizen/create',
            'error': {},
            'error_message': []
        }
        
        return request.render("mairie_services_citoyens.portal_citizen_create", values)

    @http.route('/my/citizen/create', type='http', auth="user", website=True, methods=['POST'], csrf=False)
    def portal_citizen_create_submit(self, **post):
        """Soumission du formulaire de création de profil citoyen"""
        try:
            # Validation des données
            error, error_message = self._validate_citizen_data(post)
            if error:
                values = {
                    'page_name': 'citizen_create',
                    'default_url': '/my/citizen/create',
                    'error': error,
                    'error_message': error_message,
                    'post': post
                }
                return request.render("mairie_services_citoyens.portal_citizen_create", values)
            
            # Créer le profil citoyen
            citizen = self._create_citizen_profile(post)
            
            # Rediriger vers le profil
            return request.redirect('/my/citizen')
            
        except Exception as e:
            _logger.error(f"Erreur création profil citoyen: {str(e)}")
            values = {
                'page_name': 'citizen_create',
                'default_url': '/my/citizen/create',
                'error': {'general': True},
                'error_message': [_('Une erreur est survenue lors de la création du profil.')],
                'post': post
            }
            return request.render("mairie_services_citoyens.portal_citizen_create", values)

    @http.route('/my/presences', type='http', auth="user", website=True)
    def portal_my_presences(self, **kw):
        """Page des présences communales du citoyen"""
        citizen = self._get_current_citizen()
        if not citizen:
            return request.redirect('/my/citizen/create')
        
        # Filtres
        municipality_filter = kw.get('municipality')
        status_filter = kw.get('status')
        
        # Construire le domaine de recherche
        domain = [('citoyen_id', '=', citizen.id)]
        if municipality_filter:
            domain.append(('municipality_code', '=', municipality_filter))
        if status_filter:
            domain.append(('statut', '=', status_filter))
        
        # Rechercher les présences
        presences = request.env['mairie.presence.communale'].search(domain, order='date_debut desc')
        
        # Préparer les valeurs pour le template
        values = {
            'citizen': citizen,
            'presences': presences,
            'page_name': 'presences',
            'default_url': '/my/presences',
            'municipalities': self._get_available_municipalities(),
            'status_options': [
                ('active', _('Active')),
                ('pending', _('En attente')),
                ('suspended', _('Suspendue')),
                ('expired', _('Expirée'))
            ],
            'municipality_filter': municipality_filter,
            'status_filter': status_filter,
        }
        
        return request.render("mairie_services_citoyens.portal_my_presences", values)

    @http.route('/my/services', type='http', auth="user", website=True)
    def portal_my_services(self, sortby=None, filterby=None, search=None, search_in='content', **kw):
        """Page des demandes de services du citoyen"""
        citizen = self._get_current_citizen()
        if not citizen:
            return request.redirect('/my/citizen/create')
        
        # Options de tri
        searchbar_sortings = {
            'date': {'label': _('Date de demande'), 'order': 'date_demande desc'},
            'reference': {'label': _('Référence'), 'order': 'reference'},
            'status': {'label': _('Statut'), 'order': 'statut'},
            'municipality': {'label': _('Commune'), 'order': 'commune_traitement'},
        }
        
        # Options de filtrage
        searchbar_filters = {
            'all': {'label': _('Tous'), 'domain': []},
            'draft': {'label': _('Brouillon'), 'domain': [('statut', '=', 'draft')]},
            'submitted': {'label': _('Soumises'), 'domain': [('statut', '=', 'submitted')]},
            'in_progress': {'label': _('En cours'), 'domain': [('statut', '=', 'in_progress')]},
            'completed': {'label': _('Terminées'), 'domain': [('statut', '=', 'completed')]},
            'cancelled': {'label': _('Annulées'), 'domain': [('statut', '=', 'cancelled')]},
        }
        
        # Options de recherche
        searchbar_inputs = {
            'content': {'input': 'content', 'label': _('Rechercher dans le contenu')},
            'reference': {'input': 'reference', 'label': _('Rechercher par référence')},
        }
        
        # Valeurs par défaut
        if not sortby:
            sortby = 'date'
        if not filterby:
            filterby = 'all'
        
        # Construire le domaine de recherche
        domain = [('citoyen_id', '=', citizen.id)]
        domain += searchbar_filters[filterby]['domain']
        
        # Ajouter la recherche textuelle
        if search and search_in:
            if search_in == 'content':
                domain += ['|', ('description', 'ilike', search), ('commentaires_agent', 'ilike', search)]
            elif search_in == 'reference':
                domain += [('reference', 'ilike', search)]
        
        # Rechercher les demandes
        order = searchbar_sortings[sortby]['order']
        services = request.env['mairie.service.demande'].search(domain, order=order)
        
        # Préparer les valeurs pour le template
        values = {
            'citizen': citizen,
            'services': services,
            'page_name': 'services',
            'default_url': '/my/services',
            'searchbar_sortings': searchbar_sortings,
            'searchbar_filters': searchbar_filters,
            'searchbar_inputs': searchbar_inputs,
            'sortby': sortby,
            'filterby': filterby,
            'search': search,
            'search_in': search_in,
        }
        
        return request.render("mairie_services_citoyens.portal_my_services", values)

    @http.route('/my/service/<int:service_id>', type='http', auth="user", website=True)
    def portal_service_detail(self, service_id, **kw):
        """Page de détail d'une demande de service"""
        citizen = self._get_current_citizen()
        if not citizen:
            return request.redirect('/my/citizen/create')
        
        # Vérifier que le service appartient au citoyen
        service = request.env['mairie.service.demande'].browse(service_id)
        if not service.exists() or service.citoyen_id != citizen:
            return request.redirect('/my/services')
        
        values = {
            'citizen': citizen,
            'service': service,
            'page_name': 'service_detail',
            'default_url': f'/my/service/{service_id}',
        }
        
        return request.render("mairie_services_citoyens.portal_service_detail", values)

    @http.route('/my/service/new', type='http', auth="user", website=True)
    def portal_service_new(self, **kw):
        """Page de création d'une nouvelle demande de service"""
        citizen = self._get_current_citizen()
        if not citizen:
            return request.redirect('/my/citizen/create')
        
        # Récupérer les types de services disponibles
        service_types = request.env['mairie.service.type'].search([('active', '=', True)])
        
        # Récupérer les municipalités où le citoyen a une présence active
        available_municipalities = citizen.presence_communale_ids.filtered(
            lambda p: p.statut == 'active'
        ).mapped('municipality_code')
        
        values = {
            'citizen': citizen,
            'service_types': service_types,
            'available_municipalities': available_municipalities,
            'municipalities': self._get_available_municipalities(),
            'page_name': 'service_new',
            'default_url': '/my/service/new',
            'error': {},
            'error_message': []
        }
        
        return request.render("mairie_services_citoyens.portal_service_new", values)

    @http.route('/my/service/new', type='http', auth="user", website=True, methods=['POST'], csrf=False)
    def portal_service_new_submit(self, **post):
        """Soumission d'une nouvelle demande de service"""
        citizen = self._get_current_citizen()
        if not citizen:
            return request.redirect('/my/citizen/create')
        
        try:
            # Validation des données
            error, error_message = self._validate_service_data(post, citizen)
            if error:
                service_types = request.env['mairie.service.type'].search([('active', '=', True)])
                available_municipalities = citizen.presence_communale_ids.filtered(
                    lambda p: p.statut == 'active'
                ).mapped('municipality_code')
                
                values = {
                    'citizen': citizen,
                    'service_types': service_types,
                    'available_municipalities': available_municipalities,
                    'municipalities': self._get_available_municipalities(),
                    'page_name': 'service_new',
                    'default_url': '/my/service/new',
                    'error': error,
                    'error_message': error_message,
                    'post': post
                }
                return request.render("mairie_services_citoyens.portal_service_new", values)
            
            # Créer la demande de service
            service = self._create_service_request(post, citizen)
            
            # Rediriger vers le détail du service
            return request.redirect(f'/my/service/{service.id}')
            
        except Exception as e:
            _logger.error(f"Erreur création demande service: {str(e)}")
            service_types = request.env['mairie.service.type'].search([('active', '=', True)])
            available_municipalities = citizen.presence_communale_ids.filtered(
                lambda p: p.statut == 'active'
            ).mapped('municipality_code')
            
            values = {
                'citizen': citizen,
                'service_types': service_types,
                'available_municipalities': available_municipalities,
                'municipalities': self._get_available_municipalities(),
                'page_name': 'service_new',
                'default_url': '/my/service/new',
                'error': {'general': True},
                'error_message': [_('Une erreur est survenue lors de la création de la demande.')],
                'post': post
            }
            return request.render("mairie_services_citoyens.portal_service_new", values)

    @http.route('/my/municipalities', type='http', auth="user", website=True)
    def portal_my_municipalities(self, **kw):
        """Page des municipalités accessibles au citoyen"""
        citizen = self._get_current_citizen()
        if not citizen:
            return request.redirect('/my/citizen/create')
        
        # Récupérer les présences actives
        active_presences = citizen.presence_communale_ids.filtered(lambda p: p.statut == 'active')
        
        # Statistiques par municipalité
        municipality_stats = {}
        for presence in active_presences:
            municipality_code = presence.municipality_code
            services_count = len(citizen.service_demande_ids.filtered(
                lambda s: s.commune_traitement == municipality_code
            ))
            
            municipality_stats[municipality_code] = {
                'presence': presence,
                'services_count': services_count,
                'last_service': citizen.service_demande_ids.filtered(
                    lambda s: s.commune_traitement == municipality_code
                ).sorted('date_demande', reverse=True)[:1]
            }
        
        values = {
            'citizen': citizen,
            'active_presences': active_presences,
            'municipality_stats': municipality_stats,
            'page_name': 'municipalities',
            'default_url': '/my/municipalities',
        }
        
        return request.render("mairie_services_citoyens.portal_my_municipalities", values)

    @http.route('/my/qr-code', type='http', auth="user", website=True)
    def portal_my_qr_code(self, **kw):
        """Page d'affichage du QR Code du citoyen"""
        citizen = self._get_current_citizen()
        if not citizen:
            return request.redirect('/my/citizen/create')
        
        values = {
            'citizen': citizen,
            'page_name': 'qr_code',
            'default_url': '/my/qr-code',
        }
        
        return request.render("mairie_services_citoyens.portal_my_qr_code", values)

    # ========== MÉTHODES UTILITAIRES ==========

    def _get_current_citizen(self):
        """Récupère le citoyen associé à l'utilisateur actuel"""
        try:
            user = request.env.user
            if not user or user._is_public():
                return None
            
            # Rechercher par email ou par utilisateur lié
            citizen = request.env['mairie.citoyen'].search([
                '|',
                ('email', '=', user.email),
                ('user_id', '=', user.id)
            ], limit=1)
            
            return citizen if citizen else None
            
        except Exception as e:
            _logger.error(f"Erreur récupération citoyen actuel: {str(e)}")
            return None

    def _validate_citizen_data(self, post):
        """Valide les données de création d'un profil citoyen"""
        error = {}
        error_message = []
        
        # Validation des champs obligatoires
        required_fields = ['nom', 'prenom', 'date_naissance', 'lieu_naissance', 'telephone']
        for field in required_fields:
            if not post.get(field):
                error[field] = True
                error_message.append(_(f'Le champ {field} est obligatoire.'))
        
        # Validation de l'email
        email = post.get('email')
        if email:
            # Vérifier le format de l'email
            import re
            if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
                error['email'] = True
                error_message.append(_('Le format de l\'email est invalide.'))
            
            # Vérifier l'unicité de l'email
            existing_citizen = request.env['mairie.citoyen'].search([('email', '=', email)], limit=1)
            if existing_citizen:
                error['email'] = True
                error_message.append(_('Un citoyen avec cet email existe déjà.'))
        
        # Validation du téléphone
        telephone = post.get('telephone')
        if telephone:
            # Vérifier le format du téléphone sénégalais
            if not re.match(r'^(77|78|70|76|75)\d{7}$', telephone):
                error['telephone'] = True
                error_message.append(_('Le format du téléphone est invalide (ex: 771234567).'))
        
        # Validation de la date de naissance
        date_naissance = post.get('date_naissance')
        if date_naissance:
            try:
                birth_date = fields.Date.from_string(date_naissance)
                if birth_date > fields.Date.today():
                    error['date_naissance'] = True
                    error_message.append(_('La date de naissance ne peut pas être dans le futur.'))
                
                # Vérifier l'âge minimum (par exemple 16 ans)
                min_age_date = fields.Date.today() - timedelta(days=365*16)
                if birth_date > min_age_date:
                    error['date_naissance'] = True
                    error_message.append(_('L\'âge minimum requis est de 16 ans.'))
                    
            except ValueError:
                error['date_naissance'] = True
                error_message.append(_('Le format de la date de naissance est invalide.'))
        
        return error, error_message

    def _create_citizen_profile(self, post):
        """Crée un profil citoyen à partir des données du formulaire"""
        try:
            user = request.env.user
            
            # Préparer les données du citoyen
            citizen_data = {
                'nom': post.get('nom'),
                'prenom': post.get('prenom'),
                'date_naissance': post.get('date_naissance'),
                'lieu_naissance': post.get('lieu_naissance'),
                'email': post.get('email') or user.email,
                'telephone': post.get('telephone'),
                'adresse': post.get('adresse'),
                'profession': post.get('profession'),
                'statut_matrimonial': post.get('statut_matrimonial'),
                'user_id': user.id,
            }
            
            # Créer le citoyen
            citizen = request.env['mairie.citoyen'].sudo().create(citizen_data)
            
            # Créer une présence par défaut si une municipalité est spécifiée
            municipality_code = post.get('municipality_code')
            if municipality_code:
                municipality_name = dict(self._get_available_municipalities()).get(municipality_code)
                if municipality_name:
                    request.env['mairie.presence.communale'].sudo().create({
                        'citoyen_id': citizen.id,
                        'municipality_code': municipality_code,
                        'municipality_name': municipality_name,
                        'type_presence': 'resident',
                        'statut': 'pending',
                        'date_debut': fields.Date.today(),
                        'droits_acces': ['read'],
                        'motif_presence': 'Inscription via portail citoyen'
                    })
            
            return citizen
            
        except Exception as e:
            _logger.error(f"Erreur création profil citoyen: {str(e)}")
            raise

    def _validate_service_data(self, post, citizen):
        """Valide les données de création d'une demande de service"""
        error = {}
        error_message = []
        
        # Validation des champs obligatoires
        required_fields = ['service_type_id', 'commune_traitement', 'description']
        for field in required_fields:
            if not post.get(field):
                error[field] = True
                error_message.append(_(f'Le champ {field} est obligatoire.'))
        
        # Validation du type de service
        service_type_id = post.get('service_type_id')
        if service_type_id:
            try:
                service_type = request.env['mairie.service.type'].browse(int(service_type_id))
                if not service_type.exists() or not service_type.active:
                    error['service_type_id'] = True
                    error_message.append(_('Le type de service sélectionné n\'est pas valide.'))
            except ValueError:
                error['service_type_id'] = True
                error_message.append(_('Le type de service sélectionné n\'est pas valide.'))
        
        # Validation de la commune de traitement
        commune_traitement = post.get('commune_traitement')
        if commune_traitement:
            # Vérifier que le citoyen a une présence active dans cette commune
            has_presence = citizen.presence_communale_ids.filtered(
                lambda p: p.municipality_code == commune_traitement and p.statut == 'active'
            )
            if not has_presence:
                error['commune_traitement'] = True
                error_message.append(_('Vous n\'avez pas de présence active dans cette commune.'))
        
        # Validation de la description
        description = post.get('description')
        if description and len(description) < 10:
            error['description'] = True
            error_message.append(_('La description doit contenir au moins 10 caractères.'))
        
        return error, error_message

    def _create_service_request(self, post, citizen):
        """Crée une demande de service à partir des données du formulaire"""
        try:
            # Préparer les données de la demande
            service_data = {
                'citoyen_id': citizen.id,
                'service_type_id': int(post.get('service_type_id')),
                'commune_traitement': post.get('commune_traitement'),
                'description': post.get('description'),
                'priorite': post.get('priorite', 'normale'),
                'statut': 'draft',
            }
            
            # Créer la demande
            service = request.env['mairie.service.demande'].sudo().create(service_data)
            
            # Soumettre automatiquement si demandé
            if post.get('submit_immediately'):
                service.sudo().write({'statut': 'submitted'})
            
            return service
            
        except Exception as e:
            _logger.error(f"Erreur création demande service: {str(e)}")
            raise

    def _get_available_municipalities(self):
        """Récupère la liste des municipalités disponibles"""
        try:
            # Pour l'instant, retourner une liste statique
            # En production, ceci pourrait venir d'une configuration
            return [
                ('DAKAR001', 'Dakar Centre'),
                ('THIES002', 'Thiès Nord'),
                ('RUFISQUE003', 'Rufisque Est'),
                ('PIKINE004', 'Pikine Ouest'),
                ('KAOLACK005', 'Kaolack Sud'),
                ('SAINT_LOUIS006', 'Saint-Louis'),
                ('ZIGUINCHOR007', 'Ziguinchor'),
                ('LOUGA008', 'Louga'),
                ('FATICK009', 'Fatick'),
                ('KOLDA010', 'Kolda')
            ]
            
        except Exception as e:
            _logger.error(f"Erreur récupération municipalités: {str(e)}")
            return []

    def _prepare_portal_layout_values(self):
        """Prépare les valeurs pour le layout du portail"""
        values = super()._prepare_portal_layout_values()
        
        # Ajouter les compteurs spécifiques aux citoyens
        citizen = self._get_current_citizen()
        if citizen:
            values.update({
                'presences_count': len(citizen.presence_communale_ids),
                'services_count': len(citizen.service_demande_ids),
                'active_presences_count': len(citizen.presence_communale_ids.filtered(lambda p: p.statut == 'active')),
                'pending_services_count': len(citizen.service_demande_ids.filtered(lambda s: s.statut in ['submitted', 'in_progress']))
            })
        
        return values