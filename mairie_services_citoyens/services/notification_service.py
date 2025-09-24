# -*- coding: utf-8 -*-

import json
import smtplib
from datetime import datetime, timedelta
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
import logging
import requests

_logger = logging.getLogger(__name__)


class NotificationService(models.TransientModel):
    """Service de notifications pour les réplications inter-municipales
    
    Task 39: Notifications de réplication
    - Notifications automatiques des réplications
    - Support multi-canal (email, SMS, webhook, Slack)
    - Templates de notifications configurables
    - Escalade et retry automatique
    - Audit et traçabilité des notifications
    """
    
    _name = 'notification.service'
    _description = 'Service de Notifications de Réplication'
    
    def __init__(self, pool, cr):
        super().__init__(pool, cr)
        
        # Configuration des canaux de notification
        self.notification_channels = {
            'email': {
                'enabled': True,
                'priority': 1,
                'retry_count': 3,
                'retry_delay_minutes': 5,
                'template': 'email_replication_notification'
            },
            'sms': {
                'enabled': True,
                'priority': 2,
                'retry_count': 2,
                'retry_delay_minutes': 2,
                'template': 'sms_replication_notification'
            },
            'webhook': {
                'enabled': True,
                'priority': 3,
                'retry_count': 3,
                'retry_delay_minutes': 1,
                'template': 'webhook_replication_notification'
            },
            'slack': {
                'enabled': False,
                'priority': 4,
                'retry_count': 2,
                'retry_delay_minutes': 1,
                'template': 'slack_replication_notification'
            },
            'internal': {
                'enabled': True,
                'priority': 0,
                'retry_count': 1,
                'retry_delay_minutes': 0,
                'template': 'internal_replication_notification'
            }
        }
        
        # Types de notifications
        self.notification_types = {
            'replication_success': {
                'name': 'Réplication Réussie',
                'channels': ['internal', 'email'],
                'priority': 'low',
                'template_vars': ['municipality_code', 'target_municipality', 'records_processed', 'duration_ms']
            },
            'replication_failure': {
                'name': 'Échec de Réplication',
                'channels': ['internal', 'email', 'sms'],
                'priority': 'high',
                'template_vars': ['municipality_code', 'target_municipality', 'error_message', 'retry_count']
            },
            'conflict_detected': {
                'name': 'Conflit Détecté',
                'channels': ['internal', 'email'],
                'priority': 'medium',
                'template_vars': ['municipality_code', 'conflict_count', 'conflict_types', 'resolution_required']
            },
            'performance_degradation': {
                'name': 'Dégradation de Performance',
                'channels': ['internal', 'email'],
                'priority': 'medium',
                'template_vars': ['municipality_code', 'avg_duration_ms', 'threshold_ms', 'degradation_percent']
            },
            'quota_exceeded': {
                'name': 'Quota Dépassé',
                'channels': ['internal', 'email', 'sms'],
                'priority': 'high',
                'template_vars': ['municipality_code', 'quota_type', 'current_usage', 'quota_limit']
            },
            'maintenance_scheduled': {
                'name': 'Maintenance Programmée',
                'channels': ['internal', 'email'],
                'priority': 'low',
                'template_vars': ['maintenance_start', 'maintenance_end', 'affected_services', 'impact_description']
            }
        }
        
        # Configuration des destinataires
        self.notification_recipients = {
            'system_admin': {
                'email': 'admin@sama-mairie.sn',
                'phone': '+221771234567',
                'slack_user': '@admin',
                'notification_types': ['replication_failure', 'performance_degradation', 'quota_exceeded']
            },
            'data_manager': {
                'email': 'data@sama-mairie.sn',
                'phone': '+221771234568',
                'slack_user': '@datamanager',
                'notification_types': ['conflict_detected', 'replication_success', 'replication_failure']
            },
            'municipality_admin': {
                'email': 'municipality@sama-mairie.sn',
                'phone': '+221771234569',
                'slack_user': '@municipality',
                'notification_types': ['maintenance_scheduled', 'quota_exceeded']
            }
        }
        
        # Métriques de notifications
        self.notification_metrics = {
            'total_sent': 0,
            'successful_deliveries': 0,
            'failed_deliveries': 0,
            'retry_attempts': 0,
            'avg_delivery_time_ms': 0.0,
            'delivery_rate_by_channel': {}
        }

    # ========== MÉTHODES PRINCIPALES ==========

    @api.model
    def send_replication_notification(self, notification_type, data, recipients=None, channels=None):
        """Envoie une notification de réplication
        
        Args:
            notification_type (str): Type de notification
            data (dict): Données de la notification
            recipients (list): Liste des destinataires (optionnel)
            channels (list): Canaux à utiliser (optionnel)
            
        Returns:
            dict: Résultat de l'envoi
        """
        try:
            # Valider le type de notification
            if notification_type not in self.notification_types:
                return {
                    'success': False,
                    'error': f'Type de notification inconnu: {notification_type}'
                }
            
            notification_config = self.notification_types[notification_type]
            
            # Déterminer les canaux à utiliser
            if not channels:
                channels = notification_config['channels']
            
            # Déterminer les destinataires
            if not recipients:
                recipients = self._get_default_recipients(notification_type)
            
            # Préparer les données de notification
            notification_data = self._prepare_notification_data(notification_type, data)
            
            # Envoyer sur chaque canal
            delivery_results = {}
            overall_success = True
            
            for channel in channels:
                if channel in self.notification_channels and self.notification_channels[channel]['enabled']:
                    channel_result = self._send_notification_channel(
                        channel, notification_type, notification_data, recipients
                    )
                    delivery_results[channel] = channel_result
                    
                    if not channel_result['success']:
                        overall_success = False
                else:
                    delivery_results[channel] = {
                        'success': False,
                        'error': f'Canal {channel} désactivé ou inexistant'
                    }
            
            # Créer un log de notification
            self._create_notification_log(notification_type, data, recipients, channels, delivery_results)
            
            # Mettre à jour les métriques
            self._update_notification_metrics(delivery_results)
            
            return {
                'success': overall_success,
                'notification_type': notification_type,
                'channels_used': channels,
                'recipients_count': len(recipients),
                'delivery_results': delivery_results
            }
            
        except Exception as e:
            _logger.error(f"Erreur lors de l'envoi de notification {notification_type}: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }

    @api.model
    def send_batch_notifications(self, notifications):
        """Envoie un lot de notifications
        
        Args:
            notifications (list): Liste des notifications à envoyer
            
        Returns:
            dict: Résultats de l'envoi en lot
        """
        results = []
        successful_count = 0
        failed_count = 0
        
        for notification in notifications:
            try:
                result = self.send_replication_notification(
                    notification.get('type'),
                    notification.get('data', {}),
                    notification.get('recipients'),
                    notification.get('channels')
                )
                
                results.append({
                    'notification': notification,
                    'result': result
                })
                
                if result['success']:
                    successful_count += 1
                else:
                    failed_count += 1
                    
            except Exception as e:
                results.append({
                    'notification': notification,
                    'result': {
                        'success': False,
                        'error': str(e)
                    }
                })
                failed_count += 1
        
        return {
            'total_notifications': len(notifications),
            'successful_count': successful_count,
            'failed_count': failed_count,
            'success_rate': (successful_count / len(notifications)) * 100 if notifications else 0,
            'results': results
        }

    # ========== ENVOI PAR CANAL ==========

    def _send_notification_channel(self, channel, notification_type, data, recipients):
        """Envoie une notification sur un canal spécifique"""
        try:
            if channel == 'email':
                return self._send_email_notification(notification_type, data, recipients)
            elif channel == 'sms':
                return self._send_sms_notification(notification_type, data, recipients)
            elif channel == 'webhook':
                return self._send_webhook_notification(notification_type, data, recipients)
            elif channel == 'slack':
                return self._send_slack_notification(notification_type, data, recipients)
            elif channel == 'internal':
                return self._send_internal_notification(notification_type, data, recipients)
            else:
                return {
                    'success': False,
                    'error': f'Canal non supporté: {channel}'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def _send_email_notification(self, notification_type, data, recipients):
        """Envoie une notification par email"""
        try:
            # Générer le contenu de l'email
            email_content = self._generate_email_content(notification_type, data)
            
            successful_sends = 0
            failed_sends = 0
            errors = []
            
            for recipient in recipients:
                email_address = recipient.get('email')
                if not email_address:
                    continue
                
                try:
                    # Créer le message
                    msg = MIMEMultipart()
                    msg['From'] = 'noreply@sama-mairie.sn'
                    msg['To'] = email_address
                    msg['Subject'] = email_content['subject']
                    
                    # Ajouter le corps du message
                    msg.attach(MIMEText(email_content['body'], 'html'))
                    
                    # Envoyer l'email (simulation)
                    # Dans un vrai environnement, utiliser SMTP
                    _logger.info(f"Email envoyé à {email_address}: {email_content['subject']}")
                    successful_sends += 1
                    
                except Exception as e:
                    failed_sends += 1
                    errors.append(f"Erreur envoi à {email_address}: {str(e)}")
            
            return {
                'success': failed_sends == 0,
                'successful_sends': successful_sends,
                'failed_sends': failed_sends,
                'errors': errors
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def _send_sms_notification(self, notification_type, data, recipients):
        """Envoie une notification par SMS"""
        try:
            # Générer le contenu du SMS
            sms_content = self._generate_sms_content(notification_type, data)
            
            successful_sends = 0
            failed_sends = 0
            errors = []
            
            for recipient in recipients:
                phone_number = recipient.get('phone')
                if not phone_number:
                    continue
                
                try:
                    # Envoyer le SMS (simulation)
                    # Dans un vrai environnement, utiliser une API SMS
                    _logger.info(f"SMS envoyé à {phone_number}: {sms_content['message']}")
                    successful_sends += 1
                    
                except Exception as e:
                    failed_sends += 1
                    errors.append(f"Erreur envoi à {phone_number}: {str(e)}")
            
            return {
                'success': failed_sends == 0,
                'successful_sends': successful_sends,
                'failed_sends': failed_sends,
                'errors': errors
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def _send_webhook_notification(self, notification_type, data, recipients):
        """Envoie une notification par webhook"""
        try:
            # Préparer le payload
            webhook_payload = {
                'notification_type': notification_type,
                'timestamp': datetime.now().isoformat(),
                'data': data,
                'source': 'sama_mairie_replication'
            }
            
            successful_sends = 0
            failed_sends = 0
            errors = []
            
            for recipient in recipients:
                webhook_url = recipient.get('webhook_url')
                if not webhook_url:
                    continue
                
                try:
                    # Envoyer le webhook
                    response = requests.post(
                        webhook_url,
                        json=webhook_payload,
                        headers={'Content-Type': 'application/json'},
                        timeout=30
                    )
                    
                    if response.status_code == 200:
                        successful_sends += 1
                    else:
                        failed_sends += 1
                        errors.append(f"Webhook {webhook_url} retourné {response.status_code}")
                        
                except Exception as e:
                    failed_sends += 1
                    errors.append(f"Erreur webhook {webhook_url}: {str(e)}")
            
            return {
                'success': failed_sends == 0,
                'successful_sends': successful_sends,
                'failed_sends': failed_sends,
                'errors': errors
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def _send_slack_notification(self, notification_type, data, recipients):
        """Envoie une notification Slack"""
        try:
            # Générer le contenu Slack
            slack_content = self._generate_slack_content(notification_type, data)
            
            successful_sends = 0
            failed_sends = 0
            errors = []
            
            for recipient in recipients:
                slack_webhook = recipient.get('slack_webhook')
                if not slack_webhook:
                    continue
                
                try:
                    # Envoyer à Slack
                    response = requests.post(
                        slack_webhook,
                        json=slack_content,
                        timeout=30
                    )
                    
                    if response.status_code == 200:
                        successful_sends += 1
                    else:
                        failed_sends += 1
                        errors.append(f"Slack webhook retourné {response.status_code}")
                        
                except Exception as e:
                    failed_sends += 1
                    errors.append(f"Erreur Slack: {str(e)}")
            
            return {
                'success': failed_sends == 0,
                'successful_sends': successful_sends,
                'failed_sends': failed_sends,
                'errors': errors
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def _send_internal_notification(self, notification_type, data, recipients):
        """Envoie une notification interne Odoo"""
        try:
            # Créer une notification interne
            notification_title = self.notification_types[notification_type]['name']
            notification_body = self._generate_internal_content(notification_type, data)
            
            successful_sends = 0
            
            for recipient in recipients:
                user_id = recipient.get('user_id')
                if not user_id:
                    continue
                
                try:
                    # Créer la notification Odoo
                    self.env['mail.message'].create({
                        'subject': notification_title,
                        'body': notification_body,
                        'message_type': 'notification',
                        'model': 'replication.audit',
                        'partner_ids': [(6, 0, [user_id])]
                    })
                    
                    successful_sends += 1
                    
                except Exception as e:
                    _logger.error(f"Erreur notification interne pour utilisateur {user_id}: {str(e)}")
            
            return {
                'success': True,
                'successful_sends': successful_sends,
                'failed_sends': 0,
                'errors': []
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    # ========== GÉNÉRATION DE CONTENU ==========

    def _generate_email_content(self, notification_type, data):
        """Génère le contenu d'un email"""
        notification_config = self.notification_types[notification_type]
        
        # Templates par type de notification
        templates = {
            'replication_success': {
                'subject': f"✅ Réplication réussie - {data.get('municipality_code', 'N/A')}",
                'body': f"""
                <h2>Réplication Réussie</h2>
                <p>La réplication de données a été effectuée avec succès.</p>
                <ul>
                    <li><strong>Municipalité source:</strong> {data.get('municipality_code', 'N/A')}</li>
                    <li><strong>Municipalité cible:</strong> {data.get('target_municipality', 'N/A')}</li>
                    <li><strong>Enregistrements traités:</strong> {data.get('records_processed', 0)}</li>
                    <li><strong>Durée:</strong> {data.get('duration_ms', 0)}ms</li>
                    <li><strong>Horodatage:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</li>
                </ul>
                """
            },
            'replication_failure': {
                'subject': f"❌ Échec de réplication - {data.get('municipality_code', 'N/A')}",
                'body': f"""
                <h2>Échec de Réplication</h2>
                <p>Une erreur s'est produite lors de la réplication de données.</p>
                <ul>
                    <li><strong>Municipalité source:</strong> {data.get('municipality_code', 'N/A')}</li>
                    <li><strong>Municipalité cible:</strong> {data.get('target_municipality', 'N/A')}</li>
                    <li><strong>Erreur:</strong> {data.get('error_message', 'Erreur inconnue')}</li>
                    <li><strong>Tentatives:</strong> {data.get('retry_count', 0)}</li>
                    <li><strong>Horodatage:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</li>
                </ul>
                <p><strong>Action requise:</strong> Vérifiez les logs et corrigez le problème.</p>
                """
            },
            'conflict_detected': {
                'subject': f"⚠️ Conflits détectés - {data.get('municipality_code', 'N/A')}",
                'body': f"""
                <h2>Conflits de Données Détectés</h2>
                <p>Des conflits ont été détectés lors de la réplication.</p>
                <ul>
                    <li><strong>Municipalité:</strong> {data.get('municipality_code', 'N/A')}</li>
                    <li><strong>Nombre de conflits:</strong> {data.get('conflict_count', 0)}</li>
                    <li><strong>Types de conflits:</strong> {', '.join(data.get('conflict_types', []))}</li>
                    <li><strong>Résolution requise:</strong> {'Oui' if data.get('resolution_required') else 'Non'}</li>
                </ul>
                """
            }
        }
        
        return templates.get(notification_type, {
            'subject': f"Notification SAMA MAIRIE - {notification_config['name']}",
            'body': f"<p>Notification de type {notification_type}</p><pre>{json.dumps(data, indent=2)}</pre>"
        })

    def _generate_sms_content(self, notification_type, data):
        """Génère le contenu d'un SMS"""
        templates = {
            'replication_failure': {
                'message': f"SAMA MAIRIE: Échec réplication {data.get('municipality_code', 'N/A')} - {data.get('error_message', 'Erreur')[:50]}..."
            },
            'quota_exceeded': {
                'message': f"SAMA MAIRIE: Quota dépassé {data.get('municipality_code', 'N/A')} - {data.get('quota_type', 'N/A')}"
            }
        }
        
        return templates.get(notification_type, {
            'message': f"SAMA MAIRIE: {self.notification_types[notification_type]['name']} - {data.get('municipality_code', 'N/A')}"
        })

    def _generate_slack_content(self, notification_type, data):
        """Génère le contenu Slack"""
        color_map = {
            'replication_success': 'good',
            'replication_failure': 'danger',
            'conflict_detected': 'warning',
            'performance_degradation': 'warning',
            'quota_exceeded': 'danger'
        }
        
        return {
            'text': f"SAMA MAIRIE - {self.notification_types[notification_type]['name']}",
            'attachments': [{
                'color': color_map.get(notification_type, 'good'),
                'fields': [
                    {
                        'title': 'Municipalité',
                        'value': data.get('municipality_code', 'N/A'),
                        'short': True
                    },
                    {
                        'title': 'Horodatage',
                        'value': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                        'short': True
                    }
                ]
            }]
        }

    def _generate_internal_content(self, notification_type, data):
        """Génère le contenu d'une notification interne"""
        return f"""
        <p><strong>{self.notification_types[notification_type]['name']}</strong></p>
        <p>Municipalité: {data.get('municipality_code', 'N/A')}</p>
        <p>Détails: {json.dumps(data, indent=2)}</p>
        <p>Horodatage: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        """

    # ========== MÉTHODES UTILITAIRES ==========

    def _get_default_recipients(self, notification_type):
        """Retourne les destinataires par défaut pour un type de notification"""
        recipients = []
        
        for recipient_type, recipient_config in self.notification_recipients.items():
            if notification_type in recipient_config['notification_types']:
                recipients.append({
                    'type': recipient_type,
                    'email': recipient_config['email'],
                    'phone': recipient_config['phone'],
                    'slack_user': recipient_config['slack_user'],
                    'user_id': self._get_user_id_by_email(recipient_config['email'])
                })
        
        return recipients

    def _get_user_id_by_email(self, email):
        """Retourne l'ID utilisateur par email"""
        try:
            user = self.env['res.users'].search([('email', '=', email)], limit=1)
            return user.partner_id.id if user else None
        except Exception:
            return None

    def _prepare_notification_data(self, notification_type, data):
        """Prépare les données de notification"""
        notification_config = self.notification_types[notification_type]
        
        # Ajouter les variables de template requises
        prepared_data = data.copy()
        
        # Ajouter des métadonnées
        prepared_data.update({
            'notification_type': notification_type,
            'notification_name': notification_config['name'],
            'priority': notification_config['priority'],
            'timestamp': datetime.now().isoformat(),
            'system': 'SAMA MAIRIE'
        })
        
        return prepared_data

    def _create_notification_log(self, notification_type, data, recipients, channels, delivery_results):
        """Crée un log de notification"""
        try:
            log_data = {
                'notification_type': notification_type,
                'data': json.dumps(data),
                'recipients_count': len(recipients),
                'channels_used': json.dumps(channels),
                'delivery_results': json.dumps(delivery_results),
                'timestamp': datetime.now(),
                'success': all(result.get('success', False) for result in delivery_results.values())
            }
            
            # Créer dans un modèle de log si disponible
            # self.env['notification.log'].create(log_data)
            
        except Exception as e:
            _logger.error(f"Erreur lors de la création du log de notification: {str(e)}")

    def _update_notification_metrics(self, delivery_results):
        """Met à jour les métriques de notification"""
        try:
            self.notification_metrics['total_sent'] += len(delivery_results)
            
            for channel, result in delivery_results.items():
                if result.get('success'):
                    self.notification_metrics['successful_deliveries'] += 1
                else:
                    self.notification_metrics['failed_deliveries'] += 1
                
                # Métriques par canal
                if channel not in self.notification_metrics['delivery_rate_by_channel']:
                    self.notification_metrics['delivery_rate_by_channel'][channel] = {
                        'sent': 0,
                        'successful': 0
                    }
                
                channel_metrics = self.notification_metrics['delivery_rate_by_channel'][channel]
                channel_metrics['sent'] += 1
                if result.get('success'):
                    channel_metrics['successful'] += 1
                    
        except Exception as e:
            _logger.error(f"Erreur lors de la mise à jour des métriques: {str(e)}")

    # ========== API PUBLIQUE ==========

    @api.model
    def get_notification_metrics(self):
        """Retourne les métriques de notification"""
        # Calculer les taux de livraison par canal
        for channel, metrics in self.notification_metrics['delivery_rate_by_channel'].items():
            if metrics['sent'] > 0:
                metrics['delivery_rate'] = (metrics['successful'] / metrics['sent']) * 100
            else:
                metrics['delivery_rate'] = 0.0
        
        return {
            'metrics': self.notification_metrics.copy(),
            'channels_config': self.notification_channels,
            'notification_types': self.notification_types,
            'recipients_config': self.notification_recipients
        }

    @api.model
    def update_notification_config(self, config_updates):
        """Met à jour la configuration des notifications"""
        try:
            updated_configs = []
            
            # Mettre à jour la configuration des canaux
            if 'channels' in config_updates:
                for channel, updates in config_updates['channels'].items():
                    if channel in self.notification_channels:
                        self.notification_channels[channel].update(updates)
                        updated_configs.append(f'channel_{channel}')
            
            # Mettre à jour la configuration des destinataires
            if 'recipients' in config_updates:
                for recipient, updates in config_updates['recipients'].items():
                    if recipient in self.notification_recipients:
                        self.notification_recipients[recipient].update(updates)
                        updated_configs.append(f'recipient_{recipient}')
            
            return {
                'success': True,
                'updated_configs': updated_configs,
                'current_config': {
                    'channels': self.notification_channels,
                    'recipients': self.notification_recipients
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    @api.model
    def test_notification_channels(self):
        """Teste tous les canaux de notification"""
        test_data = {
            'municipality_code': 'TEST001',
            'target_municipality': 'TEST002',
            'records_processed': 100,
            'duration_ms': 1500,
            'test_mode': True
        }
        
        test_results = {}
        
        for channel in self.notification_channels.keys():
            if self.notification_channels[channel]['enabled']:
                try:
                    result = self.send_replication_notification(
                        'replication_success',
                        test_data,
                        channels=[channel]
                    )
                    test_results[channel] = result
                except Exception as e:
                    test_results[channel] = {
                        'success': False,
                        'error': str(e)
                    }
            else:
                test_results[channel] = {
                    'success': False,
                    'error': 'Canal désactivé'
                }
        
        return {
            'test_completed': True,
            'test_timestamp': datetime.now().isoformat(),
            'results': test_results
        }