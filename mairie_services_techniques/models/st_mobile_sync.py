# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import datetime, timedelta
import json
import logging

_logger = logging.getLogger(__name__)

class StMobileDevice(models.Model):
    """Modèle pour la gestion des appareils mobiles"""
    
    _name = 'st.mobile.device'
    _description = 'Appareil Mobile Services Techniques'
    _order = 'last_activity desc'
    
    # ===== IDENTIFICATION =====
    device_id = fields.Char(
        'ID Appareil',
        required=True,
        help="Identifiant unique de l'appareil"
    )
    
    user_id = fields.Many2one(
        'res.users',
        'Utilisateur',
        required=True,
        ondelete='cascade'
    )
    
    device_name = fields.Char(
        'Nom Appareil',
        help="Nom convivial de l'appareil"
    )
    
    # ===== INFORMATIONS APPAREIL =====
    device_info = fields.Text(
        'Informations Appareil',
        help="Informations techniques de l'appareil (JSON)"
    )
    
    platform = fields.Selection([
        ('android', 'Android'),
        ('ios', 'iOS'),
        ('web', 'Web Mobile'),
        ('other', 'Autre')
    ], string='Plateforme')
    
    app_version = fields.Char(
        'Version Application',
        help="Version de l'application mobile"
    )
    
    os_version = fields.Char(
        'Version OS',
        help="Version du système d'exploitation"
    )
    
    # ===== STATUT ET ACTIVITÉ =====
    active = fields.Boolean(
        'Actif',
        default=True
    )
    
    first_connection = fields.Datetime(
        'Première Connexion',
        default=fields.Datetime.now
    )
    
    last_activity = fields.Datetime(
        'Dernière Activité',
        default=fields.Datetime.now
    )
    
    last_sync = fields.Datetime(
        'Dernière Synchronisation'
    )
    
    is_online = fields.Boolean(
        'En Ligne',
        compute='_compute_is_online',
        help="Appareil considéré en ligne si activité < 5 minutes"
    )
    
    # ===== SYNCHRONISATION =====
    sync_enabled = fields.Boolean(
        'Synchronisation Activée',
        default=True
    )
    
    auto_sync_interval = fields.Integer(
        'Intervalle Auto-Sync (minutes)',
        default=15,
        help="Intervalle de synchronisation automatique"
    )
    
    offline_mode_enabled = fields.Boolean(
        'Mode Hors-Ligne Activé',
        default=True
    )
    
    last_offline_sync = fields.Datetime(
        'Dernière Sync Hors-Ligne'
    )
    
    # ===== LOCALISATION =====
    location_enabled = fields.Boolean(
        'Localisation Activée',
        default=False
    )
    
    last_known_location = fields.Char(
        'Dernière Position Connue',
        help="Dernières coordonnées GPS connues"
    )
    
    location_accuracy = fields.Float(
        'Précision Localisation (m)',
        help="Précision de la localisation en mètres"
    )
    
    location_timestamp = fields.Datetime(
        'Timestamp Localisation'
    )
    
    # ===== NOTIFICATIONS =====
    push_notifications_enabled = fields.Boolean(
        'Notifications Push Activées',
        default=True
    )
    
    push_token = fields.Char(
        'Token Push',
        help="Token pour notifications push"
    )
    
    notification_preferences = fields.Text(
        'Préférences Notifications',
        help="Préférences de notifications (JSON)"
    )
    
    # ===== STATISTIQUES =====
    total_interventions = fields.Integer(
        'Total Interventions',
        compute='_compute_statistics'
    )
    
    interventions_completed = fields.Integer(
        'Interventions Terminées',
        compute='_compute_statistics'
    )
    
    total_sync_sessions = fields.Integer(
        'Sessions Synchronisation',
        compute='_compute_sync_statistics'
    )
    
    total_offline_time = fields.Float(
        'Temps Hors-Ligne Total (heures)',
        compute='_compute_offline_statistics'
    )
    
    # ===== MÉTHODES CALCULÉES =====
    
    @api.depends('last_activity')
    def _compute_is_online(self):
        """Calcul statut en ligne"""
        for device in self:
            if device.last_activity:
                time_diff = fields.Datetime.now() - device.last_activity
                device.is_online = time_diff.total_seconds() < 300  # 5 minutes
            else:
                device.is_online = False
    
    @api.depends('user_id')
    def _compute_statistics(self):
        """Calcul statistiques interventions"""
        for device in self:
            if device.user_id and device.user_id.employee_id:
                # Interventions assignées à l'agent
                interventions = self.env['st.intervention'].search([
                    ('agents_ids', 'in', [device.user_id.employee_id.id])
                ])
                
                device.total_interventions = len(interventions)
                device.interventions_completed = len(interventions.filtered(
                    lambda i: i.state == 'terminee'
                ))
            else:
                device.total_interventions = 0
                device.interventions_completed = 0
    
    @api.depends('user_id')
    def _compute_sync_statistics(self):
        """Calcul statistiques synchronisation"""
        for device in self:
            sync_activities = self.env['st.mobile.activity'].search([
                ('device_id', '=', device.device_id),
                ('activity_type', 'in', ['sync_download', 'sync_upload'])
            ])
            device.total_sync_sessions = len(sync_activities)
    
    @api.depends('user_id')
    def _compute_offline_statistics(self):
        """Calcul statistiques hors-ligne"""
        for device in self:
            offline_activities = self.env['st.mobile.activity'].search([
                ('device_id', '=', device.device_id),
                ('activity_type', 'like', 'offline_%')
            ])
            
            # Estimation temps hors-ligne basée sur activités
            total_offline_hours = 0
            for activity in offline_activities:
                # Logique d'estimation à améliorer
                total_offline_hours += 0.5  # 30 minutes par activité offline
            
            device.total_offline_time = total_offline_hours
    
    # ===== MÉTHODES MÉTIER =====
    
    def update_location(self, latitude, longitude, accuracy=None):
        """Mise à jour localisation appareil"""
        self.ensure_one()
        
        if not self.location_enabled:
            return False
        
        self.write({
            'last_known_location': f"{latitude},{longitude}",
            'location_accuracy': accuracy or 0,
            'location_timestamp': fields.Datetime.now(),
            'last_activity': fields.Datetime.now()
        })
        
        # Log activité localisation
        self.env['st.mobile.activity'].sudo().create({
            'user_id': self.user_id.id,
            'device_id': self.device_id,
            'activity_type': 'location_update',
            'location_gps': f"{latitude},{longitude}",
            'data_json': json.dumps({
                'accuracy': accuracy,
                'timestamp': fields.Datetime.now().isoformat()
            }),
            'timestamp': fields.Datetime.now()
        })
        
        return True
    
    def send_push_notification(self, title, message, data=None):
        """Envoi notification push"""
        self.ensure_one()
        
        if not self.push_notifications_enabled or not self.push_token:
            return False
        
        try:
            # Création notification
            notification = self.env['st.mobile.notification'].create({
                'device_id': self.id,
                'title': title,
                'message': message,
                'data_json': json.dumps(data or {}),
                'status': 'pending'
            })
            
            # Envoi via service push (à implémenter selon plateforme)
            success = self._send_push_notification_service(title, message, data)
            
            notification.write({
                'status': 'sent' if success else 'failed',
                'sent_date': fields.Datetime.now() if success else None
            })
            
            return success
            
        except Exception as e:
            _logger.error(f"Erreur envoi notification push: {e}")
            return False
    
    def _send_push_notification_service(self, title, message, data):
        """Service d'envoi notification push (à implémenter)"""
        # Implémentation selon plateforme (FCM, APNS, etc.)
        _logger.info(f"Push notification: {title} - {message}")
        return True
    
    def sync_offline_data(self, offline_data):
        """Synchronisation données hors-ligne"""
        self.ensure_one()
        
        try:
            sync_result = {
                'success': True,
                'processed': 0,
                'errors': 0,
                'conflicts': []
            }
            
            # Traitement des données offline
            for data_item in offline_data:
                try:
                    # Logique de synchronisation selon type de données
                    self._process_offline_item(data_item)
                    sync_result['processed'] += 1
                    
                except Exception as e:
                    sync_result['errors'] += 1
                    _logger.error(f"Erreur sync item: {e}")
            
            # Mise à jour timestamp sync
            self.write({
                'last_sync': fields.Datetime.now(),
                'last_offline_sync': fields.Datetime.now()
            })
            
            # Log session sync
            self.env['st.mobile.activity'].sudo().create({
                'user_id': self.user_id.id,
                'device_id': self.device_id,
                'activity_type': 'sync_upload',
                'data_json': json.dumps(sync_result),
                'timestamp': fields.Datetime.now()
            })
            
            return sync_result
            
        except Exception as e:
            _logger.error(f"Erreur sync_offline_data: {e}")
            return {'success': False, 'error': str(e)}
    
    def _process_offline_item(self, data_item):
        """Traitement item de données offline"""
        item_type = data_item.get('type')
        
        if item_type == 'intervention_update':
            intervention_id = data_item.get('intervention_id')
            update_data = data_item.get('data')
            
            intervention = self.env['st.intervention'].browse(intervention_id)
            if intervention.exists():
                intervention.write(update_data)
        
        elif item_type == 'photo_upload':
            # Traitement upload photos
            pass
        
        elif item_type == 'location_track':
            # Traitement tracking localisation
            pass
    
    def get_sync_data(self, last_sync_timestamp=None):
        """Récupération données pour synchronisation"""
        self.ensure_one()
        
        # Données utilisateur
        sync_data = {
            'user_profile': {
                'id': self.user_id.id,
                'name': self.user_id.name,
                'employee_id': self.user_id.employee_id.id if self.user_id.employee_id else None
            },
            'device_config': {
                'sync_interval': self.auto_sync_interval,
                'offline_enabled': self.offline_mode_enabled,
                'location_enabled': self.location_enabled
            }
        }
        
        # Interventions assignées
        domain = [
            ('agents_ids', 'in', [self.user_id.employee_id.id]),
            ('state', 'in', ['planifie', 'en_cours'])
        ]
        
        if last_sync_timestamp:
            try:
                last_sync_dt = datetime.fromisoformat(last_sync_timestamp)
                domain.append(('write_date', '>=', last_sync_dt))
            except:
                pass
        
        interventions = self.env['st.intervention'].search(domain)
        
        sync_data['interventions'] = []
        for intervention in interventions:
            sync_data['interventions'].append({
                'id': intervention.id,
                'reference': intervention.reference,
                'name': intervention.name,
                'state': intervention.state,
                'priority': intervention.priorite_municipale,
                'location': {
                    'address': intervention.adresse_intervention,
                    'coordinates': intervention.coordonnees_gps
                },
                'last_modified': intervention.write_date.isoformat() if intervention.write_date else None
            })
        
        return sync_data
    
    # ===== MÉTHODES D'ACTION =====
    
    def action_reset_sync(self):
        """Reset synchronisation appareil"""
        self.ensure_one()
        
        self.write({
            'last_sync': None,
            'last_offline_sync': None
        })
        
        # Suppression activités sync anciennes
        old_activities = self.env['st.mobile.activity'].search([
            ('device_id', '=', self.device_id),
            ('activity_type', 'in', ['sync_download', 'sync_upload']),
            ('timestamp', '<', fields.Datetime.now() - timedelta(days=30))
        ])
        old_activities.unlink()
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Synchronisation Reset'),
                'message': _('La synchronisation a été réinitialisée.'),
                'type': 'success'
            }
        }
    
    def action_send_test_notification(self):
        """Envoi notification test"""
        self.ensure_one()
        
        success = self.send_push_notification(
            'Test Notification',
            'Ceci est une notification de test depuis SAMA MAIRIE',
            {'type': 'test', 'timestamp': fields.Datetime.now().isoformat()}
        )
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Notification Test'),
                'message': _('Notification envoyée avec succès') if success else _('Erreur envoi notification'),
                'type': 'success' if success else 'danger'
            }
        }
    
    # ===== CONTRAINTES =====
    
    @api.constrains('device_id', 'user_id')
    def _check_device_unique(self):
        """Vérifier unicité device_id par utilisateur"""
        for device in self:
            existing = self.search([
                ('device_id', '=', device.device_id),
                ('user_id', '=', device.user_id.id),
                ('id', '!=', device.id)
            ])
            if existing:
                raise ValidationError(_("Un appareil avec cet ID existe déjà pour cet utilisateur."))


