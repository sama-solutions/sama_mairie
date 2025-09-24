# -*- coding: utf-8 -*-

import json
import logging
from datetime import datetime, timedelta
from odoo import http, fields, _
from odoo.http import request
from odoo.exceptions import ValidationError, AccessError, UserError

_logger = logging.getLogger(__name__)


class NotificationSystem(http.Controller):
    """Système de notifications automatiques pour SAMA MAIRIE
    
    Task 69: Notifications automatiques
    - Notifications en temps réel pour citoyens et agents
    - Alertes automatiques selon les événements
    - Notifications multi-canal (email, SMS, web)
    - Personnalisation des préférences
    - Historique et suivi des notifications
    """

    @http.route('/api/notifications/send', type='json', auth='user', methods=['POST'], csrf=False)
    def send_notification(self, **kwargs):
        """API pour envoyer une notification"""
        try:
            notification_data = {
                'recipient_id': kwargs.get('recipient_id'),
                'recipient_type': kwargs.get('recipient_type', 'citizen'),  # citizen, agent
                'notification_type': kwargs.get('notification_type'),
                'title': kwargs.get('title'),
                'message': kwargs.get('message'),
                'channels': kwargs.get('channels', ['web']),  # web, email, sms
                'priority': kwargs.get('priority', 'normal'),  # low, normal, high, urgent
                'related_object_type': kwargs.get('related_object_type'),
                'related_object_id': kwargs.get('related_object_id'),
                'action_url': kwargs.get('action_url'),
                'expiry_date': kwargs.get('expiry_date'),
                'metadata': kwargs.get('metadata', {})
            }
            
            # Valider les données
            validation_result = self._validate_notification_data(notification_data)
            if not validation_result['valid']:
                return {
                    'success': False,
                    'error': 'INVALID_DATA',
                    'message': validation_result['message']
                }
            
            # Envoyer la notification
            send_result = self._send_notification(notification_data)
            
            if send_result['success']:
                return {
                    'success': True,
                    'data': {
                        'notification_id': send_result['notification_id'],
                        'channels_sent': send_result['channels_sent'],
                        'delivery_status': send_result['delivery_status']
                    }
                }
            else:
                return {
                    'success': False,
                    'error': 'SEND_FAILED',
                    'message': send_result['message']
                }
                
        except Exception as e:
            _logger.error(f"Erreur envoi notification: {str(e)}")
            return {
                'success': False,
                'error': 'SEND_ERROR',
                'message': 'Erreur lors de l\'envoi de la notification'
            }

    @http.route('/api/notifications/bulk-send', type='json', auth='user', methods=['POST'], csrf=False)
    def bulk_send_notifications(self, **kwargs):
        """API pour envoyer des notifications en lot"""
        try:
            notifications = kwargs.get('notifications', [])
            send_options = kwargs.get('options', {})
            
            if not notifications:
                return {
                    'success': False,
                    'error': 'EMPTY_BATCH',
                    'message': 'Aucune notification à envoyer'
                }
            
            # Traiter le lot de notifications
            batch_result = self._process_notification_batch(notifications, send_options)
            
            return {
                'success': True,
                'data': batch_result
            }
            
        except Exception as e:
            _logger.error(f"Erreur envoi lot notifications: {str(e)}")
            return {
                'success': False,
                'error': 'BATCH_ERROR',
                'message': 'Erreur lors de l\'envoi en lot'
            }

    @http.route('/api/notifications/preferences', type='json', auth='user', methods=['GET', 'POST'], csrf=False)
    def manage_notification_preferences(self, **kwargs):
        """API pour gérer les préférences de notification"""
        try:
            user = request.env.user
            
            if request.httprequest.method == 'GET':
                # Récupérer les préférences
                preferences = self._get_user_notification_preferences(user)
                
                return {
                    'success': True,
                    'data': preferences
                }
                
            elif request.httprequest.method == 'POST':
                # Mettre à jour les préférences
                new_preferences = kwargs.get('preferences', {})
                
                update_result = self._update_user_notification_preferences(user, new_preferences)
                
                if update_result['success']:
                    return {
                        'success': True,
                        'data': {
                            'preferences': update_result['preferences'],
                            'message': 'Préférences mises à jour avec succès'
                        }
                    }
                else:
                    return {
                        'success': False,
                        'error': 'UPDATE_FAILED',
                        'message': update_result['message']
                    }
                    
        except Exception as e:
            _logger.error(f"Erreur gestion préférences: {str(e)}")
            return {
                'success': False,
                'error': 'PREFERENCES_ERROR',
                'message': 'Erreur lors de la gestion des préférences'
            }

    @http.route('/api/notifications/history', type='json', auth='user', methods=['GET'], csrf=False)
    def get_notification_history(self, **kwargs):
        """API pour récupérer l'historique des notifications"""
        try:
            user = request.env.user
            filters = kwargs.get('filters', {})
            pagination = kwargs.get('pagination', {'limit': 20, 'offset': 0})
            
            # Récupérer l'historique
            history = self._get_user_notification_history(user, filters, pagination)
            
            return {
                'success': True,
                'data': history
            }
            
        except Exception as e:
            _logger.error(f"Erreur historique notifications: {str(e)}")
            return {
                'success': False,
                'error': 'HISTORY_ERROR',
                'message': 'Erreur lors de la récupération de l\'historique'
            }

    @http.route('/api/notifications/mark-read', type='json', auth='user', methods=['POST'], csrf=False)
    def mark_notifications_read(self, **kwargs):
        """API pour marquer des notifications comme lues"""
        try:
            user = request.env.user
            notification_ids = kwargs.get('notification_ids', [])
            mark_all = kwargs.get('mark_all', False)
            
            if mark_all:
                # Marquer toutes les notifications comme lues
                result = self._mark_all_notifications_read(user)
            else:
                # Marquer les notifications spécifiées
                result = self._mark_notifications_read(user, notification_ids)
            
            return {
                'success': True,
                'data': {
                    'marked_count': result['marked_count'],
                    'remaining_unread': result['remaining_unread']
                }
            }
            
        except Exception as e:
            _logger.error(f"Erreur marquage notifications: {str(e)}")
            return {
                'success': False,
                'error': 'MARK_READ_ERROR',
                'message': 'Erreur lors du marquage des notifications'
            }

    @http.route('/api/notifications/templates', type='json', auth='user', methods=['GET'], csrf=False)
    def get_notification_templates(self, **kwargs):
        """API pour récupérer les templates de notification"""
        try:
            template_type = kwargs.get('template_type', 'all')
            language = kwargs.get('language', 'fr')
            
            # Récupérer les templates
            templates = self._get_notification_templates(template_type, language)
            
            return {
                'success': True,
                'data': {
                    'templates': templates,
                    'template_type': template_type,
                    'language': language
                }
            }
            
        except Exception as e:
            _logger.error(f"Erreur récupération templates: {str(e)}")
            return {
                'success': False,
                'error': 'TEMPLATES_ERROR',
                'message': 'Erreur lors de la récupération des templates'
            }

    @http.route('/api/notifications/auto-trigger', type='json', auth='user', methods=['POST'], csrf=False)
    def trigger_automatic_notifications(self, **kwargs):
        """API pour déclencher des notifications automatiques"""
        try:
            event_type = kwargs.get('event_type')
            event_data = kwargs.get('event_data', {})
            
            if not event_type:
                return {
                    'success': False,
                    'error': 'MISSING_EVENT_TYPE',
                    'message': 'Type d\'événement manquant'
                }
            
            # Déclencher les notifications automatiques
            trigger_result = self._trigger_automatic_notifications(event_type, event_data)
            
            return {
                'success': True,
                'data': trigger_result
            }
            
        except Exception as e:
            _logger.error(f"Erreur déclenchement automatique: {str(e)}")
            return {
                'success': False,
                'error': 'AUTO_TRIGGER_ERROR',
                'message': 'Erreur lors du déclenchement automatique'
            }

    @http.route('/my/notifications', type='http', auth='user', website=True)
    def notification_center(self, **kw):
        """Centre de notifications pour les utilisateurs"""
        
        user = request.env.user
        
        # Récupérer les notifications récentes
        recent_notifications = self._get_user_recent_notifications(user, limit=20)
        
        # Récupérer les statistiques
        notification_stats = self._get_user_notification_stats(user)
        
        # Récupérer les préférences
        preferences = self._get_user_notification_preferences(user)
        
        values = {
            'user': user,
            'recent_notifications': recent_notifications,
            'notification_stats': notification_stats,
            'preferences': preferences,
            'page_name': 'notification_center',
            'page_title': 'Centre de Notifications'
        }
        
        return request.render("mairie_services_citoyens.notification_center", values)

    # ========== SYSTÈME DE NOTIFICATIONS AUTOMATIQUES ==========

    def _trigger_automatic_notifications(self, event_type, event_data):
        """Déclenche les notifications automatiques selon l'événement"""
        try:
            triggered_notifications = []
            
            # Récupérer les règles de notification pour cet événement
            notification_rules = self._get_notification_rules(event_type)
            
            for rule in notification_rules:
                # Vérifier les conditions de déclenchement
                if self._check_trigger_conditions(rule, event_data):
                    # Générer et envoyer la notification
                    notification = self._generate_notification_from_rule(rule, event_data)
                    
                    if notification:
                        send_result = self._send_notification(notification)
                        triggered_notifications.append({
                            'rule_id': rule['id'],
                            'notification_id': send_result.get('notification_id'),
                            'success': send_result['success'],
                            'channels': send_result.get('channels_sent', [])
                        })
            
            return {
                'event_type': event_type,
                'triggered_count': len(triggered_notifications),
                'notifications': triggered_notifications
            }
            
        except Exception as e:
            _logger.error(f"Erreur déclenchement automatique: {str(e)}")
            return {
                'event_type': event_type,
                'triggered_count': 0,
                'error': str(e)
            }

    def _get_notification_rules(self, event_type):
        """Récupère les règles de notification pour un type d'événement"""
        try:
            # Configuration des règles de notification
            notification_rules = {
                'service_request_submitted': [
                    {
                        'id': 'citizen_confirmation',
                        'recipient_type': 'citizen',
                        'recipient_field': 'citoyen_id',
                        'template': 'service_request_confirmation',
                        'channels': ['web', 'email'],
                        'priority': 'normal',
                        'conditions': [],
                        'delay_minutes': 0
                    },
                    {
                        'id': 'agent_assignment',
                        'recipient_type': 'agent',
                        'recipient_field': 'assigned_agent',
                        'template': 'new_request_assignment',
                        'channels': ['web', 'email'],
                        'priority': 'normal',
                        'conditions': [{'field': 'auto_assign', 'value': True}],
                        'delay_minutes': 5
                    }
                ],
                'service_request_approved': [
                    {
                        'id': 'citizen_approval',
                        'recipient_type': 'citizen',
                        'recipient_field': 'citoyen_id',
                        'template': 'service_request_approved',
                        'channels': ['web', 'email', 'sms'],
                        'priority': 'high',
                        'conditions': [],
                        'delay_minutes': 0
                    }
                ],
                'service_request_rejected': [
                    {
                        'id': 'citizen_rejection',
                        'recipient_type': 'citizen',
                        'recipient_field': 'citoyen_id',
                        'template': 'service_request_rejected',
                        'channels': ['web', 'email'],
                        'priority': 'high',
                        'conditions': [],
                        'delay_minutes': 0
                    }
                ],
                'service_request_info_needed': [
                    {
                        'id': 'citizen_info_request',
                        'recipient_type': 'citizen',
                        'recipient_field': 'citoyen_id',
                        'template': 'additional_info_needed',
                        'channels': ['web', 'email', 'sms'],
                        'priority': 'high',
                        'conditions': [],
                        'delay_minutes': 0
                    }
                ],
                'service_request_deadline_approaching': [
                    {
                        'id': 'agent_deadline_warning',
                        'recipient_type': 'agent',
                        'recipient_field': 'assigned_agent',
                        'template': 'deadline_approaching',
                        'channels': ['web', 'email'],
                        'priority': 'high',
                        'conditions': [{'field': 'days_remaining', 'operator': '<=', 'value': 2}],
                        'delay_minutes': 0
                    },
                    {
                        'id': 'supervisor_escalation',
                        'recipient_type': 'agent',
                        'recipient_field': 'supervisor',
                        'template': 'deadline_escalation',
                        'channels': ['web', 'email'],
                        'priority': 'urgent',
                        'conditions': [{'field': 'days_remaining', 'operator': '<=', 'value': 1}],
                        'delay_minutes': 0
                    }
                ],
                'service_request_overdue': [
                    {
                        'id': 'citizen_delay_notification',
                        'recipient_type': 'citizen',
                        'recipient_field': 'citoyen_id',
                        'template': 'service_delay_notification',
                        'channels': ['web', 'email'],
                        'priority': 'normal',
                        'conditions': [],
                        'delay_minutes': 0
                    },
                    {
                        'id': 'management_alert',
                        'recipient_type': 'agent',
                        'recipient_field': 'department_manager',
                        'template': 'overdue_request_alert',
                        'channels': ['web', 'email'],
                        'priority': 'urgent',
                        'conditions': [],
                        'delay_minutes': 0
                    }
                ],
                'document_uploaded': [
                    {
                        'id': 'agent_document_notification',
                        'recipient_type': 'agent',
                        'recipient_field': 'assigned_agent',
                        'template': 'new_document_uploaded',
                        'channels': ['web'],
                        'priority': 'normal',
                        'conditions': [],
                        'delay_minutes': 0
                    }
                ],
                'citizen_message_received': [
                    {
                        'id': 'agent_message_notification',
                        'recipient_type': 'agent',
                        'recipient_field': 'assigned_agent',
                        'template': 'citizen_message_received',
                        'channels': ['web', 'email'],
                        'priority': 'normal',
                        'conditions': [],
                        'delay_minutes': 0
                    }
                ],
                'agent_message_sent': [
                    {
                        'id': 'citizen_agent_message',
                        'recipient_type': 'citizen',
                        'recipient_field': 'citoyen_id',
                        'template': 'agent_message_received',
                        'channels': ['web', 'email'],
                        'priority': 'normal',
                        'conditions': [],
                        'delay_minutes': 0
                    }
                ]
            }
            
            return notification_rules.get(event_type, [])
            
        except Exception as e:
            _logger.error(f"Erreur récupération règles notification: {str(e)}")
            return []

    def _check_trigger_conditions(self, rule, event_data):
        """Vérifie les conditions de déclenchement d'une règle"""
        try:
            conditions = rule.get('conditions', [])
            
            if not conditions:
                return True  # Pas de conditions = toujours déclencher
            
            for condition in conditions:
                field = condition.get('field')
                operator = condition.get('operator', '=')
                expected_value = condition.get('value')
                
                actual_value = event_data.get(field)
                
                # Évaluer la condition
                if operator == '=':
                    if actual_value != expected_value:
                        return False
                elif operator == '!=':
                    if actual_value == expected_value:
                        return False
                elif operator == '>':
                    if not (actual_value and actual_value > expected_value):
                        return False
                elif operator == '<':
                    if not (actual_value and actual_value < expected_value):
                        return False
                elif operator == '>=':
                    if not (actual_value and actual_value >= expected_value):
                        return False
                elif operator == '<=':
                    if not (actual_value and actual_value <= expected_value):
                        return False
                elif operator == 'in':
                    if actual_value not in expected_value:
                        return False
                elif operator == 'not_in':
                    if actual_value in expected_value:
                        return False
            
            return True  # Toutes les conditions sont remplies
            
        except Exception as e:
            _logger.error(f"Erreur vérification conditions: {str(e)}")
            return False

    def _generate_notification_from_rule(self, rule, event_data):
        """Génère une notification à partir d'une règle"""
        try:
            # Récupérer le destinataire
            recipient = self._get_rule_recipient(rule, event_data)
            if not recipient:
                return None
            
            # Récupérer le template
            template = self._get_notification_template(rule['template'], event_data)
            if not template:
                return None
            
            # Générer la notification
            notification = {
                'recipient_id': recipient['id'],
                'recipient_type': rule['recipient_type'],
                'notification_type': rule['template'],
                'title': template['title'],
                'message': template['message'],
                'channels': rule['channels'],
                'priority': rule['priority'],
                'related_object_type': event_data.get('object_type'),
                'related_object_id': event_data.get('object_id'),
                'action_url': template.get('action_url'),
                'metadata': {
                    'rule_id': rule['id'],
                    'event_data': event_data,
                    'generated_at': datetime.now().isoformat()
                }
            }
            
            return notification
            
        except Exception as e:
            _logger.error(f"Erreur génération notification: {str(e)}")
            return None

    def _get_rule_recipient(self, rule, event_data):
        """Récupère le destinataire d'une règle"""
        try:
            recipient_field = rule.get('recipient_field')
            recipient_type = rule.get('recipient_type')
            
            if recipient_type == 'citizen':
                # Récupérer le citoyen
                if recipient_field == 'citoyen_id':
                    citizen_id = event_data.get('citoyen_id')
                    if citizen_id:
                        citizen = request.env['mairie.citoyen'].browse(citizen_id)
                        if citizen.exists():
                            return {
                                'id': citizen.id,
                                'name': f"{citizen.prenom} {citizen.nom}",
                                'email': citizen.email,
                                'phone': citizen.telephone
                            }
            
            elif recipient_type == 'agent':
                # Récupérer l'agent
                if recipient_field == 'assigned_agent':
                    agent_id = event_data.get('assigned_agent_id')
                    if agent_id:
                        agent = request.env['res.users'].browse(agent_id)
                        if agent.exists():
                            return {
                                'id': agent.id,
                                'name': agent.name,
                                'email': agent.email,
                                'phone': agent.phone if hasattr(agent, 'phone') else None
                            }
                
                elif recipient_field in ['supervisor', 'department_manager']:
                    # En production, récupérer selon la hiérarchie
                    # Pour l'instant, simuler
                    return {
                        'id': 1,
                        'name': 'Superviseur',
                        'email': 'supervisor@mairie.sn',
                        'phone': '+221 33 XXX XX XX'
                    }
            
            return None
            
        except Exception as e:
            _logger.error(f"Erreur récupération destinataire: {str(e)}")
            return None

    def _get_notification_template(self, template_name, event_data):
        """Récupère un template de notification"""
        try:
            # Templates de notification
            templates = {
                'service_request_confirmation': {
                    'title': 'Demande reçue',
                    'message': 'Votre demande {service_name} a été reçue avec succès. Référence: {reference}',
                    'action_url': '/my/services/tracking/{request_id}'
                },
                'new_request_assignment': {
                    'title': 'Nouvelle demande assignée',
                    'message': 'Une nouvelle demande {service_name} vous a été assignée. Référence: {reference}',
                    'action_url': '/agent/validation/request/{request_id}'
                },
                'service_request_approved': {
                    'title': 'Demande approuvée',
                    'message': 'Votre demande {service_name} a été approuvée. Vous pouvez récupérer votre document.',
                    'action_url': '/my/services/tracking/{request_id}'
                },
                'service_request_rejected': {
                    'title': 'Demande rejetée',
                    'message': 'Votre demande {service_name} a été rejetée. Motif: {rejection_reason}',
                    'action_url': '/my/services/tracking/{request_id}'
                },
                'additional_info_needed': {
                    'title': 'Informations supplémentaires requises',
                    'message': 'Des informations supplémentaires sont nécessaires pour traiter votre demande {service_name}.',
                    'action_url': '/my/services/tracking/{request_id}'
                },
                'deadline_approaching': {
                    'title': 'Délai approchant',
                    'message': 'La demande {reference} arrive à échéance dans {days_remaining} jour(s).',
                    'action_url': '/agent/validation/request/{request_id}'
                },
                'deadline_escalation': {
                    'title': 'Escalade - Délai critique',
                    'message': 'La demande {reference} est en retard de {days_overdue} jour(s).',
                    'action_url': '/agent/workflow/request/{request_id}'
                },
                'service_delay_notification': {
                    'title': 'Délai de traitement dépassé',
                    'message': 'Le traitement de votre demande {service_name} prend plus de temps que prévu. Nous nous excusons pour ce retard.',
                    'action_url': '/my/services/tracking/{request_id}'
                },
                'overdue_request_alert': {
                    'title': 'Alerte - Demande en retard',
                    'message': 'La demande {reference} est en retard de {days_overdue} jour(s) et nécessite une attention immédiate.',
                    'action_url': '/agent/workflow/dashboard?filter=overdue'
                },
                'new_document_uploaded': {
                    'title': 'Nouveau document',
                    'message': 'Un nouveau document a été ajouté à la demande {reference}.',
                    'action_url': '/agent/validation/request/{request_id}'
                },
                'citizen_message_received': {
                    'title': 'Message du citoyen',
                    'message': 'Vous avez reçu un nouveau message concernant la demande {reference}.',
                    'action_url': '/agent/validation/request/{request_id}'
                },
                'agent_message_received': {
                    'title': 'Message de l\'agent',
                    'message': 'Vous avez reçu un nouveau message concernant votre demande {service_name}.',
                    'action_url': '/my/services/tracking/{request_id}'
                }
            }
            
            template = templates.get(template_name)
            if not template:
                return None
            
            # Remplacer les variables dans le template
            formatted_template = self._format_template(template, event_data)
            
            return formatted_template
            
        except Exception as e:
            _logger.error(f"Erreur récupération template: {str(e)}")
            return None

    def _format_template(self, template, event_data):
        """Formate un template avec les données de l'événement"""
        try:
            formatted_template = template.copy()
            
            # Variables disponibles pour le formatage
            variables = {
                'service_name': event_data.get('service_name', 'Service'),
                'reference': event_data.get('reference', 'REF-XXXX'),
                'request_id': event_data.get('request_id', ''),
                'citizen_name': event_data.get('citizen_name', 'Citoyen'),
                'agent_name': event_data.get('agent_name', 'Agent'),
                'days_remaining': event_data.get('days_remaining', 0),
                'days_overdue': event_data.get('days_overdue', 0),
                'rejection_reason': event_data.get('rejection_reason', 'Non spécifié'),
                'municipality': event_data.get('municipality', 'Commune')
            }
            
            # Formater le titre et le message
            for key in ['title', 'message', 'action_url']:
                if key in formatted_template:
                    formatted_template[key] = formatted_template[key].format(**variables)
            
            return formatted_template
            
        except Exception as e:
            _logger.error(f"Erreur formatage template: {str(e)}")
            return template

    # ========== MÉTHODES D'ENVOI ==========

    def _send_notification(self, notification_data):
        """Envoie une notification selon les canaux spécifiés"""
        try:
            notification_id = f"notif_{datetime.now().timestamp()}"
            channels_sent = []
            delivery_status = {}
            
            # Enregistrer la notification
            notification_record = self._create_notification_record(notification_id, notification_data)
            
            # Envoyer selon chaque canal
            for channel in notification_data.get('channels', ['web']):
                try:
                    if channel == 'web':
                        result = self._send_web_notification(notification_data)
                        delivery_status['web'] = result
                        if result['success']:
                            channels_sent.append('web')
                    
                    elif channel == 'email':
                        result = self._send_email_notification(notification_data)
                        delivery_status['email'] = result
                        if result['success']:
                            channels_sent.append('email')
                    
                    elif channel == 'sms':
                        result = self._send_sms_notification(notification_data)
                        delivery_status['sms'] = result
                        if result['success']:
                            channels_sent.append('sms')
                    
                except Exception as e:
                    delivery_status[channel] = {
                        'success': False,
                        'error': str(e)
                    }
            
            # Mettre à jour le statut de la notification
            self._update_notification_status(notification_id, channels_sent, delivery_status)
            
            return {
                'success': len(channels_sent) > 0,
                'notification_id': notification_id,
                'channels_sent': channels_sent,
                'delivery_status': delivery_status,
                'message': f'Notification envoyée sur {len(channels_sent)} canal(aux)'
            }
            
        except Exception as e:
            _logger.error(f"Erreur envoi notification: {str(e)}")
            return {
                'success': False,
                'message': f'Erreur lors de l\'envoi: {str(e)}'
            }

    def _send_web_notification(self, notification_data):
        """Envoie une notification web"""
        try:
            # En production, enregistrer dans la table des notifications web
            # et utiliser WebSocket pour notification temps réel
            
            web_notification = {
                'recipient_id': notification_data['recipient_id'],
                'title': notification_data['title'],
                'message': notification_data['message'],
                'action_url': notification_data.get('action_url'),
                'priority': notification_data['priority'],
                'created_at': datetime.now().isoformat(),
                'read': False
            }
            
            # Simuler l'envoi
            _logger.info(f"Notification web envoyée: {web_notification}")
            
            return {
                'success': True,
                'delivery_time': datetime.now().isoformat(),
                'message': 'Notification web envoyée'
            }
            
        except Exception as e:
            _logger.error(f"Erreur notification web: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }

    def _send_email_notification(self, notification_data):
        """Envoie une notification par email"""
        try:
            # Récupérer l'email du destinataire
            recipient_email = self._get_recipient_email(notification_data)
            
            if not recipient_email:
                return {
                    'success': False,
                    'error': 'Email du destinataire non trouvé'
                }
            
            # Préparer l'email
            email_data = {
                'to': recipient_email,
                'subject': notification_data['title'],
                'body': self._format_email_body(notification_data),
                'priority': notification_data['priority']
            }
            
            # En production, utiliser le système d'email d'Odoo
            # mail_template = request.env['mail.template']
            # mail_template.send_mail(...)
            
            # Simuler l'envoi
            _logger.info(f"Email envoyé: {email_data}")
            
            return {
                'success': True,
                'delivery_time': datetime.now().isoformat(),
                'email': recipient_email,
                'message': 'Email envoyé avec succès'
            }
            
        except Exception as e:
            _logger.error(f"Erreur envoi email: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }

    def _send_sms_notification(self, notification_data):
        """Envoie une notification par SMS"""
        try:
            # Récupérer le numéro de téléphone du destinataire
            recipient_phone = self._get_recipient_phone(notification_data)
            
            if not recipient_phone:
                return {
                    'success': False,
                    'error': 'Numéro de téléphone du destinataire non trouvé'
                }
            
            # Préparer le SMS
            sms_data = {
                'to': recipient_phone,
                'message': self._format_sms_message(notification_data),
                'priority': notification_data['priority']
            }
            
            # En production, utiliser un service SMS (Twilio, etc.)
            # sms_service.send_sms(...)
            
            # Simuler l'envoi
            _logger.info(f"SMS envoyé: {sms_data}")
            
            return {
                'success': True,
                'delivery_time': datetime.now().isoformat(),
                'phone': recipient_phone,
                'message': 'SMS envoyé avec succès'
            }
            
        except Exception as e:
            _logger.error(f"Erreur envoi SMS: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }

    # ========== MÉTHODES UTILITAIRES ==========

    def _validate_notification_data(self, notification_data):
        """Valide les données d'une notification"""
        try:
            required_fields = ['recipient_id', 'notification_type', 'title', 'message']
            
            for field in required_fields:
                if not notification_data.get(field):
                    return {
                        'valid': False,
                        'message': f'Champ obligatoire manquant: {field}'
                    }
            
            # Valider les canaux
            valid_channels = ['web', 'email', 'sms']
            channels = notification_data.get('channels', [])
            
            for channel in channels:
                if channel not in valid_channels:
                    return {
                        'valid': False,
                        'message': f'Canal invalide: {channel}'
                    }
            
            # Valider la priorité
            valid_priorities = ['low', 'normal', 'high', 'urgent']
            priority = notification_data.get('priority', 'normal')
            
            if priority not in valid_priorities:
                return {
                    'valid': False,
                    'message': f'Priorité invalide: {priority}'
                }
            
            return {
                'valid': True,
                'message': 'Données valides'
            }
            
        except Exception as e:
            _logger.error(f"Erreur validation données: {str(e)}")
            return {
                'valid': False,
                'message': f'Erreur de validation: {str(e)}'
            }

    def _process_notification_batch(self, notifications, options):
        """Traite un lot de notifications"""
        try:
            batch_result = {
                'total_count': len(notifications),
                'success_count': 0,
                'error_count': 0,
                'results': []
            }
            
            for notification in notifications:
                try:
                    send_result = self._send_notification(notification)
                    
                    batch_result['results'].append({
                        'notification': notification,
                        'success': send_result['success'],
                        'notification_id': send_result.get('notification_id'),
                        'channels_sent': send_result.get('channels_sent', []),
                        'message': send_result.get('message', '')
                    })
                    
                    if send_result['success']:
                        batch_result['success_count'] += 1
                    else:
                        batch_result['error_count'] += 1
                        
                except Exception as e:
                    batch_result['results'].append({
                        'notification': notification,
                        'success': False,
                        'error': str(e)
                    })
                    batch_result['error_count'] += 1
            
            return batch_result
            
        except Exception as e:
            _logger.error(f"Erreur traitement lot: {str(e)}")
            return {
                'total_count': len(notifications),
                'success_count': 0,
                'error_count': len(notifications),
                'error': str(e)
            }

    def _get_user_notification_preferences(self, user):
        """Récupère les préférences de notification d'un utilisateur"""
        try:
            # En production, récupérer depuis une table de préférences
            # Pour l'instant, retourner des préférences par défaut
            
            default_preferences = {
                'channels': {
                    'web': {
                        'enabled': True,
                        'types': ['all']
                    },
                    'email': {
                        'enabled': True,
                        'types': ['service_request_approved', 'service_request_rejected', 'deadline_approaching']
                    },
                    'sms': {
                        'enabled': False,
                        'types': ['service_request_approved', 'urgent']
                    }
                },
                'frequency': {
                    'immediate': ['urgent', 'service_request_approved', 'service_request_rejected'],
                    'daily_digest': ['info', 'reminders'],
                    'weekly_digest': ['statistics', 'reports']
                },
                'quiet_hours': {
                    'enabled': True,
                    'start_time': '22:00',
                    'end_time': '08:00'
                },
                'language': 'fr'
            }
            
            return default_preferences
            
        except Exception as e:
            _logger.error(f"Erreur récupération préférences: {str(e)}")
            return {}

    def _update_user_notification_preferences(self, user, new_preferences):
        """Met à jour les préférences de notification d'un utilisateur"""
        try:
            # En production, sauvegarder en base de données
            # Pour l'instant, simuler la mise à jour
            
            _logger.info(f"Préférences mises à jour pour {user.name}: {new_preferences}")
            
            return {
                'success': True,
                'preferences': new_preferences
            }
            
        except Exception as e:
            _logger.error(f"Erreur mise à jour préférences: {str(e)}")
            return {
                'success': False,
                'message': f'Erreur: {str(e)}'
            }

    def _get_user_notification_history(self, user, filters, pagination):
        """Récupère l'historique des notifications d'un utilisateur"""
        try:
            # En production, récupérer depuis la table des notifications
            # Pour l'instant, simuler l'historique
            
            notifications = []
            for i in range(pagination['limit']):
                notifications.append({
                    'id': f'notif_{i}',
                    'title': f'Notification {i+1}',
                    'message': f'Message de la notification {i+1}',
                    'type': 'service_request_update',
                    'priority': 'normal',
                    'channels': ['web', 'email'],
                    'created_at': (datetime.now() - timedelta(hours=i)).isoformat(),
                    'read': i > 5,
                    'action_url': f'/my/services/tracking/{i+1}'
                })
            
            return {
                'notifications': notifications,
                'pagination': {
                    'total': 50,  # Simulation
                    'limit': pagination['limit'],
                    'offset': pagination['offset'],
                    'has_next': pagination['offset'] + pagination['limit'] < 50,
                    'has_prev': pagination['offset'] > 0
                },
                'filters_applied': filters
            }
            
        except Exception as e:
            _logger.error(f"Erreur historique notifications: {str(e)}")
            return {
                'notifications': [],
                'pagination': {'total': 0}
            }

    def _mark_notifications_read(self, user, notification_ids):
        """Marque des notifications comme lues"""
        try:
            # En production, mettre à jour en base de données
            marked_count = len(notification_ids)
            
            _logger.info(f"Notifications marquées comme lues: {notification_ids}")
            
            return {
                'marked_count': marked_count,
                'remaining_unread': 5  # Simulation
            }
            
        except Exception as e:
            _logger.error(f"Erreur marquage notifications: {str(e)}")
            return {
                'marked_count': 0,
                'remaining_unread': 0
            }

    def _mark_all_notifications_read(self, user):
        """Marque toutes les notifications comme lues"""
        try:
            # En production, mettre à jour toutes les notifications non lues
            marked_count = 10  # Simulation
            
            _logger.info(f"Toutes les notifications marquées comme lues pour {user.name}")
            
            return {
                'marked_count': marked_count,
                'remaining_unread': 0
            }
            
        except Exception as e:
            _logger.error(f"Erreur marquage toutes notifications: {str(e)}")
            return {
                'marked_count': 0,
                'remaining_unread': 0
            }

    def _get_notification_templates(self, template_type, language):
        """Récupère les templates de notification"""
        try:
            # En production, récupérer depuis une table de templates
            # avec support multilingue
            
            templates = [
                {
                    'id': 'service_request_confirmation',
                    'name': 'Confirmation de demande',
                    'type': 'citizen',
                    'language': language,
                    'subject': 'Demande reçue',
                    'content': 'Votre demande {service_name} a été reçue.',
                    'variables': ['service_name', 'reference', 'citizen_name']
                },
                {
                    'id': 'service_request_approved',
                    'name': 'Demande approuvée',
                    'type': 'citizen',
                    'language': language,
                    'subject': 'Demande approuvée',
                    'content': 'Votre demande {service_name} a été approuvée.',
                    'variables': ['service_name', 'reference', 'citizen_name']
                }
            ]
            
            if template_type != 'all':
                templates = [t for t in templates if t['type'] == template_type]
            
            return templates
            
        except Exception as e:
            _logger.error(f"Erreur récupération templates: {str(e)}")
            return []

    def _get_user_recent_notifications(self, user, limit=20):
        """Récupère les notifications récentes d'un utilisateur"""
        try:
            # Simulation des notifications récentes
            notifications = []
            for i in range(limit):
                notifications.append({
                    'id': f'recent_{i}',
                    'title': f'Notification récente {i+1}',
                    'message': f'Message de notification {i+1}',
                    'type': 'service_update',
                    'priority': 'normal',
                    'created_at': (datetime.now() - timedelta(hours=i)).isoformat(),
                    'read': i > 3,
                    'action_url': f'/my/services/{i+1}'
                })
            
            return notifications
            
        except Exception as e:
            _logger.error(f"Erreur notifications récentes: {str(e)}")
            return []

    def _get_user_notification_stats(self, user):
        """Récupère les statistiques de notification d'un utilisateur"""
        try:
            return {
                'total_notifications': 45,
                'unread_count': 8,
                'today_count': 5,
                'week_count': 23,
                'by_type': {
                    'service_updates': 20,
                    'system_alerts': 15,
                    'reminders': 10
                },
                'by_priority': {
                    'urgent': 2,
                    'high': 8,
                    'normal': 30,
                    'low': 5
                }
            }
        except Exception as e:
            _logger.error(f"Erreur statistiques notifications: {str(e)}")
            return {}

    def _create_notification_record(self, notification_id, notification_data):
        """Crée un enregistrement de notification"""
        try:
            # En production, créer en base de données
            notification_record = {
                'id': notification_id,
                'recipient_id': notification_data['recipient_id'],
                'recipient_type': notification_data['recipient_type'],
                'type': notification_data['notification_type'],
                'title': notification_data['title'],
                'message': notification_data['message'],
                'channels': notification_data['channels'],
                'priority': notification_data['priority'],
                'created_at': datetime.now().isoformat(),
                'status': 'pending'
            }
            
            _logger.info(f"Notification créée: {notification_record}")
            return notification_record
            
        except Exception as e:
            _logger.error(f"Erreur création notification: {str(e)}")
            return None

    def _update_notification_status(self, notification_id, channels_sent, delivery_status):
        """Met à jour le statut d'une notification"""
        try:
            # En production, mettre à jour en base de données
            _logger.info(f"Statut notification {notification_id} mis à jour: {channels_sent}")
        except Exception as e:
            _logger.error(f"Erreur mise à jour statut: {str(e)}")

    def _get_recipient_email(self, notification_data):
        """Récupère l'email du destinataire"""
        try:
            recipient_id = notification_data['recipient_id']
            recipient_type = notification_data['recipient_type']
            
            if recipient_type == 'citizen':
                citizen = request.env['mairie.citoyen'].browse(recipient_id)
                return citizen.email if citizen.exists() else None
            elif recipient_type == 'agent':
                agent = request.env['res.users'].browse(recipient_id)
                return agent.email if agent.exists() else None
            
            return None
        except Exception as e:
            _logger.error(f"Erreur récupération email: {str(e)}")
            return None

    def _get_recipient_phone(self, notification_data):
        """Récupère le téléphone du destinataire"""
        try:
            recipient_id = notification_data['recipient_id']
            recipient_type = notification_data['recipient_type']
            
            if recipient_type == 'citizen':
                citizen = request.env['mairie.citoyen'].browse(recipient_id)
                return citizen.telephone if citizen.exists() else None
            elif recipient_type == 'agent':
                agent = request.env['res.users'].browse(recipient_id)
                return getattr(agent, 'phone', None) if agent.exists() else None
            
            return None
        except Exception as e:
            _logger.error(f"Erreur récupération téléphone: {str(e)}")
            return None

    def _format_email_body(self, notification_data):
        """Formate le corps d'un email"""
        try:
            return f"""
            <html>
            <body>
                <h2>{notification_data['title']}</h2>
                <p>{notification_data['message']}</p>
                
                {f'<p><a href="{notification_data["action_url"]}">Voir les détails</a></p>' if notification_data.get('action_url') else ''}
                
                <hr>
                <p><small>SAMA MAIRIE - Système de gestion municipale</small></p>
            </body>
            </html>
            """
        except Exception as e:
            _logger.error(f"Erreur formatage email: {str(e)}")
            return notification_data['message']

    def _format_sms_message(self, notification_data):
        """Formate un message SMS"""
        try:
            # Limiter à 160 caractères pour SMS
            message = f"{notification_data['title']}: {notification_data['message']}"
            
            if len(message) > 160:
                message = message[:157] + "..."
            
            return message
        except Exception as e:
            _logger.error(f"Erreur formatage SMS: {str(e)}")
            return notification_data['message'][:160]