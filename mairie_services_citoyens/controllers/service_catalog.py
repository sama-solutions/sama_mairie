# -*- coding: utf-8 -*-

import json
import logging
from datetime import datetime, timedelta
from odoo import http, fields, _
from odoo.http import request
from odoo.exceptions import ValidationError, AccessError, UserError

_logger = logging.getLogger(__name__)


class ServiceCatalog(http.Controller):
    """Catalogue de services pour SAMA MAIRIE
    
    Task 61: Catalogue de services disponibles
    - Affichage des services par catégorie
    - Détails complets des services
    - Prérequis et documents nécessaires
    - Tarification et délais
    - Interface responsive et intuitive
    """

    @http.route('/services', type='http', auth='public', website=True)
    def service_catalog_public(self, **kw):
        """Page publique du catalogue de services"""
        
        # Récupérer les paramètres de filtrage
        category = kw.get('category')
        municipality = kw.get('municipality')
        search = kw.get('search')
        
        # Construire les filtres
        filters = self._build_service_filters(category, municipality, search)
        
        # Récupérer les services
        services = self._get_public_services(filters)
        
        # Récupérer les catégories et municipalités pour les filtres
        categories = self._get_service_categories()
        municipalities = self._get_available_municipalities()
        
        values = {
            'services': services,
            'categories': categories,
            'municipalities': municipalities,
            'current_filters': {
                'category': category,
                'municipality': municipality,
                'search': search
            },
            'page_title': 'Catalogue des Services Municipaux',
            'total_services': len(services)
        }
        
        return request.render("mairie_services_citoyens.service_catalog_public", values)

    @http.route('/services/<int:service_id>', type='http', auth='public', website=True)
    def service_detail_public(self, service_id, **kw):
        """Page de détail d'un service (publique)"""
        
        service_type = request.env['mairie.service.type'].sudo().browse(service_id)
        
        if not service_type.exists() or not service_type.active:
            return request.redirect('/services')
        
        # Récupérer les informations détaillées du service
        service_details = self._get_service_details(service_type)
        
        # Récupérer les services similaires
        similar_services = self._get_similar_services(service_type)
        
        values = {
            'service': service_type,
            'service_details': service_details,
            'similar_services': similar_services,
            'page_title': service_type.name,
            'can_request': self._can_user_request_service(service_type)
        }
        
        return request.render("mairie_services_citoyens.service_detail_public", values)

    @http.route('/my/services/catalog', type='http', auth='user', website=True)
    def service_catalog_user(self, **kw):
        """Catalogue de services pour utilisateurs connectés"""
        
        citizen = self._get_current_citizen()
        if not citizen:
            return request.redirect('/my/citizen/create')
        
        # Récupérer les paramètres de filtrage
        category = kw.get('category')
        municipality = kw.get('municipality')
        search = kw.get('search')
        available_only = kw.get('available_only', 'true') == 'true'
        
        # Construire les filtres
        filters = self._build_service_filters(category, municipality, search)
        
        # Récupérer les services disponibles pour ce citoyen
        services = self._get_user_services(citizen, filters, available_only)
        
        # Récupérer les catégories et municipalités
        categories = self._get_service_categories()
        municipalities = self._get_citizen_municipalities(citizen)
        
        values = {
            'citizen': citizen,
            'services': services,
            'categories': categories,
            'municipalities': municipalities,
            'current_filters': {
                'category': category,
                'municipality': municipality,
                'search': search,
                'available_only': available_only
            },
            'page_name': 'service_catalog',
            'page_title': 'Catalogue des Services',
            'total_services': len(services)
        }
        
        return request.render("mairie_services_citoyens.service_catalog_user", values)

    @http.route('/my/services/catalog/<int:service_id>', type='http', auth='user', website=True)
    def service_detail_user(self, service_id, **kw):
        """Page de détail d'un service pour utilisateurs connectés"""
        
        citizen = self._get_current_citizen()
        if not citizen:
            return request.redirect('/my/citizen/create')
        
        service_type = request.env['mairie.service.type'].browse(service_id)
        
        if not service_type.exists():
            return request.redirect('/my/services/catalog')
        
        # Récupérer les informations détaillées du service
        service_details = self._get_service_details(service_type)
        
        # Vérifier la disponibilité pour ce citoyen
        availability = self._check_service_availability(citizen, service_type)
        
        # Récupérer l'historique des demandes pour ce service
        service_history = self._get_citizen_service_history(citizen, service_type)
        
        # Récupérer les services similaires
        similar_services = self._get_similar_services(service_type)
        
        values = {
            'citizen': citizen,
            'service': service_type,
            'service_details': service_details,
            'availability': availability,
            'service_history': service_history,
            'similar_services': similar_services,
            'page_name': 'service_detail',
            'page_title': service_type.name
        }
        
        return request.render("mairie_services_citoyens.service_detail_user", values)

    @http.route('/api/services/catalog', type='json', auth='public', methods=['GET'], csrf=False)
    def get_services_catalog_api(self, **kwargs):
        """API pour récupérer le catalogue de services"""
        try:
            # Paramètres de filtrage
            category = kwargs.get('category')
            municipality = kwargs.get('municipality')
            search = kwargs.get('search')
            limit = min(kwargs.get('limit', 50), 100)
            offset = kwargs.get('offset', 0)
            
            # Construire les filtres
            filters = self._build_service_filters(category, municipality, search)
            
            # Récupérer les services
            all_services = self._get_public_services(filters)
            total_count = len(all_services)
            
            # Appliquer la pagination
            services = all_services[offset:offset+limit]
            
            # Formater les données
            services_data = []
            for service in services:
                service_details = self._get_service_details(service)
                services_data.append({
                    'id': service.id,
                    'name': service.name,
                    'code': service.code,
                    'category': service.category,
                    'description': service.description,
                    'price': service_details.get('price', 0),
                    'duration': service_details.get('duration', ''),
                    'requirements': service_details.get('requirements', []),
                    'municipalities': service_details.get('municipalities', []),
                    'online_available': service_details.get('online_available', False)
                })
            
            return {
                'success': True,
                'data': {
                    'services': services_data,
                    'pagination': {
                        'total': total_count,
                        'limit': limit,
                        'offset': offset,
                        'has_next': offset + limit < total_count,
                        'has_prev': offset > 0
                    }
                }
            }
            
        except Exception as e:
            _logger.error(f"Erreur API catalogue services: {str(e)}")
            return {
                'success': False,
                'error': 'CATALOG_ERROR',
                'message': 'Erreur lors de la récupération du catalogue'
            }

    @http.route('/api/services/<int:service_id>/details', type='json', auth='public', methods=['GET'], csrf=False)
    def get_service_details_api(self, service_id, **kwargs):
        """API pour récupérer les détails d'un service"""
        try:
            service_type = request.env['mairie.service.type'].sudo().browse(service_id)
            
            if not service_type.exists():
                return {
                    'success': False,
                    'error': 'SERVICE_NOT_FOUND',
                    'message': 'Service non trouvé'
                }
            
            # Récupérer les détails complets
            service_details = self._get_service_details(service_type)
            
            # Vérifier la disponibilité pour l'utilisateur connecté
            availability = None
            citizen = self._get_current_citizen()
            if citizen:
                availability = self._check_service_availability(citizen, service_type)
            
            return {
                'success': True,
                'data': {
                    'service': {
                        'id': service_type.id,
                        'name': service_type.name,
                        'code': service_type.code,
                        'category': service_type.category,
                        'description': service_type.description,
                        'active': service_type.active
                    },
                    'details': service_details,
                    'availability': availability
                }
            }
            
        except Exception as e:
            _logger.error(f"Erreur API détails service {service_id}: {str(e)}")
            return {
                'success': False,
                'error': 'DETAILS_ERROR',
                'message': 'Erreur lors de la récupération des détails'
            }

    @http.route('/api/services/categories', type='json', auth='public', methods=['GET'], csrf=False)
    def get_service_categories_api(self, **kwargs):
        """API pour récupérer les catégories de services"""
        try:
            categories = self._get_service_categories()
            
            return {
                'success': True,
                'data': {
                    'categories': [
                        {
                            'code': cat['code'],
                            'name': cat['name'],
                            'description': cat.get('description', ''),
                            'icon': cat.get('icon', 'fa-folder'),
                            'service_count': cat.get('service_count', 0)
                        }
                        for cat in categories
                    ]
                }
            }
            
        except Exception as e:
            _logger.error(f"Erreur API catégories services: {str(e)}")
            return {
                'success': False,
                'error': 'CATEGORIES_ERROR',
                'message': 'Erreur lors de la récupération des catégories'
            }

    @http.route('/api/services/search', type='json', auth='public', methods=['POST'], csrf=False)
    def search_services_api(self, **kwargs):
        """API de recherche avancée de services"""
        try:
            # Paramètres de recherche
            query = kwargs.get('query', '')
            filters = kwargs.get('filters', {})
            sort_by = kwargs.get('sort_by', 'name')
            sort_order = kwargs.get('sort_order', 'asc')
            limit = min(kwargs.get('limit', 20), 100)
            offset = kwargs.get('offset', 0)
            
            # Effectuer la recherche
            search_results = self._search_services(query, filters, sort_by, sort_order, limit, offset)
            
            return {
                'success': True,
                'data': search_results
            }
            
        except Exception as e:
            _logger.error(f"Erreur API recherche services: {str(e)}")
            return {
                'success': False,
                'error': 'SEARCH_ERROR',
                'message': 'Erreur lors de la recherche'
            }

    # ========== MÉTHODES UTILITAIRES ==========

    def _build_service_filters(self, category=None, municipality=None, search=None):
        """Construit les filtres pour la recherche de services"""
        filters = [('active', '=', True)]
        
        if category:
            filters.append(('category', '=', category))
        
        if search:
            filters.extend([
                '|', '|',
                ('name', 'ilike', search),
                ('description', 'ilike', search),
                ('code', 'ilike', search)
            ])
        
        return filters

    def _get_public_services(self, filters):
        """Récupère les services publics selon les filtres"""
        try:
            return request.env['mairie.service.type'].sudo().search(filters, order='category, name')
        except Exception as e:
            _logger.error(f"Erreur récupération services publics: {str(e)}")
            return request.env['mairie.service.type']

    def _get_user_services(self, citizen, filters, available_only=True):
        """Récupère les services disponibles pour un citoyen"""
        try:
            services = request.env['mairie.service.type'].search(filters, order='category, name')
            
            if available_only:
                # Filtrer selon les présences du citoyen
                available_services = []
                for service in services:
                    availability = self._check_service_availability(citizen, service)
                    if availability['available']:
                        available_services.append(service)
                return available_services
            
            return services
        except Exception as e:
            _logger.error(f"Erreur récupération services utilisateur: {str(e)}")
            return request.env['mairie.service.type']

    def _get_service_details(self, service_type):
        """Récupère les détails complets d'un service"""
        try:
            # Informations de base
            details = {
                'price': 0,  # À récupérer depuis la configuration
                'duration': '5-10 jours ouvrés',  # À récupérer depuis la configuration
                'online_available': True,
                'requirements': [],
                'documents': [],
                'municipalities': [],
                'process_steps': [],
                'contact_info': {}
            }
            
            # Prérequis selon le type de service
            if service_type.category == 'etat_civil':
                details['requirements'] = [
                    'Être citoyen sénégalais',
                    'Avoir une présence active dans la commune',
                    'Fournir les documents justificatifs'
                ]
                details['documents'] = [
                    'Carte d\'identité nationale',
                    'Justificatif de domicile',
                    'Acte de naissance (si applicable)'
                ]
                details['price'] = 1000  # FCFA
                
            elif service_type.category == 'urbanisme':
                details['requirements'] = [
                    'Être propriétaire ou mandataire',
                    'Terrain situé dans la commune',
                    'Dossier technique complet'
                ]
                details['documents'] = [
                    'Titre de propriété',
                    'Plan de situation',
                    'Plan architectural',
                    'Étude d\'impact (si applicable)'
                ]
                details['price'] = 25000  # FCFA
                details['duration'] = '30-45 jours ouvrés'
                
            elif service_type.category == 'fiscalite':
                details['requirements'] = [
                    'Être contribuable de la commune',
                    'Être à jour des obligations fiscales'
                ]
                details['documents'] = [
                    'Carte d\'identité nationale',
                    'Justificatifs de revenus',
                    'Quittances précédentes (si applicable)'
                ]
                details['price'] = 2000  # FCFA
                
            elif service_type.category == 'social':
                details['requirements'] = [
                    'Résider dans la commune',
                    'Remplir les conditions d\'éligibilité'
                ]
                details['documents'] = [
                    'Carte d\'identité nationale',
                    'Certificat de résidence',
                    'Justificatifs de situation (revenus, famille, etc.)'
                ]
                details['price'] = 0  # Gratuit
                details['duration'] = '15-20 jours ouvrés'
            
            # Étapes du processus
            details['process_steps'] = [
                {
                    'step': 1,
                    'title': 'Soumission de la demande',
                    'description': 'Remplir le formulaire en ligne avec les documents requis',
                    'duration': '1 jour'
                },
                {
                    'step': 2,
                    'title': 'Vérification des documents',
                    'description': 'Contrôle de la conformité et de la complétude du dossier',
                    'duration': '2-3 jours'
                },
                {
                    'step': 3,
                    'title': 'Traitement de la demande',
                    'description': 'Instruction du dossier par les services compétents',
                    'duration': '3-7 jours'
                },
                {
                    'step': 4,
                    'title': 'Validation et délivrance',
                    'description': 'Validation finale et mise à disposition du document',
                    'duration': '1-2 jours'
                }
            ]
            
            # Municipalités où le service est disponible
            details['municipalities'] = self._get_available_municipalities()
            
            # Informations de contact
            details['contact_info'] = {
                'phone': '+221 33 XXX XX XX',
                'email': 'services@sama-mairie.sn',
                'address': 'Hôtel de Ville, Dakar',
                'hours': 'Lundi - Vendredi: 8h00 - 17h00'
            }
            
            return details
            
        except Exception as e:
            _logger.error(f"Erreur récupération détails service: {str(e)}")
            return {}

    def _get_service_categories(self):
        """Récupère les catégories de services avec statistiques"""
        try:
            categories = [
                {
                    'code': 'etat_civil',
                    'name': 'État Civil',
                    'description': 'Actes et certificats d\'état civil',
                    'icon': 'fa-file-text-o',
                    'color': 'primary'
                },
                {
                    'code': 'urbanisme',
                    'name': 'Urbanisme',
                    'description': 'Permis de construire, autorisations',
                    'icon': 'fa-building',
                    'color': 'success'
                },
                {
                    'code': 'fiscalite',
                    'name': 'Fiscalité',
                    'description': 'Taxes et impôts locaux',
                    'icon': 'fa-calculator',
                    'color': 'warning'
                },
                {
                    'code': 'social',
                    'name': 'Social',
                    'description': 'Aides et services sociaux',
                    'icon': 'fa-heart',
                    'color': 'info'
                },
                {
                    'code': 'administrative',
                    'name': 'Administrative',
                    'description': 'Démarches administratives générales',
                    'icon': 'fa-folder',
                    'color': 'secondary'
                }
            ]
            
            # Ajouter le nombre de services par catégorie
            for category in categories:
                service_count = request.env['mairie.service.type'].sudo().search_count([
                    ('category', '=', category['code']),
                    ('active', '=', True)
                ])
                category['service_count'] = service_count
            
            return categories
            
        except Exception as e:
            _logger.error(f"Erreur récupération catégories: {str(e)}")
            return []

    def _check_service_availability(self, citizen, service_type):
        """Vérifie la disponibilité d'un service pour un citoyen"""
        try:
            availability = {
                'available': False,
                'reasons': [],
                'requirements_met': [],
                'requirements_missing': [],
                'suggested_actions': []
            }
            
            # Vérifier les présences actives
            active_presences = citizen.presence_communale_ids.filtered(lambda p: p.statut == 'active')
            
            if not active_presences:
                availability['reasons'].append('Aucune présence communale active')
                availability['suggested_actions'].append('Demander une présence dans une commune')
                return availability
            
            # Vérifier selon le type de service
            if service_type.category == 'etat_civil':
                # Nécessite une présence de type résident
                resident_presence = active_presences.filtered(lambda p: p.type_presence == 'resident')
                if resident_presence:
                    availability['available'] = True
                    availability['requirements_met'].append('Présence résidentielle active')
                else:
                    availability['reasons'].append('Nécessite une présence de type résident')
                    availability['suggested_actions'].append('Demander une présence résidentielle')
            
            elif service_type.category == 'urbanisme':
                # Nécessite une présence avec droits d'écriture
                write_presence = active_presences.filtered(lambda p: 'write' in p.droits_acces)
                if write_presence:
                    availability['available'] = True
                    availability['requirements_met'].append('Droits d\'accès suffisants')
                else:
                    availability['reasons'].append('Nécessite des droits d\'accès étendus')
                    availability['suggested_actions'].append('Demander une extension des droits d\'accès')
            
            else:
                # Services généraux - présence active suffisante
                availability['available'] = True
                availability['requirements_met'].append('Présence communale active')
            
            # Vérifier les demandes en cours
            pending_requests = citizen.service_demande_ids.filtered(
                lambda s: s.service_type_id == service_type and s.statut in ['submitted', 'in_progress']
            )
            
            if pending_requests:
                availability['available'] = False
                availability['reasons'].append('Demande en cours de traitement')
                availability['suggested_actions'].append('Attendre le traitement de la demande en cours')
            
            return availability
            
        except Exception as e:
            _logger.error(f"Erreur vérification disponibilité service: {str(e)}")
            return {'available': False, 'reasons': ['Erreur de vérification']}

    def _get_citizen_service_history(self, citizen, service_type):
        """Récupère l'historique des demandes d'un citoyen pour un service"""
        try:
            history = citizen.service_demande_ids.filtered(
                lambda s: s.service_type_id == service_type
            ).sorted('date_demande', reverse=True)
            
            return [
                {
                    'id': service.id,
                    'reference': service.reference,
                    'status': service.statut,
                    'date': service.date_demande.isoformat() if service.date_demande else None,
                    'municipality': service.commune_traitement,
                    'description': service.description
                }
                for service in history[:10]  # Limiter aux 10 dernières
            ]
            
        except Exception as e:
            _logger.error(f"Erreur récupération historique service: {str(e)}")
            return []

    def _get_similar_services(self, service_type):
        """Récupère les services similaires"""
        try:
            similar = request.env['mairie.service.type'].sudo().search([
                ('category', '=', service_type.category),
                ('id', '!=', service_type.id),
                ('active', '=', True)
            ], limit=5)
            
            return similar
            
        except Exception as e:
            _logger.error(f"Erreur récupération services similaires: {str(e)}")
            return request.env['mairie.service.type']

    def _search_services(self, query, filters, sort_by, sort_order, limit, offset):
        """Effectue une recherche avancée de services"""
        try:
            # Construire le domaine de recherche
            domain = [('active', '=', True)]
            
            # Ajouter la recherche textuelle
            if query:
                domain.extend([
                    '|', '|', '|',
                    ('name', 'ilike', query),
                    ('description', 'ilike', query),
                    ('code', 'ilike', query),
                    ('category', 'ilike', query)
                ])
            
            # Ajouter les filtres
            if filters.get('category'):
                domain.append(('category', '=', filters['category']))
            
            if filters.get('price_range'):
                # Filtrage par gamme de prix (à implémenter selon la logique métier)
                pass
            
            # Construire l'ordre de tri
            order = f"{sort_by} {sort_order}"
            
            # Effectuer la recherche
            all_results = request.env['mairie.service.type'].sudo().search(domain, order=order)
            total_count = len(all_results)
            
            # Appliquer la pagination
            results = all_results[offset:offset+limit]
            
            # Formater les résultats
            services_data = []
            for service in results:
                service_details = self._get_service_details(service)
                services_data.append({
                    'id': service.id,
                    'name': service.name,
                    'code': service.code,
                    'category': service.category,
                    'description': service.description,
                    'price': service_details.get('price', 0),
                    'duration': service_details.get('duration', ''),
                    'online_available': service_details.get('online_available', False)
                })
            
            return {
                'services': services_data,
                'pagination': {
                    'total': total_count,
                    'limit': limit,
                    'offset': offset,
                    'has_next': offset + limit < total_count,
                    'has_prev': offset > 0
                },
                'search_info': {
                    'query': query,
                    'filters': filters,
                    'sort_by': sort_by,
                    'sort_order': sort_order
                }
            }
            
        except Exception as e:
            _logger.error(f"Erreur recherche services: {str(e)}")
            return {
                'services': [],
                'pagination': {'total': 0, 'limit': limit, 'offset': offset},
                'search_info': {}
            }

    def _get_current_citizen(self):
        """Récupère le citoyen associé à l'utilisateur actuel"""
        try:
            user = request.env.user
            if not user or user._is_public():
                return None
            
            citizen = request.env['mairie.citoyen'].search([
                '|',
                ('email', '=', user.email),
                ('user_id', '=', user.id)
            ], limit=1)
            
            return citizen if citizen else None
        except Exception as e:
            _logger.error(f"Erreur récupération citoyen actuel: {str(e)}")
            return None

    def _get_citizen_municipalities(self, citizen):
        """Récupère les municipalités où le citoyen a une présence"""
        try:
            municipalities = []
            for presence in citizen.presence_communale_ids.filtered(lambda p: p.statut == 'active'):
                municipalities.append({
                    'code': presence.municipality_code,
                    'name': presence.municipality_name
                })
            return municipalities
        except Exception as e:
            _logger.error(f"Erreur récupération municipalités citoyen: {str(e)}")
            return []

    def _get_available_municipalities(self):
        """Récupère la liste des municipalités disponibles"""
        try:
            return [
                {'code': 'DAKAR001', 'name': 'Dakar Centre'},
                {'code': 'THIES002', 'name': 'Thiès Nord'},
                {'code': 'RUFISQUE003', 'name': 'Rufisque Est'},
                {'code': 'PIKINE004', 'name': 'Pikine Ouest'},
                {'code': 'KAOLACK005', 'name': 'Kaolack Sud'},
                {'code': 'SAINT_LOUIS006', 'name': 'Saint-Louis'},
                {'code': 'ZIGUINCHOR007', 'name': 'Ziguinchor'},
                {'code': 'LOUGA008', 'name': 'Louga'},
                {'code': 'FATICK009', 'name': 'Fatick'},
                {'code': 'KOLDA010', 'name': 'Kolda'}
            ]
        except Exception as e:
            _logger.error(f"Erreur récupération municipalités: {str(e)}")
            return []

    def _can_user_request_service(self, service_type):
        """Vérifie si l'utilisateur peut demander un service"""
        try:
            user = request.env.user
            if not user or user._is_public():
                return False
            
            citizen = self._get_current_citizen()
            if not citizen:
                return False
            
            availability = self._check_service_availability(citizen, service_type)
            return availability['available']
            
        except Exception as e:
            _logger.error(f"Erreur vérification demande service: {str(e)}")
            return False