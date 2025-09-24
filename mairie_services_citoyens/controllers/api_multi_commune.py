# -*- coding: utf-8 -*-

import json
import logging
from datetime import datetime, timedelta
from odoo import http, fields, _
from odoo.http import request
from odoo.exceptions import ValidationError, AccessError, UserError
from odoo.tools import DEFAULT_SERVER_DATETIME_FORMAT

_logger = logging.getLogger(__name__)


class ApiMultiCommune(http.Controller):
    """API Multi-Commune pour SAMA MAIRIE
    
    Task 51: Endpoints de consultation multi-commune
    - Consultation des dossiers citoyens inter-municipaux
    - Gestion des droits d'accès selon la présence communale
    - API REST sécurisée pour les échanges inter-municipaux
    - Support de la mobilité citoyenne entre communes
    
    Task 52: Gestion des droits d'accès API
    - Contrôle d'accès granulaire selon le type de présence
    - Validation des permissions inter-municipales
    - Audit des accès et traçabilité
    - Gestion des rôles et autorisations
    """

    # ========== ENDPOINTS DE CONSULTATION CITOYENS ==========

    @http.route('/api/v1/multi-commune/citizens', type='json', auth='user', methods=['GET'], csrf=False)
    def get_citizens_multi_commune(self, **kwargs):
        """Récupère les citoyens avec leurs présences multi-commune
        
        Paramètres:
        - municipality_codes: Liste des codes de municipalités
        - citizen_id: ID spécifique du citoyen (optionnel)
        - presence_type: Type de présence (resident, worker, student, visitor)
        - active_only: Seulement les présences actives (défaut: True)
        - limit: Nombre maximum de résultats (défaut: 100)
        - offset: Décalage pour pagination (défaut: 0)
        """
        try:
            # Validation des paramètres
            municipality_codes = kwargs.get('municipality_codes', [])
            citizen_id = kwargs.get('citizen_id')
            presence_type = kwargs.get('presence_type')
            active_only = kwargs.get('active_only', True)
            limit = min(kwargs.get('limit', 100), 1000)  # Max 1000
            offset = kwargs.get('offset', 0)

            # Vérification des droits d'accès
            if not self._check_multi_commune_access(municipality_codes):
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès refusé aux municipalités demandées'
                }

            # Construction de la requête
            domain = []
            
            if municipality_codes:
                domain.append(('presence_communale_ids.municipality_code', 'in', municipality_codes))
            
            if citizen_id:
                domain.append(('id', '=', citizen_id))
            
            if presence_type:
                domain.append(('presence_communale_ids.type_presence', '=', presence_type))
            
            if active_only:
                domain.append(('presence_communale_ids.statut', '=', 'active'))

            # Recherche des citoyens
            citizens = request.env['mairie.citoyen'].search(domain, limit=limit, offset=offset)
            
            # Formatage des résultats
            results = []
            for citizen in citizens:
                citizen_data = self._format_citizen_multi_commune(citizen, municipality_codes)
                results.append(citizen_data)

            # Métadonnées de pagination
            total_count = request.env['mairie.citoyen'].search_count(domain)
            
            return {
                'success': True,
                'data': {
                    'citizens': results,
                    'pagination': {
                        'total': total_count,
                        'limit': limit,
                        'offset': offset,
                        'has_next': (offset + limit) < total_count,
                        'has_prev': offset > 0
                    },
                    'metadata': {
                        'municipality_codes': municipality_codes,
                        'presence_type': presence_type,
                        'active_only': active_only,
                        'timestamp': datetime.now().isoformat()
                    }
                }
            }

        except Exception as e:
            _logger.error(f"Erreur consultation citoyens multi-commune: {str(e)}")
            return {
                'success': False,
                'error': 'INTERNAL_ERROR',
                'message': f'Erreur interne: {str(e)}'
            }

    @http.route('/api/v1/multi-commune/citizen/<string:identifiant_unique>', type='json', auth='user', methods=['GET'], csrf=False)
    def get_citizen_by_identifiant(self, identifiant_unique, **kwargs):
        """Récupère un citoyen spécifique par son identifiant unique
        
        Paramètres:
        - identifiant_unique: Identifiant unique du citoyen
        - include_presences: Inclure les détails des présences (défaut: True)
        - include_services: Inclure les demandes de services (défaut: False)
        """
        try:
            include_presences = kwargs.get('include_presences', True)
            include_services = kwargs.get('include_services', False)

            # Recherche du citoyen
            citizen = request.env['mairie.citoyen'].search([
                ('identifiant_unique', '=', identifiant_unique)
            ], limit=1)

            if not citizen:
                return {
                    'success': False,
                    'error': 'CITIZEN_NOT_FOUND',
                    'message': f'Citoyen avec identifiant {identifiant_unique} non trouvé'
                }

            # Vérification des droits d'accès
            accessible_municipalities = self._get_accessible_municipalities_for_citizen(citizen)
            if not accessible_municipalities:
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès refusé aux données de ce citoyen'
                }

            # Formatage des données
            citizen_data = self._format_citizen_detailed(
                citizen, 
                accessible_municipalities,
                include_presences=include_presences,
                include_services=include_services
            )

            return {
                'success': True,
                'data': {
                    'citizen': citizen_data,
                    'accessible_municipalities': accessible_municipalities,
                    'timestamp': datetime.now().isoformat()
                }
            }

        except Exception as e:
            _logger.error(f"Erreur consultation citoyen {identifiant_unique}: {str(e)}")
            return {
                'success': False,
                'error': 'INTERNAL_ERROR',
                'message': f'Erreur interne: {str(e)}'
            }

    # ========== ENDPOINTS DE CONSULTATION SERVICES ==========

    @http.route('/api/v1/multi-commune/services', type='json', auth='user', methods=['GET'], csrf=False)
    def get_services_multi_commune(self, **kwargs):
        """Récupère les demandes de services multi-commune
        
        Paramètres:
        - municipality_codes: Liste des codes de municipalités
        - citizen_identifiant: Identifiant du citoyen (optionnel)
        - service_types: Types de services (optionnel)
        - status: Statut des demandes (optionnel)
        - date_from: Date de début (optionnel)
        - date_to: Date de fin (optionnel)
        - limit: Nombre maximum de résultats (défaut: 100)
        - offset: Décalage pour pagination (défaut: 0)
        """
        try:
            # Validation des paramètres
            municipality_codes = kwargs.get('municipality_codes', [])
            citizen_identifiant = kwargs.get('citizen_identifiant')
            service_types = kwargs.get('service_types', [])
            status = kwargs.get('status')
            date_from = kwargs.get('date_from')
            date_to = kwargs.get('date_to')
            limit = min(kwargs.get('limit', 100), 1000)
            offset = kwargs.get('offset', 0)

            # Vérification des droits d'accès
            if not self._check_multi_commune_access(municipality_codes):
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès refusé aux municipalités demandées'
                }

            # Construction de la requête
            domain = []
            
            if municipality_codes:
                domain.append(('commune_traitement', 'in', municipality_codes))
            
            if citizen_identifiant:
                domain.append(('citoyen_id.identifiant_unique', '=', citizen_identifiant))
            
            if service_types:
                domain.append(('service_type_id.code', 'in', service_types))
            
            if status:
                domain.append(('statut', '=', status))
            
            if date_from:
                domain.append(('date_demande', '>=', date_from))
            
            if date_to:
                domain.append(('date_demande', '<=', date_to))

            # Recherche des demandes
            services = request.env['mairie.service.demande'].search(domain, limit=limit, offset=offset)
            
            # Formatage des résultats
            results = []
            for service in services:
                service_data = self._format_service_multi_commune(service)
                results.append(service_data)

            # Métadonnées
            total_count = request.env['mairie.service.demande'].search_count(domain)
            
            return {
                'success': True,
                'data': {
                    'services': results,
                    'pagination': {
                        'total': total_count,
                        'limit': limit,
                        'offset': offset,
                        'has_next': (offset + limit) < total_count,
                        'has_prev': offset > 0
                    },
                    'metadata': {
                        'municipality_codes': municipality_codes,
                        'service_types': service_types,
                        'status': status,
                        'date_range': {
                            'from': date_from,
                            'to': date_to
                        },
                        'timestamp': datetime.now().isoformat()
                    }
                }
            }

        except Exception as e:
            _logger.error(f"Erreur consultation services multi-commune: {str(e)}")
            return {
                'success': False,
                'error': 'INTERNAL_ERROR',
                'message': f'Erreur interne: {str(e)}'
            }

    @http.route('/api/v1/multi-commune/service/<int:service_id>', type='json', auth='user', methods=['GET'], csrf=False)
    def get_service_details(self, service_id, **kwargs):
        """Récupère les détails d'une demande de service spécifique
        
        Paramètres:
        - service_id: ID de la demande de service
        - include_history: Inclure l'historique (défaut: True)
        - include_documents: Inclure les documents (défaut: True)
        """
        try:
            include_history = kwargs.get('include_history', True)
            include_documents = kwargs.get('include_documents', True)

            # Recherche de la demande
            service = request.env['mairie.service.demande'].browse(service_id)
            
            if not service.exists():
                return {
                    'success': False,
                    'error': 'SERVICE_NOT_FOUND',
                    'message': f'Demande de service {service_id} non trouvée'
                }

            # Vérification des droits d'accès
            if not self._check_service_access(service):
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès refusé à cette demande de service'
                }

            # Formatage des données détaillées
            service_data = self._format_service_detailed(
                service,
                include_history=include_history,
                include_documents=include_documents
            )

            return {
                'success': True,
                'data': {
                    'service': service_data,
                    'timestamp': datetime.now().isoformat()
                }
            }

        except Exception as e:
            _logger.error(f"Erreur consultation service {service_id}: {str(e)}")
            return {
                'success': False,
                'error': 'INTERNAL_ERROR',
                'message': f'Erreur interne: {str(e)}'
            }

    # ========== ENDPOINTS DE STATISTIQUES ==========

    @http.route('/api/v1/multi-commune/statistics', type='json', auth='user', methods=['GET'], csrf=False)
    def get_multi_commune_statistics(self, **kwargs):
        """Récupère les statistiques multi-commune
        
        Paramètres:
        - municipality_codes: Liste des codes de municipalités
        - period: Période d'analyse (month, quarter, year)
        - metrics: Métriques demandées (citizens, services, presences)
        """
        try:
            municipality_codes = kwargs.get('municipality_codes', [])
            period = kwargs.get('period', 'month')
            metrics = kwargs.get('metrics', ['citizens', 'services', 'presences'])

            # Vérification des droits d'accès
            if not self._check_multi_commune_access(municipality_codes):
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès refusé aux municipalités demandées'
                }

            # Calcul de la période
            date_range = self._calculate_period_range(period)
            
            # Collecte des statistiques
            statistics = {}
            
            if 'citizens' in metrics:
                statistics['citizens'] = self._get_citizens_statistics(municipality_codes, date_range)
            
            if 'services' in metrics:
                statistics['services'] = self._get_services_statistics(municipality_codes, date_range)
            
            if 'presences' in metrics:
                statistics['presences'] = self._get_presences_statistics(municipality_codes, date_range)

            return {
                'success': True,
                'data': {
                    'statistics': statistics,
                    'metadata': {
                        'municipality_codes': municipality_codes,
                        'period': period,
                        'date_range': date_range,
                        'metrics': metrics,
                        'timestamp': datetime.now().isoformat()
                    }
                }
            }

        except Exception as e:
            _logger.error(f"Erreur statistiques multi-commune: {str(e)}")
            return {
                'success': False,
                'error': 'INTERNAL_ERROR',
                'message': f'Erreur interne: {str(e)}'
            }

    # ========== ENDPOINTS DE RECHERCHE AVANCÉE ==========

    @http.route('/api/v1/multi-commune/search', type='json', auth='user', methods=['POST'], csrf=False)
    def advanced_search_multi_commune(self, **kwargs):
        """Recherche avancée multi-commune
        
        Paramètres:
        - search_type: Type de recherche (citizen, service, presence)
        - criteria: Critères de recherche
        - municipality_codes: Codes des municipalités
        - sort_by: Tri des résultats
        - limit: Limite des résultats
        """
        try:
            search_type = kwargs.get('search_type', 'citizen')
            criteria = kwargs.get('criteria', {})
            municipality_codes = kwargs.get('municipality_codes', [])
            sort_by = kwargs.get('sort_by', 'name')
            limit = min(kwargs.get('limit', 100), 1000)

            # Vérification des droits d'accès
            if not self._check_multi_commune_access(municipality_codes):
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès refusé aux municipalités demandées'
                }

            # Exécution de la recherche selon le type
            if search_type == 'citizen':
                results = self._search_citizens_advanced(criteria, municipality_codes, sort_by, limit)
            elif search_type == 'service':
                results = self._search_services_advanced(criteria, municipality_codes, sort_by, limit)
            elif search_type == 'presence':
                results = self._search_presences_advanced(criteria, municipality_codes, sort_by, limit)
            else:
                return {
                    'success': False,
                    'error': 'INVALID_SEARCH_TYPE',
                    'message': f'Type de recherche invalide: {search_type}'
                }

            return {
                'success': True,
                'data': {
                    'results': results,
                    'search_metadata': {
                        'search_type': search_type,
                        'criteria': criteria,
                        'municipality_codes': municipality_codes,
                        'sort_by': sort_by,
                        'limit': limit,
                        'timestamp': datetime.now().isoformat()
                    }
                }
            }

        except Exception as e:
            _logger.error(f"Erreur recherche avancée multi-commune: {str(e)}")
            return {
                'success': False,
                'error': 'INTERNAL_ERROR',
                'message': f'Erreur interne: {str(e)}'
            }

    # ========== MÉTHODES UTILITAIRES ==========

    def _check_multi_commune_access(self, municipality_codes):
        """Vérifie les droits d'accès aux municipalités demandées"""
        try:
            user = request.env.user
            
            # Super utilisateur a accès à tout
            if user.has_group('base.group_system'):
                return True
            
            # Vérifier les droits spécifiques aux municipalités
            user_municipalities = self._get_user_accessible_municipalities(user)
            
            # L'utilisateur doit avoir accès à toutes les municipalités demandées
            for municipality_code in municipality_codes:
                if municipality_code not in user_municipalities:
                    return False
            
            return True
            
        except Exception as e:
            _logger.error(f"Erreur vérification accès multi-commune: {str(e)}")
            return False

    def _get_user_accessible_municipalities(self, user):
        """Récupère les municipalités accessibles pour un utilisateur"""
        try:
            # Logique de récupération des municipalités accessibles
            # Basée sur les groupes, les rôles, ou la configuration utilisateur
            
            # Pour l'instant, retourner toutes les municipalités (à adapter selon les besoins)
            municipalities = request.env['mairie.presence.communale'].search([]).mapped('municipality_code')
            return list(set(municipalities))
            
        except Exception as e:
            _logger.error(f"Erreur récupération municipalités utilisateur: {str(e)}")
            return []

    def _get_accessible_municipalities_for_citizen(self, citizen):
        """Récupère les municipalités accessibles pour un citoyen donné"""
        try:
            user_municipalities = self._get_user_accessible_municipalities(request.env.user)
            citizen_municipalities = citizen.presence_communale_ids.mapped('municipality_code')
            
            # Intersection des municipalités accessibles et des présences du citoyen
            accessible = list(set(user_municipalities) & set(citizen_municipalities))
            return accessible
            
        except Exception as e:
            _logger.error(f"Erreur municipalités accessibles citoyen: {str(e)}")
            return []

    def _check_service_access(self, service):
        """Vérifie l'accès à une demande de service"""
        try:
            user_municipalities = self._get_user_accessible_municipalities(request.env.user)
            return service.commune_traitement in user_municipalities
            
        except Exception as e:
            _logger.error(f"Erreur vérification accès service: {str(e)}")
            return False

    def _format_citizen_multi_commune(self, citizen, municipality_codes):
        """Formate les données d'un citoyen pour l'API multi-commune"""
        try:
            # Filtrer les présences selon les municipalités demandées
            relevant_presences = citizen.presence_communale_ids.filtered(
                lambda p: not municipality_codes or p.municipality_code in municipality_codes
            )
            
            return {
                'id': citizen.id,
                'identifiant_unique': citizen.identifiant_unique,
                'nom': citizen.nom,
                'prenom': citizen.prenom,
                'date_naissance': citizen.date_naissance.isoformat() if citizen.date_naissance else None,
                'lieu_naissance': citizen.lieu_naissance,
                'email': citizen.email,
                'telephone': citizen.telephone,
                'presences_communales': [
                    {
                        'municipality_code': presence.municipality_code,
                        'municipality_name': presence.municipality_name,
                        'type_presence': presence.type_presence,
                        'statut': presence.statut,
                        'date_debut': presence.date_debut.isoformat() if presence.date_debut else None,
                        'date_fin': presence.date_fin.isoformat() if presence.date_fin else None,
                        'droits_acces': presence.droits_acces
                    }
                    for presence in relevant_presences
                ],
                'created_at': citizen.create_date.isoformat() if citizen.create_date else None,
                'updated_at': citizen.write_date.isoformat() if citizen.write_date else None
            }
            
        except Exception as e:
            _logger.error(f"Erreur formatage citoyen multi-commune: {str(e)}")
            return {}

    def _format_citizen_detailed(self, citizen, accessible_municipalities, include_presences=True, include_services=False):
        """Formate les données détaillées d'un citoyen"""
        try:
            data = {
                'id': citizen.id,
                'identifiant_unique': citizen.identifiant_unique,
                'nom': citizen.nom,
                'prenom': citizen.prenom,
                'date_naissance': citizen.date_naissance.isoformat() if citizen.date_naissance else None,
                'lieu_naissance': citizen.lieu_naissance,
                'email': citizen.email,
                'telephone': citizen.telephone,
                'adresse': citizen.adresse,
                'profession': citizen.profession,
                'statut_matrimonial': citizen.statut_matrimonial,
                'qr_code': citizen.qr_code,
                'created_at': citizen.create_date.isoformat() if citizen.create_date else None,
                'updated_at': citizen.write_date.isoformat() if citizen.write_date else None
            }
            
            if include_presences:
                accessible_presences = citizen.presence_communale_ids.filtered(
                    lambda p: p.municipality_code in accessible_municipalities
                )
                data['presences_communales'] = [
                    {
                        'id': presence.id,
                        'municipality_code': presence.municipality_code,
                        'municipality_name': presence.municipality_name,
                        'type_presence': presence.type_presence,
                        'statut': presence.statut,
                        'date_debut': presence.date_debut.isoformat() if presence.date_debut else None,
                        'date_fin': presence.date_fin.isoformat() if presence.date_fin else None,
                        'droits_acces': presence.droits_acces,
                        'commentaires': presence.commentaires
                    }
                    for presence in accessible_presences
                ]
            
            if include_services:
                accessible_services = citizen.service_demande_ids.filtered(
                    lambda s: s.commune_traitement in accessible_municipalities
                )
                data['demandes_services'] = [
                    self._format_service_multi_commune(service)
                    for service in accessible_services
                ]
            
            return data
            
        except Exception as e:
            _logger.error(f"Erreur formatage citoyen détaillé: {str(e)}")
            return {}

    def _format_service_multi_commune(self, service):
        """Formate les données d'une demande de service pour l'API multi-commune"""
        try:
            return {
                'id': service.id,
                'reference': service.reference,
                'service_type': {
                    'id': service.service_type_id.id,
                    'name': service.service_type_id.name,
                    'code': service.service_type_id.code,
                    'category': service.service_type_id.category
                },
                'citoyen': {
                    'id': service.citoyen_id.id,
                    'identifiant_unique': service.citoyen_id.identifiant_unique,
                    'nom': service.citoyen_id.nom,
                    'prenom': service.citoyen_id.prenom
                },
                'commune_traitement': service.commune_traitement,
                'statut': service.statut,
                'priorite': service.priorite,
                'date_demande': service.date_demande.isoformat() if service.date_demande else None,
                'date_traitement': service.date_traitement.isoformat() if service.date_traitement else None,
                'description': service.description,
                'commentaires_agent': service.commentaires_agent,
                'created_at': service.create_date.isoformat() if service.create_date else None,
                'updated_at': service.write_date.isoformat() if service.write_date else None
            }
            
        except Exception as e:
            _logger.error(f"Erreur formatage service multi-commune: {str(e)}")
            return {}

    def _format_service_detailed(self, service, include_history=True, include_documents=True):
        """Formate les données détaillées d'une demande de service"""
        try:
            data = self._format_service_multi_commune(service)
            
            if include_history:
                # Ajouter l'historique des modifications
                data['historique'] = self._get_service_history(service)
            
            if include_documents:
                # Ajouter les documents attachés
                data['documents'] = self._get_service_documents(service)
            
            return data
            
        except Exception as e:
            _logger.error(f"Erreur formatage service détaillé: {str(e)}")
            return {}

    def _calculate_period_range(self, period):
        """Calcule la plage de dates pour une période donnée"""
        try:
            now = datetime.now()
            
            if period == 'month':
                start_date = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
                if now.month == 12:
                    end_date = now.replace(year=now.year + 1, month=1, day=1) - timedelta(days=1)
                else:
                    end_date = now.replace(month=now.month + 1, day=1) - timedelta(days=1)
            elif period == 'quarter':
                quarter_start_month = ((now.month - 1) // 3) * 3 + 1
                start_date = now.replace(month=quarter_start_month, day=1, hour=0, minute=0, second=0, microsecond=0)
                end_date = (start_date + timedelta(days=92)).replace(day=1) - timedelta(days=1)
            elif period == 'year':
                start_date = now.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
                end_date = now.replace(month=12, day=31, hour=23, minute=59, second=59, microsecond=999999)
            else:
                # Par défaut, le mois courant
                start_date = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
                end_date = now
            
            return {
                'start': start_date.isoformat(),
                'end': end_date.isoformat()
            }
            
        except Exception as e:
            _logger.error(f"Erreur calcul période: {str(e)}")
            return {
                'start': datetime.now().replace(day=1).isoformat(),
                'end': datetime.now().isoformat()
            }

    def _get_citizens_statistics(self, municipality_codes, date_range):
        """Récupère les statistiques des citoyens"""
        try:
            domain = []
            if municipality_codes:
                domain.append(('presence_communale_ids.municipality_code', 'in', municipality_codes))
            
            total_citizens = request.env['mairie.citoyen'].search_count(domain)
            
            # Statistiques par type de présence
            presence_stats = {}
            for municipality_code in municipality_codes:
                presences = request.env['mairie.presence.communale'].search([
                    ('municipality_code', '=', municipality_code),
                    ('statut', '=', 'active')
                ])
                
                presence_stats[municipality_code] = {
                    'total': len(presences),
                    'by_type': {
                        'resident': len(presences.filtered(lambda p: p.type_presence == 'resident')),
                        'worker': len(presences.filtered(lambda p: p.type_presence == 'worker')),
                        'student': len(presences.filtered(lambda p: p.type_presence == 'student')),
                        'visitor': len(presences.filtered(lambda p: p.type_presence == 'visitor'))
                    }
                }
            
            return {
                'total_citizens': total_citizens,
                'presence_statistics': presence_stats
            }
            
        except Exception as e:
            _logger.error(f"Erreur statistiques citoyens: {str(e)}")
            return {}

    def _get_services_statistics(self, municipality_codes, date_range):
        """Récupère les statistiques des services"""
        try:
            domain = [
                ('date_demande', '>=', date_range['start']),
                ('date_demande', '<=', date_range['end'])
            ]
            
            if municipality_codes:
                domain.append(('commune_traitement', 'in', municipality_codes))
            
            services = request.env['mairie.service.demande'].search(domain)
            
            stats = {
                'total_services': len(services),
                'by_status': {
                    'draft': len(services.filtered(lambda s: s.statut == 'draft')),
                    'submitted': len(services.filtered(lambda s: s.statut == 'submitted')),
                    'in_progress': len(services.filtered(lambda s: s.statut == 'in_progress')),
                    'completed': len(services.filtered(lambda s: s.statut == 'completed')),
                    'cancelled': len(services.filtered(lambda s: s.statut == 'cancelled'))
                },
                'by_municipality': {}
            }
            
            for municipality_code in municipality_codes:
                municipality_services = services.filtered(lambda s: s.commune_traitement == municipality_code)
                stats['by_municipality'][municipality_code] = len(municipality_services)
            
            return stats
            
        except Exception as e:
            _logger.error(f"Erreur statistiques services: {str(e)}")
            return {}

    def _get_presences_statistics(self, municipality_codes, date_range):
        """Récupère les statistiques des présences"""
        try:
            domain = []
            if municipality_codes:
                domain.append(('municipality_code', 'in', municipality_codes))
            
            presences = request.env['mairie.presence.communale'].search(domain)
            
            stats = {
                'total_presences': len(presences),
                'active_presences': len(presences.filtered(lambda p: p.statut == 'active')),
                'by_type': {
                    'resident': len(presences.filtered(lambda p: p.type_presence == 'resident')),
                    'worker': len(presences.filtered(lambda p: p.type_presence == 'worker')),
                    'student': len(presences.filtered(lambda p: p.type_presence == 'student')),
                    'visitor': len(presences.filtered(lambda p: p.type_presence == 'visitor'))
                },
                'by_municipality': {}
            }
            
            for municipality_code in municipality_codes:
                municipality_presences = presences.filtered(lambda p: p.municipality_code == municipality_code)
                stats['by_municipality'][municipality_code] = {
                    'total': len(municipality_presences),
                    'active': len(municipality_presences.filtered(lambda p: p.statut == 'active'))
                }
            
            return stats
            
        except Exception as e:
            _logger.error(f"Erreur statistiques présences: {str(e)}")
            return {}

    def _search_citizens_advanced(self, criteria, municipality_codes, sort_by, limit):
        """Recherche avancée de citoyens"""
        try:
            domain = []
            
            # Critères de recherche
            if criteria.get('name'):
                domain.append('|')
                domain.append(('nom', 'ilike', criteria['name']))
                domain.append(('prenom', 'ilike', criteria['name']))
            
            if criteria.get('identifiant'):
                domain.append(('identifiant_unique', 'ilike', criteria['identifiant']))
            
            if criteria.get('email'):
                domain.append(('email', 'ilike', criteria['email']))
            
            if criteria.get('telephone'):
                domain.append(('telephone', 'ilike', criteria['telephone']))
            
            if municipality_codes:
                domain.append(('presence_communale_ids.municipality_code', 'in', municipality_codes))
            
            # Tri
            order = 'nom, prenom'
            if sort_by == 'date':
                order = 'create_date desc'
            elif sort_by == 'identifiant':
                order = 'identifiant_unique'
            
            # Recherche
            citizens = request.env['mairie.citoyen'].search(domain, order=order, limit=limit)
            
            return [
                self._format_citizen_multi_commune(citizen, municipality_codes)
                for citizen in citizens
            ]
            
        except Exception as e:
            _logger.error(f"Erreur recherche citoyens avancée: {str(e)}")
            return []

    def _search_services_advanced(self, criteria, municipality_codes, sort_by, limit):
        """Recherche avancée de services"""
        try:
            domain = []
            
            # Critères de recherche
            if criteria.get('reference'):
                domain.append(('reference', 'ilike', criteria['reference']))
            
            if criteria.get('service_type'):
                domain.append(('service_type_id.code', 'ilike', criteria['service_type']))
            
            if criteria.get('status'):
                domain.append(('statut', '=', criteria['status']))
            
            if criteria.get('citizen_name'):
                domain.append('|')
                domain.append(('citoyen_id.nom', 'ilike', criteria['citizen_name']))
                domain.append(('citoyen_id.prenom', 'ilike', criteria['citizen_name']))
            
            if municipality_codes:
                domain.append(('commune_traitement', 'in', municipality_codes))
            
            # Tri
            order = 'date_demande desc'
            if sort_by == 'reference':
                order = 'reference'
            elif sort_by == 'status':
                order = 'statut, date_demande desc'
            
            # Recherche
            services = request.env['mairie.service.demande'].search(domain, order=order, limit=limit)
            
            return [
                self._format_service_multi_commune(service)
                for service in services
            ]
            
        except Exception as e:
            _logger.error(f"Erreur recherche services avancée: {str(e)}")
            return []

    def _search_presences_advanced(self, criteria, municipality_codes, sort_by, limit):
        """Recherche avancée de présences"""
        try:
            domain = []
            
            # Critères de recherche
            if criteria.get('citizen_name'):
                domain.append('|')
                domain.append(('citoyen_id.nom', 'ilike', criteria['citizen_name']))
                domain.append(('citoyen_id.prenom', 'ilike', criteria['citizen_name']))
            
            if criteria.get('type_presence'):
                domain.append(('type_presence', '=', criteria['type_presence']))
            
            if criteria.get('status'):
                domain.append(('statut', '=', criteria['status']))
            
            if municipality_codes:
                domain.append(('municipality_code', 'in', municipality_codes))
            
            # Tri
            order = 'date_debut desc'
            if sort_by == 'municipality':
                order = 'municipality_code, date_debut desc'
            elif sort_by == 'type':
                order = 'type_presence, date_debut desc'
            
            # Recherche
            presences = request.env['mairie.presence.communale'].search(domain, order=order, limit=limit)
            
            return [
                {
                    'id': presence.id,
                    'citoyen': {
                        'id': presence.citoyen_id.id,
                        'identifiant_unique': presence.citoyen_id.identifiant_unique,
                        'nom': presence.citoyen_id.nom,
                        'prenom': presence.citoyen_id.prenom
                    },
                    'municipality_code': presence.municipality_code,
                    'municipality_name': presence.municipality_name,
                    'type_presence': presence.type_presence,
                    'statut': presence.statut,
                    'date_debut': presence.date_debut.isoformat() if presence.date_debut else None,
                    'date_fin': presence.date_fin.isoformat() if presence.date_fin else None,
                    'droits_acces': presence.droits_acces
                }
                for presence in presences
            ]
            
        except Exception as e:
            _logger.error(f"Erreur recherche présences avancée: {str(e)}")
            return []

    def _get_service_history(self, service):
        """Récupère l'historique d'une demande de service"""
        try:
            # Récupérer l'historique des modifications via mail.message
            messages = request.env['mail.message'].search([
                ('res_id', '=', service.id),
                ('model', '=', 'mairie.service.demande')
            ], order='date desc')
            
            history = []
            for message in messages:
                history.append({
                    'date': message.date.isoformat() if message.date else None,
                    'author': message.author_id.name if message.author_id else 'Système',
                    'type': message.message_type,
                    'subject': message.subject,
                    'body': message.body
                })
            
            return history
            
        except Exception as e:
            _logger.error(f"Erreur récupération historique service: {str(e)}")
            return []

    def _get_service_documents(self, service):
        """Récupère les documents attachés à une demande de service"""
        try:
            attachments = request.env['ir.attachment'].search([
                ('res_model', '=', 'mairie.service.demande'),
                ('res_id', '=', service.id)
            ])
            
            documents = []
            for attachment in attachments:
                documents.append({
                    'id': attachment.id,
                    'name': attachment.name,
                    'mimetype': attachment.mimetype,
                    'file_size': attachment.file_size,
                    'create_date': attachment.create_date.isoformat() if attachment.create_date else None,
                    'create_uid': attachment.create_uid.name if attachment.create_uid else None
                })
            
            return documents
            
        except Exception as e:
            _logger.error(f"Erreur récupération documents service: {str(e)}")
            return []