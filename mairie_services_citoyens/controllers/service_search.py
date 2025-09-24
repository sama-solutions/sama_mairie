# -*- coding: utf-8 -*-

import json
import logging
from datetime import datetime, timedelta
from odoo import http, fields, _
from odoo.http import request
from odoo.exceptions import ValidationError, AccessError, UserError

_logger = logging.getLogger(__name__)


class ServiceSearch(http.Controller):
    """Recherche et filtrage de services pour SAMA MAIRIE
    
    Task 62: Recherche et filtrage de services
    - Recherche textuelle avancée
    - Filtres multiples et combinables
    - Tri et pagination
    - Suggestions et autocomplétion
    - Recherche géolocalisée
    """

    @http.route('/services/search', type='http', auth='public', website=True)
    def service_search_page(self, **kw):
        """Page de recherche de services"""
        
        # Récupérer les paramètres de recherche
        query = kw.get('q', '')
        category = kw.get('category', '')
        municipality = kw.get('municipality', '')
        price_range = kw.get('price_range', '')
        duration_range = kw.get('duration_range', '')
        online_only = kw.get('online_only', False)
        sort_by = kw.get('sort_by', 'relevance')
        page = int(kw.get('page', 1))
        
        # Paramètres de pagination
        limit = 12
        offset = (page - 1) * limit
        
        # Effectuer la recherche
        search_results = self._perform_search(
            query=query,
            filters={
                'category': category,
                'municipality': municipality,
                'price_range': price_range,
                'duration_range': duration_range,
                'online_only': online_only
            },
            sort_by=sort_by,
            limit=limit,
            offset=offset
        )
        
        # Récupérer les options de filtrage
        filter_options = self._get_filter_options()
        
        # Calculer la pagination
        total_pages = (search_results['total'] + limit - 1) // limit
        
        values = {
            'search_query': query,
            'search_results': search_results,
            'filter_options': filter_options,
            'current_filters': {
                'category': category,
                'municipality': municipality,
                'price_range': price_range,
                'duration_range': duration_range,
                'online_only': online_only,
                'sort_by': sort_by
            },
            'pagination': {
                'current_page': page,
                'total_pages': total_pages,
                'has_prev': page > 1,
                'has_next': page < total_pages,
                'prev_page': page - 1 if page > 1 else None,
                'next_page': page + 1 if page < total_pages else None
            },
            'page_title': f'Recherche: {query}' if query else 'Recherche de Services'
        }
        
        return request.render("mairie_services_citoyens.service_search_page", values)

    @http.route('/api/services/search/advanced', type='json', auth='public', methods=['POST'], csrf=False)
    def advanced_search_api(self, **kwargs):
        """API de recherche avancée de services"""
        try:
            # Paramètres de recherche
            search_params = kwargs.get('search', {})
            filters = kwargs.get('filters', {})
            sort_options = kwargs.get('sort', {})
            pagination = kwargs.get('pagination', {})
            
            # Effectuer la recherche
            results = self._perform_advanced_search(search_params, filters, sort_options, pagination)
            
            return {
                'success': True,
                'data': results
            }
            
        except Exception as e:
            _logger.error(f"Erreur recherche avancée: {str(e)}")
            return {
                'success': False,
                'error': 'SEARCH_ERROR',
                'message': 'Erreur lors de la recherche avancée'
            }

    @http.route('/api/services/search/suggestions', type='json', auth='public', methods=['GET'], csrf=False)
    def get_search_suggestions(self, **kwargs):
        """API pour obtenir des suggestions de recherche"""
        try:
            query = kwargs.get('query', '')
            limit = min(kwargs.get('limit', 10), 20)
            
            if len(query) < 2:
                return {
                    'success': True,
                    'data': {'suggestions': []}
                }
            
            suggestions = self._get_search_suggestions(query, limit)
            
            return {
                'success': True,
                'data': {'suggestions': suggestions}
            }
            
        except Exception as e:
            _logger.error(f"Erreur suggestions recherche: {str(e)}")
            return {
                'success': False,
                'error': 'SUGGESTIONS_ERROR',
                'message': 'Erreur lors de la récupération des suggestions'
            }

    @http.route('/api/services/search/autocomplete', type='json', auth='public', methods=['GET'], csrf=False)
    def autocomplete_search(self, **kwargs):
        """API d'autocomplétion pour la recherche"""
        try:
            query = kwargs.get('query', '')
            category = kwargs.get('category', '')
            limit = min(kwargs.get('limit', 8), 15)
            
            if len(query) < 2:
                return {
                    'success': True,
                    'data': {'completions': []}
                }
            
            completions = self._get_autocomplete_results(query, category, limit)
            
            return {
                'success': True,
                'data': {'completions': completions}
            }
            
        except Exception as e:
            _logger.error(f"Erreur autocomplétion: {str(e)}")
            return {
                'success': False,
                'error': 'AUTOCOMPLETE_ERROR',
                'message': 'Erreur lors de l\'autocomplétion'
            }

    @http.route('/api/services/search/filters', type='json', auth='public', methods=['GET'], csrf=False)
    def get_search_filters(self, **kwargs):
        """API pour récupérer les options de filtrage"""
        try:
            filter_options = self._get_filter_options()
            
            return {
                'success': True,
                'data': {'filters': filter_options}
            }
            
        except Exception as e:
            _logger.error(f"Erreur récupération filtres: {str(e)}")
            return {
                'success': False,
                'error': 'FILTERS_ERROR',
                'message': 'Erreur lors de la récupération des filtres'
            }

    @http.route('/api/services/search/popular', type='json', auth='public', methods=['GET'], csrf=False)
    def get_popular_searches(self, **kwargs):
        """API pour récupérer les recherches populaires"""
        try:
            limit = min(kwargs.get('limit', 10), 20)
            period = kwargs.get('period', 'week')  # week, month, all
            
            popular_searches = self._get_popular_searches(limit, period)
            
            return {
                'success': True,
                'data': {'popular_searches': popular_searches}
            }
            
        except Exception as e:
            _logger.error(f"Erreur recherches populaires: {str(e)}")
            return {
                'success': False,
                'error': 'POPULAR_ERROR',
                'message': 'Erreur lors de la récupération des recherches populaires'
            }

    @http.route('/api/services/search/geolocation', type='json', auth='public', methods=['POST'], csrf=False)
    def search_by_location(self, **kwargs):
        """API de recherche par géolocalisation"""
        try:
            latitude = kwargs.get('latitude')
            longitude = kwargs.get('longitude')
            radius = kwargs.get('radius', 10)  # km
            query = kwargs.get('query', '')
            limit = min(kwargs.get('limit', 20), 50)
            
            if not latitude or not longitude:
                return {
                    'success': False,
                    'error': 'MISSING_COORDINATES',
                    'message': 'Coordonnées géographiques requises'
                }
            
            results = self._search_by_geolocation(latitude, longitude, radius, query, limit)
            
            return {
                'success': True,
                'data': results
            }
            
        except Exception as e:
            _logger.error(f"Erreur recherche géolocalisée: {str(e)}")
            return {
                'success': False,
                'error': 'GEOLOCATION_ERROR',
                'message': 'Erreur lors de la recherche géolocalisée'
            }

    # ========== MÉTHODES DE RECHERCHE ==========

    def _perform_search(self, query='', filters=None, sort_by='relevance', limit=20, offset=0):
        """Effectue une recherche de services"""
        try:
            if filters is None:
                filters = {}
            
            # Construire le domaine de recherche
            domain = [('active', '=', True)]
            
            # Recherche textuelle
            if query:
                search_terms = query.split()
                for term in search_terms:
                    domain.extend([
                        '|', '|', '|',
                        ('name', 'ilike', term),
                        ('description', 'ilike', term),
                        ('code', 'ilike', term),
                        ('category', 'ilike', term)
                    ])
            
            # Filtres
            if filters.get('category'):
                domain.append(('category', '=', filters['category']))
            
            # Tri
            order = self._build_sort_order(sort_by)
            
            # Recherche
            all_services = request.env['mairie.service.type'].sudo().search(domain, order=order)
            
            # Filtrage post-recherche (pour les critères complexes)
            filtered_services = self._apply_complex_filters(all_services, filters)
            
            total_count = len(filtered_services)
            services = filtered_services[offset:offset+limit]
            
            # Formater les résultats
            results = []
            for service in services:
                service_data = self._format_service_result(service, query)
                results.append(service_data)
            
            return {
                'services': results,
                'total': total_count,
                'query': query,
                'filters_applied': filters,
                'sort_by': sort_by
            }
            
        except Exception as e:
            _logger.error(f"Erreur recherche services: {str(e)}")
            return {'services': [], 'total': 0}

    def _perform_advanced_search(self, search_params, filters, sort_options, pagination):
        """Effectue une recherche avancée avec paramètres complexes"""
        try:
            # Paramètres de recherche
            query = search_params.get('query', '')
            exact_match = search_params.get('exact_match', False)
            include_inactive = search_params.get('include_inactive', False)
            
            # Construire le domaine
            domain = []
            if not include_inactive:
                domain.append(('active', '=', True))
            
            # Recherche textuelle avancée
            if query:
                if exact_match:
                    domain.extend([
                        '|', '|',
                        ('name', '=', query),
                        ('code', '=', query),
                        ('description', '=', query)
                    ])
                else:
                    # Recherche floue
                    search_terms = query.split()
                    for term in search_terms:
                        domain.extend([
                            '|', '|', '|',
                            ('name', 'ilike', f'%{term}%'),
                            ('description', 'ilike', f'%{term}%'),
                            ('code', 'ilike', f'%{term}%'),
                            ('category', 'ilike', f'%{term}%')
                        ])
            
            # Filtres avancés
            if filters.get('categories'):
                domain.append(('category', 'in', filters['categories']))
            
            if filters.get('price_min') is not None or filters.get('price_max') is not None:
                # Filtrage par prix (nécessite une logique métier spécifique)
                pass
            
            if filters.get('date_created_from'):
                domain.append(('create_date', '>=', filters['date_created_from']))
            
            if filters.get('date_created_to'):
                domain.append(('create_date', '<=', filters['date_created_to']))
            
            # Tri
            sort_by = sort_options.get('field', 'name')
            sort_order = sort_options.get('order', 'asc')
            order = f"{sort_by} {sort_order}"
            
            # Pagination
            limit = min(pagination.get('limit', 20), 100)
            offset = pagination.get('offset', 0)
            
            # Exécuter la recherche
            services = request.env['mairie.service.type'].sudo().search(domain, order=order, limit=limit, offset=offset)
            total_count = request.env['mairie.service.type'].sudo().search_count(domain)
            
            # Formater les résultats
            results = []
            for service in services:
                service_data = self._format_service_result(service, query)
                results.append(service_data)
            
            return {
                'services': results,
                'total': total_count,
                'pagination': {
                    'limit': limit,
                    'offset': offset,
                    'has_next': offset + limit < total_count,
                    'has_prev': offset > 0
                },
                'search_params': search_params,
                'filters': filters,
                'sort': sort_options
            }
            
        except Exception as e:
            _logger.error(f"Erreur recherche avancée: {str(e)}")
            return {'services': [], 'total': 0}

    def _apply_complex_filters(self, services, filters):
        """Applique des filtres complexes post-recherche"""
        try:
            filtered_services = services
            
            # Filtre par gamme de prix
            if filters.get('price_range'):
                price_range = filters['price_range']
                if price_range == 'free':
                    # Services gratuits
                    filtered_services = filtered_services.filtered(
                        lambda s: self._get_service_price(s) == 0
                    )
                elif price_range == 'low':
                    # Prix bas (0-5000 FCFA)
                    filtered_services = filtered_services.filtered(
                        lambda s: 0 <= self._get_service_price(s) <= 5000
                    )
                elif price_range == 'medium':
                    # Prix moyen (5000-25000 FCFA)
                    filtered_services = filtered_services.filtered(
                        lambda s: 5000 < self._get_service_price(s) <= 25000
                    )
                elif price_range == 'high':
                    # Prix élevé (>25000 FCFA)
                    filtered_services = filtered_services.filtered(
                        lambda s: self._get_service_price(s) > 25000
                    )
            
            # Filtre par durée de traitement
            if filters.get('duration_range'):
                duration_range = filters['duration_range']
                if duration_range == 'fast':
                    # Traitement rapide (≤ 5 jours)
                    filtered_services = filtered_services.filtered(
                        lambda s: self._get_service_duration_days(s) <= 5
                    )
                elif duration_range == 'medium':
                    # Traitement moyen (6-15 jours)
                    filtered_services = filtered_services.filtered(
                        lambda s: 6 <= self._get_service_duration_days(s) <= 15
                    )
                elif duration_range == 'slow':
                    # Traitement long (>15 jours)
                    filtered_services = filtered_services.filtered(
                        lambda s: self._get_service_duration_days(s) > 15
                    )
            
            # Filtre services en ligne uniquement
            if filters.get('online_only'):
                filtered_services = filtered_services.filtered(
                    lambda s: self._is_service_online_available(s)
                )
            
            return filtered_services
            
        except Exception as e:
            _logger.error(f"Erreur application filtres complexes: {str(e)}")
            return services

    def _get_search_suggestions(self, query, limit):
        """Génère des suggestions de recherche"""
        try:
            suggestions = []
            
            # Suggestions basées sur les noms de services
            services = request.env['mairie.service.type'].sudo().search([
                ('active', '=', True),
                ('name', 'ilike', f'%{query}%')
            ], limit=limit//2)
            
            for service in services:
                suggestions.append({
                    'text': service.name,
                    'type': 'service',
                    'category': service.category,
                    'url': f'/services/{service.id}'
                })
            
            # Suggestions basées sur les catégories
            categories = self._get_service_categories()
            for category in categories:
                if query.lower() in category['name'].lower():
                    suggestions.append({
                        'text': category['name'],
                        'type': 'category',
                        'category': category['code'],
                        'url': f'/services?category={category["code"]}'
                    })
            
            # Suggestions de termes populaires
            popular_terms = [
                'certificat', 'permis', 'autorisation', 'déclaration',
                'extrait', 'attestation', 'carte', 'licence'
            ]
            
            for term in popular_terms:
                if query.lower() in term.lower() and len(suggestions) < limit:
                    suggestions.append({
                        'text': term,
                        'type': 'term',
                        'url': f'/services/search?q={term}'
                    })
            
            return suggestions[:limit]
            
        except Exception as e:
            _logger.error(f"Erreur génération suggestions: {str(e)}")
            return []

    def _get_autocomplete_results(self, query, category, limit):
        """Génère des résultats d'autocomplétion"""
        try:
            completions = []
            
            # Construire le domaine de recherche
            domain = [('active', '=', True)]
            if category:
                domain.append(('category', '=', category))
            
            # Recherche par nom
            domain_name = domain + [('name', 'ilike', f'{query}%')]
            services_by_name = request.env['mairie.service.type'].sudo().search(
                domain_name, limit=limit//2, order='name'
            )
            
            for service in services_by_name:
                completions.append({
                    'id': service.id,
                    'text': service.name,
                    'description': service.description[:100] + '...' if len(service.description) > 100 else service.description,
                    'category': service.category,
                    'match_type': 'name'
                })
            
            # Recherche par description si pas assez de résultats
            if len(completions) < limit:
                domain_desc = domain + [
                    ('description', 'ilike', f'%{query}%'),
                    ('id', 'not in', [s.id for s in services_by_name])
                ]
                services_by_desc = request.env['mairie.service.type'].sudo().search(
                    domain_desc, limit=limit - len(completions), order='name'
                )
                
                for service in services_by_desc:
                    completions.append({
                        'id': service.id,
                        'text': service.name,
                        'description': service.description[:100] + '...' if len(service.description) > 100 else service.description,
                        'category': service.category,
                        'match_type': 'description'
                    })
            
            return completions
            
        except Exception as e:
            _logger.error(f"Erreur autocomplétion: {str(e)}")
            return []

    def _get_popular_searches(self, limit, period):
        """Récupère les recherches populaires"""
        try:
            # En production, ces données viendraient d'une table de logs de recherche
            # Pour l'instant, retourner des données simulées
            
            popular_searches = [
                {'query': 'certificat de résidence', 'count': 150, 'category': 'etat_civil'},
                {'query': 'permis de construire', 'count': 120, 'category': 'urbanisme'},
                {'query': 'extrait de naissance', 'count': 100, 'category': 'etat_civil'},
                {'query': 'autorisation de voirie', 'count': 80, 'category': 'urbanisme'},
                {'query': 'carte d\'identité', 'count': 75, 'category': 'etat_civil'},
                {'query': 'déclaration fiscale', 'count': 60, 'category': 'fiscalite'},
                {'query': 'aide sociale', 'count': 45, 'category': 'social'},
                {'query': 'licence commerciale', 'count': 40, 'category': 'administrative'},
                {'query': 'certificat de mariage', 'count': 35, 'category': 'etat_civil'},
                {'query': 'permis de démolir', 'count': 30, 'category': 'urbanisme'}
            ]
            
            # Filtrer selon la période (simulation)
            if period == 'week':
                # Réduire les compteurs pour simuler une semaine
                for search in popular_searches:
                    search['count'] = int(search['count'] * 0.3)
            elif period == 'month':
                # Réduire les compteurs pour simuler un mois
                for search in popular_searches:
                    search['count'] = int(search['count'] * 0.7)
            
            return popular_searches[:limit]
            
        except Exception as e:
            _logger.error(f"Erreur recherches populaires: {str(e)}")
            return []

    def _search_by_geolocation(self, latitude, longitude, radius, query, limit):
        """Effectue une recherche par géolocalisation"""
        try:
            # Pour l'instant, simuler la recherche géolocalisée
            # En production, utiliser les coordonnées des municipalités
            
            # Municipalités avec coordonnées simulées
            municipalities_coords = {
                'DAKAR001': {'lat': 14.6928, 'lng': -17.4467, 'name': 'Dakar Centre'},
                'THIES002': {'lat': 14.7886, 'lng': -16.9317, 'name': 'Thiès Nord'},
                'RUFISQUE003': {'lat': 14.7167, 'lng': -17.2667, 'name': 'Rufisque Est'},
                'PIKINE004': {'lat': 14.7547, 'lng': -17.3906, 'name': 'Pikine Ouest'},
                'KAOLACK005': {'lat': 14.1500, 'lng': -16.0833, 'name': 'Kaolack Sud'}
            }
            
            # Calculer les distances (simulation simple)
            nearby_municipalities = []
            for code, coords in municipalities_coords.items():
                # Distance euclidienne simplifiée
                distance = ((latitude - coords['lat'])**2 + (longitude - coords['lng'])**2)**0.5 * 111  # Approximation en km
                if distance <= radius:
                    nearby_municipalities.append({
                        'code': code,
                        'name': coords['name'],
                        'distance': round(distance, 2)
                    })
            
            # Trier par distance
            nearby_municipalities.sort(key=lambda x: x['distance'])
            
            # Rechercher les services dans ces municipalités
            domain = [('active', '=', True)]
            if query:
                domain.extend([
                    '|', '|',
                    ('name', 'ilike', query),
                    ('description', 'ilike', query),
                    ('code', 'ilike', query)
                ])
            
            services = request.env['mairie.service.type'].sudo().search(domain, limit=limit)
            
            # Formater les résultats avec informations de géolocalisation
            results = []
            for service in services:
                for municipality in nearby_municipalities:
                    service_data = self._format_service_result(service, query)
                    service_data.update({
                        'municipality': municipality,
                        'distance': municipality['distance']
                    })
                    results.append(service_data)
                    if len(results) >= limit:
                        break
                if len(results) >= limit:
                    break
            
            return {
                'services': results,
                'nearby_municipalities': nearby_municipalities,
                'search_center': {'latitude': latitude, 'longitude': longitude},
                'radius': radius
            }
            
        except Exception as e:
            _logger.error(f"Erreur recherche géolocalisée: {str(e)}")
            return {'services': [], 'nearby_municipalities': []}

    # ========== MÉTHODES UTILITAIRES ==========

    def _build_sort_order(self, sort_by):
        """Construit l'ordre de tri"""
        sort_options = {
            'relevance': 'name asc',  # Par défaut, tri par nom
            'name_asc': 'name asc',
            'name_desc': 'name desc',
            'category': 'category asc, name asc',
            'newest': 'create_date desc',
            'oldest': 'create_date asc'
        }
        
        return sort_options.get(sort_by, 'name asc')

    def _format_service_result(self, service, query=''):
        """Formate un résultat de service pour l'affichage"""
        try:
            # Récupérer les détails du service
            from .service_catalog import ServiceCatalog
            catalog_controller = ServiceCatalog()
            service_details = catalog_controller._get_service_details(service)
            
            # Calculer la pertinence (simulation)
            relevance_score = self._calculate_relevance(service, query)
            
            return {
                'id': service.id,
                'name': service.name,
                'code': service.code,
                'category': service.category,
                'description': service.description,
                'price': service_details.get('price', 0),
                'duration': service_details.get('duration', ''),
                'online_available': service_details.get('online_available', False),
                'requirements_count': len(service_details.get('requirements', [])),
                'documents_count': len(service_details.get('documents', [])),
                'relevance_score': relevance_score,
                'url': f'/services/{service.id}'
            }
            
        except Exception as e:
            _logger.error(f"Erreur formatage résultat service: {str(e)}")
            return {
                'id': service.id,
                'name': service.name,
                'category': service.category,
                'description': service.description
            }

    def _calculate_relevance(self, service, query):
        """Calcule un score de pertinence pour un service"""
        try:
            if not query:
                return 0.5
            
            score = 0.0
            query_lower = query.lower()
            
            # Score basé sur le nom
            if query_lower in service.name.lower():
                if service.name.lower().startswith(query_lower):
                    score += 1.0  # Correspondance au début
                else:
                    score += 0.7  # Correspondance partielle
            
            # Score basé sur le code
            if query_lower in service.code.lower():
                score += 0.5
            
            # Score basé sur la description
            if query_lower in service.description.lower():
                score += 0.3
            
            # Score basé sur la catégorie
            if query_lower in service.category.lower():
                score += 0.4
            
            return min(score, 1.0)
            
        except Exception as e:
            _logger.error(f"Erreur calcul pertinence: {str(e)}")
            return 0.0

    def _get_filter_options(self):
        """Récupère les options de filtrage disponibles"""
        try:
            from .service_catalog import ServiceCatalog
            catalog_controller = ServiceCatalog()
            
            return {
                'categories': catalog_controller._get_service_categories(),
                'municipalities': catalog_controller._get_available_municipalities(),
                'price_ranges': [
                    {'code': 'free', 'name': 'Gratuit', 'description': '0 FCFA'},
                    {'code': 'low', 'name': 'Prix bas', 'description': '1 - 5 000 FCFA'},
                    {'code': 'medium', 'name': 'Prix moyen', 'description': '5 001 - 25 000 FCFA'},
                    {'code': 'high', 'name': 'Prix élevé', 'description': '> 25 000 FCFA'}
                ],
                'duration_ranges': [
                    {'code': 'fast', 'name': 'Rapide', 'description': '≤ 5 jours'},
                    {'code': 'medium', 'name': 'Moyen', 'description': '6 - 15 jours'},
                    {'code': 'slow', 'name': 'Long', 'description': '> 15 jours'}
                ],
                'sort_options': [
                    {'code': 'relevance', 'name': 'Pertinence'},
                    {'code': 'name_asc', 'name': 'Nom (A-Z)'},
                    {'code': 'name_desc', 'name': 'Nom (Z-A)'},
                    {'code': 'category', 'name': 'Catégorie'},
                    {'code': 'newest', 'name': 'Plus récents'},
                    {'code': 'oldest', 'name': 'Plus anciens'}
                ]
            }
            
        except Exception as e:
            _logger.error(f"Erreur récupération options filtrage: {str(e)}")
            return {}

    def _get_service_categories(self):
        """Récupère les catégories de services"""
        try:
            from .service_catalog import ServiceCatalog
            catalog_controller = ServiceCatalog()
            return catalog_controller._get_service_categories()
        except Exception as e:
            _logger.error(f"Erreur récupération catégories: {str(e)}")
            return []

    def _get_service_price(self, service):
        """Récupère le prix d'un service"""
        try:
            from .service_catalog import ServiceCatalog
            catalog_controller = ServiceCatalog()
            details = catalog_controller._get_service_details(service)
            return details.get('price', 0)
        except Exception as e:
            _logger.error(f"Erreur récupération prix service: {str(e)}")
            return 0

    def _get_service_duration_days(self, service):
        """Récupère la durée de traitement d'un service en jours"""
        try:
            from .service_catalog import ServiceCatalog
            catalog_controller = ServiceCatalog()
            details = catalog_controller._get_service_details(service)
            duration_str = details.get('duration', '5-10 jours')
            
            # Extraire le nombre de jours (logique simplifiée)
            import re
            numbers = re.findall(r'\d+', duration_str)
            if numbers:
                return int(numbers[-1])  # Prendre le dernier nombre
            return 7  # Valeur par défaut
            
        except Exception as e:
            _logger.error(f"Erreur récupération durée service: {str(e)}")
            return 7

    def _is_service_online_available(self, service):
        """Vérifie si un service est disponible en ligne"""
        try:
            from .service_catalog import ServiceCatalog
            catalog_controller = ServiceCatalog()
            details = catalog_controller._get_service_details(service)
            return details.get('online_available', False)
        except Exception as e:
            _logger.error(f"Erreur vérification disponibilité en ligne: {str(e)}")
            return False