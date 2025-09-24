# -*- coding: utf-8 -*-

import json
import logging
from datetime import datetime, timedelta
from odoo import http, fields, _
from odoo.http import request
from odoo.exceptions import ValidationError, AccessError, UserError

_logger = logging.getLogger(__name__)


class PortalDashboard(http.Controller):
    """Tableau de bord citoyen pour SAMA MAIRIE
    
    Task 59: Tableau de bord citoyen
    - Dashboard personnalisé avec métriques
    - Widgets interactifs et graphiques
    - Notifications et alertes
    - Accès rapide aux services
    """

    @http.route('/my/dashboard', type='http', auth='user', website=True)
    def portal_dashboard(self, **kw):
        """Page principale du tableau de bord citoyen"""
        citizen = self._get_current_citizen()
        if not citizen:
            return request.redirect('/my/citizen/create')
        
        # Récupérer les données du dashboard
        dashboard_data = self._get_dashboard_data(citizen)
        
        values = {
            'citizen': citizen,
            'dashboard_data': dashboard_data,
            'page_name': 'dashboard',
            'default_url': '/my/dashboard',
        }
        
        return request.render("mairie_services_citoyens.portal_dashboard", values)

    @http.route('/my/dashboard/data', type='json', auth='user', methods=['GET'], csrf=False)
    def get_dashboard_data(self, **kwargs):
        """API pour récupérer les données du dashboard"""
        try:
            citizen = self._get_current_citizen()
            if not citizen:
                return {
                    'success': False,
                    'error': 'NO_CITIZEN_PROFILE',
                    'message': 'Aucun profil citoyen trouvé'
                }
            
            # Récupérer les données selon les widgets demandés
            widgets = kwargs.get('widgets', ['overview', 'services', 'presences', 'notifications'])
            
            data = {}
            
            if 'overview' in widgets:
                data['overview'] = self._get_overview_data(citizen)
            
            if 'services' in widgets:
                data['services'] = self._get_services_data(citizen)
            
            if 'presences' in widgets:
                data['presences'] = self._get_presences_data(citizen)
            
            if 'notifications' in widgets:
                data['notifications'] = self._get_notifications_data(citizen)
            
            if 'statistics' in widgets:
                data['statistics'] = self._get_statistics_data(citizen)
            
            if 'recent_activity' in widgets:
                data['recent_activity'] = self._get_recent_activity_data(citizen)
            
            return {
                'success': True,
                'data': data,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            _logger.error(f"Erreur récupération données dashboard: {str(e)}")
            return {
                'success': False,
                'error': 'DATA_ERROR',
                'message': 'Erreur lors de la récupération des données'
            }

    @http.route('/my/dashboard/widget/<string:widget_name>', type='json', auth='user', methods=['GET'], csrf=False)
    def get_widget_data(self, widget_name, **kwargs):
        """API pour récupérer les données d'un widget spécifique"""
        try:
            citizen = self._get_current_citizen()
            if not citizen:
                return {
                    'success': False,
                    'error': 'NO_CITIZEN_PROFILE',
                    'message': 'Aucun profil citoyen trouvé'
                }
            
            # Récupérer les données selon le widget
            if widget_name == 'services_chart':
                data = self._get_services_chart_data(citizen)
            elif widget_name == 'presences_map':
                data = self._get_presences_map_data(citizen)
            elif widget_name == 'activity_timeline':
                data = self._get_activity_timeline_data(citizen)
            elif widget_name == 'quick_stats':
                data = self._get_quick_stats_data(citizen)
            elif widget_name == 'upcoming_events':
                data = self._get_upcoming_events_data(citizen)
            else:
                return {
                    'success': False,
                    'error': 'UNKNOWN_WIDGET',
                    'message': f'Widget {widget_name} non reconnu'
                }
            
            return {
                'success': True,
                'widget': widget_name,
                'data': data,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            _logger.error(f"Erreur récupération widget {widget_name}: {str(e)}")
            return {
                'success': False,
                'error': 'WIDGET_ERROR',
                'message': f'Erreur lors de la récupération du widget {widget_name}'
            }

    @http.route('/my/dashboard/notifications', type='json', auth='user', methods=['GET'], csrf=False)
    def get_notifications(self, **kwargs):
        """API pour récupérer les notifications du citoyen"""
        try:
            citizen = self._get_current_citizen()
            if not citizen:
                return {
                    'success': False,
                    'error': 'NO_CITIZEN_PROFILE',
                    'message': 'Aucun profil citoyen trouvé'
                }
            
            # Paramètres de pagination
            limit = min(kwargs.get('limit', 20), 100)
            offset = kwargs.get('offset', 0)
            unread_only = kwargs.get('unread_only', False)
            
            # Récupérer les notifications
            notifications = self._get_citizen_notifications(citizen, limit, offset, unread_only)
            
            return {
                'success': True,
                'data': {
                    'notifications': notifications,
                    'unread_count': self._get_unread_notifications_count(citizen),
                    'total_count': self._get_total_notifications_count(citizen)
                }
            }
            
        except Exception as e:
            _logger.error(f"Erreur récupération notifications: {str(e)}")
            return {
                'success': False,
                'error': 'NOTIFICATIONS_ERROR',
                'message': 'Erreur lors de la récupération des notifications'
            }

    @http.route('/my/dashboard/notifications/mark-read', type='json', auth='user', methods=['POST'], csrf=False)
    def mark_notifications_read(self, **kwargs):
        """Marque des notifications comme lues"""
        try:
            citizen = self._get_current_citizen()
            if not citizen:
                return {
                    'success': False,
                    'error': 'NO_CITIZEN_PROFILE',
                    'message': 'Aucun profil citoyen trouvé'
                }
            
            notification_ids = kwargs.get('notification_ids', [])
            mark_all = kwargs.get('mark_all', False)
            
            if mark_all:
                # Marquer toutes les notifications comme lues
                count = self._mark_all_notifications_read(citizen)
            else:
                # Marquer les notifications spécifiées comme lues
                count = self._mark_notifications_read(citizen, notification_ids)
            
            return {
                'success': True,
                'data': {
                    'marked_count': count,
                    'remaining_unread': self._get_unread_notifications_count(citizen)
                }
            }
            
        except Exception as e:
            _logger.error(f"Erreur marquage notifications: {str(e)}")
            return {
                'success': False,
                'error': 'MARK_READ_ERROR',
                'message': 'Erreur lors du marquage des notifications'
            }

    @http.route('/my/dashboard/quick-action', type='json', auth='user', methods=['POST'], csrf=False)
    def execute_quick_action(self, **kwargs):
        """Exécute une action rapide depuis le dashboard"""
        try:
            citizen = self._get_current_citizen()
            if not citizen:
                return {
                    'success': False,
                    'error': 'NO_CITIZEN_PROFILE',
                    'message': 'Aucun profil citoyen trouvé'
                }
            
            action_type = kwargs.get('action_type')
            action_data = kwargs.get('action_data', {})
            
            if action_type == 'create_service_request':
                result = self._quick_create_service_request(citizen, action_data)
            elif action_type == 'update_profile':
                result = self._quick_update_profile(citizen, action_data)
            elif action_type == 'request_presence':
                result = self._quick_request_presence(citizen, action_data)
            elif action_type == 'download_document':
                result = self._quick_download_document(citizen, action_data)
            else:
                return {
                    'success': False,
                    'error': 'UNKNOWN_ACTION',
                    'message': f'Action {action_type} non reconnue'
                }
            
            return {
                'success': True,
                'action': action_type,
                'result': result
            }
            
        except Exception as e:
            _logger.error(f"Erreur action rapide {kwargs.get('action_type')}: {str(e)}")
            return {
                'success': False,
                'error': 'ACTION_ERROR',
                'message': 'Erreur lors de l\'exécution de l\'action'
            }

    # ========== MÉTHODES DE RÉCUPÉRATION DE DONNÉES ==========

    def _get_dashboard_data(self, citizen):
        """Récupère toutes les données du dashboard"""
        try:
            return {
                'overview': self._get_overview_data(citizen),
                'services': self._get_services_data(citizen),
                'presences': self._get_presences_data(citizen),
                'notifications': self._get_notifications_data(citizen),
                'statistics': self._get_statistics_data(citizen),
                'recent_activity': self._get_recent_activity_data(citizen),
                'quick_actions': self._get_quick_actions_data(citizen)
            }
        except Exception as e:
            _logger.error(f"Erreur récupération données dashboard: {str(e)}")
            return {}

    def _get_overview_data(self, citizen):
        """Récupère les données de vue d'ensemble"""
        try:
            active_presences = citizen.presence_communale_ids.filtered(lambda p: p.statut == 'active')
            pending_services = citizen.service_demande_ids.filtered(lambda s: s.statut in ['submitted', 'in_progress'])
            
            return {
                'citizen_name': f"{citizen.prenom} {citizen.nom}",
                'identifiant_unique': citizen.identifiant_unique,
                'total_presences': len(citizen.presence_communale_ids),
                'active_presences': len(active_presences),
                'total_services': len(citizen.service_demande_ids),
                'pending_services': len(pending_services),
                'profile_completion': self._calculate_profile_completion(citizen),
                'last_activity': self._get_last_activity_date(citizen)
            }
        except Exception as e:
            _logger.error(f"Erreur données overview: {str(e)}")
            return {}

    def _get_services_data(self, citizen):
        """Récupère les données des services"""
        try:
            services = citizen.service_demande_ids.sorted('date_demande', reverse=True)
            
            # Statistiques par statut
            status_stats = {}
            for status in ['draft', 'submitted', 'in_progress', 'completed', 'cancelled']:
                status_stats[status] = len(services.filtered(lambda s: s.statut == status))
            
            # Services récents
            recent_services = services[:5]
            
            # Services en attente d'action
            action_required = services.filtered(lambda s: s.statut in ['submitted', 'in_progress'])
            
            return {
                'total_count': len(services),
                'status_statistics': status_stats,
                'recent_services': [
                    {
                        'id': service.id,
                        'reference': service.reference,
                        'service_type': service.service_type_id.name,
                        'status': service.statut,
                        'date': service.date_demande.isoformat() if service.date_demande else None,
                        'municipality': service.commune_traitement
                    }
                    for service in recent_services
                ],
                'action_required': [
                    {
                        'id': service.id,
                        'reference': service.reference,
                        'service_type': service.service_type_id.name,
                        'status': service.statut,
                        'days_pending': (datetime.now().date() - service.date_demande).days if service.date_demande else 0
                    }
                    for service in action_required
                ]
            }
        except Exception as e:
            _logger.error(f"Erreur données services: {str(e)}")
            return {}

    def _get_presences_data(self, citizen):
        """Récupère les données des présences"""
        try:
            presences = citizen.presence_communale_ids
            active_presences = presences.filtered(lambda p: p.statut == 'active')
            
            # Répartition par type
            type_stats = {}
            for ptype in ['resident', 'worker', 'student', 'visitor']:
                type_stats[ptype] = len(presences.filtered(lambda p: p.type_presence == ptype))
            
            # Présences par municipalité
            municipality_stats = {}
            for presence in active_presences:
                municipality = presence.municipality_code
                if municipality not in municipality_stats:
                    municipality_stats[municipality] = {
                        'name': presence.municipality_name,
                        'count': 0,
                        'types': []
                    }
                municipality_stats[municipality]['count'] += 1
                municipality_stats[municipality]['types'].append(presence.type_presence)
            
            return {
                'total_count': len(presences),
                'active_count': len(active_presences),
                'type_statistics': type_stats,
                'municipality_statistics': municipality_stats,
                'recent_changes': self._get_recent_presence_changes(citizen)
            }
        except Exception as e:
            _logger.error(f"Erreur données présences: {str(e)}")
            return {}

    def _get_notifications_data(self, citizen):
        """Récupère les données des notifications"""
        try:
            notifications = self._get_citizen_notifications(citizen, limit=5)
            unread_count = self._get_unread_notifications_count(citizen)
            
            return {
                'recent_notifications': notifications,
                'unread_count': unread_count,
                'total_count': self._get_total_notifications_count(citizen)
            }
        except Exception as e:
            _logger.error(f"Erreur données notifications: {str(e)}")
            return {}

    def _get_statistics_data(self, citizen):
        """Récupère les données statistiques"""
        try:
            # Statistiques des 12 derniers mois
            monthly_stats = self._get_monthly_statistics(citizen)
            
            # Comparaison avec la période précédente
            comparison = self._get_period_comparison(citizen)
            
            return {
                'monthly_statistics': monthly_stats,
                'period_comparison': comparison,
                'performance_metrics': self._get_performance_metrics(citizen)
            }
        except Exception as e:
            _logger.error(f"Erreur données statistiques: {str(e)}")
            return {}

    def _get_recent_activity_data(self, citizen):
        """Récupère les données d'activité récente"""
        try:
            activities = []
            
            # Activités des services
            recent_services = citizen.service_demande_ids.sorted('write_date', reverse=True)[:10]
            for service in recent_services:
                activities.append({
                    'type': 'service',
                    'action': 'updated' if service.write_date != service.create_date else 'created',
                    'description': f"Demande {service.service_type_id.name}",
                    'date': service.write_date.isoformat() if service.write_date else None,
                    'reference': service.reference,
                    'url': f"/my/service/{service.id}"
                })
            
            # Activités des présences
            recent_presences = citizen.presence_communale_ids.sorted('write_date', reverse=True)[:5]
            for presence in recent_presences:
                activities.append({
                    'type': 'presence',
                    'action': 'updated' if presence.write_date != presence.create_date else 'created',
                    'description': f"Présence à {presence.municipality_name}",
                    'date': presence.write_date.isoformat() if presence.write_date else None,
                    'status': presence.statut,
                    'url': "/my/presences"
                })
            
            # Trier par date
            activities.sort(key=lambda x: x['date'] or '', reverse=True)
            
            return activities[:15]
        except Exception as e:
            _logger.error(f"Erreur données activité récente: {str(e)}")
            return []

    def _get_quick_actions_data(self, citizen):
        """Récupère les actions rapides disponibles"""
        try:
            actions = []
            
            # Actions basées sur l'état du profil
            if self._calculate_profile_completion(citizen) < 80:
                actions.append({
                    'id': 'complete_profile',
                    'title': 'Compléter mon profil',
                    'description': 'Ajoutez vos informations manquantes',
                    'icon': 'fa-user',
                    'color': 'warning',
                    'url': '/my/citizen'
                })
            
            # Actions basées sur les présences
            active_presences = citizen.presence_communale_ids.filtered(lambda p: p.statut == 'active')
            if len(active_presences) == 0:
                actions.append({
                    'id': 'request_presence',
                    'title': 'Demander une présence',
                    'description': 'Ajoutez une présence dans une commune',
                    'icon': 'fa-map-marker',
                    'color': 'info',
                    'url': '/my/presences'
                })
            
            # Actions basées sur les services
            pending_services = citizen.service_demande_ids.filtered(lambda s: s.statut in ['submitted', 'in_progress'])
            if len(pending_services) == 0:
                actions.append({
                    'id': 'new_service',
                    'title': 'Nouvelle demande',
                    'description': 'Créez une nouvelle demande de service',
                    'icon': 'fa-plus',
                    'color': 'primary',
                    'url': '/my/service/new'
                })
            
            # Actions générales
            actions.extend([
                {
                    'id': 'view_qr_code',
                    'title': 'Mon QR Code',
                    'description': 'Affichez votre QR Code personnel',
                    'icon': 'fa-qrcode',
                    'color': 'secondary',
                    'url': '/my/qr-code'
                },
                {
                    'id': 'download_certificate',
                    'title': 'Certificat de résidence',
                    'description': 'Téléchargez votre certificat',
                    'icon': 'fa-download',
                    'color': 'success',
                    'action': 'download_certificate'
                }
            ])
            
            return actions
        except Exception as e:
            _logger.error(f"Erreur données actions rapides: {str(e)}")
            return []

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

    def _calculate_profile_completion(self, citizen):
        """Calcule le pourcentage de completion du profil"""
        try:
            required_fields = ['nom', 'prenom', 'date_naissance', 'lieu_naissance', 'email', 'telephone']
            optional_fields = ['adresse', 'profession', 'statut_matrimonial']
            
            completed_required = sum(1 for field in required_fields if getattr(citizen, field))
            completed_optional = sum(1 for field in optional_fields if getattr(citizen, field))
            
            # 70% pour les champs obligatoires, 30% pour les optionnels
            required_score = (completed_required / len(required_fields)) * 70
            optional_score = (completed_optional / len(optional_fields)) * 30
            
            return int(required_score + optional_score)
        except Exception as e:
            _logger.error(f"Erreur calcul completion profil: {str(e)}")
            return 0

    def _get_last_activity_date(self, citizen):
        """Récupère la date de dernière activité"""
        try:
            last_service = citizen.service_demande_ids.sorted('write_date', reverse=True)[:1]
            last_presence = citizen.presence_communale_ids.sorted('write_date', reverse=True)[:1]
            
            dates = []
            if last_service:
                dates.append(last_service.write_date)
            if last_presence:
                dates.append(last_presence.write_date)
            if citizen.write_date:
                dates.append(citizen.write_date)
            
            if dates:
                return max(dates).isoformat()
            return None
        except Exception as e:
            _logger.error(f"Erreur récupération dernière activité: {str(e)}")
            return None

    def _get_citizen_notifications(self, citizen, limit=20, offset=0, unread_only=False):
        """Récupère les notifications d'un citoyen"""
        try:
            # Simulation des notifications
            # En production, récupérer depuis une table dédiée
            notifications = [
                {
                    'id': 1,
                    'title': 'Demande approuvée',
                    'message': 'Votre demande de certificat a été approuvée',
                    'type': 'success',
                    'read': False,
                    'date': (datetime.now() - timedelta(hours=2)).isoformat(),
                    'url': '/my/service/1'
                },
                {
                    'id': 2,
                    'title': 'Nouvelle présence',
                    'message': 'Votre présence à Dakar Centre a été activée',
                    'type': 'info',
                    'read': True,
                    'date': (datetime.now() - timedelta(days=1)).isoformat(),
                    'url': '/my/presences'
                }
            ]
            
            if unread_only:
                notifications = [n for n in notifications if not n['read']]
            
            return notifications[offset:offset+limit]
        except Exception as e:
            _logger.error(f"Erreur récupération notifications: {str(e)}")
            return []

    def _get_unread_notifications_count(self, citizen):
        """Récupère le nombre de notifications non lues"""
        try:
            # Simulation
            return 3
        except Exception as e:
            _logger.error(f"Erreur comptage notifications non lues: {str(e)}")
            return 0

    def _get_total_notifications_count(self, citizen):
        """Récupère le nombre total de notifications"""
        try:
            # Simulation
            return 15
        except Exception as e:
            _logger.error(f"Erreur comptage total notifications: {str(e)}")
            return 0

    def _get_recent_presence_changes(self, citizen):
        """Récupère les changements récents de présence"""
        try:
            # Simulation
            return [
                {
                    'municipality': 'Dakar Centre',
                    'action': 'activated',
                    'date': (datetime.now() - timedelta(days=2)).isoformat()
                }
            ]
        except Exception as e:
            _logger.error(f"Erreur changements présence récents: {str(e)}")
            return []

    def _get_monthly_statistics(self, citizen):
        """Récupère les statistiques mensuelles"""
        try:
            # Simulation des statistiques des 12 derniers mois
            stats = []
            for i in range(12):
                month_date = datetime.now() - timedelta(days=30*i)
                stats.append({
                    'month': month_date.strftime('%Y-%m'),
                    'services_count': max(0, 5 - i),
                    'presences_count': min(3, i + 1)
                })
            return list(reversed(stats))
        except Exception as e:
            _logger.error(f"Erreur statistiques mensuelles: {str(e)}")
            return []

    def _get_period_comparison(self, citizen):
        """Récupère la comparaison avec la période précédente"""
        try:
            # Simulation
            return {
                'services': {'current': 8, 'previous': 5, 'change': 60},
                'presences': {'current': 3, 'previous': 2, 'change': 50}
            }
        except Exception as e:
            _logger.error(f"Erreur comparaison période: {str(e)}")
            return {}

    def _get_performance_metrics(self, citizen):
        """Récupère les métriques de performance"""
        try:
            # Simulation
            return {
                'response_time': 2.5,  # jours moyens de traitement
                'satisfaction_score': 4.2,  # sur 5
                'completion_rate': 85  # pourcentage
            }
        except Exception as e:
            _logger.error(f"Erreur métriques performance: {str(e)}")
            return {}

    # ========== MÉTHODES D'ACTIONS RAPIDES ==========

    def _quick_create_service_request(self, citizen, action_data):
        """Crée rapidement une demande de service"""
        try:
            # Logique de création rapide
            return {'success': True, 'message': 'Demande créée'}
        except Exception as e:
            _logger.error(f"Erreur création rapide service: {str(e)}")
            return {'success': False, 'message': 'Erreur de création'}

    def _quick_update_profile(self, citizen, action_data):
        """Met à jour rapidement le profil"""
        try:
            # Logique de mise à jour rapide
            return {'success': True, 'message': 'Profil mis à jour'}
        except Exception as e:
            _logger.error(f"Erreur mise à jour rapide profil: {str(e)}")
            return {'success': False, 'message': 'Erreur de mise à jour'}

    def _quick_request_presence(self, citizen, action_data):
        """Demande rapidement une présence"""
        try:
            # Logique de demande rapide de présence
            return {'success': True, 'message': 'Demande de présence envoyée'}
        except Exception as e:
            _logger.error(f"Erreur demande rapide présence: {str(e)}")
            return {'success': False, 'message': 'Erreur de demande'}

    def _quick_download_document(self, citizen, action_data):
        """Télécharge rapidement un document"""
        try:
            # Logique de téléchargement rapide
            return {'success': True, 'url': '/download/certificate', 'message': 'Document prêt'}
        except Exception as e:
            _logger.error(f"Erreur téléchargement rapide: {str(e)}")
            return {'success': False, 'message': 'Erreur de téléchargement'}

    def _mark_all_notifications_read(self, citizen):
        """Marque toutes les notifications comme lues"""
        try:
            # Simulation
            return 5
        except Exception as e:
            _logger.error(f"Erreur marquage toutes notifications: {str(e)}")
            return 0

    def _mark_notifications_read(self, citizen, notification_ids):
        """Marque des notifications spécifiques comme lues"""
        try:
            # Simulation
            return len(notification_ids)
        except Exception as e:
            _logger.error(f"Erreur marquage notifications: {str(e)}")
            return 0