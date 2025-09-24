# -*- coding: utf-8 -*-

import json
import logging
import time
import threading
from datetime import datetime, timedelta
from odoo import http, fields, _
from odoo.http import request
from odoo.exceptions import ValidationError, AccessError, UserError

_logger = logging.getLogger(__name__)


class MonitoringAlerts(http.Controller):
    """Système de monitoring et alertes pour SAMA MAIRIE
    
    Task 78: Système de monitoring et alertes
    - Monitoring en temps réel des services
    - Système d'alertes intelligent
    - Escalade automatique des incidents
    - Tableaux de bord de monitoring
    - Notifications multi-canal
    """

    @http.route('/admin/monitoring/dashboard', type='http', auth='user', website=True)
    def monitoring_dashboard(self, **kw):
        """Tableau de bord de monitoring"""
        
        if not self._is_monitoring_admin():
            return request.redirect('/web/login?error=access_denied')
        
        user = self._get_current_user()
        
        # Récupérer l'état global du système
        system_status = self._get_system_status()
        
        # Récupérer les alertes actives
        active_alerts = self._get_active_alerts()
        
        # Récupérer les métriques de monitoring
        monitoring_metrics = self._get_monitoring_metrics()
        
        # Récupérer l'historique des incidents
        incident_history = self._get_incident_history()
        
        values = {
            'user': user,
            'system_status': system_status,
            'active_alerts': active_alerts,
            'monitoring_metrics': monitoring_metrics,
            'incident_history': incident_history,
            'page_name': 'monitoring_dashboard',
            'page_title': 'Monitoring Système'
        }
        
        return request.render("mairie_services_citoyens.monitoring_dashboard", values)

    @http.route('/admin/monitoring/alerts', type='http', auth='user', website=True)
    def alerts_management(self, **kw):
        """Interface de gestion des alertes"""
        
        if not self._is_monitoring_admin():
            return request.redirect('/web/login?error=access_denied')
        
        user = self._get_current_user()
        
        # Récupérer toutes les alertes
        all_alerts = self._get_all_alerts()
        
        # Récupérer les règles d'alertes
        alert_rules = self._get_alert_rules()
        
        # Récupérer les canaux de notification
        notification_channels = self._get_notification_channels()
        
        values = {
            'user': user,
            'all_alerts': all_alerts,
            'alert_rules': alert_rules,
            'notification_channels': notification_channels,
            'page_name': 'alerts_management',
            'page_title': 'Gestion Alertes'
        }
        
        return request.render("mairie_services_citoyens.alerts_management", values)

    @http.route('/api/monitoring/status', type='json', auth='user', methods=['GET'], csrf=False)
    def get_system_status_api(self, **kwargs):
        """API pour récupérer l'état du système"""
        try:
            if not self._is_monitoring_user():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé'
                }
            
            # Récupérer l'état détaillé du système
            detailed_status = self._get_detailed_system_status()
            
            return {
                'success': True,
                'data': {
                    'overall_status': detailed_status['overall_status'],
                    'services_status': detailed_status['services_status'],
                    'infrastructure_status': detailed_status['infrastructure_status'],
                    'performance_metrics': detailed_status['performance_metrics'],
                    'timestamp': datetime.utcnow().isoformat(),
                    'uptime_seconds': detailed_status['uptime_seconds']
                }
            }
            
        except Exception as e:
            _logger.error(f"Erreur récupération statut: {str(e)}")
            return {
                'success': False,
                'error': 'STATUS_ERROR',
                'message': 'Erreur lors de la récupération du statut'
            }

    @http.route('/api/monitoring/alerts', type='json', auth='user', methods=['GET'], csrf=False)
    def get_alerts_api(self, **kwargs):
        """API pour récupérer les alertes"""
        try:
            if not self._is_monitoring_user():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé'
                }
            
            filters = {
                'severity': kwargs.get('severity'),  # low, medium, high, critical
                'status': kwargs.get('status'),  # active, acknowledged, resolved
                'service': kwargs.get('service'),
                'time_range': kwargs.get('time_range', '24h')
            }
            
            # Récupérer les alertes selon les filtres
            alerts = self._get_filtered_alerts(filters)
            
            return {
                'success': True,
                'data': {
                    'alerts': alerts,
                    'total_count': len(alerts),
                    'filters_applied': filters,
                    'timestamp': datetime.utcnow().isoformat()
                }
            }
            
        except Exception as e:
            _logger.error(f"Erreur récupération alertes: {str(e)}")
            return {
                'success': False,
                'error': 'ALERTS_ERROR',
                'message': 'Erreur lors de la récupération des alertes'
            }

    @http.route('/api/monitoring/create-alert', type='json', auth='user', methods=['POST'], csrf=False)
    def create_alert_api(self, **kwargs):
        """API pour créer une alerte"""
        try:
            if not self._is_monitoring_admin():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé'
                }
            
            alert_data = {
                'title': kwargs.get('title'),
                'description': kwargs.get('description'),
                'severity': kwargs.get('severity', 'medium'),
                'service': kwargs.get('service'),
                'metric': kwargs.get('metric'),
                'threshold': kwargs.get('threshold'),
                'current_value': kwargs.get('current_value'),
                'auto_resolve': kwargs.get('auto_resolve', True),
                'notification_channels': kwargs.get('notification_channels', ['email'])
            }
            
            # Valider les données de l'alerte
            validation_result = self._validate_alert_data(alert_data)
            if not validation_result['valid']:
                return {
                    'success': False,
                    'error': 'INVALID_ALERT_DATA',
                    'message': validation_result['message']
                }
            
            # Créer l'alerte
            alert_result = self._create_alert(alert_data)
            
            if alert_result['success']:
                return {
                    'success': True,
                    'data': {
                        'alert_id': alert_result['alert_id'],
                        'created_at': alert_result['created_at'],
                        'notifications_sent': alert_result['notifications_sent']
                    }
                }
            else:
                return {
                    'success': False,
                    'error': 'ALERT_CREATION_FAILED',
                    'message': alert_result['message']
                }
                
        except Exception as e:
            _logger.error(f"Erreur création alerte: {str(e)}")
            return {
                'success': False,
                'error': 'ALERT_CREATION_ERROR',
                'message': 'Erreur lors de la création de l\'alerte'
            }

    @http.route('/api/monitoring/acknowledge-alert', type='json', auth='user', methods=['POST'], csrf=False)
    def acknowledge_alert_api(self, **kwargs):
        """API pour acquitter une alerte"""
        try:
            if not self._is_monitoring_user():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé'
                }
            
            alert_id = kwargs.get('alert_id')
            acknowledgment_data = {
                'user_id': self._get_current_user()['id'],
                'comment': kwargs.get('comment', ''),
                'estimated_resolution': kwargs.get('estimated_resolution'),
                'escalate_if_not_resolved': kwargs.get('escalate_if_not_resolved', True)
            }
            
            # Acquitter l'alerte
            ack_result = self._acknowledge_alert(alert_id, acknowledgment_data)
            
            if ack_result['success']:
                return {
                    'success': True,
                    'data': {
                        'alert_id': alert_id,
                        'acknowledged_at': ack_result['acknowledged_at'],
                        'acknowledged_by': ack_result['acknowledged_by']
                    }
                }
            else:
                return {
                    'success': False,
                    'error': 'ACKNOWLEDGMENT_FAILED',
                    'message': ack_result['message']
                }
                
        except Exception as e:
            _logger.error(f"Erreur acquittement alerte: {str(e)}")
            return {
                'success': False,
                'error': 'ACKNOWLEDGMENT_ERROR',
                'message': 'Erreur lors de l\'acquittement'
            }

    @http.route('/api/monitoring/resolve-alert', type='json', auth='user', methods=['POST'], csrf=False)
    def resolve_alert_api(self, **kwargs):
        """API pour résoudre une alerte"""
        try:
            if not self._is_monitoring_user():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé'
                }
            
            alert_id = kwargs.get('alert_id')
            resolution_data = {
                'user_id': self._get_current_user()['id'],
                'resolution_comment': kwargs.get('resolution_comment', ''),
                'root_cause': kwargs.get('root_cause', ''),
                'actions_taken': kwargs.get('actions_taken', []),
                'prevent_recurrence': kwargs.get('prevent_recurrence', '')
            }
            
            # Résoudre l'alerte
            resolution_result = self._resolve_alert(alert_id, resolution_data)
            
            if resolution_result['success']:
                return {
                    'success': True,
                    'data': {
                        'alert_id': alert_id,
                        'resolved_at': resolution_result['resolved_at'],
                        'resolved_by': resolution_result['resolved_by'],
                        'resolution_time_minutes': resolution_result['resolution_time_minutes']
                    }
                }
            else:
                return {
                    'success': False,
                    'error': 'RESOLUTION_FAILED',
                    'message': resolution_result['message']
                }
                
        except Exception as e:
            _logger.error(f"Erreur résolution alerte: {str(e)}")
            return {
                'success': False,
                'error': 'RESOLUTION_ERROR',
                'message': 'Erreur lors de la résolution'
            }

    @http.route('/api/monitoring/metrics', type='json', auth='user', methods=['GET'], csrf=False)
    def get_monitoring_metrics_api(self, **kwargs):
        """API pour récupérer les métriques de monitoring"""
        try:
            if not self._is_monitoring_user():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé'
                }
            
            metrics_config = {
                'time_range': kwargs.get('time_range', '1h'),
                'metrics': kwargs.get('metrics', ['all']),
                'aggregation': kwargs.get('aggregation', 'avg'),  # avg, min, max, sum
                'interval': kwargs.get('interval', '5m')
            }
            
            # Récupérer les métriques
            metrics_data = self._collect_monitoring_metrics(metrics_config)
            
            return {
                'success': True,
                'data': {
                    'metrics': metrics_data,
                    'config': metrics_config,
                    'timestamp': datetime.utcnow().isoformat(),
                    'data_points': len(metrics_data.get('timestamps', []))
                }
            }
            
        except Exception as e:
            _logger.error(f"Erreur récupération métriques: {str(e)}")
            return {
                'success': False,
                'error': 'METRICS_ERROR',
                'message': 'Erreur lors de la récupération des métriques'
            }

    @http.route('/api/monitoring/health-check', type='json', auth='user', methods=['POST'], csrf=False)
    def trigger_health_check_api(self, **kwargs):
        """API pour déclencher un health check"""
        try:
            if not self._is_monitoring_admin():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé'
                }
            
            health_check_config = {
                'services': kwargs.get('services', ['all']),
                'check_type': kwargs.get('check_type', 'full'),  # quick, full, deep
                'create_alerts': kwargs.get('create_alerts', True),
                'timeout_seconds': kwargs.get('timeout_seconds', 30)
            }
            
            # Déclencher le health check
            health_result = self._execute_health_check(health_check_config)
            
            if health_result['success']:
                return {
                    'success': True,
                    'data': {
                        'check_id': health_result['check_id'],
                        'services_checked': health_result['services_checked'],
                        'healthy_services': health_result['healthy_services'],
                        'unhealthy_services': health_result['unhealthy_services'],
                        'alerts_created': health_result['alerts_created'],
                        'check_duration_seconds': health_result['check_duration_seconds']
                    }
                }
            else:
                return {
                    'success': False,
                    'error': 'HEALTH_CHECK_FAILED',
                    'message': health_result['message']
                }
                
        except Exception as e:
            _logger.error(f"Erreur health check: {str(e)}")
            return {
                'success': False,
                'error': 'HEALTH_CHECK_ERROR',
                'message': 'Erreur lors du health check'
            }

    # ========== MÉTHODES DE MONITORING ==========

    def _get_detailed_system_status(self):
        """Récupère l'état détaillé du système"""
        try:
            # État des services
            services_status = self._check_all_services_status()
            
            # État de l'infrastructure
            infrastructure_status = self._check_infrastructure_status()
            
            # Métriques de performance
            performance_metrics = self._get_current_performance_metrics()
            
            # Calculer l'état global
            overall_status = self._calculate_overall_status(
                services_status, infrastructure_status, performance_metrics
            )
            
            return {
                'overall_status': overall_status,
                'services_status': services_status,
                'infrastructure_status': infrastructure_status,
                'performance_metrics': performance_metrics,
                'uptime_seconds': self._get_system_uptime()
            }
            
        except Exception as e:
            _logger.error(f"Erreur état détaillé système: {str(e)}")
            return {}

    def _check_all_services_status(self):
        """Vérifie l'état de tous les services"""
        try:
            services = [
                'mairie_citoyen',
                'mairie_etat_civil',
                'mairie_fiscalite',
                'mairie_urbanisme',
                'mairie_services_citoyens'
            ]
            
            services_status = {}
            
            for service in services:
                status = self._check_service_health(service)
                services_status[service] = {
                    'status': status['status'],  # healthy, degraded, unhealthy
                    'response_time_ms': status['response_time_ms'],
                    'last_check': status['last_check'],
                    'error_rate': status['error_rate'],
                    'availability': status['availability']
                }
            
            return services_status
            
        except Exception as e:
            _logger.error(f"Erreur vérification services: {str(e)}")
            return {}

    def _check_infrastructure_status(self):
        """Vérifie l'état de l'infrastructure"""
        try:
            return {
                'database': {
                    'status': 'healthy',
                    'connections': 25,
                    'max_connections': 100,
                    'query_time_avg_ms': 45,
                    'disk_usage_percent': 65
                },
                'web_server': {
                    'status': 'healthy',
                    'active_connections': 150,
                    'requests_per_second': 85,
                    'cpu_usage_percent': 35,
                    'memory_usage_percent': 60
                },
                'cache': {
                    'status': 'healthy',
                    'hit_rate_percent': 92,
                    'memory_usage_mb': 512,
                    'evictions_per_hour': 5
                },
                'storage': {
                    'status': 'healthy',
                    'disk_usage_percent': 68,
                    'io_operations_per_second': 120,
                    'free_space_gb': 45.8
                }
            }
            
        except Exception as e:
            _logger.error(f"Erreur vérification infrastructure: {str(e)}")
            return {}

    def _create_alert(self, alert_data):
        """Crée une nouvelle alerte"""
        try:
            alert_id = f"alert_{datetime.now().timestamp()}"
            created_at = datetime.utcnow().isoformat()
            
            # Créer l'alerte
            alert_record = {
                'id': alert_id,
                'title': alert_data['title'],
                'description': alert_data['description'],
                'severity': alert_data['severity'],
                'service': alert_data['service'],
                'metric': alert_data['metric'],
                'threshold': alert_data['threshold'],
                'current_value': alert_data['current_value'],
                'status': 'active',
                'created_at': created_at,
                'auto_resolve': alert_data['auto_resolve'],
                'notification_channels': alert_data['notification_channels']
            }
            
            # En production, sauvegarder en base de données
            # request.env['monitoring.alert'].create(alert_record)
            
            # Envoyer les notifications
            notifications_sent = self._send_alert_notifications(alert_record)
            
            # Enregistrer dans les logs
            self._log_alert_creation(alert_record)
            
            return {
                'success': True,
                'alert_id': alert_id,
                'created_at': created_at,
                'notifications_sent': notifications_sent
            }
            
        except Exception as e:
            _logger.error(f"Erreur création alerte: {str(e)}")
            return {
                'success': False,
                'message': f'Erreur: {str(e)}'
            }

    def _acknowledge_alert(self, alert_id, acknowledgment_data):
        """Acquitte une alerte"""
        try:
            acknowledged_at = datetime.utcnow().isoformat()
            
            # Mettre à jour l'alerte
            alert_update = {
                'status': 'acknowledged',
                'acknowledged_at': acknowledged_at,
                'acknowledged_by': acknowledgment_data['user_id'],
                'acknowledgment_comment': acknowledgment_data['comment'],
                'estimated_resolution': acknowledgment_data.get('estimated_resolution')
            }
            
            # En production, mettre à jour en base de données
            # alert = request.env['monitoring.alert'].browse(alert_id)
            # alert.write(alert_update)
            
            # Programmer l'escalade si nécessaire
            if acknowledgment_data.get('escalate_if_not_resolved'):
                self._schedule_escalation(alert_id, acknowledgment_data.get('estimated_resolution'))
            
            return {
                'success': True,
                'acknowledged_at': acknowledged_at,
                'acknowledged_by': acknowledgment_data['user_id']
            }
            
        except Exception as e:
            _logger.error(f"Erreur acquittement alerte: {str(e)}")
            return {
                'success': False,
                'message': f'Erreur: {str(e)}'
            }

    def _resolve_alert(self, alert_id, resolution_data):
        """Résout une alerte"""
        try:
            resolved_at = datetime.utcnow().isoformat()
            
            # Calculer le temps de résolution
            # En production, récupérer created_at depuis la base
            created_at = datetime.utcnow() - timedelta(hours=1)  # Simulation
            resolution_time = (datetime.utcnow() - created_at).total_seconds() / 60
            
            # Mettre à jour l'alerte
            alert_update = {
                'status': 'resolved',
                'resolved_at': resolved_at,
                'resolved_by': resolution_data['user_id'],
                'resolution_comment': resolution_data['resolution_comment'],
                'root_cause': resolution_data['root_cause'],
                'actions_taken': resolution_data['actions_taken'],
                'prevent_recurrence': resolution_data['prevent_recurrence'],
                'resolution_time_minutes': resolution_time
            }
            
            # En production, mettre à jour en base de données
            # alert = request.env['monitoring.alert'].browse(alert_id)
            # alert.write(alert_update)
            
            # Envoyer notification de résolution
            self._send_resolution_notification(alert_id, resolution_data)
            
            return {
                'success': True,
                'resolved_at': resolved_at,
                'resolved_by': resolution_data['user_id'],
                'resolution_time_minutes': round(resolution_time, 1)
            }
            
        except Exception as e:
            _logger.error(f"Erreur résolution alerte: {str(e)}")
            return {
                'success': False,
                'message': f'Erreur: {str(e)}'
            }

    def _execute_health_check(self, config):
        """Exécute un health check"""
        try:
            check_id = f"health_{datetime.now().timestamp()}"
            start_time = time.time()
            
            services = config['services']
            check_type = config['check_type']
            
            if 'all' in services:
                services = ['mairie_citoyen', 'mairie_etat_civil', 'mairie_fiscalite', 
                           'mairie_urbanisme', 'mairie_services_citoyens']
            
            healthy_services = []
            unhealthy_services = []
            alerts_created = []
            
            for service in services:
                try:
                    health_result = self._check_service_health(service, check_type)
                    
                    if health_result['status'] == 'healthy':
                        healthy_services.append(service)
                    else:
                        unhealthy_services.append({
                            'service': service,
                            'status': health_result['status'],
                            'issues': health_result.get('issues', [])
                        })
                        
                        # Créer une alerte si demandé
                        if config.get('create_alerts', True):
                            alert_data = {
                                'title': f'Service {service} en mauvaise santé',
                                'description': f'Health check a détecté des problèmes: {health_result.get("issues", [])}',
                                'severity': 'high' if health_result['status'] == 'unhealthy' else 'medium',
                                'service': service,
                                'metric': 'health_status',
                                'threshold': 'healthy',
                                'current_value': health_result['status'],
                                'auto_resolve': True,
                                'notification_channels': ['email', 'slack']
                            }
                            
                            alert_result = self._create_alert(alert_data)
                            if alert_result['success']:
                                alerts_created.append(alert_result['alert_id'])
                                
                except Exception as e:
                    unhealthy_services.append({
                        'service': service,
                        'status': 'error',
                        'issues': [str(e)]
                    })
            
            check_duration = time.time() - start_time
            
            return {
                'success': True,
                'check_id': check_id,
                'services_checked': services,
                'healthy_services': healthy_services,
                'unhealthy_services': unhealthy_services,
                'alerts_created': alerts_created,
                'check_duration_seconds': round(check_duration, 2)
            }
            
        except Exception as e:
            _logger.error(f"Erreur health check: {str(e)}")
            return {
                'success': False,
                'message': f'Erreur: {str(e)}'
            }

    # ========== MÉTHODES UTILITAIRES ==========

    def _is_monitoring_admin(self):
        """Vérifie si l'utilisateur est administrateur de monitoring"""
        try:
            user = request.env.user
            admin_groups = [
                'mairie_services_citoyens.group_monitoring_admin',
                'mairie_services_citoyens.group_directeur'
            ]
            
            for group_xml_id in admin_groups:
                try:
                    group = request.env.ref(group_xml_id)
                    if group in user.groups_id:
                        return True
                except:
                    continue
            
            return False
        except Exception as e:
            _logger.error(f"Erreur vérification admin monitoring: {str(e)}")
            return False

    def _is_monitoring_user(self):
        """Vérifie si l'utilisateur peut accéder au monitoring"""
        try:
            user = request.env.user
            user_groups = [
                'mairie_services_citoyens.group_monitoring_admin',
                'mairie_services_citoyens.group_monitoring_user',
                'mairie_services_citoyens.group_responsable_service',
                'mairie_services_citoyens.group_directeur'
            ]
            
            for group_xml_id in user_groups:
                try:
                    group = request.env.ref(group_xml_id)
                    if group in user.groups_id:
                        return True
                except:
                    continue
            
            return False
        except Exception as e:
            _logger.error(f"Erreur vérification utilisateur monitoring: {str(e)}")
            return False

    def _get_current_user(self):
        """Récupère l'utilisateur actuel"""
        try:
            user = request.env.user
            return {
                'id': user.id,
                'name': user.name,
                'email': user.email,
                'role': 'monitoring_user'
            }
        except Exception as e:
            _logger.error(f"Erreur récupération utilisateur: {str(e)}")
            return None

    # Méthodes de simulation pour les données
    def _get_system_status(self):
        return {
            'overall': 'healthy',
            'services_up': 5,
            'services_total': 5,
            'active_alerts': 2,
            'uptime_hours': 168.5
        }

    def _get_active_alerts(self):
        return [
            {
                'id': 'alert_1',
                'title': 'Utilisation mémoire élevée',
                'severity': 'medium',
                'service': 'mairie_services_citoyens',
                'created_at': (datetime.now() - timedelta(minutes=15)).isoformat(),
                'status': 'active'
            },
            {
                'id': 'alert_2',
                'title': 'Requête lente détectée',
                'severity': 'low',
                'service': 'mairie_fiscalite',
                'created_at': (datetime.now() - timedelta(hours=1)).isoformat(),
                'status': 'acknowledged'
            }
        ]

    def _get_monitoring_metrics(self):
        return {
            'alerts_24h': 8,
            'incidents_resolved': 6,
            'average_resolution_time_minutes': 25.5,
            'system_availability_percent': 99.8,
            'services_monitored': 5
        }

    def _get_incident_history(self):
        return [
            {
                'id': 'inc_1',
                'title': 'Panne base de données',
                'severity': 'critical',
                'started_at': (datetime.now() - timedelta(days=2)).isoformat(),
                'resolved_at': (datetime.now() - timedelta(days=2, hours=-2)).isoformat(),
                'duration_minutes': 120,
                'status': 'resolved'
            }
        ]

    def _get_all_alerts(self):
        return self._get_active_alerts() + [
            {
                'id': 'alert_3',
                'title': 'Service indisponible',
                'severity': 'critical',
                'service': 'mairie_etat_civil',
                'created_at': (datetime.now() - timedelta(days=1)).isoformat(),
                'status': 'resolved'
            }
        ]

    def _get_alert_rules(self):
        return [
            {
                'id': 'rule_1',
                'name': 'CPU élevé',
                'metric': 'cpu_usage_percent',
                'threshold': 80,
                'severity': 'medium',
                'enabled': True
            },
            {
                'id': 'rule_2',
                'name': 'Mémoire critique',
                'metric': 'memory_usage_percent',
                'threshold': 90,
                'severity': 'high',
                'enabled': True
            }
        ]

    def _get_notification_channels(self):
        return [
            {
                'id': 'email',
                'name': 'Email',
                'enabled': True,
                'config': {'smtp_server': 'smtp.sama-mairie.sn'}
            },
            {
                'id': 'slack',
                'name': 'Slack',
                'enabled': True,
                'config': {'webhook_url': 'https://hooks.slack.com/...'}
            }
        ]

    def _validate_alert_data(self, data):
        if not data.get('title'):
            return {'valid': False, 'message': 'Titre requis'}
        if not data.get('severity') in ['low', 'medium', 'high', 'critical']:
            return {'valid': False, 'message': 'Sévérité invalide'}
        return {'valid': True, 'message': 'Données valides'}

    def _send_alert_notifications(self, alert):
        return ['email', 'slack']

    def _log_alert_creation(self, alert):
        _logger.info(f"Alerte créée: {alert['id']} - {alert['title']}")

    def _schedule_escalation(self, alert_id, estimated_resolution):
        _logger.info(f"Escalade programmée pour alerte {alert_id}")

    def _send_resolution_notification(self, alert_id, resolution_data):
        _logger.info(f"Notification résolution envoyée pour alerte {alert_id}")

    def _check_service_health(self, service, check_type='quick'):
        return {
            'status': 'healthy',
            'response_time_ms': 150,
            'last_check': datetime.now().isoformat(),
            'error_rate': 0.02,
            'availability': 99.9
        }

    def _get_current_performance_metrics(self):
        return {
            'cpu_usage_percent': 45,
            'memory_usage_percent': 68,
            'disk_usage_percent': 65,
            'network_throughput_mbps': 125
        }

    def _calculate_overall_status(self, services, infrastructure, performance):
        # Logique de calcul du statut global
        return 'healthy'

    def _get_system_uptime(self):
        return 604800  # 7 jours en secondes

    def _get_filtered_alerts(self, filters):
        # Filtrer les alertes selon les critères
        return self._get_active_alerts()

    def _collect_monitoring_metrics(self, config):
        return {
            'timestamps': ['2025-09-24T10:00:00Z', '2025-09-24T10:05:00Z'],
            'cpu_usage': [45, 48],
            'memory_usage': [68, 70],
            'response_time': [150, 155]
        }