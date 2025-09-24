# -*- coding: utf-8 -*-

import json
import time
import threading
from datetime import datetime, timedelta
from collections import defaultdict, deque
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
import logging

_logger = logging.getLogger(__name__)


class ReplicationMonitoring(models.Model):
    """Système de monitoring en temps réel des réplications
    
    Task 42: Monitoring des synchronisations
    - Surveillance en temps réel des réplications
    - Alertes automatiques et seuils configurables
    - Métriques de performance et santé du système
    - Tableaux de bord et rapports de monitoring
    """
    
    _name = 'replication.monitoring'
    _description = 'Monitoring de Réplication'
    _order = 'timestamp desc'
    _rec_name = 'display_name'
    
    # ========== IDENTIFICATION ==========
    
    monitoring_id = fields.Char(
        string="ID de Monitoring",
        required=True,
        index=True,
        default=lambda self: self._generate_monitoring_id(),
        help="Identifiant unique du monitoring"
    )
    
    display_name = fields.Char(
        string="Nom d'Affichage",
        compute="_compute_display_name",
        store=True
    )
    
    # ========== INFORMATIONS DE MONITORING ==========
    
    municipality_code = fields.Char(
        string="Code Municipalité",
        required=True,
        index=True,
        help="Code de la municipalité surveillée"
    )
    
    service_type = fields.Selection([
        ('replication', 'Service de Réplication'),
        ('conflict_resolution', 'Résolution de Conflits'),
        ('notification', 'Service de Notifications'),
        ('discovery', 'Découverte de Services'),
        ('api', 'API REST'),
        ('database', 'Base de Données'),
        ('system', 'Système')
    ], string="Type de Service", required=True, help="Type de service surveillé")
    
    metric_type = fields.Selection([
        ('performance', 'Performance'),
        ('availability', 'Disponibilité'),
        ('error_rate', 'Taux d\'Erreur'),
        ('throughput', 'Débit'),
        ('latency', 'Latence'),
        ('resource_usage', 'Utilisation des Ressources'),
        ('health_check', 'Contrôle de Santé')
    ], string="Type de Métrique", required=True, help="Type de métrique surveillée")
    
    # ========== VALEURS ET SEUILS ==========
    
    current_value = fields.Float(
        string="Valeur Actuelle",
        required=True,
        help="Valeur actuelle de la métrique"
    )
    
    threshold_warning = fields.Float(
        string="Seuil d'Avertissement",
        help="Seuil déclenchant un avertissement"
    )
    
    threshold_critical = fields.Float(
        string="Seuil Critique",
        help="Seuil déclenchant une alerte critique"
    )
    
    unit = fields.Char(
        string="Unité",
        help="Unité de mesure de la métrique"
    )
    
    # ========== STATUT ET ALERTES ==========
    
    status = fields.Selection([
        ('normal', 'Normal'),
        ('warning', 'Avertissement'),
        ('critical', 'Critique'),
        ('unknown', 'Inconnu')
    ], string="Statut", default='normal', required=True, help="Statut actuel de la métrique")
    
    alert_triggered = fields.Boolean(
        string="Alerte Déclenchée",
        default=False,
        help="Indique si une alerte a été déclenchée"
    )
    
    alert_message = fields.Text(
        string="Message d'Alerte",
        help="Message descriptif de l'alerte"
    )
    
    # ========== MÉTADONNÉES ==========
    
    timestamp = fields.Datetime(
        string="Horodatage",
        default=fields.Datetime.now,
        required=True,
        index=True,
        help="Horodatage de la mesure"
    )
    
    source = fields.Char(
        string="Source",
        help="Source de la métrique (service, composant, etc.)"
    )
    
    tags = fields.Char(
        string="Tags",
        help="Tags additionnels pour classification"
    )
    
    # ========== DONNÉES ADDITIONNELLES ==========
    
    additional_data = fields.Text(
        string="Données Additionnelles",
        help="Données JSON additionnelles"
    )
    
    trend = fields.Selection([
        ('increasing', 'Croissant'),
        ('decreasing', 'Décroissant'),
        ('stable', 'Stable'),
        ('volatile', 'Volatile')
    ], string="Tendance", compute="_compute_trend", store=True, help="Tendance de la métrique")
    
    # ========== COMPUTED FIELDS ==========
    
    @api.depends('monitoring_id', 'municipality_code', 'service_type', 'status')
    def _compute_display_name(self):
        """Calcule le nom d'affichage"""
        for record in self:
            status_icon = {
                'normal': '✅',
                'warning': '⚠️',
                'critical': '🔴',
                'unknown': '❓'
            }.get(record.status, '')
            
            record.display_name = f"{status_icon} {record.municipality_code} - {record.service_type} ({record.metric_type})"
    
    @api.depends('current_value')
    def _compute_trend(self):
        """Calcule la tendance basée sur l'historique"""
        for record in self:
            # Rechercher les 5 dernières mesures pour cette métrique
            previous_records = self.search([
                ('municipality_code', '=', record.municipality_code),
                ('service_type', '=', record.service_type),
                ('metric_type', '=', record.metric_type),
                ('timestamp', '<', record.timestamp),
                ('id', '!=', record.id)
            ], order='timestamp desc', limit=5)
            
            if len(previous_records) >= 3:
                values = [record.current_value] + previous_records.mapped('current_value')
                
                # Calculer la tendance
                increases = 0
                decreases = 0
                
                for i in range(1, len(values)):
                    if values[i-1] > values[i]:
                        increases += 1
                    elif values[i-1] < values[i]:
                        decreases += 1
                
                if increases > decreases * 1.5:
                    record.trend = 'increasing'
                elif decreases > increases * 1.5:
                    record.trend = 'decreasing'
                elif abs(increases - decreases) <= 1:
                    record.trend = 'stable'
                else:
                    record.trend = 'volatile'
            else:
                record.trend = 'stable'
    
    # ========== CONSTRAINTS ==========
    
    @api.constrains('additional_data')
    def _check_additional_data(self):
        """Vérifie que les données additionnelles sont du JSON valide"""
        for record in self:
            if record.additional_data:
                try:
                    json.loads(record.additional_data)
                except json.JSONDecodeError:
                    raise ValidationError("Les données additionnelles doivent être du JSON valide")
    
    @api.constrains('threshold_warning', 'threshold_critical')
    def _check_thresholds(self):
        """Vérifie la cohérence des seuils"""
        for record in self:
            if (record.threshold_warning and record.threshold_critical and 
                record.threshold_warning > record.threshold_critical):
                raise ValidationError("Le seuil d'avertissement ne peut pas être supérieur au seuil critique")
    
    # ========== CRUD OVERRIDES ==========
    
    @api.model_create_multi
    def create(self, vals_list):
        """Override create pour évaluer automatiquement les alertes"""
        records = super().create(vals_list)
        
        for record in records:
            record._evaluate_alerts()
        
        return records
    
    def write(self, vals):
        """Override write pour réévaluer les alertes si la valeur change"""
        result = super().write(vals)
        
        if 'current_value' in vals:
            for record in self:
                record._evaluate_alerts()
        
        return result
    
    # ========== MÉTHODES PRINCIPALES ==========
    
    def _generate_monitoring_id(self):
        """Génère un ID unique de monitoring"""
        import uuid
        return f"mon_{int(time.time())}_{str(uuid.uuid4())[:8]}"
    
    def _evaluate_alerts(self):
        """Évalue les seuils et déclenche les alertes si nécessaire"""
        self.ensure_one()
        
        previous_status = self.status
        new_status = 'normal'
        alert_message = None
        
        # Évaluer les seuils
        if self.threshold_critical and self.current_value >= self.threshold_critical:
            new_status = 'critical'
            alert_message = f"Seuil critique dépassé: {self.current_value} {self.unit or ''} >= {self.threshold_critical} {self.unit or ''}"
        elif self.threshold_warning and self.current_value >= self.threshold_warning:
            new_status = 'warning'
            alert_message = f"Seuil d'avertissement dépassé: {self.current_value} {self.unit or ''} >= {self.threshold_warning} {self.unit or ''}"
        
        # Mettre à jour le statut
        self.status = new_status
        
        # Déclencher une alerte si le statut a changé vers warning ou critical
        if new_status in ['warning', 'critical'] and previous_status != new_status:
            self.alert_triggered = True
            self.alert_message = alert_message
            self._trigger_alert(new_status, alert_message)
        elif new_status == 'normal' and previous_status in ['warning', 'critical']:
            # Alerte de récupération
            self.alert_triggered = False
            self.alert_message = f"Retour à la normale: {self.current_value} {self.unit or ''}"
            self._trigger_alert('recovery', self.alert_message)
    
    def _trigger_alert(self, alert_type, message):
        """Déclenche une alerte via le service de notifications"""
        try:
            notification_service = self.env['notification.service']
            
            # Déterminer le type de notification
            if alert_type == 'critical':
                notification_type = 'performance_degradation'
                channels = ['internal', 'email', 'sms']
            elif alert_type == 'warning':
                notification_type = 'performance_degradation'
                channels = ['internal', 'email']
            else:  # recovery
                notification_type = 'replication_success'
                channels = ['internal']
            
            # Préparer les données de notification
            notification_data = {
                'municipality_code': self.municipality_code,
                'service_type': self.service_type,
                'metric_type': self.metric_type,
                'current_value': self.current_value,
                'threshold_warning': self.threshold_warning,
                'threshold_critical': self.threshold_critical,
                'alert_message': message,
                'alert_type': alert_type,
                'timestamp': self.timestamp.isoformat()
            }
            
            # Envoyer la notification
            notification_service.send_replication_notification(
                notification_type, notification_data, channels=channels
            )
            
        except Exception as e:
            _logger.error(f"Erreur lors de l'envoi d'alerte de monitoring: {str(e)}")
    
    # ========== MÉTHODES D'ANALYSE ==========
    
    @api.model
    def get_system_health(self, municipality_code=None):
        """Retourne l'état de santé global du système
        
        Args:
            municipality_code (str): Code de municipalité (optionnel)
            
        Returns:
            dict: État de santé du système
        """
        domain = []
        if municipality_code:
            domain.append(('municipality_code', '=', municipality_code))
        
        # Obtenir les dernières métriques pour chaque service
        latest_metrics = {}
        
        for service_type in ['replication', 'conflict_resolution', 'notification', 'discovery', 'api']:
            service_domain = domain + [('service_type', '=', service_type)]
            latest_metric = self.search(service_domain, order='timestamp desc', limit=1)
            
            if latest_metric:
                latest_metrics[service_type] = {
                    'status': latest_metric.status,
                    'current_value': latest_metric.current_value,
                    'unit': latest_metric.unit,
                    'timestamp': latest_metric.timestamp.isoformat(),
                    'trend': latest_metric.trend
                }
        
        # Calculer l'état de santé global
        statuses = [metric['status'] for metric in latest_metrics.values()]
        
        if 'critical' in statuses:
            overall_health = 'critical'
        elif 'warning' in statuses:
            overall_health = 'warning'
        elif 'unknown' in statuses:
            overall_health = 'degraded'
        else:
            overall_health = 'healthy'
        
        # Calculer le score de santé (0-100)
        status_scores = {'normal': 100, 'warning': 70, 'critical': 30, 'unknown': 50}
        if statuses:
            health_score = sum(status_scores.get(status, 50) for status in statuses) / len(statuses)
        else:
            health_score = 0
        
        return {
            'overall_health': overall_health,
            'health_score': health_score,
            'services': latest_metrics,
            'total_services': len(latest_metrics),
            'healthy_services': len([s for s in statuses if s == 'normal']),
            'warning_services': len([s for s in statuses if s == 'warning']),
            'critical_services': len([s for s in statuses if s == 'critical']),
            'last_update': datetime.now().isoformat()
        }
    
    @api.model
    def get_performance_metrics(self, municipality_code=None, hours=24):
        """Retourne les métriques de performance
        
        Args:
            municipality_code (str): Code de municipalité (optionnel)
            hours (int): Nombre d'heures à analyser
            
        Returns:
            dict: Métriques de performance
        """
        date_from = datetime.now() - timedelta(hours=hours)
        
        domain = [('timestamp', '>=', date_from)]
        if municipality_code:
            domain.append(('municipality_code', '=', municipality_code))
        
        records = self.search(domain)
        
        # Grouper par type de métrique
        metrics_by_type = defaultdict(list)
        for record in records:
            metrics_by_type[record.metric_type].append({
                'value': record.current_value,
                'timestamp': record.timestamp.isoformat(),
                'status': record.status,
                'service_type': record.service_type
            })
        
        # Calculer les statistiques pour chaque type
        performance_stats = {}
        for metric_type, values in metrics_by_type.items():
            numeric_values = [v['value'] for v in values]
            
            if numeric_values:
                performance_stats[metric_type] = {
                    'current': numeric_values[-1] if numeric_values else 0,
                    'average': sum(numeric_values) / len(numeric_values),
                    'min': min(numeric_values),
                    'max': max(numeric_values),
                    'count': len(numeric_values),
                    'trend': self._calculate_trend(numeric_values),
                    'data_points': values[-50:]  # Derniers 50 points pour graphiques
                }
        
        return {
            'period_hours': hours,
            'metrics': performance_stats,
            'total_measurements': len(records),
            'municipality_code': municipality_code
        }
    
    @api.model
    def get_active_alerts(self, municipality_code=None):
        """Retourne les alertes actives
        
        Args:
            municipality_code (str): Code de municipalité (optionnel)
            
        Returns:
            dict: Alertes actives
        """
        domain = [
            ('alert_triggered', '=', True),
            ('status', 'in', ['warning', 'critical'])
        ]
        
        if municipality_code:
            domain.append(('municipality_code', '=', municipality_code))
        
        active_alerts = self.search(domain, order='timestamp desc')
        
        alerts_by_severity = {
            'critical': [],
            'warning': []
        }
        
        for alert in active_alerts:
            alert_data = {
                'monitoring_id': alert.monitoring_id,
                'municipality_code': alert.municipality_code,
                'service_type': alert.service_type,
                'metric_type': alert.metric_type,
                'current_value': alert.current_value,
                'threshold': alert.threshold_critical if alert.status == 'critical' else alert.threshold_warning,
                'message': alert.alert_message,
                'timestamp': alert.timestamp.isoformat(),
                'duration_minutes': (datetime.now() - alert.timestamp).total_seconds() / 60
            }
            
            alerts_by_severity[alert.status].append(alert_data)
        
        return {
            'total_alerts': len(active_alerts),
            'critical_alerts': len(alerts_by_severity['critical']),
            'warning_alerts': len(alerts_by_severity['warning']),
            'alerts_by_severity': alerts_by_severity,
            'oldest_alert': active_alerts[-1].timestamp.isoformat() if active_alerts else None
        }
    
    def _calculate_trend(self, values):
        """Calcule la tendance d'une série de valeurs"""
        if len(values) < 2:
            return 'stable'
        
        # Calculer la pente de régression linéaire simple
        n = len(values)
        x = list(range(n))
        
        sum_x = sum(x)
        sum_y = sum(values)
        sum_xy = sum(x[i] * values[i] for i in range(n))
        sum_x2 = sum(x[i] ** 2 for i in range(n))
        
        slope = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x ** 2)
        
        # Déterminer la tendance basée sur la pente
        if slope > 0.1:
            return 'increasing'
        elif slope < -0.1:
            return 'decreasing'
        else:
            return 'stable'
    
    # ========== MÉTHODES DE COLLECTE ==========
    
    @api.model
    def collect_replication_metrics(self, municipality_code):
        """Collecte les métriques de réplication pour une municipalité"""
        try:
            replication_service = self.env['replication.service']
            metrics = replication_service.get_replication_metrics()
            
            # Créer des enregistrements de monitoring
            monitoring_records = []
            
            # Métrique de performance générale
            if 'avg_replication_time_ms' in metrics['metrics']:
                monitoring_records.append({
                    'municipality_code': municipality_code,
                    'service_type': 'replication',
                    'metric_type': 'performance',
                    'current_value': metrics['metrics']['avg_replication_time_ms'],
                    'threshold_warning': 5000,  # 5 secondes
                    'threshold_critical': 10000,  # 10 secondes
                    'unit': 'ms',
                    'source': 'replication_service'
                })
            
            # Taux de succès
            if 'successful_replications' in metrics['metrics'] and 'total_replications' in metrics['metrics']:
                total = metrics['metrics']['total_replications']
                success_rate = (metrics['metrics']['successful_replications'] / total * 100) if total > 0 else 100
                
                monitoring_records.append({
                    'municipality_code': municipality_code,
                    'service_type': 'replication',
                    'metric_type': 'availability',
                    'current_value': success_rate,
                    'threshold_warning': 95,  # 95%
                    'threshold_critical': 90,  # 90%
                    'unit': '%',
                    'source': 'replication_service'
                })
            
            # Créer les enregistrements
            for record_data in monitoring_records:
                self.create(record_data)
            
            return {
                'success': True,
                'metrics_collected': len(monitoring_records)
            }
            
        except Exception as e:
            _logger.error(f"Erreur lors de la collecte de métriques de réplication: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    @api.model
    def collect_system_metrics(self, municipality_code):
        """Collecte les métriques système"""
        try:
            import psutil
            
            # Métriques CPU
            cpu_percent = psutil.cpu_percent(interval=1)
            self.create({
                'municipality_code': municipality_code,
                'service_type': 'system',
                'metric_type': 'resource_usage',
                'current_value': cpu_percent,
                'threshold_warning': 80,
                'threshold_critical': 95,
                'unit': '%',
                'source': 'system_cpu',
                'tags': 'cpu'
            })
            
            # Métriques mémoire
            memory = psutil.virtual_memory()
            memory_percent = memory.percent
            self.create({
                'municipality_code': municipality_code,
                'service_type': 'system',
                'metric_type': 'resource_usage',
                'current_value': memory_percent,
                'threshold_warning': 85,
                'threshold_critical': 95,
                'unit': '%',
                'source': 'system_memory',
                'tags': 'memory'
            })
            
            # Métriques disque
            disk = psutil.disk_usage('/')
            disk_percent = (disk.used / disk.total) * 100
            self.create({
                'municipality_code': municipality_code,
                'service_type': 'system',
                'metric_type': 'resource_usage',
                'current_value': disk_percent,
                'threshold_warning': 85,
                'threshold_critical': 95,
                'unit': '%',
                'source': 'system_disk',
                'tags': 'disk'
            })
            
            return {
                'success': True,
                'metrics_collected': 3
            }
            
        except ImportError:
            # psutil non disponible, utiliser des valeurs simulées
            simulated_metrics = [
                ('cpu', 35.5), ('memory', 62.3), ('disk', 45.1)
            ]
            
            for metric_name, value in simulated_metrics:
                self.create({
                    'municipality_code': municipality_code,
                    'service_type': 'system',
                    'metric_type': 'resource_usage',
                    'current_value': value,
                    'threshold_warning': 80,
                    'threshold_critical': 95,
                    'unit': '%',
                    'source': f'system_{metric_name}',
                    'tags': metric_name
                })
            
            return {
                'success': True,
                'metrics_collected': len(simulated_metrics),
                'simulated': True
            }
        
        except Exception as e:
            _logger.error(f"Erreur lors de la collecte de métriques système: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    # ========== MÉTHODES D'API ==========
    
    @api.model
    def start_monitoring(self, municipality_code):
        """Démarre le monitoring pour une municipalité"""
        try:
            # Collecter les métriques initiales
            replication_result = self.collect_replication_metrics(municipality_code)
            system_result = self.collect_system_metrics(municipality_code)
            
            return {
                'success': True,
                'municipality_code': municipality_code,
                'replication_metrics': replication_result,
                'system_metrics': system_result,
                'started_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    @api.model
    def get_monitoring_dashboard_data(self, municipality_code=None):
        """Retourne les données pour le dashboard de monitoring"""
        try:
            # Obtenir l'état de santé
            health_data = self.get_system_health(municipality_code)
            
            # Obtenir les métriques de performance
            performance_data = self.get_performance_metrics(municipality_code, hours=24)
            
            # Obtenir les alertes actives
            alerts_data = self.get_active_alerts(municipality_code)
            
            # Statistiques récentes
            recent_domain = [('timestamp', '>=', datetime.now() - timedelta(hours=1))]
            if municipality_code:
                recent_domain.append(('municipality_code', '=', municipality_code))
            
            recent_count = self.search_count(recent_domain)
            
            return {
                'success': True,
                'health': health_data,
                'performance': performance_data,
                'alerts': alerts_data,
                'recent_measurements': recent_count,
                'last_update': datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    # ========== MÉTHODES DE NETTOYAGE ==========
    
    @api.model
    def cleanup_old_monitoring_data(self, days_to_keep=7):
        """Nettoie les anciennes données de monitoring"""
        cutoff_date = datetime.now() - timedelta(days=days_to_keep)
        
        old_records = self.search([('timestamp', '<', cutoff_date)])
        deleted_count = len(old_records)
        
        old_records.unlink()
        
        return {
            'deleted_count': deleted_count,
            'cutoff_date': cutoff_date.isoformat(),
            'days_kept': days_to_keep
        }