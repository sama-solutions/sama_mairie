# -*- coding: utf-8 -*-

import json
import logging
from datetime import datetime, timedelta
from odoo import http, fields, _
from odoo.http import request
from odoo.exceptions import ValidationError, AccessError, UserError

_logger = logging.getLogger(__name__)


class ServiceTracking(http.Controller):
    """Suivi de demandes pour SAMA MAIRIE
    
    Task 64: Suivi de demandes
    - Suivi en temps réel des demandes
    - Historique détaillé des étapes
    - Notifications automatiques
    - Estimation des délais
    - Interface de communication
    """

    @http.route('/my/services/tracking', type='http', auth='user', website=True)
    def service_tracking_list(self, **kw):
        """Page de suivi de toutes les demandes du citoyen"""
        
        citizen = self._get_current_citizen()
        if not citizen:
            return request.redirect('/my/citizen/create')
        
        # Paramètres de filtrage
        status_filter = kw.get('status', 'all')
        municipality_filter = kw.get('municipality', 'all')
        service_type_filter = kw.get('service_type', 'all')
        date_range = kw.get('date_range', 'all')
        
        # Récupérer les demandes avec filtres
        requests = self._get_citizen_requests_with_filters(
            citizen, status_filter, municipality_filter, service_type_filter, date_range
        )
        
        # Récupérer les options de filtrage
        filter_options = self._get_tracking_filter_options(citizen)
        
        # Statistiques rapides
        stats = self._get_tracking_statistics(citizen)
        
        values = {
            'citizen': citizen,
            'requests': requests,
            'filter_options': filter_options,
            'current_filters': {
                'status': status_filter,
                'municipality': municipality_filter,
                'service_type': service_type_filter,
                'date_range': date_range
            },
            'stats': stats,
            'page_name': 'service_tracking',
            'page_title': 'Suivi de mes Demandes'
        }
        
        return request.render("mairie_services_citoyens.service_tracking_list", values)

    @http.route('/my/services/tracking/<int:request_id>', type='http', auth='user', website=True)
    def service_tracking_detail(self, request_id, **kw):
        """Page de suivi détaillé d'une demande"""
        
        citizen = self._get_current_citizen()
        if not citizen:
            return request.redirect('/my/citizen/create')
        
        # Vérifier que la demande appartient au citoyen
        service_request = request.env['mairie.service.demande'].search([
            ('id', '=', request_id),
            ('citoyen_id', '=', citizen.id)
        ], limit=1)
        
        if not service_request:
            return request.redirect('/my/services/tracking')
        
        # Récupérer les détails de suivi
        tracking_details = self._get_request_tracking_details(service_request)
        
        # Récupérer l'historique complet
        history = self._get_request_history(service_request)
        
        # Récupérer les communications
        communications = self._get_request_communications(service_request)
        
        # Estimation des délais
        timeline_estimation = self._get_timeline_estimation(service_request)
        
        values = {
            'citizen': citizen,
            'service_request': service_request,
            'tracking_details': tracking_details,
            'history': history,
            'communications': communications,
            'timeline_estimation': timeline_estimation,
            'page_name': 'service_tracking_detail',
            'page_title': f'Suivi: {service_request.reference}'
        }
        
        return request.render("mairie_services_citoyens.service_tracking_detail", values)

    @http.route('/api/services/tracking/status/<int:request_id>', type='json', auth='user', methods=['GET'], csrf=False)
    def get_request_status(self, request_id, **kwargs):
        """API pour récupérer le statut d'une demande"""
        try:
            citizen = self._get_current_citizen()
            if not citizen:
                return {
                    'success': False,
                    'error': 'NO_CITIZEN_PROFILE',
                    'message': 'Aucun profil citoyen trouvé'
                }
            
            # Vérifier que la demande appartient au citoyen
            service_request = request.env['mairie.service.demande'].search([
                ('id', '=', request_id),
                ('citoyen_id', '=', citizen.id)
            ], limit=1)
            
            if not service_request:
                return {
                    'success': False,
                    'error': 'REQUEST_NOT_FOUND',
                    'message': 'Demande non trouvée'
                }
            
            # Récupérer les détails de statut
            status_details = self._get_request_status_details(service_request)
            
            return {
                'success': True,
                'data': status_details
            }
            
        except Exception as e:
            _logger.error(f"Erreur récupération statut demande: {str(e)}")
            return {
                'success': False,
                'error': 'STATUS_ERROR',
                'message': 'Erreur lors de la récupération du statut'
            }

    @http.route('/api/services/tracking/timeline/<int:request_id>', type='json', auth='user', methods=['GET'], csrf=False)
    def get_request_timeline(self, request_id, **kwargs):
        """API pour récupérer la timeline d'une demande"""
        try:
            citizen = self._get_current_citizen()
            if not citizen:
                return {
                    'success': False,
                    'error': 'NO_CITIZEN_PROFILE',
                    'message': 'Aucun profil citoyen trouvé'
                }
            
            service_request = request.env['mairie.service.demande'].search([
                ('id', '=', request_id),
                ('citoyen_id', '=', citizen.id)
            ], limit=1)
            
            if not service_request:
                return {
                    'success': False,
                    'error': 'REQUEST_NOT_FOUND',
                    'message': 'Demande non trouvée'
                }
            
            # Récupérer la timeline complète
            timeline = self._get_request_timeline(service_request)
            
            return {
                'success': True,
                'data': {
                    'timeline': timeline,
                    'request_id': request_id,
                    'current_status': service_request.statut
                }
            }
            
        except Exception as e:
            _logger.error(f"Erreur récupération timeline: {str(e)}")
            return {
                'success': False,
                'error': 'TIMELINE_ERROR',
                'message': 'Erreur lors de la récupération de la timeline'
            }

    @http.route('/api/services/tracking/notifications/<int:request_id>', type='json', auth='user', methods=['GET'], csrf=False)
    def get_request_notifications(self, request_id, **kwargs):
        """API pour récupérer les notifications d'une demande"""
        try:
            citizen = self._get_current_citizen()
            if not citizen:
                return {
                    'success': False,
                    'error': 'NO_CITIZEN_PROFILE',
                    'message': 'Aucun profil citoyen trouvé'
                }
            
            service_request = request.env['mairie.service.demande'].search([
                ('id', '=', request_id),
                ('citoyen_id', '=', citizen.id)
            ], limit=1)
            
            if not service_request:
                return {
                    'success': False,
                    'error': 'REQUEST_NOT_FOUND',
                    'message': 'Demande non trouvée'
                }
            
            # Récupérer les notifications
            notifications = self._get_request_notifications_data(service_request)
            
            return {
                'success': True,
                'data': {
                    'notifications': notifications,
                    'unread_count': len([n for n in notifications if not n.get('read', True)])
                }
            }
            
        except Exception as e:
            _logger.error(f"Erreur récupération notifications: {str(e)}")
            return {
                'success': False,
                'error': 'NOTIFICATIONS_ERROR',
                'message': 'Erreur lors de la récupération des notifications'
            }

    @http.route('/api/services/tracking/communication', type='json', auth='user', methods=['POST'], csrf=False)
    def send_communication(self, **kwargs):
        """API pour envoyer une communication sur une demande"""
        try:
            citizen = self._get_current_citizen()
            if not citizen:
                return {
                    'success': False,
                    'error': 'NO_CITIZEN_PROFILE',
                    'message': 'Aucun profil citoyen trouvé'
                }
            
            request_id = kwargs.get('request_id')
            message = kwargs.get('message', '').strip()
            message_type = kwargs.get('type', 'question')  # question, complaint, info
            
            if not message:
                return {
                    'success': False,
                    'error': 'EMPTY_MESSAGE',
                    'message': 'Le message ne peut pas être vide'
                }
            
            service_request = request.env['mairie.service.demande'].search([
                ('id', '=', request_id),
                ('citoyen_id', '=', citizen.id)
            ], limit=1)
            
            if not service_request:
                return {
                    'success': False,
                    'error': 'REQUEST_NOT_FOUND',
                    'message': 'Demande non trouvée'
                }
            
            # Enregistrer la communication
            communication = self._create_communication(service_request, citizen, message, message_type)
            
            # Notifier les agents
            self._notify_agents_new_communication(service_request, communication)
            
            return {
                'success': True,
                'data': {
                    'communication_id': communication['id'],
                    'sent_at': communication['sent_at'],
                    'message': 'Message envoyé avec succès'
                }
            }
            
        except Exception as e:
            _logger.error(f"Erreur envoi communication: {str(e)}")
            return {
                'success': False,
                'error': 'SEND_ERROR',
                'message': 'Erreur lors de l\'envoi du message'
            }

    @http.route('/api/services/tracking/bulk-status', type='json', auth='user', methods=['POST'], csrf=False)
    def get_bulk_status(self, **kwargs):
        """API pour récupérer le statut de plusieurs demandes"""
        try:
            citizen = self._get_current_citizen()
            if not citizen:
                return {
                    'success': False,
                    'error': 'NO_CITIZEN_PROFILE',
                    'message': 'Aucun profil citoyen trouvé'
                }
            
            request_ids = kwargs.get('request_ids', [])
            
            if not request_ids:
                return {
                    'success': False,
                    'error': 'NO_REQUEST_IDS',
                    'message': 'Aucun ID de demande fourni'
                }
            
            # Récupérer les demandes du citoyen
            service_requests = request.env['mairie.service.demande'].search([
                ('id', 'in', request_ids),
                ('citoyen_id', '=', citizen.id)
            ])
            
            # Récupérer les statuts
            statuses = {}
            for req in service_requests:
                statuses[req.id] = self._get_request_status_summary(req)
            
            return {
                'success': True,
                'data': {
                    'statuses': statuses,
                    'updated_at': datetime.now().isoformat()
                }
            }
            
        except Exception as e:
            _logger.error(f"Erreur récupération statuts multiples: {str(e)}")
            return {
                'success': False,
                'error': 'BULK_STATUS_ERROR',
                'message': 'Erreur lors de la récupération des statuts'
            }

    # ========== MÉTHODES DE RÉCUPÉRATION DE DONNÉES ==========

    def _get_citizen_requests_with_filters(self, citizen, status_filter, municipality_filter, service_type_filter, date_range):
        """Récupère les demandes d'un citoyen avec filtres"""
        try:
            domain = [('citoyen_id', '=', citizen.id)]
            
            # Filtre par statut
            if status_filter != 'all':
                if status_filter == 'active':
                    domain.append(('statut', 'in', ['submitted', 'in_progress']))
                elif status_filter == 'completed':
                    domain.append(('statut', '=', 'completed'))
                elif status_filter == 'cancelled':
                    domain.append(('statut', '=', 'cancelled'))
                else:
                    domain.append(('statut', '=', status_filter))
            
            # Filtre par municipalité
            if municipality_filter != 'all':
                domain.append(('commune_traitement', '=', municipality_filter))
            
            # Filtre par type de service
            if service_type_filter != 'all':
                domain.append(('service_type_id.category', '=', service_type_filter))
            
            # Filtre par période
            if date_range != 'all':
                date_from = self._get_date_from_range(date_range)
                if date_from:
                    domain.append(('date_demande', '>=', date_from))
            
            # Récupérer les demandes
            requests = request.env['mairie.service.demande'].search(
                domain, order='date_demande desc'
            )
            
            # Enrichir avec les données de suivi
            enriched_requests = []
            for req in requests:
                req_data = self._enrich_request_with_tracking(req)
                enriched_requests.append(req_data)
            
            return enriched_requests
            
        except Exception as e:
            _logger.error(f"Erreur récupération demandes avec filtres: {str(e)}")
            return []

    def _get_request_tracking_details(self, service_request):
        """Récupère les détails de suivi d'une demande"""
        try:
            details = {
                'current_status': service_request.statut,
                'progress_percentage': self._calculate_progress_percentage(service_request),
                'estimated_completion': self._estimate_completion_date(service_request),
                'days_since_submission': self._calculate_days_since_submission(service_request),
                'next_step': self._get_next_step(service_request),
                'responsible_agent': self._get_responsible_agent(service_request),
                'priority_level': service_request.priorite,
                'last_update': service_request.write_date,
                'can_cancel': self._can_citizen_cancel(service_request),
                'can_modify': self._can_citizen_modify(service_request)
            }
            
            return details
            
        except Exception as e:
            _logger.error(f"Erreur récupération détails suivi: {str(e)}")
            return {}

    def _get_request_history(self, service_request):
        """Récupère l'historique complet d'une demande"""
        try:
            history = []
            
            # Événement de création
            history.append({
                'date': service_request.create_date,
                'event': 'created',
                'title': 'Demande créée',
                'description': 'Votre demande a été créée en brouillon',
                'status': 'draft',
                'icon': 'fa-file-o',
                'color': 'secondary'
            })
            
            # Événement de soumission
            if service_request.statut != 'draft':
                history.append({
                    'date': service_request.date_demande or service_request.create_date,
                    'event': 'submitted',
                    'title': 'Demande soumise',
                    'description': 'Votre demande a été soumise pour traitement',
                    'status': 'submitted',
                    'icon': 'fa-paper-plane',
                    'color': 'info'
                })
            
            # Événements de traitement (simulation)
            if service_request.statut in ['in_progress', 'completed']:
                history.append({
                    'date': service_request.date_demande + timedelta(days=1) if service_request.date_demande else datetime.now(),
                    'event': 'in_progress',
                    'title': 'Traitement en cours',
                    'description': 'Votre demande est en cours de traitement par nos services',
                    'status': 'in_progress',
                    'icon': 'fa-cogs',
                    'color': 'warning'
                })
            
            # Événement de completion
            if service_request.statut == 'completed':
                history.append({
                    'date': service_request.date_completion or datetime.now(),
                    'event': 'completed',
                    'title': 'Demande terminée',
                    'description': 'Votre demande a été traitée avec succès',
                    'status': 'completed',
                    'icon': 'fa-check-circle',
                    'color': 'success'
                })
            
            # Événement d'annulation
            if service_request.statut == 'cancelled':
                history.append({
                    'date': service_request.write_date,
                    'event': 'cancelled',
                    'title': 'Demande annulée',
                    'description': 'Votre demande a été annulée',
                    'status': 'cancelled',
                    'icon': 'fa-times-circle',
                    'color': 'danger'
                })
            
            # Trier par date
            history.sort(key=lambda x: x['date'])
            
            return history
            
        except Exception as e:
            _logger.error(f"Erreur récupération historique: {str(e)}")
            return []

    def _get_request_communications(self, service_request):
        """Récupère les communications d'une demande"""
        try:
            # En production, récupérer depuis une table de communications
            # Pour l'instant, simuler des communications
            
            communications = []
            
            if service_request.statut in ['in_progress', 'completed']:
                communications.append({
                    'id': 1,
                    'date': service_request.date_demande + timedelta(days=2) if service_request.date_demande else datetime.now(),
                    'sender': 'agent',
                    'sender_name': 'Agent Municipal',
                    'type': 'info',
                    'subject': 'Demande en cours de traitement',
                    'message': 'Votre demande est actuellement en cours de vérification. Nous vous tiendrons informé de l\'avancement.',
                    'read': True
                })
            
            if service_request.statut == 'completed':
                communications.append({
                    'id': 2,
                    'date': service_request.date_completion or datetime.now(),
                    'sender': 'agent',
                    'sender_name': 'Agent Municipal',
                    'type': 'success',
                    'subject': 'Demande terminée',
                    'message': 'Votre demande a été traitée avec succès. Vous pouvez récupérer votre document.',
                    'read': False
                })
            
            return communications
            
        except Exception as e:
            _logger.error(f"Erreur récupération communications: {str(e)}")
            return []

    def _get_timeline_estimation(self, service_request):
        """Récupère l'estimation de timeline pour une demande"""
        try:
            # Délais standards par type de service
            standard_delays = {
                'etat_civil': 7,      # 7 jours
                'urbanisme': 30,      # 30 jours
                'fiscalite': 15,      # 15 jours
                'social': 20,         # 20 jours
                'administrative': 10  # 10 jours
            }
            
            service_category = service_request.service_type_id.category
            standard_delay = standard_delays.get(service_category, 10)
            
            # Calculer les dates estimées
            submission_date = service_request.date_demande or service_request.create_date
            estimated_completion = submission_date + timedelta(days=standard_delay)
            
            # Étapes de traitement
            steps = [
                {
                    'name': 'Soumission',
                    'estimated_date': submission_date,
                    'actual_date': submission_date,
                    'status': 'completed',
                    'duration_days': 0
                },
                {
                    'name': 'Vérification',
                    'estimated_date': submission_date + timedelta(days=2),
                    'actual_date': submission_date + timedelta(days=1) if service_request.statut in ['in_progress', 'completed'] else None,
                    'status': 'completed' if service_request.statut in ['in_progress', 'completed'] else 'pending',
                    'duration_days': 2
                },
                {
                    'name': 'Traitement',
                    'estimated_date': submission_date + timedelta(days=standard_delay-3),
                    'actual_date': None,
                    'status': 'in_progress' if service_request.statut == 'in_progress' else 'pending',
                    'duration_days': standard_delay-5
                },
                {
                    'name': 'Validation',
                    'estimated_date': submission_date + timedelta(days=standard_delay-1),
                    'actual_date': service_request.date_completion if service_request.statut == 'completed' else None,
                    'status': 'completed' if service_request.statut == 'completed' else 'pending',
                    'duration_days': 2
                },
                {
                    'name': 'Finalisation',
                    'estimated_date': estimated_completion,
                    'actual_date': service_request.date_completion if service_request.statut == 'completed' else None,
                    'status': 'completed' if service_request.statut == 'completed' else 'pending',
                    'duration_days': 1
                }
            ]
            
            return {
                'steps': steps,
                'estimated_completion': estimated_completion,
                'standard_delay_days': standard_delay,
                'current_delay': self._calculate_current_delay(service_request, estimated_completion)
            }
            
        except Exception as e:
            _logger.error(f"Erreur estimation timeline: {str(e)}")
            return {}

    def _get_tracking_filter_options(self, citizen):
        """Récupère les options de filtrage pour le suivi"""
        try:
            # Statuts disponibles
            status_options = [
                {'value': 'all', 'label': 'Tous les statuts'},
                {'value': 'active', 'label': 'En cours'},
                {'value': 'completed', 'label': 'Terminées'},
                {'value': 'cancelled', 'label': 'Annulées'},
                {'value': 'draft', 'label': 'Brouillons'}
            ]
            
            # Municipalités où le citoyen a des demandes
            municipalities = request.env['mairie.service.demande'].search([
                ('citoyen_id', '=', citizen.id)
            ]).mapped('commune_traitement')
            
            municipality_options = [{'value': 'all', 'label': 'Toutes les communes'}]
            for municipality in set(municipalities):
                municipality_options.append({
                    'value': municipality,
                    'label': municipality  # En production, récupérer le nom complet
                })
            
            # Types de services
            service_types = request.env['mairie.service.demande'].search([
                ('citoyen_id', '=', citizen.id)
            ]).mapped('service_type_id.category')
            
            service_type_options = [{'value': 'all', 'label': 'Tous les types'}]
            for service_type in set(service_types):
                service_type_options.append({
                    'value': service_type,
                    'label': service_type.title()
                })
            
            # Périodes
            date_range_options = [
                {'value': 'all', 'label': 'Toutes les périodes'},
                {'value': 'week', 'label': 'Cette semaine'},
                {'value': 'month', 'label': 'Ce mois'},
                {'value': 'quarter', 'label': 'Ce trimestre'},
                {'value': 'year', 'label': 'Cette année'}
            ]
            
            return {
                'status': status_options,
                'municipality': municipality_options,
                'service_type': service_type_options,
                'date_range': date_range_options
            }
            
        except Exception as e:
            _logger.error(f"Erreur récupération options filtrage: {str(e)}")
            return {}

    def _get_tracking_statistics(self, citizen):
        """Récupère les statistiques de suivi pour un citoyen"""
        try:
            requests = request.env['mairie.service.demande'].search([
                ('citoyen_id', '=', citizen.id)
            ])
            
            stats = {
                'total': len(requests),
                'active': len(requests.filtered(lambda r: r.statut in ['submitted', 'in_progress'])),
                'completed': len(requests.filtered(lambda r: r.statut == 'completed')),
                'cancelled': len(requests.filtered(lambda r: r.statut == 'cancelled')),
                'average_processing_time': self._calculate_average_processing_time(requests),
                'success_rate': self._calculate_success_rate(requests)
            }
            
            return stats
            
        except Exception as e:
            _logger.error(f"Erreur récupération statistiques: {str(e)}")
            return {}

    # ========== MÉTHODES UTILITAIRES ==========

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

    def _enrich_request_with_tracking(self, service_request):
        """Enrichit une demande avec les données de suivi"""
        try:
            return {
                'request': service_request,
                'progress_percentage': self._calculate_progress_percentage(service_request),
                'days_since_submission': self._calculate_days_since_submission(service_request),
                'estimated_completion': self._estimate_completion_date(service_request),
                'next_step': self._get_next_step(service_request),
                'has_new_communications': self._has_new_communications(service_request),
                'urgency_level': self._calculate_urgency_level(service_request)
            }
        except Exception as e:
            _logger.error(f"Erreur enrichissement demande: {str(e)}")
            return {'request': service_request}

    def _calculate_progress_percentage(self, service_request):
        """Calcule le pourcentage de progression d'une demande"""
        try:
            status_progress = {
                'draft': 0,
                'submitted': 25,
                'in_progress': 60,
                'completed': 100,
                'cancelled': 0
            }
            
            return status_progress.get(service_request.statut, 0)
        except Exception as e:
            _logger.error(f"Erreur calcul progression: {str(e)}")
            return 0

    def _calculate_days_since_submission(self, service_request):
        """Calcule le nombre de jours depuis la soumission"""
        try:
            if service_request.date_demande:
                delta = datetime.now().date() - service_request.date_demande
                return delta.days
            return 0
        except Exception as e:
            _logger.error(f"Erreur calcul jours depuis soumission: {str(e)}")
            return 0

    def _estimate_completion_date(self, service_request):
        """Estime la date de completion d'une demande"""
        try:
            if service_request.statut == 'completed':
                return service_request.date_completion
            
            # Délais standards par catégorie
            standard_delays = {
                'etat_civil': 7,
                'urbanisme': 30,
                'fiscalite': 15,
                'social': 20,
                'administrative': 10
            }
            
            delay = standard_delays.get(service_request.service_type_id.category, 10)
            submission_date = service_request.date_demande or service_request.create_date.date()
            
            return submission_date + timedelta(days=delay)
        except Exception as e:
            _logger.error(f"Erreur estimation completion: {str(e)}")
            return None

    def _get_next_step(self, service_request):
        """Récupère la prochaine étape d'une demande"""
        try:
            next_steps = {
                'draft': 'Soumission de la demande',
                'submitted': 'Vérification des documents',
                'in_progress': 'Traitement en cours',
                'completed': 'Demande terminée',
                'cancelled': 'Demande annulée'
            }
            
            return next_steps.get(service_request.statut, 'Étape inconnue')
        except Exception as e:
            _logger.error(f"Erreur récupération prochaine étape: {str(e)}")
            return 'Étape inconnue'

    def _get_responsible_agent(self, service_request):
        """Récupère l'agent responsable d'une demande"""
        try:
            # En production, récupérer l'agent assigné
            return {
                'name': 'Agent Municipal',
                'email': 'agent@mairie.sn',
                'phone': '+221 33 XXX XX XX'
            }
        except Exception as e:
            _logger.error(f"Erreur récupération agent responsable: {str(e)}")
            return None

    def _can_citizen_cancel(self, service_request):
        """Vérifie si le citoyen peut annuler une demande"""
        try:
            # Peut annuler si en brouillon ou soumise (pas encore en traitement)
            return service_request.statut in ['draft', 'submitted']
        except Exception as e:
            _logger.error(f"Erreur vérification annulation: {str(e)}")
            return False

    def _can_citizen_modify(self, service_request):
        """Vérifie si le citoyen peut modifier une demande"""
        try:
            # Peut modifier si en brouillon uniquement
            return service_request.statut == 'draft'
        except Exception as e:
            _logger.error(f"Erreur vérification modification: {str(e)}")
            return False

    def _has_new_communications(self, service_request):
        """Vérifie s'il y a de nouvelles communications"""
        try:
            # En production, vérifier les communications non lues
            return False  # Simulation
        except Exception as e:
            _logger.error(f"Erreur vérification nouvelles communications: {str(e)}")
            return False

    def _calculate_urgency_level(self, service_request):
        """Calcule le niveau d'urgence d'une demande"""
        try:
            # Basé sur la priorité et le délai
            if service_request.priorite == 'urgente':
                return 'high'
            elif service_request.priorite == 'haute':
                return 'medium'
            
            # Vérifier si en retard
            estimated_completion = self._estimate_completion_date(service_request)
            if estimated_completion and datetime.now().date() > estimated_completion:
                return 'high'
            
            return 'low'
        except Exception as e:
            _logger.error(f"Erreur calcul urgence: {str(e)}")
            return 'low'

    def _get_date_from_range(self, date_range):
        """Convertit une période en date de début"""
        try:
            now = datetime.now()
            
            if date_range == 'week':
                return now - timedelta(days=7)
            elif date_range == 'month':
                return now - timedelta(days=30)
            elif date_range == 'quarter':
                return now - timedelta(days=90)
            elif date_range == 'year':
                return now - timedelta(days=365)
            
            return None
        except Exception as e:
            _logger.error(f"Erreur conversion période: {str(e)}")
            return None

    def _calculate_average_processing_time(self, requests):
        """Calcule le temps de traitement moyen"""
        try:
            completed_requests = requests.filtered(lambda r: r.statut == 'completed' and r.date_completion and r.date_demande)
            
            if not completed_requests:
                return 0
            
            total_days = 0
            for req in completed_requests:
                delta = req.date_completion - req.date_demande
                total_days += delta.days
            
            return total_days / len(completed_requests)
        except Exception as e:
            _logger.error(f"Erreur calcul temps moyen: {str(e)}")
            return 0

    def _calculate_success_rate(self, requests):
        """Calcule le taux de succès"""
        try:
            if not requests:
                return 0
            
            completed = len(requests.filtered(lambda r: r.statut == 'completed'))
            total_processed = len(requests.filtered(lambda r: r.statut in ['completed', 'cancelled']))
            
            if total_processed == 0:
                return 0
            
            return (completed / total_processed) * 100
        except Exception as e:
            _logger.error(f"Erreur calcul taux succès: {str(e)}")
            return 0

    def _get_request_status_details(self, service_request):
        """Récupère les détails de statut d'une demande"""
        try:
            return {
                'id': service_request.id,
                'reference': service_request.reference,
                'status': service_request.statut,
                'progress_percentage': self._calculate_progress_percentage(service_request),
                'last_update': service_request.write_date.isoformat() if service_request.write_date else None,
                'next_step': self._get_next_step(service_request),
                'estimated_completion': self._estimate_completion_date(service_request).isoformat() if self._estimate_completion_date(service_request) else None
            }
        except Exception as e:
            _logger.error(f"Erreur détails statut: {str(e)}")
            return {}

    def _get_request_status_summary(self, service_request):
        """Récupère un résumé du statut d'une demande"""
        try:
            return {
                'status': service_request.statut,
                'progress': self._calculate_progress_percentage(service_request),
                'last_update': service_request.write_date.isoformat() if service_request.write_date else None
            }
        except Exception as e:
            _logger.error(f"Erreur résumé statut: {str(e)}")
            return {}

    def _get_request_timeline(self, service_request):
        """Récupère la timeline d'une demande"""
        try:
            timeline = []
            
            # Événements passés
            history = self._get_request_history(service_request)
            for event in history:
                timeline.append({
                    'date': event['date'].isoformat() if event['date'] else None,
                    'title': event['title'],
                    'description': event['description'],
                    'status': 'completed',
                    'icon': event['icon'],
                    'color': event['color']
                })
            
            # Événements futurs estimés
            if service_request.statut not in ['completed', 'cancelled']:
                estimation = self._get_timeline_estimation(service_request)
                for step in estimation.get('steps', []):
                    if step['status'] == 'pending':
                        timeline.append({
                            'date': step['estimated_date'].isoformat() if step['estimated_date'] else None,
                            'title': f"Étape: {step['name']}",
                            'description': f"Durée estimée: {step['duration_days']} jour(s)",
                            'status': 'estimated',
                            'icon': 'fa-clock-o',
                            'color': 'muted'
                        })
            
            return timeline
        except Exception as e:
            _logger.error(f"Erreur timeline demande: {str(e)}")
            return []

    def _get_request_notifications_data(self, service_request):
        """Récupère les données de notifications d'une demande"""
        try:
            # En production, récupérer depuis une table de notifications
            notifications = []
            
            # Notification de soumission
            if service_request.statut != 'draft':
                notifications.append({
                    'id': 1,
                    'type': 'info',
                    'title': 'Demande soumise',
                    'message': 'Votre demande a été soumise avec succès',
                    'date': service_request.date_demande.isoformat() if service_request.date_demande else None,
                    'read': True
                })
            
            # Notification de traitement
            if service_request.statut in ['in_progress', 'completed']:
                notifications.append({
                    'id': 2,
                    'type': 'warning',
                    'title': 'Traitement en cours',
                    'message': 'Votre demande est en cours de traitement',
                    'date': (service_request.date_demande + timedelta(days=1)).isoformat() if service_request.date_demande else None,
                    'read': True
                })
            
            # Notification de completion
            if service_request.statut == 'completed':
                notifications.append({
                    'id': 3,
                    'type': 'success',
                    'title': 'Demande terminée',
                    'message': 'Votre demande a été traitée avec succès',
                    'date': service_request.date_completion.isoformat() if service_request.date_completion else None,
                    'read': False
                })
            
            return notifications
        except Exception as e:
            _logger.error(f"Erreur données notifications: {str(e)}")
            return []

    def _create_communication(self, service_request, citizen, message, message_type):
        """Crée une communication sur une demande"""
        try:
            # En production, enregistrer en base de données
            communication = {
                'id': f"comm_{datetime.now().timestamp()}",
                'request_id': service_request.id,
                'sender_id': citizen.id,
                'sender_type': 'citizen',
                'message': message,
                'type': message_type,
                'sent_at': datetime.now().isoformat()
            }
            
            return communication
        except Exception as e:
            _logger.error(f"Erreur création communication: {str(e)}")
            raise

    def _notify_agents_new_communication(self, service_request, communication):
        """Notifie les agents d'une nouvelle communication"""
        try:
            # En production, envoyer des notifications aux agents
            pass
        except Exception as e:
            _logger.error(f"Erreur notification agents: {str(e)}")

    def _calculate_current_delay(self, service_request, estimated_completion):
        """Calcule le retard actuel d'une demande"""
        try:
            if service_request.statut == 'completed':
                if service_request.date_completion and estimated_completion:
                    delta = service_request.date_completion - estimated_completion.date()
                    return delta.days
                return 0
            
            # Pour les demandes en cours
            if estimated_completion:
                delta = datetime.now().date() - estimated_completion.date()
                return max(0, delta.days)  # Retard positif uniquement
            
            return 0
        except Exception as e:
            _logger.error(f"Erreur calcul retard: {str(e)}")
            return 0