class StMobileActivity(models.Model):
    """Modèle pour le tracking des activités mobiles"""
    
    _name = 'st.mobile.activity'
    _description = 'Activité Mobile'
    _order = 'timestamp desc'
    
    # ===== IDENTIFICATION =====
    user_id = fields.Many2one(
        'res.users',
        'Utilisateur',
        required=True,
        ondelete='cascade'
    )
    
    device_id = fields.Char(
        'ID Appareil',
        required=True
    )
    
    intervention_id = fields.Many2one(
        'st.intervention',
        'Intervention',
        ondelete='cascade'
    )
    
    # ===== ACTIVITÉ =====
    activity_type = fields.Selection([
        ('login', 'Connexion'),
        ('logout', 'Déconnexion'),
        ('sync_download', 'Téléchargement Sync'),
        ('sync_upload', 'Upload Sync'),
        ('location_update', 'Mise à jour Position'),
        ('start_intervention', 'Début Intervention'),
        ('update_progress', 'Mise à jour Progression'),
        ('complete_intervention', 'Fin Intervention'),
        ('photo_upload', 'Upload Photo'),
        ('emergency_report', 'Signalement Urgence'),
        ('offline_work', 'Travail Hors-ligne'),
        ('offline_sync_download', 'Sync Offline Download'),
        ('offline_sync_upload', 'Sync Offline Upload'),
        ('other', 'Autre')
    ], string='Type Activité', required=True)
    
    timestamp = fields.Datetime(
        'Timestamp',
        required=True,
        default=fields.Datetime.now
    )
    
    # ===== DONNÉES =====
    location_gps = fields.Char(
        'Position GPS',
        help="Coordonnées GPS au moment de l'activité"
    )
    
    data_json = fields.Text(
        'Données JSON',
        help="Données additionnelles de l'activité"
    )
    
    duration_seconds = fields.Integer(
        'Durée (secondes)',
        help="Durée de l'activité si applicable"
    )
    
    # ===== STATUT =====
    status = fields.Selection([
        ('success', 'Succès'),
        ('error', 'Erreur'),
        ('pending', 'En Attente'),
        ('cancelled', 'Annulé')
    ], string='Statut', default='success')
    
    error_message = fields.Text(
        'Message Erreur'
    )
    
    # ===== MÉTHODES MÉTIER =====
    
    @api.model
    def log_activity(self, user_id, device_id, activity_type, **kwargs):
        """Log d'activité mobile"""
        
        activity_data = {
            'user_id': user_id,
            'device_id': device_id,
            'activity_type': activity_type,
            'timestamp': fields.Datetime.now()
        }
        
        # Données optionnelles
        if kwargs.get('intervention_id'):
            activity_data['intervention_id'] = kwargs['intervention_id']
        
        if kwargs.get('location_gps'):
            activity_data['location_gps'] = kwargs['location_gps']
        
        if kwargs.get('data'):
            activity_data['data_json'] = json.dumps(kwargs['data'], default=str)
        
        if kwargs.get('duration'):
            activity_data['duration_seconds'] = kwargs['duration']
        
        if kwargs.get('status'):
            activity_data['status'] = kwargs['status']
        
        if kwargs.get('error'):
            activity_data['error_message'] = kwargs['error']
        
        return self.create(activity_data)
    
    @api.model
    def get_user_activity_stats(self, user_id, days=30):
        """Statistiques d'activité utilisateur"""
        
        date_from = fields.Datetime.now() - timedelta(days=days)
        
        activities = self.search([
            ('user_id', '=', user_id),
            ('timestamp', '>=', date_from)
        ])
        
        stats = {
            'total_activities': len(activities),
            'by_type': {},
            'by_day': {},
            'interventions_worked': len(activities.mapped('intervention_id')),
            'total_duration': sum(activities.mapped('duration_seconds')),
            'success_rate': 0
        }
        
        # Répartition par type
        for activity_type in activities.mapped('activity_type'):
            count = len(activities.filtered(lambda a: a.activity_type == activity_type))
            stats['by_type'][activity_type] = count
        
        # Répartition par jour
        for activity in activities:
            day_key = activity.timestamp.strftime('%Y-%m-%d')
            if day_key not in stats['by_day']:
                stats['by_day'][day_key] = 0
            stats['by_day'][day_key] += 1
        
        # Taux de succès
        if activities:
            success_count = len(activities.filtered(lambda a: a.status == 'success'))
            stats['success_rate'] = (success_count / len(activities)) * 100
        
        return stats


