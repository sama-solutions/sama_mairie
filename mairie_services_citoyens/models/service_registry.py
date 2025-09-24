# -*- coding: utf-8 -*-

import json
import hashlib
import time
from datetime import datetime, timedelta
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
import logging

_logger = logging.getLogger(__name__)


class ServiceRegistry(models.Model):
    """Registry central des services inter-municipaux
    
    Gère :
    - Enregistrement automatique des services
    - Métadonnées complètes des services
    - Health checks et heartbeat
    - Découverte par nom, capacités, géolocalisation
    - Versioning et compatibilité
    - Load balancing et haute disponibilité
    """
    
    _name = 'service.registry'
    _description = 'Registry des Services Inter-Municipaux'
    _order = 'last_heartbeat desc, name'
    _rec_name = 'display_name'
    
    # ========== IDENTIFICATION ==========
    
    name = fields.Char(
        string="Nom du Service",
        required=True,
        index=True,
        help="Nom unique du service (ex: mairie_etat_civil)"
    )
    
    service_id = fields.Char(
        string="ID Unique du Service",
        required=True,
        index=True,
        help="Identifiant unique global du service"
    )
    
    display_name = fields.Char(
        string="Nom d'Affichage",
        compute="_compute_display_name",
        store=True
    )
    
    description = fields.Text(
        string="Description",
        help="Description détaillée du service"
    )
    
    # ========== LOCALISATION ==========
    
    commune_code = fields.Char(
        string="Code Commune",
        required=True,
        index=True,
        help="Code de la commune qui héberge le service"
    )
    
    commune_name = fields.Char(
        string="Nom Commune",
        compute="_compute_commune_name",
        store=True
    )
    
    region = fields.Char(
        string="Région",
        help="Région administrative"
    )
    
    coordinates = fields.Char(
        string="Coordonnées GPS",
        help="Latitude,Longitude pour routage géographique"
    )
    
    # ========== RÉSEAU ==========
    
    host = fields.Char(
        string="Adresse Host",
        required=True,
        help="Adresse IP ou nom de domaine"
    )
    
    port = fields.Integer(
        string="Port",
        required=True,
        default=8069,
        help="Port d'écoute du service"
    )
    
    base_url = fields.Char(
        string="URL de Base",
        compute="_compute_base_url",
        store=True,
        help="URL complète du service"
    )
    
    protocol = fields.Selection([
        ('http', 'HTTP'),
        ('https', 'HTTPS'),
        ('tcp', 'TCP'),
        ('udp', 'UDP')
    ], string="Protocole", default='https', required=True)
    
    # ========== VERSIONING ==========
    
    version = fields.Char(
        string="Version",
        required=True,
        default="1.0.0",
        help="Version sémantique du service (x.y.z)"
    )
    
    api_version = fields.Char(
        string="Version API",
        default="v1",
        help="Version de l'API exposée"
    )
    
    compatibility_versions = fields.Text(
        string="Versions Compatibles",
        help="JSON: Liste des versions compatibles"
    )
    
    # ========== CAPACITÉS ==========
    
    service_type = fields.Selection([
        ('api', 'API REST'),
        ('web', 'Service Web'),
        ('database', 'Base de Données'),
        ('file', 'Stockage de Fichiers'),
        ('auth', 'Authentification'),
        ('notification', 'Notifications'),
        ('workflow', 'Workflow'),
        ('reporting', 'Rapports'),
        ('integration', 'Intégration'),
        ('other', 'Autre')
    ], string="Type de Service", required=True, default='api')
    
    capabilities = fields.Text(
        string="Capacités",
        help="JSON: Liste des capacités du service"
    )
    
    endpoints = fields.Text(
        string="Endpoints",
        help="JSON: Liste des endpoints disponibles"
    )
    
    tags = fields.Text(
        string="Tags",
        help="JSON: Tags pour découverte et classification"
    )
    
    # ========== ÉTAT ET SANTÉ ==========
    
    status = fields.Selection([
        ('starting', 'Démarrage'),
        ('healthy', 'Sain'),
        ('unhealthy', 'Défaillant'),
        ('critical', 'Critique'),
        ('maintenance', 'Maintenance'),
        ('stopped', 'Arrêté')
    ], string="Statut", default='starting', required=True, index=True)
    
    is_available = fields.Boolean(
        string="Disponible",
        compute="_compute_availability",
        store=True,
        help="Service actuellement disponible"
    )
    
    last_heartbeat = fields.Datetime(
        string="Dernier Heartbeat",
        help="Dernière fois que le service a signalé sa présence"
    )
    
    heartbeat_interval = fields.Integer(
        string="Intervalle Heartbeat (s)",
        default=30,
        help="Intervalle en secondes entre les heartbeats"
    )
    
    health_check_url = fields.Char(
        string="URL Health Check",
        help="URL pour vérifier la santé du service"
    )
    
    last_health_check = fields.Datetime(
        string="Dernier Health Check",
        help="Dernière vérification de santé"
    )
    
    health_check_failures = fields.Integer(
        string="Échecs Health Check",
        default=0,
        help="Nombre d'échecs consécutifs"
    )
    
    # ========== MÉTRIQUES ==========
    
    load_average = fields.Float(
        string="Charge Moyenne",
        help="Charge moyenne du service (0.0 à 1.0)"
    )
    
    response_time_ms = fields.Float(
        string="Temps de Réponse (ms)",
        help="Temps de réponse moyen en millisecondes"
    )
    
    requests_per_second = fields.Float(
        string="Requêtes/Seconde",
        help="Nombre de requêtes par seconde"
    )
    
    error_rate = fields.Float(
        string="Taux d'Erreur (%)",
        help="Pourcentage d'erreurs"
    )
    
    uptime_percentage = fields.Float(
        string="Disponibilité (%)",
        help="Pourcentage de disponibilité"
    )
    
    # ========== CONFIGURATION ==========
    
    weight = fields.Integer(
        string="Poids",
        default=100,
        help="Poids pour load balancing (plus élevé = plus de trafic)"
    )
    
    max_connections = fields.Integer(
        string="Connexions Max",
        default=1000,
        help="Nombre maximum de connexions simultanées"
    )
    
    timeout_seconds = fields.Integer(
        string="Timeout (s)",
        default=30,
        help="Timeout pour les requêtes"
    )
    
    retry_attempts = fields.Integer(
        string="Tentatives de Retry",
        default=3,
        help="Nombre de tentatives en cas d'échec"
    )
    
    # ========== SÉCURITÉ ==========
    
    requires_auth = fields.Boolean(
        string="Authentification Requise",
        default=True,
        help="Le service nécessite une authentification"
    )
    
    auth_methods = fields.Text(
        string="Méthodes d'Authentification",
        help="JSON: Méthodes d'authentification supportées"
    )
    
    ssl_certificate_id = fields.Many2one(
        'ssl.certificate',
        string="Certificat SSL",
        help="Certificat SSL pour connexions sécurisées"
    )
    
    allowed_clients = fields.Text(
        string="Clients Autorisés",
        help="JSON: Liste des clients autorisés"
    )
    
    # ========== MÉTADONNÉES ==========
    
    registered_at = fields.Datetime(
        string="Enregistré le",
        default=fields.Datetime.now,
        readonly=True
    )
    
    registered_by_id = fields.Many2one(
        'res.users',
        string="Enregistré par",
        default=lambda self: self.env.user,
        readonly=True
    )
    
    metadata = fields.Text(
        string="Métadonnées",
        help="JSON: Métadonnées additionnelles"
    )
    
    notes = fields.Text(
        string="Notes",
        help="Notes internes sur ce service"
    )
    
    # ========== COMPUTED FIELDS ==========
    
    @api.depends('name', 'commune_code', 'version')
    def _compute_display_name(self):
        """Calcule le nom d'affichage"""
        for record in self:
            if record.name and record.commune_code:
                record.display_name = f"{record.name} ({record.commune_code}) v{record.version}"
            else:
                record.display_name = record.name or "Nouveau Service"
    
    @api.depends('commune_code')
    def _compute_commune_name(self):
        """Calcule le nom de la commune"""
        for record in self:
            # Ici on pourrait récupérer le nom depuis une table de communes
            # Pour l'instant, on utilise le code
            record.commune_name = record.commune_code
    
    @api.depends('protocol', 'host', 'port')
    def _compute_base_url(self):
        """Calcule l'URL de base"""
        for record in self:
            if record.host and record.port:
                if record.protocol in ['http', 'https']:
                    record.base_url = f"{record.protocol}://{record.host}:{record.port}"
                else:
                    record.base_url = f"{record.host}:{record.port}"
            else:
                record.base_url = ""
    
    @api.depends('status', 'last_heartbeat', 'heartbeat_interval')
    def _compute_availability(self):
        """Calcule la disponibilité du service"""
        now = fields.Datetime.now()
        
        for record in self:
            if record.status in ['healthy', 'starting']:
                if record.last_heartbeat:
                    # Vérifier si le heartbeat est récent
                    max_age = timedelta(seconds=record.heartbeat_interval * 3)  # 3x l'intervalle
                    age = now - record.last_heartbeat
                    record.is_available = age <= max_age
                else:
                    record.is_available = False
            else:
                record.is_available = False
    
    # ========== CONSTRAINTS ==========
    
    @api.constrains('service_id')
    def _check_service_id_unique(self):
        """Vérifie l'unicité de l'ID de service"""
        for record in self:
            if record.service_id:
                existing = self.search([
                    ('service_id', '=', record.service_id),
                    ('id', '!=', record.id)
                ])
                if existing:
                    raise ValidationError(
                        _("Un service avec l'ID '%s' existe déjà") % record.service_id
                    )
    
    @api.constrains('port')
    def _check_port_range(self):
        """Vérifie que le port est dans une plage valide"""
        for record in self:
            if record.port and not (1 <= record.port <= 65535):
                raise ValidationError(
                    _("Le port doit être entre 1 et 65535")
                )
    
    @api.constrains('weight')
    def _check_weight_positive(self):
        """Vérifie que le poids est positif"""
        for record in self:
            if record.weight < 0:
                raise ValidationError(
                    _("Le poids doit être positif")
                )
    
    # ========== CRUD OVERRIDES ==========
    
    @api.model_create_multi
    def create(self, vals_list):
        """Override create pour générer l'ID de service"""
        for vals in vals_list:
            # Générer un ID de service unique si non fourni
            if not vals.get('service_id'):
                vals['service_id'] = self._generate_service_id(
                    vals.get('name', ''),
                    vals.get('commune_code', ''),
                    vals.get('host', ''),
                    vals.get('port', 0)
                )
            
            # Définir l'URL de health check par défaut
            if not vals.get('health_check_url') and vals.get('protocol') in ['http', 'https']:
                base_url = f"{vals.get('protocol', 'https')}://{vals.get('host', '')}:{vals.get('port', 8069)}"
                vals['health_check_url'] = f"{base_url}/health"
        
        services = super().create(vals_list)
        
        # Enregistrer l'événement de sécurité
        for service in services:
            self.env['security.audit'].sudo().log_security_event(
                'system', 'service_registered', {
                    'service_id': service.service_id,
                    'service_name': service.name,
                    'commune_code': service.commune_code,
                    'host': service.host,
                    'port': service.port
                }
            )
        
        return services
    
    def unlink(self):
        """Override unlink pour audit"""
        for service in self:
            # Enregistrer l'événement de désenregistrement
            self.env['security.audit'].sudo().log_security_event(
                'system', 'service_unregistered', {
                    'service_id': service.service_id,
                    'service_name': service.name,
                    'commune_code': service.commune_code
                }
            )
        
        return super().unlink()
    
    # ========== MÉTHODES PUBLIQUES ==========
    
    def send_heartbeat(self, metrics=None):
        """Envoie un heartbeat pour signaler que le service est vivant
        
        Args:
            metrics (dict): Métriques optionnelles à mettre à jour
        """
        self.ensure_one()
        
        update_vals = {
            'last_heartbeat': fields.Datetime.now(),
            'health_check_failures': 0  # Reset des échecs
        }
        
        # Mettre à jour les métriques si fournies
        if metrics:
            if 'load_average' in metrics:
                update_vals['load_average'] = metrics['load_average']
            if 'response_time_ms' in metrics:
                update_vals['response_time_ms'] = metrics['response_time_ms']
            if 'requests_per_second' in metrics:
                update_vals['requests_per_second'] = metrics['requests_per_second']
            if 'error_rate' in metrics:
                update_vals['error_rate'] = metrics['error_rate']
        
        # Déterminer le statut basé sur les métriques
        if metrics:
            if metrics.get('error_rate', 0) > 50:
                update_vals['status'] = 'critical'
            elif metrics.get('error_rate', 0) > 10:
                update_vals['status'] = 'unhealthy'
            elif metrics.get('load_average', 0) > 0.9:
                update_vals['status'] = 'unhealthy'
            else:
                update_vals['status'] = 'healthy'
        else:
            update_vals['status'] = 'healthy'
        
        self.write(update_vals)
    
    def perform_health_check(self):
        """Effectue un health check du service
        
        Returns:
            tuple: (bool, str, dict) - (succès, message, métriques)
        """
        self.ensure_one()
        
        if not self.health_check_url:
            return False, "Pas d'URL de health check configurée", {}
        
        try:
            import requests
            
            # Effectuer la requête de health check
            response = requests.get(
                self.health_check_url,
                timeout=self.timeout_seconds,
                verify=False  # Pour les certificats auto-signés
            )
            
            # Mettre à jour les informations
            self.write({
                'last_health_check': fields.Datetime.now(),
                'health_check_failures': 0 if response.status_code == 200 else self.health_check_failures + 1
            })
            
            if response.status_code == 200:
                # Essayer d'extraire les métriques de la réponse
                try:
                    data = response.json()
                    metrics = data.get('metrics', {})
                    return True, "Service sain", metrics
                except:
                    return True, "Service sain", {}
            else:
                return False, f"HTTP {response.status_code}", {}
                
        except Exception as e:
            # Incrémenter les échecs
            self.write({
                'last_health_check': fields.Datetime.now(),
                'health_check_failures': self.health_check_failures + 1
            })
            
            return False, str(e), {}
    
    def update_status(self, new_status, reason=None):
        """Met à jour le statut du service
        
        Args:\n            new_status (str): Nouveau statut\n            reason (str): Raison du changement\n        \"\"\"\n        self.ensure_one()\n        \n        old_status = self.status\n        self.status = new_status\n        \n        # Enregistrer l'événement si le statut change\n        if old_status != new_status:\n            self.env['security.audit'].sudo().log_security_event(\n                'system', 'service_status_changed', {\n                    'service_id': self.service_id,\n                    'old_status': old_status,\n                    'new_status': new_status,\n                    'reason': reason\n                }\n            )\n    \n    def get_capabilities_list(self):\n        \"\"\"Retourne la liste des capacités\n        \n        Returns:\n            list: Liste des capacités\n        \"\"\"\n        self.ensure_one()\n        \n        try:\n            return json.loads(self.capabilities or '[]')\n        except json.JSONDecodeError:\n            return []\n    \n    def get_endpoints_list(self):\n        \"\"\"Retourne la liste des endpoints\n        \n        Returns:\n            list: Liste des endpoints\n        \"\"\"\n        self.ensure_one()\n        \n        try:\n            return json.loads(self.endpoints or '[]')\n        except json.JSONDecodeError:\n            return []\n    \n    def get_tags_list(self):\n        \"\"\"Retourne la liste des tags\n        \n        Returns:\n            list: Liste des tags\n        \"\"\"\n        self.ensure_one()\n        \n        try:\n            return json.loads(self.tags or '[]')\n        except json.JSONDecodeError:\n            return []\n    \n    def get_metadata_dict(self):\n        \"\"\"Retourne les métadonnées sous forme de dictionnaire\n        \n        Returns:\n            dict: Métadonnées\n        \"\"\"\n        self.ensure_one()\n        \n        try:\n            return json.loads(self.metadata or '{}')\n        except json.JSONDecodeError:\n            return {}\n    \n    def is_compatible_with(self, required_version):\n        \"\"\"Vérifie la compatibilité avec une version requise\n        \n        Args:\n            required_version (str): Version requise\n            \n        Returns:\n            bool: True si compatible\n        \"\"\"\n        self.ensure_one()\n        \n        # Vérifier la version exacte\n        if self.version == required_version:\n            return True\n        \n        # Vérifier les versions compatibles\n        try:\n            compatible_versions = json.loads(self.compatibility_versions or '[]')\n            return required_version in compatible_versions\n        except json.JSONDecodeError:\n            return False\n    \n    # ========== MÉTHODES PRIVÉES ==========\n    \n    def _generate_service_id(self, name, commune_code, host, port):\n        \"\"\"Génère un ID unique pour le service\n        \n        Args:\n            name (str): Nom du service\n            commune_code (str): Code de la commune\n            host (str): Adresse host\n            port (int): Port\n            \n        Returns:\n            str: ID unique du service\n        \"\"\"\n        # Créer une chaîne unique\n        unique_string = f\"{name}:{commune_code}:{host}:{port}:{time.time()}\"\n        \n        # Générer un hash\n        hash_object = hashlib.sha256(unique_string.encode())\n        hash_hex = hash_object.hexdigest()[:16]\n        \n        # Format: service_<commune>_<hash>\n        return f\"service_{commune_code.lower()}_{hash_hex}\"\n    \n    # ========== MÉTHODES MODÈLE ==========\n    \n    @api.model\n    def register_service(self, service_data):\n        \"\"\"Enregistre un nouveau service\n        \n        Args:\n            service_data (dict): Données du service\n            \n        Returns:\n            recordset: Service enregistré\n        \"\"\"\n        # Vérifier si le service existe déjà\n        existing = self.search([\n            ('name', '=', service_data.get('name')),\n            ('commune_code', '=', service_data.get('commune_code')),\n            ('host', '=', service_data.get('host')),\n            ('port', '=', service_data.get('port'))\n        ])\n        \n        if existing:\n            # Mettre à jour le service existant\n            existing.write(service_data)\n            existing.send_heartbeat()\n            return existing\n        else:\n            # Créer un nouveau service\n            return self.create(service_data)\n    \n    @api.model\n    def discover_services(self, filters=None):\n        \"\"\"Découvre les services selon des critères\n        \n        Args:\n            filters (dict): Filtres de recherche\n            \n        Returns:\n            recordset: Services trouvés\n        \"\"\"\n        domain = [('is_available', '=', True)]\n        \n        if filters:\n            if 'name' in filters:\n                domain.append(('name', 'ilike', filters['name']))\n            \n            if 'commune_code' in filters:\n                domain.append(('commune_code', '=', filters['commune_code']))\n            \n            if 'service_type' in filters:\n                domain.append(('service_type', '=', filters['service_type']))\n            \n            if 'capabilities' in filters:\n                # Recherche dans les capacités JSON\n                for capability in filters['capabilities']:\n                    domain.append(('capabilities', 'ilike', capability))\n            \n            if 'tags' in filters:\n                # Recherche dans les tags JSON\n                for tag in filters['tags']:\n                    domain.append(('tags', 'ilike', tag))\n            \n            if 'version' in filters:\n                domain.append(('version', '=', filters['version']))\n            \n            if 'region' in filters:\n                domain.append(('region', '=', filters['region']))\n        \n        return self.search(domain)\n    \n    @api.model\n    def get_healthy_services(self, service_name=None):\n        \"\"\"Retourne les services sains\n        \n        Args:\n            service_name (str): Nom du service spécifique\n            \n        Returns:\n            recordset: Services sains\n        \"\"\"\n        domain = [\n            ('status', '=', 'healthy'),\n            ('is_available', '=', True)\n        ]\n        \n        if service_name:\n            domain.append(('name', '=', service_name))\n        \n        return self.search(domain)\n    \n    @api.model\n    def cleanup_stale_services(self, max_age_hours=24):\n        \"\"\"Nettoie les services obsolètes (tâche cron)\n        \n        Args:\n            max_age_hours (int): Âge maximum en heures\n            \n        Returns:\n            int: Nombre de services nettoyés\n        \"\"\"\n        cutoff_date = fields.Datetime.now() - timedelta(hours=max_age_hours)\n        \n        stale_services = self.search([\n            '|',\n            ('last_heartbeat', '<', cutoff_date),\n            ('last_heartbeat', '=', False)\n        ])\n        \n        count = len(stale_services)\n        \n        # Marquer comme arrêtés plutôt que supprimer\n        stale_services.write({'status': 'stopped'})\n        \n        return count\n    \n    @api.model\n    def get_service_statistics(self):\n        \"\"\"Retourne les statistiques des services\n        \n        Returns:\n            dict: Statistiques\n        \"\"\"\n        all_services = self.search([])\n        \n        stats = {\n            'total_services': len(all_services),\n            'available_services': len(all_services.filtered('is_available')),\n            'by_status': {},\n            'by_type': {},\n            'by_commune': {},\n            'average_response_time': 0,\n            'average_load': 0\n        }\n        \n        # Statistiques par statut\n        for status in ['healthy', 'unhealthy', 'critical', 'maintenance', 'stopped']:\n            stats['by_status'][status] = len(all_services.filtered(lambda s: s.status == status))\n        \n        # Statistiques par type\n        for service_type in ['api', 'web', 'database', 'file', 'auth', 'notification', 'workflow', 'reporting']:\n            stats['by_type'][service_type] = len(all_services.filtered(lambda s: s.service_type == service_type))\n        \n        # Statistiques par commune\n        communes = set(all_services.mapped('commune_code'))\n        for commune in communes:\n            commune_services = all_services.filtered(lambda s: s.commune_code == commune)\n            stats['by_commune'][commune] = {\n                'total': len(commune_services),\n                'available': len(commune_services.filtered('is_available'))\n            }\n        \n        # Moyennes\n        available_services = all_services.filtered('is_available')\n        if available_services:\n            response_times = [s.response_time_ms for s in available_services if s.response_time_ms]\n            if response_times:\n                stats['average_response_time'] = sum(response_times) / len(response_times)\n            \n            loads = [s.load_average for s in available_services if s.load_average]\n            if loads:\n                stats['average_load'] = sum(loads) / len(loads)\n        \n        return stats"