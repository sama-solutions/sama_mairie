# -*- coding: utf-8 -*-

from odoo import http, fields, _
from odoo.http import request
from odoo.exceptions import ValidationError, UserError
import json
import logging
import hashlib
import hmac
from datetime import datetime, timedelta

_logger = logging.getLogger(__name__)

class EnvApiIot(http.Controller):
    """APIs IoT Environnementales"""
    
    def _authenticate_iot_device(self, device_id, signature, timestamp, data):
        """Authentification sécurisée dispositif IoT"""
        try:
            # Vérification timestamp (max 5 minutes)
            request_time = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            if abs((datetime.now() - request_time).total_seconds()) > 300:
                return False, "Timestamp expiré"
            
            # Recherche capteur
            capteur = request.env['env.capteur.iot'].sudo().search([
                ('reference', '=', device_id)
            ], limit=1)
            
            if not capteur:
                return False, "Capteur non trouvé"
            
            # Vérification signature HMAC
            if capteur.cle_api:
                expected_signature = hmac.new(
                    capteur.cle_api.encode(),
                    f"{device_id}{timestamp}{data}".encode(),
                    hashlib.sha256
                ).hexdigest()
                
                if not hmac.compare_digest(signature, expected_signature):
                    return False, "Signature invalide"
            
            return True, capteur
            
        except Exception as e:
            _logger.error(f"Erreur authentification IoT: {e}")
            return False, str(e)
    
    @http.route('/api/env/iot/data', type='json', auth='none', methods=['POST'], csrf=False)
    def recevoir_donnees_capteur(self, **kwargs):
        """Réception données capteurs IoT déchets"""
        try:
            data = request.jsonrequest
            
            # Validation structure données
            required_fields = ['device_id', 'timestamp', 'signature', 'measurements']
            for field in required_fields:
                if field not in data:
                    return {'error': f'Champ requis manquant: {field}', 'code': 400}
            
            # Authentification
            auth_success, auth_result = self._authenticate_iot_device(
                data['device_id'],
                data['signature'],
                data['timestamp'],
                json.dumps(data['measurements'])
            )
            
            if not auth_success:
                return {'error': f'Authentification échouée: {auth_result}', 'code': 401}
            
            capteur = auth_result
            
            # Traitement mesures
            mesures_traitees = []
            for mesure in data['measurements']:
                try:
                    # Validation mesure
                    if not self._valider_mesure_dechet(mesure, capteur):
                        continue
                    
                    # Création donnée IoT
                    donnee = request.env['env.donnee.iot'].sudo().create({
                        'capteur_id': capteur.id,
                        'timestamp': mesure['timestamp'],
                        'valeur': mesure['value'],
                        'unite': mesure.get('unit', capteur.unite_mesure),
                        'qualite_signal': mesure.get('signal_quality', 100),
                        'donnees_brutes': json.dumps(mesure)
                    })
                    
                    # Mise à jour capteur
                    capteur.sudo().write({
                        'derniere_mesure': fields.Datetime.now(),
                        'derniere_communication': fields.Datetime.now(),
                        'niveau_batterie': mesure.get('battery_level', capteur.niveau_batterie),
                        'qualite_signal': mesure.get('signal_quality', capteur.qualite_signal)
                    })
                    
                    # Mise à jour conteneur si applicable
                    if capteur.type_capteur == 'niveau_dechet' and capteur.conteneur_id:
                        capteur.conteneur_id.sudo().write({
                            'niveau_actuel': mesure['value'],
                            'derniere_mesure': fields.Datetime.now()
                        })
                        
                        # Vérification alerte collecte
                        self._verifier_alerte_collecte_dechet(capteur.conteneur_id, mesure['value'])
                    
                    mesures_traitees.append({
                        'id': donnee.id,
                        'timestamp': mesure['timestamp'],
                        'value': mesure['value'],
                        'status': 'processed'
                    })
                    
                except Exception as e:
                    _logger.error(f"Erreur traitement mesure {mesure}: {e}")
                    mesures_traitees.append({
                        'timestamp': mesure.get('timestamp'),
                        'value': mesure.get('value'),
                        'status': 'error',
                        'error': str(e)
                    })
            
            # Réponse succès
            response = {
                'status': 'success',
                'device_id': data['device_id'],
                'processed_count': len([m for m in mesures_traitees if m['status'] == 'processed']),
                'error_count': len([m for m in mesures_traitees if m['status'] == 'error']),
                'measurements': mesures_traitees,
                'next_upload_interval': capteur.frequence_mesure * 60,  # secondes
                'server_time': fields.Datetime.now().isoformat()
            }
            
            return response
            
        except Exception as e:
            _logger.error(f"Erreur API IoT données: {e}")
            return {'error': 'Erreur serveur interne', 'code': 500, 'details': str(e)}
    
    def _valider_mesure_dechet(self, mesure, capteur):
        """Validation mesure déchet"""
        try:
            # Validation champs requis
            if 'value' not in mesure or 'timestamp' not in mesure:
                return False
            
            # Validation plage valeurs
            valeur = float(mesure['value'])
            if capteur.type_capteur == 'niveau_dechet':
                if not (0 <= valeur <= 100):  # Pourcentage
                    _logger.warning(f"Valeur niveau déchet hors plage: {valeur}%")
                    return False
            
            # Validation timestamp
            timestamp = datetime.fromisoformat(mesure['timestamp'].replace('Z', '+00:00'))
            if timestamp > datetime.now() + timedelta(minutes=5):
                _logger.warning(f"Timestamp futur: {timestamp}")
                return False
            
            return True
            
        except (ValueError, TypeError) as e:
            _logger.error(f"Erreur validation mesure: {e}")
            return False
    
    def _verifier_alerte_collecte_dechet(self, conteneur, niveau):
        """Vérification alerte collecte déchets"""
        try:
            # Recherche gestion déchets associée
            gestion_dechet = request.env['env.gestion.dechets'].sudo().search([
                ('conteneur_ids', 'in', [conteneur.id]),
                ('state', '=', 'planifie')
            ], limit=1)
            
            if gestion_dechet:
                # Mise à jour niveau
                gestion_dechet.niveau_remplissage = niveau
                
                # Vérification seuil alerte
                if niveau >= gestion_dechet.seuil_alerte and not gestion_dechet.alerte_collecte:
                    gestion_dechet.generer_alerte_collecte()
                    _logger.info(f"Alerte collecte générée pour conteneur {conteneur.name}")
            
        except Exception as e:
            _logger.error(f"Erreur vérification alerte collecte: {e}")
    
    @http.route('/api/env/iot/status', type='json', auth='api_key', methods=['GET'])
    def statut_capteurs_dechets(self, **kwargs):
        """Statut capteurs déchets IoT"""
        try:
            # Filtrage par commune si spécifiée
            domain = [('type_capteur', '=', 'niveau_dechet')]
            if 'commune_id' in kwargs:
                domain.append(('commune_id', '=', int(kwargs['commune_id'])))
            
            capteurs = request.env['env.capteur.iot'].search(domain)
            
            statuts = []
            for capteur in capteurs:
                # Calcul statut communication
                if capteur.derniere_communication:
                    delai = (fields.Datetime.now() - capteur.derniere_communication).total_seconds() / 60
                    statut_comm = 'online' if delai <= capteur.timeout_communication else 'offline'
                else:
                    statut_comm = 'never_connected'
                
                # Statut batterie
                if capteur.niveau_batterie:
                    if capteur.niveau_batterie > 50:
                        statut_batterie = 'good'
                    elif capteur.niveau_batterie > 20:
                        statut_batterie = 'medium'
                    else:
                        statut_batterie = 'low'
                else:
                    statut_batterie = 'unknown'
                
                statut_capteur = {
                    'device_id': capteur.reference,
                    'name': capteur.name,
                    'location': {
                        'latitude': capteur.latitude,
                        'longitude': capteur.longitude,
                        'address': capteur.adresse
                    },
                    'status': {
                        'state': capteur.state,
                        'communication': statut_comm,
                        'battery': statut_batterie,
                        'signal_quality': capteur.qualite_signal
                    },
                    'measurements': {
                        'last_value': capteur.donnees_ids[0].valeur if capteur.donnees_ids else None,
                        'last_timestamp': capteur.derniere_mesure.isoformat() if capteur.derniere_mesure else None,
                        'count_24h': len(capteur.donnees_ids.filtered(
                            lambda d: d.timestamp >= fields.Datetime.now() - timedelta(hours=24)
                        ))
                    },
                    'container': {
                        'id': capteur.conteneur_id.id if capteur.conteneur_id else None,
                        'name': capteur.conteneur_id.name if capteur.conteneur_id else None,
                        'fill_level': capteur.conteneur_id.niveau_actuel if capteur.conteneur_id else None,
                        'alert_threshold': capteur.conteneur_id.gestion_dechet_id.seuil_alerte if capteur.conteneur_id and capteur.conteneur_id.gestion_dechet_id else None
                    }
                }
                statuts.append(statut_capteur)
            
            return {
                'status': 'success',
                'count': len(statuts),
                'sensors': statuts,
                'summary': {
                    'online': len([s for s in statuts if s['status']['communication'] == 'online']),
                    'offline': len([s for s in statuts if s['status']['communication'] == 'offline']),
                    'low_battery': len([s for s in statuts if s['status']['battery'] == 'low']),
                    'alerts_active': len([s for s in statuts if s['container']['fill_level'] and s['container']['alert_threshold'] and s['container']['fill_level'] >= s['container']['alert_threshold']])
                }
            }
            
        except Exception as e:
            _logger.error(f"Erreur statut capteurs: {e}")
            return {'error': 'Erreur récupération statut', 'details': str(e)}
    
    @http.route('/api/env/iot/alerts', type='json', auth='api_key', methods=['GET'])
    def alertes_capteurs_dechets(self, **kwargs):
        """Alertes capteurs déchets"""
        try:
            # Recherche alertes actives
            alertes_collecte = request.env['env.gestion.dechets'].search([
                ('alerte_collecte', '=', True),
                ('state', '=', 'planifie')
            ])
            
            alertes = []
            for alerte in alertes_collecte:
                alerte_data = {
                    'id': alerte.id,
                    'type': 'waste_collection',
                    'priority': alerte.priority,
                    'title': f'Collecte urgente - {alerte.name}',
                    'description': f'Niveau remplissage: {alerte.niveau_remplissage}%',
                    'location': {
                        'latitude': alerte.latitude,
                        'longitude': alerte.longitude,
                        'address': alerte.adresse,
                        'zone': alerte.zone_collecte_id.name if alerte.zone_collecte_id else None
                    },
                    'waste_info': {
                        'type': alerte.type_dechet,
                        'fill_level': alerte.niveau_remplissage,
                        'threshold': alerte.seuil_alerte,
                        'container_count': len(alerte.conteneur_ids)
                    },
                    'timestamps': {
                        'created': alerte.create_date.isoformat(),
                        'scheduled_collection': alerte.date_collecte.isoformat() if alerte.date_collecte else None
                    },
                    'intervention': {
                        'id': alerte.intervention_st_id.id if alerte.intervention_st_id else None,
                        'status': alerte.intervention_st_id.state if alerte.intervention_st_id else None
                    }
                }
                alertes.append(alerte_data)
            
            # Alertes capteurs défaillants
            capteurs_defaillants = request.env['env.capteur.iot'].search([
                ('type_capteur', '=', 'niveau_dechet'),
                ('state', '=', 'defaillant')
            ])
            
            for capteur in capteurs_defaillants:
                alerte_data = {
                    'id': f"sensor_{capteur.id}",
                    'type': 'sensor_failure',
                    'priority': '2',
                    'title': f'Capteur défaillant - {capteur.name}',
                    'description': f'Capteur {capteur.reference} ne répond plus',
                    'location': {
                        'latitude': capteur.latitude,
                        'longitude': capteur.longitude,
                        'address': capteur.adresse
                    },
                    'sensor_info': {
                        'device_id': capteur.reference,
                        'last_communication': capteur.derniere_communication.isoformat() if capteur.derniere_communication else None,
                        'battery_level': capteur.niveau_batterie,
                        'signal_quality': capteur.qualite_signal
                    },
                    'timestamps': {
                        'created': capteur.write_date.isoformat(),
                        'last_seen': capteur.derniere_communication.isoformat() if capteur.derniere_communication else None
                    }
                }
                alertes.append(alerte_data)
            
            return {
                'status': 'success',
                'count': len(alertes),
                'alerts': alertes,
                'summary': {
                    'waste_collection': len([a for a in alertes if a['type'] == 'waste_collection']),
                    'sensor_failure': len([a for a in alertes if a['type'] == 'sensor_failure']),
                    'high_priority': len([a for a in alertes if a['priority'] in ['2', '3']])
                }
            }
            
        except Exception as e:
            _logger.error(f"Erreur alertes capteurs: {e}")
            return {'error': 'Erreur récupération alertes', 'details': str(e)}
    
    @http.route('/api/env/iot/config', type='json', auth='api_key', methods=['POST'])
    def configurer_capteur_dechet(self, **kwargs):
        """Configuration capteur déchet"""
        try:
            data = request.jsonrequest
            
            if 'device_id' not in data:
                return {'error': 'device_id requis', 'code': 400}
            
            capteur = request.env['env.capteur.iot'].search([
                ('reference', '=', data['device_id'])
            ], limit=1)
            
            if not capteur:
                return {'error': 'Capteur non trouvé', 'code': 404}
            
            # Mise à jour configuration
            config_data = {}
            if 'measurement_interval' in data:
                config_data['frequence_mesure'] = int(data['measurement_interval'])
            if 'alert_threshold' in data:
                config_data['seuil_alerte'] = float(data['alert_threshold'])
            if 'location' in data:
                if 'latitude' in data['location']:
                    config_data['latitude'] = float(data['location']['latitude'])
                if 'longitude' in data['location']:
                    config_data['longitude'] = float(data['location']['longitude'])
                if 'address' in data['location']:
                    config_data['adresse'] = data['location']['address']
            
            if config_data:
                capteur.write(config_data)
            
            return {
                'status': 'success',
                'device_id': data['device_id'],
                'updated_fields': list(config_data.keys()),
                'current_config': {
                    'measurement_interval': capteur.frequence_mesure,
                    'location': {
                        'latitude': capteur.latitude,
                        'longitude': capteur.longitude,
                        'address': capteur.adresse
                    }
                }
            }
            
        except Exception as e:
            _logger.error(f"Erreur configuration capteur: {e}")
            return {'error': 'Erreur configuration', 'details': str(e)}
    
    @http.route('/api/env/iot/maintenance', type='json', auth='api_key', methods=['POST'])
    def programmer_maintenance_capteur(self, **kwargs):
        """Programmation maintenance capteur"""
        try:
            data = request.jsonrequest
            
            if 'device_id' not in data:
                return {'error': 'device_id requis', 'code': 400}
            
            capteur = request.env['env.capteur.iot'].search([
                ('reference', '=', data['device_id'])
            ], limit=1)
            
            if not capteur:
                return {'error': 'Capteur non trouvé', 'code': 404}
            
            # Création intervention maintenance
            intervention = request.env['st.intervention'].create({
                'name': f'Maintenance capteur IoT - {capteur.name}',
                'commune_id': capteur.commune_id.id,
                'domaine_technique': 'iot',
                'type_intervention': data.get('maintenance_type', 'preventive'),
                'description': data.get('description', 'Maintenance programmée capteur IoT'),
                'coordonnees_gps': capteur.coordonnees_gps,
                'priority': data.get('priority', '1'),
                'capteur_id': capteur.id,
                'date_prevue': data.get('scheduled_date', fields.Date.today())
            })
            
            # Mise à jour capteur
            capteur.write({
                'state': 'maintenance',
                'prochaine_maintenance': data.get('scheduled_date', fields.Date.today())
            })
            
            return {
                'status': 'success',
                'device_id': data['device_id'],
                'intervention_id': intervention.id,
                'scheduled_date': intervention.date_prevue.isoformat() if intervention.date_prevue else None,
                'maintenance_type': intervention.type_intervention
            }
            
        except Exception as e:
            _logger.error(f"Erreur programmation maintenance: {e}")
            return {'error': 'Erreur programmation maintenance', 'details': str(e)}