class StMobileNotification(models.Model):
    """Modèle pour les notifications push mobiles"""
    
    _name = 'st.mobile.notification'
    _description = 'Notification Mobile'
    _order = 'create_date desc'
    
    # ===== IDENTIFICATION =====
    device_id = fields.Many2one(
        'st.mobile.device',
        'Appareil',
        required=True,
        ondelete='cascade'
    )
    
    user_id = fields.Many2one(
        'res.users',
        'Utilisateur',
        related='device_id.user_id',
        store=True
    )
    
    # ===== CONTENU =====
    title = fields.Char(
        'Titre',
        required=True
    )
    
    message = fields.Text(
        'Message',
        required=True
    )
    
    notification_type = fields.Selection([
        ('info', 'Information'),
        ('warning', 'Avertissement'),
        ('error', 'Erreur'),
        ('success', 'Succès'),
        ('urgent', 'Urgent'),
        ('intervention', 'Intervention'),
        ('sync', 'Synchronisation'),
        ('system', 'Système')
    ], string='Type', default='info')
    
    # ===== DONNÉES =====
    data_json = fields.Text(
        'Données JSON',
        help="Données additionnelles pour l'application"
    )
    
    action_url = fields.Char(
        'URL Action',
        help="URL à ouvrir lors du clic"
    )
    
    # ===== STATUT =====
    status = fields.Selection([
        ('pending', 'En Attente'),
        ('sent', 'Envoyée'),
        ('delivered', 'Délivrée'),
        ('read', 'Lue'),
        ('failed', 'Échec')
    ], string='Statut', default='pending')
    
    sent_date = fields.Datetime(
        'Date Envoi'
    )
    
    delivered_date = fields.Datetime(
        'Date Délivrance'
    )
    
    read_date = fields.Datetime(
        'Date Lecture'
    )
    
    # ===== EXPIRATION =====
    expires_at = fields.Datetime(
        'Expire Le',
        help="Date d'expiration de la notification"
    )
    
    is_expired = fields.Boolean(
        'Expirée',
        compute='_compute_is_expired'
    )
    
    # ===== MÉTHODES CALCULÉES =====
    
    @api.depends('expires_at')
    def _compute_is_expired(self):
        """Calcul expiration notification"""
        for notification in self:
            if notification.expires_at:
                notification.is_expired = fields.Datetime.now() > notification.expires_at
            else:
                notification.is_expired = False
    
    # ===== MÉTHODES MÉTIER =====
    
    def mark_as_delivered(self):
        """Marquer comme délivrée"""
        self.ensure_one()
        self.write({
            'status': 'delivered',
            'delivered_date': fields.Datetime.now()
        })
    
    def mark_as_read(self):
        """Marquer comme lue"""
        self.ensure_one()
        self.write({
            'status': 'read',
            'read_date': fields.Datetime.now()
        })
    
    @api.model
    def send_bulk_notification(self, user_ids, title, message, notification_type='info', data=None):
        """Envoi notification en masse"""
        
        notifications_created = []
        
        for user_id in user_ids:
            devices = self.env['st.mobile.device'].search([
                ('user_id', '=', user_id),
                ('active', '=', True),
                ('push_notifications_enabled', '=', True)
            ])
            
            for device in devices:
                notification = self.create({
                    'device_id': device.id,
                    'title': title,
                    'message': message,
                    'notification_type': notification_type,
                    'data_json': json.dumps(data or {}),
                    'expires_at': fields.Datetime.now() + timedelta(days=7)
                })
                
                # Envoi push
                device.send_push_notification(title, message, data)
                
                notifications_created.append(notification.id)
        
        return notifications_created
    
    @api.model
    def cleanup_old_notifications(self, days=30):
        """Nettoyage anciennes notifications"""
        
        cutoff_date = fields.Datetime.now() - timedelta(days=days)
        
        old_notifications = self.search([
            '|',
            ('create_date', '<', cutoff_date),
            ('is_expired', '=', True)
        ])
        
        count = len(old_notifications)
        old_notifications.unlink()
        
        _logger.info(f"Nettoyage notifications: {count} supprimées")
        return count


