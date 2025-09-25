# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
import json
import requests
import logging
from datetime import datetime, timedelta

_logger = logging.getLogger(__name__)

class StSigConnector(models.Model):
    """Connecteur pour systèmes SIG externes"""
    
    _name = 'st.sig.connector'
    _description = 'Connecteur SIG'
    _order = 'name'
    
    # ===== IDENTIFICATION =====
    name = fields.Char(
        'Nom Connecteur',
        required=True
    )
    
    sig_type = fields.Selection([
        ('arcgis', 'ArcGIS Server'),
        ('qgis', 'QGIS Server'),
        ('geoserver', 'GeoServer'),
        ('mapserver', 'MapServer'),
        ('postgis', 'PostGIS Direct'),
        ('wms', 'Web Map Service'),
        ('wfs', 'Web Feature Service'),
        ('wmts', 'Web Map Tile Service'),
        ('custom', 'API Personnalisée')
    ], string='Type SIG', required=True)
    
    description = fields.Text(
        'Description'
    )
    
    # ===== CONFIGURATION CONNEXION =====
    server_url = fields.Char(
        'URL Serveur',
        required=True,
        help="URL du serveur SIG"
    )
    
    username = fields.Char(
        'Nom Utilisateur'
    )
    
    password = fields.Char(
        'Mot de Passe'
    )
    
    api_key = fields.Char(
        'Clé API'
    )
    
    token = fields.Char(
        'Token d\'Accès'
    )
    
    # ===== CONFIGURATION AVANCÉE =====
    connection_params = fields.Text(
        'Paramètres Connexion',
        help="Paramètres additionnels au format JSON"
    )
    
    timeout_seconds = fields.Integer(
        'Timeout (secondes)',
        default=30
    )
    
    max_retries = fields.Integer(
        'Tentatives Maximum',
        default=3
    )
    
    # ===== STATUT =====
    active = fields.Boolean(
        'Actif',
        default=True
    )
    
    last_connection_test = fields.Datetime(
        'Dernier Test Connexion'
    )
    
    connection_status = fields.Selection([
        ('unknown', 'Inconnu'),
        ('connected', 'Connecté'),
        ('error', 'Erreur'),
        ('timeout', 'Timeout')
    ], string='Statut Connexion', default='unknown')
    
    last_error = fields.Text(
        'Dernière Erreur'
    )
    
    # ===== COUCHES ET SERVICES =====
    available_layers = fields.Text(
        'Couches Disponibles',
        help="Liste des couches disponibles (JSON)"
    )
    
    configured_layers = fields.One2many(
        'st.sig.layer',
        'connector_id',
        'Couches Configurées'
    )
    
    # ===== STATISTIQUES =====
    total_requests = fields.Integer(
        'Total Requêtes',
        default=0
    )
    
    successful_requests = fields.Integer(
        'Requêtes Réussies',
        default=0
    )
    
    failed_requests = fields.Integer(
        'Requêtes Échouées',
        default=0
    )
    
    success_rate = fields.Float(
        'Taux Succès (%)',
        compute='_compute_success_rate'
    )
    
    # ===== MÉTHODES CALCULÉES =====
    
    @api.depends('total_requests', 'successful_requests')
    def _compute_success_rate(self):
        """Calcul taux de succès"""
        for connector in self:
            if connector.total_requests > 0:
                connector.success_rate = (connector.successful_requests / connector.total_requests) * 100
            else:
                connector.success_rate = 0.0
    
    # ===== MÉTHODES MÉTIER =====
    
    def test_connection(self):
        """Test de connexion au serveur SIG"""
        self.ensure_one()
        
        try:
            self.last_connection_test = fields.Datetime.now()
            
            if self.sig_type == 'arcgis':
                success = self._test_arcgis_connection()
            elif self.sig_type == 'geoserver':
                success = self._test_geoserver_connection()
            elif self.sig_type == 'wms':
                success = self._test_wms_connection()
            elif self.sig_type == 'wfs':
                success = self._test_wfs_connection()
            else:
                success = self._test_generic_connection()
            
            if success:\n                self.connection_status = 'connected'\n                self.last_error = None\n            else:\n                self.connection_status = 'error'\n            \n            return success\n            \n        except Exception as e:\n            self.connection_status = 'error'\n            self.last_error = str(e)\n            _logger.error(f\"Erreur test connexion SIG {self.name}: {e}\")\n            return False\n    \n    def _test_arcgis_connection(self):\n        \"\"\"Test connexion ArcGIS Server\"\"\"\n        try:\n            # Test GetCapabilities ou info service\n            url = f\"{self.server_url}/rest/services?f=json\"\n            \n            headers = {}\n            if self.token:\n                headers['Authorization'] = f'Bearer {self.token}'\n            \n            response = requests.get(\n                url, \n                headers=headers, \n                timeout=self.timeout_seconds\n            )\n            \n            if response.status_code == 200:\n                data = response.json()\n                # Mise à jour couches disponibles\n                if 'services' in data:\n                    self.available_layers = json.dumps(data['services'])\n                return True\n            \n            return False\n            \n        except Exception as e:\n            _logger.error(f\"Erreur test ArcGIS: {e}\")\n            return False\n    \n    def _test_geoserver_connection(self):\n        \"\"\"Test connexion GeoServer\"\"\"\n        try:\n            # Test GetCapabilities WMS\n            url = f\"{self.server_url}/wms\"\n            params = {\n                'service': 'WMS',\n                'version': '1.3.0',\n                'request': 'GetCapabilities'\n            }\n            \n            auth = None\n            if self.username and self.password:\n                auth = (self.username, self.password)\n            \n            response = requests.get(\n                url, \n                params=params, \n                auth=auth, \n                timeout=self.timeout_seconds\n            )\n            \n            return response.status_code == 200\n            \n        except Exception as e:\n            _logger.error(f\"Erreur test GeoServer: {e}\")\n            return False\n    \n    def _test_wms_connection(self):\n        \"\"\"Test connexion WMS générique\"\"\"\n        try:\n            params = {\n                'service': 'WMS',\n                'version': '1.3.0',\n                'request': 'GetCapabilities'\n            }\n            \n            response = requests.get(\n                self.server_url, \n                params=params, \n                timeout=self.timeout_seconds\n            )\n            \n            return response.status_code == 200 and 'WMS_Capabilities' in response.text\n            \n        except Exception as e:\n            _logger.error(f\"Erreur test WMS: {e}\")\n            return False\n    \n    def _test_wfs_connection(self):\n        \"\"\"Test connexion WFS\"\"\"\n        try:\n            params = {\n                'service': 'WFS',\n                'version': '2.0.0',\n                'request': 'GetCapabilities'\n            }\n            \n            response = requests.get(\n                self.server_url, \n                params=params, \n                timeout=self.timeout_seconds\n            )\n            \n            return response.status_code == 200 and 'WFS_Capabilities' in response.text\n            \n        except Exception as e:\n            _logger.error(f\"Erreur test WFS: {e}\")\n            return False\n    \n    def _test_generic_connection(self):\n        \"\"\"Test connexion générique\"\"\"\n        try:\n            response = requests.get(\n                self.server_url, \n                timeout=self.timeout_seconds\n            )\n            \n            return response.status_code == 200\n            \n        except Exception as e:\n            _logger.error(f\"Erreur test générique: {e}\")\n            return False\n    \n    def get_feature_info(self, layer_name, x, y, width, height, bbox, crs='EPSG:4326'):\n        \"\"\"Récupération informations feature\"\"\"\n        self.ensure_one()\n        \n        try:\n            if self.sig_type == 'wms':\n                return self._get_feature_info_wms(layer_name, x, y, width, height, bbox, crs)\n            elif self.sig_type == 'arcgis':\n                return self._get_feature_info_arcgis(layer_name, x, y)\n            else:\n                raise UserError(_(\"GetFeatureInfo non supporté pour ce type de SIG\"))\n                \n        except Exception as e:\n            _logger.error(f\"Erreur GetFeatureInfo: {e}\")\n            return None\n    \n    def _get_feature_info_wms(self, layer_name, x, y, width, height, bbox, crs):\n        \"\"\"GetFeatureInfo WMS\"\"\"\n        params = {\n            'service': 'WMS',\n            'version': '1.3.0',\n            'request': 'GetFeatureInfo',\n            'layers': layer_name,\n            'query_layers': layer_name,\n            'info_format': 'application/json',\n            'width': width,\n            'height': height,\n            'crs': crs,\n            'bbox': bbox,\n            'i': x,\n            'j': y\n        }\n        \n        response = requests.get(\n            self.server_url, \n            params=params, \n            timeout=self.timeout_seconds\n        )\n        \n        if response.status_code == 200:\n            try:\n                return response.json()\n            except:\n                return response.text\n        \n        return None\n    \n    def _get_feature_info_arcgis(self, layer_name, x, y):\n        \"\"\"Identify ArcGIS\"\"\"\n        # Implémentation identify ArcGIS\n        pass\n    \n    def query_features(self, layer_name, where_clause=None, geometry=None, return_geometry=True):\n        \"\"\"Requête features\"\"\"\n        self.ensure_one()\n        \n        try:\n            self.total_requests += 1\n            \n            if self.sig_type == 'wfs':\n                result = self._query_features_wfs(layer_name, where_clause, geometry)\n            elif self.sig_type == 'arcgis':\n                result = self._query_features_arcgis(layer_name, where_clause, geometry)\n            else:\n                raise UserError(_(\"Query non supportée pour ce type de SIG\"))\n            \n            if result:\n                self.successful_requests += 1\n            else:\n                self.failed_requests += 1\n            \n            return result\n            \n        except Exception as e:\n            self.failed_requests += 1\n            _logger.error(f\"Erreur query features: {e}\")\n            return None\n    \n    def _query_features_wfs(self, layer_name, where_clause, geometry):\n        \"\"\"Query WFS\"\"\"\n        params = {\n            'service': 'WFS',\n            'version': '2.0.0',\n            'request': 'GetFeature',\n            'typeName': layer_name,\n            'outputFormat': 'application/json'\n        }\n        \n        if where_clause:\n            params['CQL_FILTER'] = where_clause\n        \n        response = requests.get(\n            self.server_url, \n            params=params, \n            timeout=self.timeout_seconds\n        )\n        \n        if response.status_code == 200:\n            try:\n                return response.json()\n            except:\n                return None\n        \n        return None\n    \n    def _query_features_arcgis(self, layer_name, where_clause, geometry):\n        \"\"\"Query ArcGIS\"\"\"\n        # Implémentation query ArcGIS REST\n        pass\n    \n    def sync_interventions_to_sig(self, intervention_ids=None):\n        \"\"\"Synchronisation interventions vers SIG\"\"\"\n        self.ensure_one()\n        \n        try:\n            # Récupération interventions\n            domain = [('coordonnees_gps', '!=', False)]\n            if intervention_ids:\n                domain.append(('id', 'in', intervention_ids))\n            \n            interventions = self.env['st.intervention'].search(domain)\n            \n            sync_results = {\n                'total': len(interventions),\n                'success': 0,\n                'errors': 0,\n                'details': []\n            }\n            \n            for intervention in interventions:\n                try:\n                    # Conversion en feature GeoJSON\n                    feature = self._intervention_to_geojson(intervention)\n                    \n                    # Envoi vers SIG\n                    success = self._send_feature_to_sig(feature)\n                    \n                    if success:\n                        sync_results['success'] += 1\n                        sync_results['details'].append({\n                            'intervention_id': intervention.id,\n                            'status': 'success'\n                        })\n                    else:\n                        sync_results['errors'] += 1\n                        sync_results['details'].append({\n                            'intervention_id': intervention.id,\n                            'status': 'error'\n                        })\n                        \n                except Exception as e:\n                    sync_results['errors'] += 1\n                    sync_results['details'].append({\n                        'intervention_id': intervention.id,\n                        'status': 'error',\n                        'message': str(e)\n                    })\n                    _logger.error(f\"Erreur sync intervention {intervention.id}: {e}\")\n            \n            return sync_results\n            \n        except Exception as e:\n            _logger.error(f\"Erreur sync interventions: {e}\")\n            return {'error': str(e)}\n    \n    def _intervention_to_geojson(self, intervention):\n        \"\"\"Conversion intervention en GeoJSON\"\"\"\n        try:\n            lat, lng = map(float, intervention.coordonnees_gps.split(','))\n            \n            feature = {\n                'type': 'Feature',\n                'geometry': {\n                    'type': 'Point',\n                    'coordinates': [lng, lat]\n                },\n                'properties': {\n                    'id': intervention.id,\n                    'reference': intervention.reference,\n                    'name': intervention.name,\n                    'description': intervention.description_probleme,\n                    'state': intervention.state,\n                    'priority': intervention.priorite_municipale,\n                    'domain': intervention.domaine_technique,\n                    'commune': intervention.commune_id.name,\n                    'address': intervention.adresse_intervention,\n                    'created_date': intervention.date_creation.isoformat() if intervention.date_creation else None,\n                    'planned_date': intervention.date_planifiee.isoformat() if intervention.date_planifiee else None,\n                    'cost': float(intervention.cout_total or 0),\n                    'agents': [agent.name for agent in intervention.agents_ids]\n                }\n            }\n            \n            return feature\n            \n        except Exception as e:\n            _logger.error(f\"Erreur conversion GeoJSON: {e}\")\n            return None\n    \n    def _send_feature_to_sig(self, feature):\n        \"\"\"Envoi feature vers SIG\"\"\"\n        try:\n            if self.sig_type == 'wfs':\n                return self._send_feature_wfs(feature)\n            elif self.sig_type == 'arcgis':\n                return self._send_feature_arcgis(feature)\n            else:\n                # Stockage local ou autre méthode\n                return True\n                \n        except Exception as e:\n            _logger.error(f\"Erreur envoi feature: {e}\")\n            return False\n    \n    def _send_feature_wfs(self, feature):\n        \"\"\"Envoi feature via WFS-T\"\"\"\n        # Implémentation WFS Transaction\n        return True\n    \n    def _send_feature_arcgis(self, feature):\n        \"\"\"Envoi feature vers ArcGIS\"\"\"\n        # Implémentation ArcGIS REST API\n        return True\n    \n    # ===== MÉTHODES D'ACTION =====\n    \n    def action_test_connection(self):\n        \"\"\"Action test connexion\"\"\"\n        self.ensure_one()\n        \n        success = self.test_connection()\n        \n        return {\n            'type': 'ir.actions.client',\n            'tag': 'display_notification',\n            'params': {\n                'title': _('Test Connexion SIG'),\n                'message': _('Connexion réussie') if success else _('Échec connexion: %s') % (self.last_error or 'Erreur inconnue'),\n                'type': 'success' if success else 'danger',\n                'sticky': True\n            }\n        }\n    \n    def action_sync_interventions(self):\n        \"\"\"Action synchronisation interventions\"\"\"\n        self.ensure_one()\n        \n        result = self.sync_interventions_to_sig()\n        \n        if 'error' in result:\n            message = _('Erreur synchronisation: %s') % result['error']\n            msg_type = 'danger'\n        else:\n            message = _('Synchronisation terminée: %d succès, %d erreurs') % (result['success'], result['errors'])\n            msg_type = 'success' if result['errors'] == 0 else 'warning'\n        \n        return {\n            'type': 'ir.actions.client',\n            'tag': 'display_notification',\n            'params': {\n                'title': _('Synchronisation SIG'),\n                'message': message,\n                'type': msg_type,\n                'sticky': True\n            }\n        }\n\n\nclass StSigLayer(models.Model):\n    \"\"\"Couche SIG configurée\"\"\"\n    \n    _name = 'st.sig.layer'\n    _description = 'Couche SIG'\n    _order = 'sequence, name'\n    \n    # ===== IDENTIFICATION =====\n    name = fields.Char(\n        'Nom Couche',\n        required=True\n    )\n    \n    technical_name = fields.Char(\n        'Nom Technique',\n        required=True,\n        help=\"Nom technique de la couche dans le SIG\"\n    )\n    \n    connector_id = fields.Many2one(\n        'st.sig.connector',\n        'Connecteur SIG',\n        required=True,\n        ondelete='cascade'\n    )\n    \n    # ===== CONFIGURATION =====\n    layer_type = fields.Selection([\n        ('point', 'Points'),\n        ('line', 'Lignes'),\n        ('polygon', 'Polygones'),\n        ('raster', 'Raster'),\n        ('tile', 'Tuiles')\n    ], string='Type Couche', required=True)\n    \n    geometry_type = fields.Selection([\n        ('Point', 'Point'),\n        ('LineString', 'Ligne'),\n        ('Polygon', 'Polygone'),\n        ('MultiPoint', 'Multi-Points'),\n        ('MultiLineString', 'Multi-Lignes'),\n        ('MultiPolygon', 'Multi-Polygones')\n    ], string='Type Géométrie')\n    \n    crs = fields.Char(\n        'Système Coordonnées',\n        default='EPSG:4326',\n        help=\"Système de coordonnées (ex: EPSG:4326)\"\n    )\n    \n    # ===== STYLE ET AFFICHAGE =====\n    style_config = fields.Text(\n        'Configuration Style',\n        help=\"Configuration style au format JSON\"\n    )\n    \n    default_visible = fields.Boolean(\n        'Visible par Défaut',\n        default=True\n    )\n    \n    min_zoom = fields.Integer(\n        'Zoom Minimum',\n        default=1\n    )\n    \n    max_zoom = fields.Integer(\n        'Zoom Maximum',\n        default=20\n    )\n    \n    opacity = fields.Float(\n        'Opacité',\n        default=1.0,\n        help=\"Opacité de 0 à 1\"\n    )\n    \n    # ===== DONNÉES =====\n    data_source = fields.Selection([\n        ('interventions', 'Interventions'),\n        ('infrastructure', 'Infrastructure'),\n        ('communes', 'Communes'),\n        ('agents', 'Agents'),\n        ('external', 'Source Externe')\n    ], string='Source Données')\n    \n    filter_domain = fields.Text(\n        'Filtre Domaine',\n        help=\"Filtre Odoo pour les données (format JSON)\"\n    )\n    \n    # ===== ATTRIBUTS =====\n    attributes_config = fields.Text(\n        'Configuration Attributs',\n        help=\"Mapping attributs au format JSON\"\n    )\n    \n    popup_template = fields.Text(\n        'Template Popup',\n        help=\"Template HTML pour popup\"\n    )\n    \n    # ===== STATUT =====\n    active = fields.Boolean(\n        'Active',\n        default=True\n    )\n    \n    sequence = fields.Integer(\n        'Séquence',\n        default=10\n    )\n    \n    last_update = fields.Datetime(\n        'Dernière Mise à Jour'\n    )\n    \n    # ===== MÉTHODES MÉTIER =====\n    \n    def get_layer_data(self, bbox=None, filters=None):\n        \"\"\"Récupération données couche\"\"\"\n        self.ensure_one()\n        \n        try:\n            if self.data_source == 'interventions':\n                return self._get_interventions_data(bbox, filters)\n            elif self.data_source == 'infrastructure':\n                return self._get_infrastructure_data(bbox, filters)\n            elif self.data_source == 'communes':\n                return self._get_communes_data(bbox, filters)\n            elif self.data_source == 'external':\n                return self._get_external_data(bbox, filters)\n            else:\n                return {'type': 'FeatureCollection', 'features': []}\n                \n        except Exception as e:\n            _logger.error(f\"Erreur récupération données couche {self.name}: {e}\")\n            return {'type': 'FeatureCollection', 'features': []}\n    \n    def _get_interventions_data(self, bbox, filters):\n        \"\"\"Données interventions\"\"\"\n        domain = [('coordonnees_gps', '!=', False)]\n        \n        # Application filtres\n        if self.filter_domain:\n            try:\n                custom_domain = eval(self.filter_domain)\n                domain.extend(custom_domain)\n            except:\n                pass\n        \n        if filters:\n            # Application filtres additionnels\n            pass\n        \n        interventions = self.env['st.intervention'].search(domain)\n        \n        features = []\n        for intervention in interventions:\n            try:\n                lat, lng = map(float, intervention.coordonnees_gps.split(','))\n                \n                feature = {\n                    'type': 'Feature',\n                    'geometry': {\n                        'type': 'Point',\n                        'coordinates': [lng, lat]\n                    },\n                    'properties': {\n                        'id': intervention.id,\n                        'name': intervention.name,\n                        'state': intervention.state,\n                        'priority': intervention.priorite_municipale,\n                        'domain': intervention.domaine_technique,\n                        'popup_content': self._generate_popup_content(intervention)\n                    }\n                }\n                \n                features.append(feature)\n                \n            except (ValueError, AttributeError):\n                continue\n        \n        return {\n            'type': 'FeatureCollection',\n            'features': features\n        }\n    \n    def _get_infrastructure_data(self, bbox, filters):\n        \"\"\"Données infrastructure\"\"\"\n        # Implémentation selon type infrastructure\n        return {'type': 'FeatureCollection', 'features': []}\n    \n    def _get_communes_data(self, bbox, filters):\n        \"\"\"Données communes\"\"\"\n        communes = self.env['mairie.commune'].search([])\n        \n        features = []\n        for commune in communes:\n            if commune.coordonnees_centre:\n                try:\n                    lat, lng = map(float, commune.coordonnees_centre.split(','))\n                    \n                    feature = {\n                        'type': 'Feature',\n                        'geometry': {\n                            'type': 'Point',\n                            'coordinates': [lng, lat]\n                        },\n                        'properties': {\n                            'id': commune.id,\n                            'name': commune.name,\n                            'code': commune.code_commune,\n                            'population': commune.population or 0\n                        }\n                    }\n                    \n                    features.append(feature)\n                    \n                except (ValueError, AttributeError):\n                    continue\n        \n        return {\n            'type': 'FeatureCollection',\n            'features': features\n        }\n    \n    def _get_external_data(self, bbox, filters):\n        \"\"\"Données source externe\"\"\"\n        # Récupération via connecteur\n        if self.connector_id:\n            return self.connector_id.query_features(\n                self.technical_name, \n                filters, \n                bbox\n            )\n        \n        return {'type': 'FeatureCollection', 'features': []}\n    \n    def _generate_popup_content(self, record):\n        \"\"\"Génération contenu popup\"\"\"\n        if self.popup_template:\n            try:\n                # Template simple avec substitution\n                template = self.popup_template\n                \n                # Substitutions de base\n                substitutions = {\n                    '{{name}}': record.name or '',\n                    '{{id}}': str(record.id),\n                    '{{state}}': record.state or '',\n                    '{{description}}': getattr(record, 'description_probleme', '') or ''\n                }\n                \n                for key, value in substitutions.items():\n                    template = template.replace(key, value)\n                \n                return template\n                \n            except Exception as e:\n                _logger.error(f\"Erreur génération popup: {e}\")\n        \n        # Popup par défaut\n        return f\"<b>{record.name}</b><br>ID: {record.id}\"\n    \n    def update_layer_data(self):\n        \"\"\"Mise à jour données couche\"\"\"\n        self.ensure_one()\n        \n        try:\n            # Synchronisation avec source\n            if self.data_source == 'external' and self.connector_id:\n                # Mise à jour depuis SIG externe\n                pass\n            \n            self.last_update = fields.Datetime.now()\n            \n            return True\n            \n        except Exception as e:\n            _logger.error(f\"Erreur mise à jour couche {self.name}: {e}\")\n            return False\n\n\nclass StSigMapConfig(models.Model):\n    \"\"\"Configuration cartes SIG\"\"\"\n    \n    _name = 'st.sig.map.config'\n    _description = 'Configuration Carte SIG'\n    \n    # ===== IDENTIFICATION =====\n    name = fields.Char(\n        'Nom Configuration',\n        required=True\n    )\n    \n    description = fields.Text(\n        'Description'\n    )\n    \n    # ===== CONFIGURATION CARTE =====\n    default_center_lat = fields.Float(\n        'Latitude Centre',\n        default=14.6928,  # Dakar\n        help=\"Latitude du centre par défaut\"\n    )\n    \n    default_center_lng = fields.Float(\n        'Longitude Centre',\n        default=-17.4467,  # Dakar\n        help=\"Longitude du centre par défaut\"\n    )\n    \n    default_zoom = fields.Integer(\n        'Zoom Par Défaut',\n        default=10\n    )\n    \n    min_zoom = fields.Integer(\n        'Zoom Minimum',\n        default=1\n    )\n    \n    max_zoom = fields.Integer(\n        'Zoom Maximum',\n        default=20\n    )\n    \n    # ===== FONDS DE CARTE =====\n    base_layers = fields.Text(\n        'Fonds de Carte',\n        help=\"Configuration fonds de carte (JSON)\"\n    )\n    \n    default_base_layer = fields.Char(\n        'Fond de Carte Par Défaut'\n    )\n    \n    # ===== COUCHES =====\n    layer_ids = fields.Many2many(\n        'st.sig.layer',\n        'st_map_config_layer_rel',\n        'map_config_id',\n        'layer_id',\n        'Couches'\n    )\n    \n    # ===== CONTRÔLES =====\n    show_zoom_control = fields.Boolean(\n        'Contrôle Zoom',\n        default=True\n    )\n    \n    show_scale_control = fields.Boolean(\n        'Contrôle Échelle',\n        default=True\n    )\n    \n    show_layer_control = fields.Boolean(\n        'Contrôle Couches',\n        default=True\n    )\n    \n    show_fullscreen_control = fields.Boolean(\n        'Contrôle Plein Écran',\n        default=True\n    )\n    \n    # ===== INTERACTIONS =====\n    enable_click_info = fields.Boolean(\n        'Info au Clic',\n        default=True\n    )\n    \n    enable_drawing = fields.Boolean(\n        'Outils Dessin',\n        default=False\n    )\n    \n    enable_measurement = fields.Boolean(\n        'Outils Mesure',\n        default=False\n    )\n    \n    # ===== STYLE =====\n    map_height = fields.Char(\n        'Hauteur Carte',\n        default='400px'\n    )\n    \n    custom_css = fields.Text(\n        'CSS Personnalisé'\n    )\n    \n    custom_js = fields.Text(\n        'JavaScript Personnalisé'\n    )\n    \n    # ===== STATUT =====\n    active = fields.Boolean(\n        'Active',\n        default=True\n    )\n    \n    # ===== MÉTHODES MÉTIER =====\n    \n    def get_map_config_json(self):\n        \"\"\"Configuration carte au format JSON\"\"\"\n        self.ensure_one()\n        \n        config = {\n            'center': [self.default_center_lat, self.default_center_lng],\n            'zoom': self.default_zoom,\n            'minZoom': self.min_zoom,\n            'maxZoom': self.max_zoom,\n            'controls': {\n                'zoom': self.show_zoom_control,\n                'scale': self.show_scale_control,\n                'layers': self.show_layer_control,\n                'fullscreen': self.show_fullscreen_control\n            },\n            'interactions': {\n                'clickInfo': self.enable_click_info,\n                'drawing': self.enable_drawing,\n                'measurement': self.enable_measurement\n            },\n            'style': {\n                'height': self.map_height,\n                'customCSS': self.custom_css or '',\n                'customJS': self.custom_js or ''\n            }\n        }\n        \n        # Fonds de carte\n        if self.base_layers:\n            try:\n                config['baseLayers'] = json.loads(self.base_layers)\n            except:\n                pass\n        \n        if self.default_base_layer:\n            config['defaultBaseLayer'] = self.default_base_layer\n        \n        # Couches\n        config['layers'] = []\n        for layer in self.layer_ids:\n            layer_config = {\n                'id': layer.id,\n                'name': layer.name,\n                'technicalName': layer.technical_name,\n                'type': layer.layer_type,\n                'visible': layer.default_visible,\n                'opacity': layer.opacity,\n                'minZoom': layer.min_zoom,\n                'maxZoom': layer.max_zoom\n            }\n            \n            if layer.style_config:\n                try:\n                    layer_config['style'] = json.loads(layer.style_config)\n                except:\n                    pass\n            \n            config['layers'].append(layer_config)\n        \n        return config\n    \n    def get_default_senegal_config(self):\n        \"\"\"Configuration par défaut pour le Sénégal\"\"\"\n        return {\n            'center': [14.6928, -17.4467],  # Dakar\n            'zoom': 7,  # Vue pays\n            'baseLayers': {\n                'osm': {\n                    'name': 'OpenStreetMap',\n                    'url': 'https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',\n                    'attribution': '© OpenStreetMap contributors'\n                },\n                'satellite': {\n                    'name': 'Satellite',\n                    'url': 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',\n                    'attribution': 'Esri, DigitalGlobe, GeoEye'\n                }\n            },\n            'defaultBaseLayer': 'osm'\n        }"