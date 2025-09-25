# -*- coding: utf-8 -*-

import json
import base64
import logging
from datetime import datetime, timedelta
from odoo import http, fields, _
from odoo.http import request, Response
from odoo.exceptions import ValidationError, UserError

_logger = logging.getLogger(__name__)

class StApiMobile(http.Controller):
    """API REST spécialisée pour applications mobiles"""
    
    def _authenticate_mobile(self, token=None, device_id=None):
        """Authentification mobile avec token et device_id"""
        try:
            if not token:
                return {'error': 'Missing authentication token', 'code': 401}
            
            # Vérification token mobile (à adapter selon système auth)
            user = request.env['res.users'].sudo().search([
                ('mobile_token', '=', token),
                ('active', '=', True)
            ], limit=1)
            
            if not user:
                return {'error': 'Invalid mobile token', 'code': 401}
            
            # Vérification device_id si fourni
            if device_id:
                device = request.env['st.mobile.device'].sudo().search([
                    ('device_id', '=', device_id),
                    ('user_id', '=', user.id),
                    ('active', '=', True)
                ], limit=1)
                
                if not device:
                    return {'error': 'Device not registered', 'code': 403}
                
                # Mise à jour dernière activité
                device.last_activity = fields.Datetime.now()
            
            request.uid = user.id
            return {'success': True, 'user': user}
            
        except Exception as e:
            _logger.error(f"Erreur authentification mobile: {e}")
            return {'error': 'Authentication failed', 'code': 500}
    
    def _format_mobile_response(self, data=None, error=None, code=200, sync_info=None):
        """Formatage réponse optimisé mobile"""
        response_data = {
            'timestamp': datetime.now().isoformat(),
            'status': 'success' if not error else 'error',
            'code': code
        }
        
        if data is not None:
            response_data['data'] = data
        
        if error:
            response_data['error'] = error
        
        if sync_info:
            response_data['sync'] = sync_info
        
        return Response(
            json.dumps(response_data, default=str, ensure_ascii=False),
            content_type='application/json',
            status=code
        )
    
    # ===== AUTHENTIFICATION MOBILE =====
    
    @http.route('/api/mobile/auth/login', type='json', auth='none', methods=['POST'], csrf=False)
    def mobile_login(self, **kwargs):
        """POST /api/mobile/auth/login - Connexion mobile"""
        
        try:
            data = request.jsonrequest
            
            username = data.get('username')
            password = data.get('password')
            device_id = data.get('device_id')
            device_info = data.get('device_info', {})
            
            if not username or not password:
                return self._format_mobile_response(
                    error="Username and password required", 
                    code=400
                )
            
            # Authentification utilisateur
            try:
                uid = request.session.authenticate(request.session.db, username, password)
                if not uid:
                    return self._format_mobile_response(
                        error="Invalid credentials", 
                        code=401
                    )
            except Exception:
                return self._format_mobile_response(
                    error="Authentication failed", 
                    code=401
                )
            
            user = request.env['res.users'].browse(uid)
            
            # Vérification droits services techniques
            if not user.has_group('mairie_services_techniques.group_st_agent_terrain'):
                return self._format_mobile_response(
                    error="Access denied - Not a technical services agent", 
                    code=403
                )
            
            # Génération token mobile
            import secrets
            mobile_token = secrets.token_urlsafe(32)
            user.sudo().write({'mobile_token': mobile_token})
            
            # Enregistrement/mise à jour device
            if device_id:
                device = request.env['st.mobile.device'].sudo().search([
                    ('device_id', '=', device_id),
                    ('user_id', '=', user.id)
                ], limit=1)
                
                if device:
                    device.write({
                        'last_activity': fields.Datetime.now(),
                        'device_info': json.dumps(device_info),
                        'active': True
                    })
                else:
                    request.env['st.mobile.device'].sudo().create({
                        'device_id': device_id,
                        'user_id': user.id,
                        'device_info': json.dumps(device_info),
                        'first_connection': fields.Datetime.now(),
                        'last_activity': fields.Datetime.now()
                    })
            
            # Données utilisateur
            user_data = {
                'id': user.id,
                'name': user.name,
                'email': user.email,
                'mobile_token': mobile_token,
                'employee': {
                    'id': user.employee_id.id if user.employee_id else None,
                    'job_title': user.employee_id.job_id.name if user.employee_id and user.employee_id.job_id else None,
                    'department': user.employee_id.department_id.name if user.employee_id and user.employee_id.department_id else None
                },
                'permissions': {
                    'can_create_intervention': user.has_group('mairie_services_techniques.group_st_agent_terrain'),
                    'can_update_intervention': user.has_group('mairie_services_techniques.group_st_chef_equipe'),
                    'can_validate_intervention': user.has_group('mairie_services_techniques.group_st_manager')
                },
                'communes': [
                    {
                        'id': commune.id,
                        'name': commune.name,
                        'code': commune.code_commune
                    } for commune in user.commune_ids
                ]
            }
            
            return self._format_mobile_response(
                data=user_data,
                sync_info={
                    'last_sync': None,
                    'server_time': fields.Datetime.now().isoformat()
                }
            )
            
        except Exception as e:
            _logger.error(f"Erreur mobile_login: {e}")
            return self._format_mobile_response(error=str(e), code=500)
    
    @http.route('/api/mobile/auth/refresh', type='json', auth='none', methods=['POST'], csrf=False)
    def mobile_refresh_token(self, **kwargs):
        """POST /api/mobile/auth/refresh - Rafraîchissement token"""
        
        try:
            data = request.jsonrequest
            token = data.get('token')
            device_id = data.get('device_id')
            
            auth_result = self._authenticate_mobile(token, device_id)
            if 'error' in auth_result:
                return self._format_mobile_response(
                    error=auth_result['error'], 
                    code=auth_result['code']
                )
            
            user = auth_result['user']
            
            # Génération nouveau token
            import secrets
            new_token = secrets.token_urlsafe(32)
            user.sudo().write({'mobile_token': new_token})
            
            return self._format_mobile_response(
                data={
                    'mobile_token': new_token,
                    'expires_in': 86400  # 24h
                }
            )
            
        except Exception as e:
            _logger.error(f"Erreur mobile_refresh_token: {e}")
            return self._format_mobile_response(error=str(e), code=500)
    
    # ===== INTERVENTIONS MOBILE =====
    
    @http.route('/api/mobile/interventions/assigned', type='http', auth='none', methods=['GET'], csrf=False)
    def get_assigned_interventions(self, **kwargs):
        """GET /api/mobile/interventions/assigned - Interventions assignées à l'agent"""
        
        # Authentification
        auth_result = self._authenticate_mobile(
            kwargs.get('token'), 
            kwargs.get('device_id')
        )
        if 'error' in auth_result:
            return self._format_mobile_response(
                error=auth_result['error'], 
                code=auth_result['code']
            )
        
        try:
            user = auth_result['user']
            
            # Recherche interventions assignées
            domain = [
                ('agents_ids', 'in', [user.employee_id.id]),
                ('state', 'in', ['planifie', 'en_cours'])
            ]
            
            # Filtres optionnels
            if kwargs.get('state'):
                domain = [('state', '=', kwargs.get('state'))] + domain[1:]
            
            if kwargs.get('priority'):
                domain.append(('priorite_municipale', '=', kwargs.get('priority')))
            
            interventions = request.env['st.intervention'].search(
                domain, 
                order='priorite_municipale desc, date_planifiee asc'
            )
            
            # Formatage optimisé mobile
            data = []
            for intervention in interventions:
                # Calcul distance si position fournie
                distance = None
                if kwargs.get('lat') and kwargs.get('lng') and intervention.coordonnees_gps:
                    try:
                        user_lat, user_lng = float(kwargs.get('lat')), float(kwargs.get('lng'))
                        int_lat, int_lng = map(float, intervention.coordonnees_gps.split(','))
                        
                        # Calcul distance haversine simplifié
                        import math
                        R = 6371  # Rayon terre en km
                        dlat = math.radians(int_lat - user_lat)
                        dlng = math.radians(int_lng - user_lng)
                        a = (math.sin(dlat/2) * math.sin(dlat/2) + 
                             math.cos(math.radians(user_lat)) * math.cos(math.radians(int_lat)) * 
                             math.sin(dlng/2) * math.sin(dlng/2))
                        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
                        distance = R * c
                    except:
                        distance = None
                
                intervention_data = {
                    'id': intervention.id,
                    'reference': intervention.reference,
                    'title': intervention.name,
                    'description': intervention.description_probleme,
                    'state': intervention.state,
                    'priority': intervention.priorite_municipale,
                    'domain': intervention.domaine_technique,
                    'location': {
                        'address': intervention.adresse_intervention,
                        'coordinates': intervention.coordonnees_gps,
                        'distance_km': round(distance, 2) if distance else None
                    },
                    'timing': {
                        'planned_date': intervention.date_planifiee.isoformat() if intervention.date_planifiee else None,
                        'estimated_duration': float(intervention.duree_prevue_heures),
                        'is_urgent': intervention.priorite_municipale in ['urgente', 'critique']
                    },
                    'team': {
                        'agents': [agent.name for agent in intervention.agents_ids],
                        'vehicles': [vehicle.license_plate for vehicle in intervention.vehicules_ids]
                    },
                    'citizen': {
                        'has_report': bool(intervention.signalement_citoyen_id),
                        'contact_allowed': intervention.autoriser_contact_citoyen
                    },
                    'offline_data': {
                        'can_work_offline': True,
                        'required_photos': intervention.photos_obligatoires,
                        'checklist': intervention.checklist_intervention
                    }
                }
                
                data.append(intervention_data)
            
            # Informations de synchronisation
            sync_info = {
                'last_sync': fields.Datetime.now().isoformat(),
                'total_assigned': len(data),
                'urgent_count': len([i for i in data if i['timing']['is_urgent']]),
                'next_sync_recommended': (datetime.now() + timedelta(minutes=15)).isoformat()
            }
            
            return self._format_mobile_response(
                data={'interventions': data},
                sync_info=sync_info
            )
            
        except Exception as e:
            _logger.error(f"Erreur get_assigned_interventions: {e}")
            return self._format_mobile_response(error=str(e), code=500)
    
    @http.route('/api/mobile/interventions/<int:intervention_id>/start', type='json', auth='none', methods=['POST'], csrf=False)
    def start_intervention(self, intervention_id, **kwargs):
        """POST /api/mobile/interventions/{id}/start - Démarrer intervention"""
        
        try:
            data = request.jsonrequest
            token = request.httprequest.headers.get('Authorization', '').replace('Bearer ', '')
            device_id = data.get('device_id')
            
            # Authentification
            auth_result = self._authenticate_mobile(token, device_id)
            if 'error' in auth_result:
                return self._format_mobile_response(
                    error=auth_result['error'], 
                    code=auth_result['code']
                )
            
            user = auth_result['user']
            
            intervention = request.env['st.intervention'].browse(intervention_id)
            
            if not intervention.exists():
                return self._format_mobile_response(
                    error="Intervention not found", 
                    code=404
                )
            
            # Vérification assignation
            if user.employee_id not in intervention.agents_ids:
                return self._format_mobile_response(
                    error="Not assigned to this intervention", 
                    code=403
                )
            
            # Vérification état
            if intervention.state not in ['planifie']:
                return self._format_mobile_response(
                    error=f"Cannot start intervention in state: {intervention.state}", 
                    code=400
                )
            
            # Données de démarrage
            start_data = {
                'state': 'en_cours',
                'date_debut_reelle': fields.Datetime.now()
            }
            
            # Position GPS de démarrage
            if data.get('start_location'):
                start_data['position_debut_gps'] = data['start_location']
            
            # Photos de démarrage
            if data.get('start_photos'):
                # Traitement photos (à implémenter selon stockage)
                pass
            
            # Notes de démarrage
            if data.get('start_notes'):
                current_notes = intervention.notes_complementaires or ''
                start_data['notes_complementaires'] = f"{current_notes}\n[DÉBUT] {data['start_notes']}"
            
            intervention.write(start_data)
            
            # Log activité mobile
            request.env['st.mobile.activity'].sudo().create({
                'user_id': user.id,
                'intervention_id': intervention.id,
                'activity_type': 'start_intervention',
                'device_id': device_id,
                'location_gps': data.get('start_location'),
                'timestamp': fields.Datetime.now()
            })
            
            response_data = {
                'intervention': {
                    'id': intervention.id,
                    'state': intervention.state,
                    'started_at': intervention.date_debut_reelle.isoformat()
                },
                'next_actions': [
                    'Take progress photos',
                    'Update status regularly',
                    'Complete checklist items'
                ]
            }
            
            return self._format_mobile_response(
                data=response_data,
                sync_info={'action': 'intervention_started'}
            )
            
        except Exception as e:
            _logger.error(f"Erreur start_intervention: {e}")
            return self._format_mobile_response(error=str(e), code=500)
    
    @http.route('/api/mobile/interventions/<int:intervention_id>/update', type='json', auth='none', methods=['POST'], csrf=False)
    def update_intervention_progress(self, intervention_id, **kwargs):
        """POST /api/mobile/interventions/{id}/update - Mise à jour progression"""
        
        try:
            data = request.jsonrequest
            token = request.httprequest.headers.get('Authorization', '').replace('Bearer ', '')
            device_id = data.get('device_id')
            
            # Authentification
            auth_result = self._authenticate_mobile(token, device_id)
            if 'error' in auth_result:
                return self._format_mobile_response(
                    error=auth_result['error'], 
                    code=auth_result['code']
                )
            
            user = auth_result['user']
            
            intervention = request.env['st.intervention'].browse(intervention_id)
            
            if not intervention.exists():
                return self._format_mobile_response(
                    error="Intervention not found", 
                    code=404
                )
            
            # Vérification assignation
            if user.employee_id not in intervention.agents_ids:
                return self._format_mobile_response(
                    error="Not assigned to this intervention", 
                    code=403
                )
            
            update_data = {}
            
            # Progression pourcentage
            if data.get('progress_percentage') is not None:
                update_data['progression_pourcentage'] = data['progress_percentage']
            
            # Notes progression
            if data.get('progress_notes'):
                current_notes = intervention.notes_complementaires or ''
                timestamp = datetime.now().strftime('%H:%M')
                update_data['notes_complementaires'] = f"{current_notes}\n[{timestamp}] {data['progress_notes']}"
            
            # Photos progression
            if data.get('photos'):
                for photo_data in data['photos']:
                    # Traitement et stockage photos
                    try:
                        photo_binary = base64.b64decode(photo_data['data'])
                        attachment = request.env['ir.attachment'].sudo().create({
                            'name': f"Progress_{intervention.reference}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg",
                            'type': 'binary',
                            'datas': base64.b64encode(photo_binary),
                            'res_model': 'st.intervention',
                            'res_id': intervention.id,
                            'mimetype': 'image/jpeg'
                        })
                    except Exception as e:
                        _logger.warning(f"Erreur traitement photo: {e}")
            
            # Position actuelle
            if data.get('current_location'):
                update_data['position_actuelle_gps'] = data['current_location']
            
            # Problèmes rencontrés
            if data.get('issues'):
                issues_text = '\n'.join([f"- {issue}" for issue in data['issues']])
                current_notes = update_data.get('notes_complementaires', intervention.notes_complementaires or '')
                update_data['notes_complementaires'] = f"{current_notes}\n[PROBLÈMES]\n{issues_text}"
            
            # Matériel utilisé
            if data.get('materials_used'):
                materials_text = '\n'.join([f"- {mat}" for mat in data['materials_used']])
                current_notes = update_data.get('notes_complementaires', intervention.notes_complementaires or '')
                update_data['notes_complementaires'] = f"{current_notes}\n[MATÉRIEL]\n{materials_text}"
            
            if update_data:
                intervention.write(update_data)
            
            # Log activité
            request.env['st.mobile.activity'].sudo().create({
                'user_id': user.id,
                'intervention_id': intervention.id,
                'activity_type': 'update_progress',
                'device_id': device_id,
                'location_gps': data.get('current_location'),
                'data_json': json.dumps(data, default=str),
                'timestamp': fields.Datetime.now()
            })
            
            response_data = {
                'intervention': {
                    'id': intervention.id,
                    'progress': update_data.get('progression_pourcentage', intervention.progression_pourcentage),
                    'updated_at': fields.Datetime.now().isoformat()
                },
                'sync_status': 'updated'
            }
            
            return self._format_mobile_response(
                data=response_data,
                sync_info={'action': 'progress_updated'}
            )
            
        except Exception as e:
            _logger.error(f"Erreur update_intervention_progress: {e}")
            return self._format_mobile_response(error=str(e), code=500)
    
    @http.route('/api/mobile/interventions/<int:intervention_id>/complete', type='json', auth='none', methods=['POST'], csrf=False)
    def complete_intervention(self, intervention_id, **kwargs):
        """POST /api/mobile/interventions/{id}/complete - Terminer intervention"""
        
        try:
            data = request.jsonrequest
            token = request.httprequest.headers.get('Authorization', '').replace('Bearer ', '')
            device_id = data.get('device_id')
            
            # Authentification
            auth_result = self._authenticate_mobile(token, device_id)
            if 'error' in auth_result:
                return self._format_mobile_response(
                    error=auth_result['error'], 
                    code=auth_result['code']
                )
            
            user = auth_result['user']
            
            intervention = request.env['st.intervention'].browse(intervention_id)
            
            if not intervention.exists():
                return self._format_mobile_response(
                    error="Intervention not found", 
                    code=404
                )
            
            # Vérification assignation
            if user.employee_id not in intervention.agents_ids:
                return self._format_mobile_response(
                    error="Not assigned to this intervention", 
                    code=403
                )
            
            # Vérification état
            if intervention.state != 'en_cours':
                return self._format_mobile_response(
                    error=f"Cannot complete intervention in state: {intervention.state}", 
                    code=400
                )
            
            # Données de completion
            completion_data = {
                'state': 'terminee',
                'date_fin_reelle': fields.Datetime.now(),
                'progression_pourcentage': 100
            }
            
            # Durée réelle
            if intervention.date_debut_reelle:
                duration = fields.Datetime.now() - intervention.date_debut_reelle
                completion_data['duree_reelle_heures'] = duration.total_seconds() / 3600
            
            # Coût réel
            if data.get('actual_cost'):
                completion_data['cout_total'] = data['actual_cost']
            
            # Notes de completion
            if data.get('completion_notes'):
                current_notes = intervention.notes_complementaires or ''
                completion_data['notes_complementaires'] = f"{current_notes}\n[TERMINÉ] {data['completion_notes']}"
            
            # Photos finales
            if data.get('final_photos'):
                for photo_data in data['final_photos']:
                    try:
                        photo_binary = base64.b64decode(photo_data['data'])
                        attachment = request.env['ir.attachment'].sudo().create({
                            'name': f"Final_{intervention.reference}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg",
                            'type': 'binary',
                            'datas': base64.b64encode(photo_binary),
                            'res_model': 'st.intervention',
                            'res_id': intervention.id,
                            'mimetype': 'image/jpeg'
                        })
                    except Exception as e:
                        _logger.warning(f"Erreur traitement photo finale: {e}")
            
            # Position finale
            if data.get('final_location'):
                completion_data['position_fin_gps'] = data['final_location']
            
            # Évaluation qualité
            if data.get('quality_rating'):
                completion_data['note_qualite_execution'] = data['quality_rating']
            
            # Matériel utilisé final
            if data.get('materials_summary'):
                completion_data['materiel_utilise'] = data['materials_summary']
            
            intervention.write(completion_data)
            
            # Log activité
            request.env['st.mobile.activity'].sudo().create({
                'user_id': user.id,
                'intervention_id': intervention.id,
                'activity_type': 'complete_intervention',
                'device_id': device_id,
                'location_gps': data.get('final_location'),
                'data_json': json.dumps(data, default=str),
                'timestamp': fields.Datetime.now()
            })
            
            # Déclenchement workflows post-completion
            try:
                intervention._trigger_completion_workflow()
            except Exception as e:
                _logger.warning(f"Erreur workflow completion: {e}")
            
            response_data = {
                'intervention': {
                    'id': intervention.id,
                    'state': intervention.state,
                    'completed_at': intervention.date_fin_reelle.isoformat(),
                    'duration_hours': completion_data.get('duree_reelle_heures', 0)
                },
                'next_actions': [
                    'Citizen satisfaction survey will be sent',
                    'Quality review will be scheduled',
                    'Report will be generated'
                ]
            }
            
            return self._format_mobile_response(
                data=response_data,
                sync_info={'action': 'intervention_completed'}
            )
            
        except Exception as e:
            _logger.error(f"Erreur complete_intervention: {e}")
            return self._format_mobile_response(error=str(e), code=500)
    
    # ===== SYNCHRONISATION OFFLINE =====
    
    @http.route('/api/mobile/sync/download', type='http', auth='none', methods=['GET'], csrf=False)
    def sync_download(self, **kwargs):
        """GET /api/mobile/sync/download - Téléchargement données offline"""
        
        # Authentification
        auth_result = self._authenticate_mobile(
            kwargs.get('token'), 
            kwargs.get('device_id')
        )
        if 'error' in auth_result:
            return self._format_mobile_response(
                error=auth_result['error'], 
                code=auth_result['code']
            )
        
        try:
            user = auth_result['user']
            last_sync = kwargs.get('last_sync')
            
            # Données de base pour offline
            offline_data = {
                'user_profile': {
                    'id': user.id,
                    'name': user.name,
                    'employee_id': user.employee_id.id if user.employee_id else None
                },
                'communes': [
                    {
                        'id': commune.id,
                        'name': commune.name,
                        'code': commune.code_commune
                    } for commune in user.commune_ids
                ],
                'reference_data': {
                    'priorities': [
                        {'key': 'faible', 'label': 'Faible'},
                        {'key': 'normale', 'label': 'Normale'},
                        {'key': 'haute', 'label': 'Haute'},
                        {'key': 'urgente', 'label': 'Urgente'},
                        {'key': 'critique', 'label': 'Critique'}
                    ],
                    'domains': [
                        {'key': 'voirie', 'label': 'Voirie'},
                        {'key': 'eclairage', 'label': 'Éclairage Public'},
                        {'key': 'dechets', 'label': 'Gestion Déchets'},
                        {'key': 'espaces_verts', 'label': 'Espaces Verts'},
                        {'key': 'signalisation', 'label': 'Signalisation'}
                    ],
                    'states': [
                        {'key': 'draft', 'label': 'Brouillon'},
                        {'key': 'planifie', 'label': 'Planifiée'},
                        {'key': 'en_cours', 'label': 'En Cours'},
                        {'key': 'terminee', 'label': 'Terminée'},
                        {'key': 'annulee', 'label': 'Annulée'}
                    ]
                }
            }
            
            # Interventions assignées (données complètes pour offline)
            domain = [
                ('agents_ids', 'in', [user.employee_id.id]),
                ('state', 'in', ['planifie', 'en_cours'])
            ]
            
            if last_sync:
                try:
                    last_sync_dt = datetime.fromisoformat(last_sync.replace('Z', '+00:00'))
                    domain.append(('write_date', '>=', last_sync_dt))
                except:
                    pass
            
            interventions = request.env['st.intervention'].search(domain)
            
            offline_data['interventions'] = []
            for intervention in interventions:
                intervention_data = {
                    'id': intervention.id,
                    'reference': intervention.reference,
                    'name': intervention.name,
                    'description': intervention.description_probleme,
                    'state': intervention.state,
                    'priority': intervention.priorite_municipale,
                    'domain': intervention.domaine_technique,
                    'location': {
                        'address': intervention.adresse_intervention,
                        'coordinates': intervention.coordonnees_gps
                    },
                    'timing': {
                        'planned_date': intervention.date_planifiee.isoformat() if intervention.date_planifiee else None,
                        'estimated_duration': float(intervention.duree_prevue_heures)
                    },
                    'offline_checklist': [
                        'Prendre photos avant/après',
                        'Noter matériel utilisé',
                        'Mesurer temps intervention',
                        'Évaluer qualité travail'
                    ],
                    'required_photos': {
                        'before': True,
                        'during': False,
                        'after': True
                    }
                }
                
                offline_data['interventions'].append(intervention_data)
            
            # Informations de synchronisation
            sync_info = {
                'download_time': fields.Datetime.now().isoformat(),
                'total_interventions': len(offline_data['interventions']),
                'offline_mode_enabled': True,
                'next_sync_recommended': (datetime.now() + timedelta(hours=4)).isoformat()
            }
            
            return self._format_mobile_response(
                data=offline_data,
                sync_info=sync_info
            )
            
        except Exception as e:
            _logger.error(f"Erreur sync_download: {e}")
            return self._format_mobile_response(error=str(e), code=500)
    
    @http.route('/api/mobile/sync/upload', type='json', auth='none', methods=['POST'], csrf=False)
    def sync_upload(self, **kwargs):
        """POST /api/mobile/sync/upload - Upload données offline"""
        
        try:
            data = request.jsonrequest
            token = request.httprequest.headers.get('Authorization', '').replace('Bearer ', '')
            device_id = data.get('device_id')
            
            # Authentification
            auth_result = self._authenticate_mobile(token, device_id)
            if 'error' in auth_result:
                return self._format_mobile_response(
                    error=auth_result['error'], 
                    code=auth_result['code']
                )
            
            user = auth_result['user']
            
            # Traitement des données offline
            offline_updates = data.get('offline_updates', [])
            sync_results = {
                'processed': 0,
                'errors': 0,
                'conflicts': 0,
                'details': []
            }
            
            for update in offline_updates:
                try:
                    update_type = update.get('type')
                    intervention_id = update.get('intervention_id')
                    update_data = update.get('data', {})
                    timestamp = update.get('timestamp')
                    
                    intervention = request.env['st.intervention'].browse(intervention_id)
                    
                    if not intervention.exists():
                        sync_results['errors'] += 1
                        sync_results['details'].append({
                            'intervention_id': intervention_id,
                            'status': 'error',
                            'message': 'Intervention not found'
                        })
                        continue
                    
                    # Vérification conflits (modification serveur plus récente)
                    if intervention.write_date and timestamp:
                        try:
                            update_time = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                            if intervention.write_date > update_time:
                                sync_results['conflicts'] += 1
                                sync_results['details'].append({
                                    'intervention_id': intervention_id,
                                    'status': 'conflict',
                                    'message': 'Server version is newer'
                                })
                                continue
                        except:
                            pass
                    
                    # Application des mises à jour selon le type
                    if update_type == 'state_change':
                        intervention.write({
                            'state': update_data.get('new_state'),
                            'date_debut_reelle': update_data.get('start_time'),
                            'date_fin_reelle': update_data.get('end_time')
                        })
                    
                    elif update_type == 'progress_update':
                        current_notes = intervention.notes_complementaires or ''
                        new_notes = f"{current_notes}\n[MOBILE] {update_data.get('notes', '')}"
                        
                        intervention.write({
                            'progression_pourcentage': update_data.get('progress', 0),
                            'notes_complementaires': new_notes
                        })
                    
                    elif update_type == 'photo_upload':
                        # Traitement photos offline
                        for photo in update_data.get('photos', []):
                            try:
                                photo_binary = base64.b64decode(photo['data'])\n                                attachment = request.env['ir.attachment'].sudo().create({\n                                    'name': photo.get('name', f\"Mobile_{intervention.reference}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg\"),\n                                    'type': 'binary',\n                                    'datas': base64.b64encode(photo_binary),\n                                    'res_model': 'st.intervention',\n                                    'res_id': intervention.id,\n                                    'mimetype': 'image/jpeg'\n                                })\n                            except Exception as e:\n                                _logger.warning(f\"Erreur upload photo: {e}\")\n                    \n                    # Log activité mobile\n                    request.env['st.mobile.activity'].sudo().create({\n                        'user_id': user.id,\n                        'intervention_id': intervention.id,\n                        'activity_type': f'offline_{update_type}',\n                        'device_id': device_id,\n                        'data_json': json.dumps(update_data, default=str),\n                        'timestamp': fields.Datetime.now()\n                    })\n                    \n                    sync_results['processed'] += 1\n                    sync_results['details'].append({\n                        'intervention_id': intervention_id,\n                        'status': 'success',\n                        'message': 'Updated successfully'\n                    })\n                    \n                except Exception as e:\n                    sync_results['errors'] += 1\n                    sync_results['details'].append({\n                        'intervention_id': intervention_id,\n                        'status': 'error',\n                        'message': str(e)\n                    })\n                    _logger.error(f\"Erreur sync update: {e}\")\n            \n            # Informations de synchronisation\n            sync_info = {\n                'upload_time': fields.Datetime.now().isoformat(),\n                'total_updates': len(offline_updates),\n                'sync_status': 'completed' if sync_results['errors'] == 0 else 'partial'\n            }\n            \n            return self._format_mobile_response(\n                data=sync_results,\n                sync_info=sync_info\n            )\n            \n        except Exception as e:\n            _logger.error(f\"Erreur sync_upload: {e}\")\n            return self._format_mobile_response(error=str(e), code=500)\n    \n    # ===== UTILITAIRES MOBILE =====\n    \n    @http.route('/api/mobile/location/nearby', type='http', auth='none', methods=['GET'], csrf=False)\n    def get_nearby_interventions(self, **kwargs):\n        \"\"\"GET /api/mobile/location/nearby - Interventions à proximité\"\"\"\n        \n        # Authentification\n        auth_result = self._authenticate_mobile(\n            kwargs.get('token'), \n            kwargs.get('device_id')\n        )\n        if 'error' in auth_result:\n            return self._format_mobile_response(\n                error=auth_result['error'], \n                code=auth_result['code']\n            )\n        \n        try:\n            lat = float(kwargs.get('lat', 0))\n            lng = float(kwargs.get('lng', 0))\n            radius_km = float(kwargs.get('radius', 5))  # 5km par défaut\n            \n            if not lat or not lng:\n                return self._format_mobile_response(\n                    error=\"Latitude and longitude required\", \n                    code=400\n                )\n            \n            # Recherche interventions avec coordonnées\n            interventions = request.env['st.intervention'].search([\n                ('coordonnees_gps', '!=', False),\n                ('state', 'in', ['planifie', 'en_cours'])\n            ])\n            \n            nearby_interventions = []\n            \n            for intervention in interventions:\n                try:\n                    int_lat, int_lng = map(float, intervention.coordonnees_gps.split(','))\n                    \n                    # Calcul distance\n                    import math\n                    R = 6371  # Rayon terre en km\n                    dlat = math.radians(int_lat - lat)\n                    dlng = math.radians(int_lng - lng)\n                    a = (math.sin(dlat/2) * math.sin(dlat/2) + \n                         math.cos(math.radians(lat)) * math.cos(math.radians(int_lat)) * \n                         math.sin(dlng/2) * math.sin(dlng/2))\n                    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))\n                    distance = R * c\n                    \n                    if distance <= radius_km:\n                        nearby_interventions.append({\n                            'id': intervention.id,\n                            'reference': intervention.reference,\n                            'title': intervention.name,\n                            'state': intervention.state,\n                            'priority': intervention.priorite_municipale,\n                            'domain': intervention.domaine_technique,\n                            'distance_km': round(distance, 2),\n                            'location': {\n                                'address': intervention.adresse_intervention,\n                                'coordinates': intervention.coordonnees_gps\n                            },\n                            'is_assigned': request.env.user.employee_id in intervention.agents_ids\n                        })\n                        \n                except (ValueError, AttributeError):\n                    continue\n            \n            # Tri par distance\n            nearby_interventions.sort(key=lambda x: x['distance_km'])\n            \n            return self._format_mobile_response(\n                data={\n                    'interventions': nearby_interventions,\n                    'search_center': {'lat': lat, 'lng': lng},\n                    'radius_km': radius_km,\n                    'total_found': len(nearby_interventions)\n                }\n            )\n            \n        except Exception as e:\n            _logger.error(f\"Erreur get_nearby_interventions: {e}\")\n            return self._format_mobile_response(error=str(e), code=500)\n    \n    @http.route('/api/mobile/emergency/report', type='json', auth='none', methods=['POST'], csrf=False)\n    def report_emergency(self, **kwargs):\n        \"\"\"POST /api/mobile/emergency/report - Signalement urgence terrain\"\"\"\n        \n        try:\n            data = request.jsonrequest\n            token = request.httprequest.headers.get('Authorization', '').replace('Bearer ', '')\n            device_id = data.get('device_id')\n            \n            # Authentification\n            auth_result = self._authenticate_mobile(token, device_id)\n            if 'error' in auth_result:\n                return self._format_mobile_response(\n                    error=auth_result['error'], \n                    code=auth_result['code']\n                )\n            \n            user = auth_result['user']\n            \n            # Validation données urgence\n            required_fields = ['description', 'location', 'emergency_type']\n            for field in required_fields:\n                if field not in data:\n                    return self._format_mobile_response(\n                        error=f\"Missing required field: {field}\", \n                        code=400\n                    )\n            \n            # Création intervention urgente\n            emergency_data = {\n                'commune_id': user.commune_ids[0].id if user.commune_ids else None,\n                'description_probleme': data['description'],\n                'domaine_technique': data.get('emergency_type', 'voirie'),\n                'type_intervention': 'urgence',\n                'priorite_municipale': 'urgente',\n                'adresse_intervention': data['location'].get('address'),\n                'coordonnees_gps': data['location'].get('coordinates'),\n                'signalement_agent_id': user.employee_id.id if user.employee_id else None,\n                'date_planifiee': fields.Datetime.now(),\n                'notes_complementaires': f\"[URGENCE TERRAIN] Signalé par {user.name} via mobile\"\n            }\n            \n            # Photos urgence\n            if data.get('photos'):\n                emergency_data['photos_urgence'] = True\n            \n            intervention = request.env['st.intervention'].create(emergency_data)\n            \n            # Traitement photos\n            if data.get('photos'):\n                for photo_data in data['photos']:\n                    try:\n                        photo_binary = base64.b64decode(photo_data['data'])\n                        attachment = request.env['ir.attachment'].sudo().create({\n                            'name': f\"Emergency_{intervention.reference}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg\",\n                            'type': 'binary',\n                            'datas': base64.b64encode(photo_binary),\n                            'res_model': 'st.intervention',\n                            'res_id': intervention.id,\n                            'mimetype': 'image/jpeg'\n                        })\n                    except Exception as e:\n                        _logger.warning(f\"Erreur traitement photo urgence: {e}\")\n            \n            # Notifications urgence\n            try:\n                intervention._send_emergency_notifications()\n            except Exception as e:\n                _logger.warning(f\"Erreur notifications urgence: {e}\")\n            \n            # Log activité\n            request.env['st.mobile.activity'].sudo().create({\n                'user_id': user.id,\n                'intervention_id': intervention.id,\n                'activity_type': 'emergency_report',\n                'device_id': device_id,\n                'location_gps': data['location'].get('coordinates'),\n                'data_json': json.dumps(data, default=str),\n                'timestamp': fields.Datetime.now()\n            })\n            \n            response_data = {\n                'emergency_report': {\n                    'id': intervention.id,\n                    'reference': intervention.reference,\n                    'status': 'reported',\n                    'priority': 'urgent'\n                },\n                'next_steps': [\n                    'Emergency has been reported to dispatch',\n                    'Response team will be notified',\n                    'You will receive updates on intervention status'\n                ]\n            }\n            \n            return self._format_mobile_response(\n                data=response_data,\n                sync_info={'action': 'emergency_reported'}\n            )\n            \n        except Exception as e:\n            _logger.error(f\"Erreur report_emergency: {e}\")\n            return self._format_mobile_response(error=str(e), code=500)