class StMobileSyncQueue(models.Model):
    """File d'attente pour synchronisation mobile"""
    
    _name = 'st.mobile.sync.queue'
    _description = 'File Synchronisation Mobile'
    _order = 'priority desc, create_date asc'
    
    # ===== IDENTIFICATION =====
    device_id = fields.Many2one(
        'st.mobile.device',
        'Appareil',
        required=True,
        ondelete='cascade'
    )
    
    user_id = fields.Many2one(
        'res.users',
        'Utilisateur',
        related='device_id.user_id',
        store=True
    )
    
    # ===== DONNÉES SYNC =====
    sync_type = fields.Selection([
        ('full', 'Synchronisation Complète'),
        ('incremental', 'Synchronisation Incrémentale'),
        ('intervention', 'Intervention Spécifique'),
        ('photos', 'Photos Uniquement'),
        ('config', 'Configuration'),
        ('emergency', 'Urgence')
    ], string='Type Sync', required=True)
    
    data_json = fields.Text(
        'Données JSON',
        help="Données à synchroniser"
    )
    
    reference_id = fields.Integer(
        'ID Référence',
        help="ID de l'objet référencé (intervention, etc.)"
    )
    
    reference_model = fields.Char(
        'Modèle Référence',
        help="Modèle de l'objet référencé"
    )
    
    # ===== PRIORITÉ ET STATUT =====
    priority = fields.Selection([
        ('low', 'Basse'),
        ('normal', 'Normale'),
        ('high', 'Haute'),
        ('urgent', 'Urgente')
    ], string='Priorité', default='normal')
    
    status = fields.Selection([
        ('pending', 'En Attente'),
        ('processing', 'En Cours'),
        ('completed', 'Terminée'),
        ('failed', 'Échec'),
        ('cancelled', 'Annulée')
    ], string='Statut', default='pending')
    
    # ===== TRAITEMENT =====
    attempts = fields.Integer(
        'Tentatives',
        default=0
    )
    
    max_attempts = fields.Integer(
        'Tentatives Maximum',
        default=3
    )
    
    last_attempt = fields.Datetime(
        'Dernière Tentative'
    )
    
    next_attempt = fields.Datetime(
        'Prochaine Tentative',
        compute='_compute_next_attempt',
        store=True
    )
    
    error_message = fields.Text(
        'Message Erreur'
    )
    
    # ===== MÉTHODES CALCULÉES =====
    
    @api.depends('attempts', 'last_attempt')
    def _compute_next_attempt(self):
        """Calcul prochaine tentative avec backoff exponentiel"""
        for queue_item in self:
            if queue_item.status == 'failed' and queue_item.attempts < queue_item.max_attempts:
                # Backoff exponentiel: 1min, 5min, 15min
                delay_minutes = [1, 5, 15][min(queue_item.attempts, 2)]
                queue_item.next_attempt = (queue_item.last_attempt or fields.Datetime.now()) + timedelta(minutes=delay_minutes)
            else:
                queue_item.next_attempt = None
    
    # ===== MÉTHODES MÉTIER =====
    
    @api.model
    def add_sync_item(self, device_id, sync_type, data=None, priority='normal', reference_id=None, reference_model=None):
        """Ajout item à la file de sync"""
        
        return self.create({
            'device_id': device_id,
            'sync_type': sync_type,
            'data_json': json.dumps(data or {}),
            'priority': priority,
            'reference_id': reference_id,
            'reference_model': reference_model
        })
    
    def process_sync_item(self):
        """Traitement item de synchronisation"""
        self.ensure_one()
        
        if self.status != 'pending':
            return False
        
        try:
            self.write({
                'status': 'processing',
                'last_attempt': fields.Datetime.now(),
                'attempts': self.attempts + 1
            })
            
            # Traitement selon type
            success = self._process_by_type()
            
            if success:
                self.write({'status': 'completed'})
            else:
                self._handle_sync_failure()
            
            return success
            
        except Exception as e:
            self.write({
                'status': 'failed',
                'error_message': str(e)
            })
            _logger.error(f"Erreur traitement sync: {e}")
            return False
    
    def _process_by_type(self):
        """Traitement selon type de synchronisation"""
        
        if self.sync_type == 'intervention':
            return self._sync_intervention()
        elif self.sync_type == 'photos':
            return self._sync_photos()
        elif self.sync_type == 'config':
            return self._sync_config()
        elif self.sync_type == 'emergency':
            return self._sync_emergency()
        else:
            return self._sync_full()
    
    def _sync_intervention(self):
        """Synchronisation intervention spécifique"""
        try:
            if self.reference_id and self.reference_model == 'st.intervention':
                intervention = self.env['st.intervention'].browse(self.reference_id)
                if intervention.exists():
                    # Logique sync intervention
                    return True
            return False
        except Exception as e:
            _logger.error(f"Erreur sync intervention: {e}")
            return False
    
    def _sync_photos(self):
        """Synchronisation photos"""
        try:
            data = json.loads(self.data_json or '{}')
            # Logique sync photos
            return True
        except Exception as e:
            _logger.error(f"Erreur sync photos: {e}")
            return False
    
    def _sync_config(self):
        """Synchronisation configuration"""
        try:
            # Logique sync config
            return True
        except Exception as e:
            _logger.error(f"Erreur sync config: {e}")
            return False
    
    def _sync_emergency(self):
        """Synchronisation urgence"""
        try:
            # Traitement prioritaire urgence
            return True
        except Exception as e:
            _logger.error(f"Erreur sync urgence: {e}")
            return False
    
    def _sync_full(self):
        """Synchronisation complète"""
        try:
            # Logique sync complète
            return True
        except Exception as e:
            _logger.error(f"Erreur sync complète: {e}")
            return False
    
    def _handle_sync_failure(self):
        """Gestion échec synchronisation"""
        if self.attempts >= self.max_attempts:
            self.write({
                'status': 'failed',
                'error_message': f"Échec après {self.max_attempts} tentatives"
            })
        else:
            self.write({'status': 'pending'})  # Retry
    
    @api.model
    def process_sync_queue(self):
        """Traitement file de synchronisation (appelé par cron)"""
        
        # Items en attente ou à retry
        items_to_process = self.search([
            '|',
            ('status', '=', 'pending'),
            '&',
            ('status', '=', 'failed'),
            ('next_attempt', '<=', fields.Datetime.now())
        ], order='priority desc, create_date asc', limit=50)
        
        processed_count = 0
        
        for item in items_to_process:
            try:
                success = item.process_sync_item()
                if success:
                    processed_count += 1
            except Exception as e:
                _logger.error(f"Erreur traitement queue sync: {e}")
        
        # Nettoyage items anciens terminés
        old_completed = self.search([
            ('status', 'in', ['completed', 'cancelled']),
            ('create_date', '<', fields.Datetime.now() - timedelta(days=7))
        ])
        old_completed.unlink()
        
        return processed_count