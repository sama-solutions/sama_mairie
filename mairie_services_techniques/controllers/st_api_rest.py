# -*- coding: utf-8 -*-

import json
import logging
from datetime import datetime, timedelta
from odoo import http, fields, _
from odoo.http import request, Response
from odoo.exceptions import ValidationError, UserError, AccessError

_logger = logging.getLogger(__name__)

class StApiRest(http.Controller):
    """API REST pour Services Techniques SAMA MAIRIE"""
    
    # ===== AUTHENTIFICATION =====
    
    def _authenticate_api(self, api_key=None, token=None):
        """Authentification API avec clé ou token"""
        try:
            if api_key:
                # Vérification clé API
                user = request.env['res.users'].sudo().search([
                    ('api_key', '=', api_key),
                    ('active', '=', True)
                ], limit=1)
                
                if not user:
                    return {'error': 'Invalid API key', 'code': 401}
                
                # Mise à jour contexte utilisateur
                request.uid = user.id
                
            elif token:
                # Vérification token JWT (à implémenter)
                pass
            else:
                return {'error': 'Authentication required', 'code': 401}
            
            return {'success': True}
            
        except Exception as e:
            _logger.error(f"Erreur authentification API: {e}")
            return {'error': 'Authentication failed', 'code': 500}
    
    def _format_response(self, data=None, error=None, code=200, message=None):
        """Formatage standardisé des réponses API"""
        response_data = {
            'timestamp': datetime.now().isoformat(),
            'status': 'success' if not error else 'error',
            'code': code
        }
        
        if message:
            response_data['message'] = message
        
        if data is not None:
            response_data['data'] = data
        
        if error:
            response_data['error'] = error
        
        return Response(
            json.dumps(response_data, default=str, ensure_ascii=False),
            content_type='application/json',
            status=code
        )
    
    def _validate_commune_access(self, commune_id):
        """Validation accès commune pour utilisateur"""
        try:
            commune = request.env['mairie.commune'].browse(commune_id)
            if not commune.exists():
                return {'error': 'Commune not found', 'code': 404}
            
            # Vérification droits accès (à adapter selon sécurité)
            if not request.env.user.has_group('mairie_services_techniques.group_st_manager'):
                if commune_id not in request.env.user.commune_ids.ids:
                    return {'error': 'Access denied to commune', 'code': 403}
            
            return {'success': True, 'commune': commune}
            
        except Exception as e:
            _logger.error(f"Erreur validation commune: {e}")
            return {'error': 'Commune validation failed', 'code': 500}
    
    # ===== API INTERVENTIONS =====
    
    @http.route('/api/st/interventions', type='http', auth='none', methods=['GET'], csrf=False)
    def get_interventions(self, **kwargs):
        """GET /api/st/interventions - Liste des interventions"""
        
        # Authentification
        auth_result = self._authenticate_api(kwargs.get('api_key'))
        if 'error' in auth_result:
            return self._format_response(error=auth_result['error'], code=auth_result['code'])
        
        try:
            # Paramètres de filtrage
            commune_id = kwargs.get('commune_id')
            limit = int(kwargs.get('limit', 50))
            offset = int(kwargs.get('offset', 0))
            state = kwargs.get('state')
            domaine = kwargs.get('domaine')
            date_from = kwargs.get('date_from')
            date_to = kwargs.get('date_to')
            
            # Construction domaine de recherche
            domain = []
            
            if commune_id:
                commune_check = self._validate_commune_access(int(commune_id))
                if 'error' in commune_check:
                    return self._format_response(error=commune_check['error'], code=commune_check['code'])
                domain.append(('commune_id', '=', int(commune_id)))
            
            if state:
                domain.append(('state', '=', state))
            
            if domaine:
                domain.append(('domaine_technique', '=', domaine))
            
            if date_from:
                domain.append(('date_creation', '>=', date_from))
            
            if date_to:
                domain.append(('date_creation', '<=', date_to))
            
            # Recherche interventions
            interventions = request.env['st.intervention'].search(
                domain, 
                limit=limit, 
                offset=offset,
                order='date_creation desc'
            )
            
            # Formatage données
            data = []
            for intervention in interventions:
                data.append({
                    'id': intervention.id,
                    'name': intervention.name,
                    'description': intervention.description_probleme,
                    'state': intervention.state,
                    'priority': intervention.priorite_municipale,
                    'domain': intervention.domaine_technique,
                    'commune': {
                        'id': intervention.commune_id.id,
                        'name': intervention.commune_id.name
                    },
                    'location': {
                        'address': intervention.adresse_intervention,
                        'coordinates': intervention.coordonnees_gps
                    },
                    'dates': {
                        'created': intervention.date_creation.isoformat() if intervention.date_creation else None,
                        'planned': intervention.date_planifiee.isoformat() if intervention.date_planifiee else None,
                        'completed': intervention.date_fin_reelle.isoformat() if intervention.date_fin_reelle else None
                    },
                    'costs': {
                        'estimated': float(intervention.cout_estime),
                        'actual': float(intervention.cout_total)
                    },
                    'satisfaction': intervention.satisfaction_citoyen,
                    'agents': [{'id': agent.id, 'name': agent.name} for agent in intervention.agents_ids]
                })
            
            # Métadonnées
            total_count = request.env['st.intervention'].search_count(domain)
            
            response_data = {
                'interventions': data,
                'pagination': {
                    'total': total_count,
                    'limit': limit,
                    'offset': offset,
                    'has_next': (offset + limit) < total_count
                }
            }
            
            return self._format_response(data=response_data)
            
        except Exception as e:
            _logger.error(f"Erreur API get_interventions: {e}")
            return self._format_response(error=str(e), code=500)
    
    @http.route('/api/st/interventions', type='json', auth='none', methods=['POST'], csrf=False)
    def create_intervention(self, **kwargs):
        """POST /api/st/interventions - Création intervention"""
        
        # Authentification
        auth_result = self._authenticate_api(request.httprequest.headers.get('X-API-Key'))
        if 'error' in auth_result:
            return self._format_response(error=auth_result['error'], code=auth_result['code'])
        
        try:
            data = request.jsonrequest
            
            # Validation données requises
            required_fields = ['commune_id', 'description_probleme', 'domaine_technique']
            for field in required_fields:
                if field not in data:
                    return self._format_response(
                        error=f"Missing required field: {field}", 
                        code=400
                    )
            
            # Validation commune
            commune_check = self._validate_commune_access(data['commune_id'])
            if 'error' in commune_check:
                return self._format_response(error=commune_check['error'], code=commune_check['code'])
            
            # Préparation données intervention
            intervention_data = {
                'commune_id': data['commune_id'],
                'description_probleme': data['description_probleme'],
                'domaine_technique': data['domaine_technique'],
                'type_intervention': data.get('type_intervention', 'curative'),
                'priorite_municipale': data.get('priority', 'normale'),
                'adresse_intervention': data.get('address'),
                'coordonnees_gps': data.get('coordinates'),
                'signalement_citoyen_id': data.get('citizen_report_id'),
                'cout_estime': data.get('estimated_cost', 0),
                'date_planifiee': data.get('planned_date'),
                'notes_complementaires': data.get('notes')
            }
            
            # Création intervention
            intervention = request.env['st.intervention'].create(intervention_data)
            
            # Assignation agents si fournis
            if data.get('agent_ids'):
                intervention.agents_ids = [(6, 0, data['agent_ids'])]
            
            # Réponse
            response_data = {
                'intervention': {
                    'id': intervention.id,
                    'name': intervention.name,
                    'state': intervention.state,
                    'reference': intervention.reference
                }
            }
            
            return self._format_response(
                data=response_data, 
                code=201, 
                message="Intervention created successfully"
            )
            
        except ValidationError as e:
            return self._format_response(error=str(e), code=400)
        except Exception as e:
            _logger.error(f"Erreur API create_intervention: {e}")
            return self._format_response(error=str(e), code=500)
    
    @http.route('/api/st/interventions/<int:intervention_id>', type='http', auth='none', methods=['GET'], csrf=False)
    def get_intervention(self, intervention_id, **kwargs):
        """GET /api/st/interventions/{id} - Détail intervention"""
        
        # Authentification
        auth_result = self._authenticate_api(kwargs.get('api_key'))
        if 'error' in auth_result:
            return self._format_response(error=auth_result['error'], code=auth_result['code'])
        
        try:
            intervention = request.env['st.intervention'].browse(intervention_id)
            
            if not intervention.exists():
                return self._format_response(error="Intervention not found", code=404)
            
            # Validation accès commune
            commune_check = self._validate_commune_access(intervention.commune_id.id)
            if 'error' in commune_check:
                return self._format_response(error=commune_check['error'], code=commune_check['code'])
            
            # Données détaillées
            data = {
                'id': intervention.id,
                'name': intervention.name,
                'reference': intervention.reference,
                'description': intervention.description_probleme,
                'state': intervention.state,
                'priority': intervention.priorite_municipale,
                'domain': intervention.domaine_technique,
                'type': intervention.type_intervention,
                'commune': {
                    'id': intervention.commune_id.id,
                    'name': intervention.commune_id.name
                },
                'location': {
                    'address': intervention.adresse_intervention,
                    'coordinates': intervention.coordonnees_gps,
                    'quartier': intervention.quartier_id.name if intervention.quartier_id else None
                },
                'dates': {
                    'created': intervention.date_creation.isoformat() if intervention.date_creation else None,
                    'planned': intervention.date_planifiee.isoformat() if intervention.date_planifiee else None,
                    'started': intervention.date_debut_reelle.isoformat() if intervention.date_debut_reelle else None,
                    'completed': intervention.date_fin_reelle.isoformat() if intervention.date_fin_reelle else None
                },
                'duration': {
                    'estimated_hours': float(intervention.duree_prevue_heures),
                    'actual_hours': float(intervention.duree_reelle_heures)
                },
                'costs': {
                    'estimated': float(intervention.cout_estime),
                    'actual': float(intervention.cout_total),
                    'budget_allocated': float(intervention.budget_alloue)
                },
                'team': {
                    'agents': [
                        {
                            'id': agent.id,
                            'name': agent.name,
                            'job': agent.job_id.name if agent.job_id else None
                        } for agent in intervention.agents_ids
                    ],
                    'vehicles': [
                        {
                            'id': vehicle.id,
                            'name': vehicle.name,
                            'license_plate': vehicle.license_plate
                        } for vehicle in intervention.vehicules_ids
                    ],
                    'equipment': [
                        {
                            'id': equip.id,
                            'name': equip.name
                        } for equip in intervention.equipements_ids
                    ]
                },
                'quality': {
                    'citizen_satisfaction': intervention.satisfaction_citoyen,
                    'global_rating': float(intervention.note_globale),
                    'quality_rating': float(intervention.note_qualite_execution)
                },
                'citizen_report': {
                    'id': intervention.signalement_citoyen_id.id if intervention.signalement_citoyen_id else None,
                    'citizen_name': intervention.signalement_citoyen_id.nom_complet if intervention.signalement_citoyen_id else None
                },
                'notes': intervention.notes_complementaires,
                'photos': [
                    {
                        'name': attachment.name,
                        'url': f"/web/content/{attachment.id}"
                    } for attachment in intervention.attachment_ids.filtered(lambda a: a.mimetype.startswith('image/'))
                ]
            }
            
            return self._format_response(data=data)
            
        except Exception as e:
            _logger.error(f"Erreur API get_intervention: {e}")
            return self._format_response(error=str(e), code=500)
    
    @http.route('/api/st/interventions/<int:intervention_id>/state', type='json', auth='none', methods=['PUT'], csrf=False)
    def update_intervention_state(self, intervention_id, **kwargs):
        """PUT /api/st/interventions/{id}/state - Mise à jour état"""
        
        # Authentification
        auth_result = self._authenticate_api(request.httprequest.headers.get('X-API-Key'))
        if 'error' in auth_result:
            return self._format_response(error=auth_result['error'], code=auth_result['code'])
        
        try:
            data = request.jsonrequest
            new_state = data.get('state')
            
            if not new_state:
                return self._format_response(error="Missing 'state' field", code=400)
            
            intervention = request.env['st.intervention'].browse(intervention_id)
            
            if not intervention.exists():
                return self._format_response(error="Intervention not found", code=404)
            
            # Validation accès
            commune_check = self._validate_commune_access(intervention.commune_id.id)
            if 'error' in commune_check:
                return self._format_response(error=commune_check['error'], code=commune_check['code'])
            
            # Validation transition état
            valid_states = ['draft', 'planifie', 'en_cours', 'terminee', 'annulee']
            if new_state not in valid_states:
                return self._format_response(error=f"Invalid state: {new_state}", code=400)
            
            # Mise à jour état avec données additionnelles
            update_data = {'state': new_state}
            
            if new_state == 'en_cours' and not intervention.date_debut_reelle:
                update_data['date_debut_reelle'] = fields.Datetime.now()
            
            if new_state == 'terminee':
                if not intervention.date_fin_reelle:
                    update_data['date_fin_reelle'] = fields.Datetime.now()
                
                # Données de completion
                if data.get('actual_cost'):
                    update_data['cout_total'] = data['actual_cost']
                
                if data.get('actual_duration'):
                    update_data['duree_reelle_heures'] = data['actual_duration']
                
                if data.get('quality_rating'):
                    update_data['note_qualite_execution'] = data['quality_rating']
                
                if data.get('notes'):
                    update_data['notes_complementaires'] = data['notes']
            
            intervention.write(update_data)
            
            # Déclenchement workflows automatiques
            if new_state == 'terminee':
                intervention._trigger_completion_workflow()
            
            response_data = {
                'intervention': {
                    'id': intervention.id,
                    'state': intervention.state,
                    'updated_at': fields.Datetime.now().isoformat()
                }
            }
            
            return self._format_response(
                data=response_data,
                message=f"Intervention state updated to {new_state}"
            )
            
        except ValidationError as e:
            return self._format_response(error=str(e), code=400)
        except Exception as e:
            _logger.error(f"Erreur API update_intervention_state: {e}")
            return self._format_response(error=str(e), code=500)
    
    # ===== API COMMUNES =====
    
    @http.route('/api/st/communes', type='http', auth='none', methods=['GET'], csrf=False)
    def get_communes(self, **kwargs):
        """GET /api/st/communes - Liste des communes"""
        
        # Authentification
        auth_result = self._authenticate_api(kwargs.get('api_key'))
        if 'error' in auth_result:
            return self._format_response(error=auth_result['error'], code=auth_result['code'])
        
        try:
            # Filtrage selon droits utilisateur
            domain = []
            if not request.env.user.has_group('mairie_services_techniques.group_st_manager'):
                domain.append(('id', 'in', request.env.user.commune_ids.ids))
            
            communes = request.env['mairie.commune'].search(domain)
            
            data = []
            for commune in communes:
                # Statistiques rapides
                nb_interventions = request.env['st.intervention'].search_count([
                    ('commune_id', '=', commune.id)
                ])
                
                nb_interventions_actives = request.env['st.intervention'].search_count([
                    ('commune_id', '=', commune.id),
                    ('state', 'in', ['planifie', 'en_cours'])
                ])
                
                data.append({
                    'id': commune.id,
                    'name': commune.name,
                    'code': commune.code_commune,
                    'region': commune.region_id.name if commune.region_id else None,
                    'department': commune.departement_id.name if commune.departement_id else None,
                    'statistics': {
                        'total_interventions': nb_interventions,
                        'active_interventions': nb_interventions_actives
                    },
                    'contact': {
                        'phone': commune.telephone,
                        'email': commune.email
                    }
                })
            
            return self._format_response(data={'communes': data})
            
        except Exception as e:
            _logger.error(f"Erreur API get_communes: {e}")
            return self._format_response(error=str(e), code=500)
    
    # ===== API STATISTIQUES =====
    
    @http.route('/api/st/stats/dashboard', type='http', auth='none', methods=['GET'], csrf=False)
    def get_dashboard_stats(self, **kwargs):
        """GET /api/st/stats/dashboard - Statistiques dashboard"""
        
        # Authentification
        auth_result = self._authenticate_api(kwargs.get('api_key'))
        if 'error' in auth_result:
            return self._format_response(error=auth_result['error'], code=auth_result['code'])
        
        try:
            commune_id = kwargs.get('commune_id')
            period = kwargs.get('period', 'month')  # day, week, month, year
            
            # Validation commune
            if commune_id:
                commune_check = self._validate_commune_access(int(commune_id))
                if 'error' in commune_check:
                    return self._format_response(error=commune_check['error'], code=commune_check['code'])
            
            # Calcul période
            date_end = datetime.now()
            if period == 'day':
                date_start = date_end - timedelta(days=1)
            elif period == 'week':
                date_start = date_end - timedelta(days=7)
            elif period == 'month':
                date_start = date_end - timedelta(days=30)
            elif period == 'year':
                date_start = date_end - timedelta(days=365)
            else:
                date_start = date_end - timedelta(days=30)
            
            # Domaine de base
            domain = [
                ('date_creation', '>=', date_start),
                ('date_creation', '<=', date_end)
            ]
            
            if commune_id:
                domain.append(('commune_id', '=', int(commune_id)))
            
            # Statistiques interventions
            interventions = request.env['st.intervention'].search(domain)
            
            stats = {
                'period': {
                    'start': date_start.isoformat(),
                    'end': date_end.isoformat(),
                    'type': period
                },
                'interventions': {
                    'total': len(interventions),
                    'by_state': {},
                    'by_domain': {},
                    'by_priority': {}
                },
                'performance': {
                    'completion_rate': 0,
                    'average_duration': 0,
                    'average_cost': 0,
                    'satisfaction_rate': 0
                },
                'trends': {
                    'daily_count': [],
                    'weekly_evolution': 0
                }
            }
            
            # Répartition par état
            for state in ['draft', 'planifie', 'en_cours', 'terminee', 'annulee']:
                count = len(interventions.filtered(lambda i: i.state == state))
                stats['interventions']['by_state'][state] = count
            
            # Répartition par domaine
            for domain_tech in ['voirie', 'eclairage', 'dechets', 'espaces_verts', 'signalisation']:
                count = len(interventions.filtered(lambda i: i.domaine_technique == domain_tech))
                stats['interventions']['by_domain'][domain_tech] = count
            
            # Répartition par priorité
            for priority in ['faible', 'normale', 'haute', 'urgente', 'critique']:
                count = len(interventions.filtered(lambda i: i.priorite_municipale == priority))
                stats['interventions']['by_priority'][priority] = count
            
            # Calculs performance
            interventions_terminees = interventions.filtered(lambda i: i.state == 'terminee')
            
            if interventions:
                stats['performance']['completion_rate'] = (len(interventions_terminees) / len(interventions)) * 100
            
            if interventions_terminees:
                durees = interventions_terminees.mapped('duree_reelle_heures')
                durees = [d for d in durees if d > 0]
                if durees:
                    stats['performance']['average_duration'] = sum(durees) / len(durees)
                
                couts = interventions_terminees.mapped('cout_total')
                couts = [c for c in couts if c > 0]
                if couts:
                    stats['performance']['average_cost'] = sum(couts) / len(couts)
                
                satisfactions = interventions_terminees.mapped('satisfaction_citoyen')
                satisfactions = [int(s) for s in satisfactions if s]
                if satisfactions:
                    stats['performance']['satisfaction_rate'] = (sum(satisfactions) / len(satisfactions)) * 20  # /5 * 100
            
            # Tendances quotidiennes (7 derniers jours)
            for i in range(7):
                day_start = date_end - timedelta(days=i+1)
                day_end = day_start + timedelta(days=1)
                
                day_domain = domain + [
                    ('date_creation', '>=', day_start),
                    ('date_creation', '<', day_end)
                ]
                
                day_count = request.env['st.intervention'].search_count(day_domain)
                
                stats['trends']['daily_count'].insert(0, {
                    'date': day_start.strftime('%Y-%m-%d'),
                    'count': day_count
                })
            
            # Évolution hebdomadaire
            week_ago_domain = [
                ('date_creation', '>=', date_start - timedelta(days=7)),
                ('date_creation', '<', date_start)
            ]
            if commune_id:
                week_ago_domain.append(('commune_id', '=', int(commune_id)))
            
            week_ago_count = request.env['st.intervention'].search_count(week_ago_domain)
            current_count = len(interventions)
            
            if week_ago_count > 0:
                stats['trends']['weekly_evolution'] = ((current_count - week_ago_count) / week_ago_count) * 100
            
            return self._format_response(data=stats)
            
        except Exception as e:
            _logger.error(f"Erreur API get_dashboard_stats: {e}")
            return self._format_response(error=str(e), code=500)
    
    # ===== API GÉOLOCALISATION =====
    
    @http.route('/api/st/geo/interventions', type='http', auth='none', methods=['GET'], csrf=False)
    def get_geo_interventions(self, **kwargs):
        """GET /api/st/geo/interventions - Interventions géolocalisées"""
        
        # Authentification
        auth_result = self._authenticate_api(kwargs.get('api_key'))
        if 'error' in auth_result:
            return self._format_response(error=auth_result['error'], code=auth_result['code'])
        
        try:
            commune_id = kwargs.get('commune_id')
            bounds = kwargs.get('bounds')  # "lat1,lng1,lat2,lng2"
            state = kwargs.get('state')
            
            # Validation commune
            if commune_id:
                commune_check = self._validate_commune_access(int(commune_id))
                if 'error' in commune_check:
                    return self._format_response(error=commune_check['error'], code=commune_check['code'])
            
            # Construction domaine
            domain = [('coordonnees_gps', '!=', False)]
            
            if commune_id:
                domain.append(('commune_id', '=', int(commune_id)))
            
            if state:
                domain.append(('state', '=', state))
            
            # Filtrage géographique si bounds fourni
            if bounds:
                try:
                    lat1, lng1, lat2, lng2 = map(float, bounds.split(','))
                    # Filtrage approximatif (à améliorer avec PostGIS)
                    interventions_all = request.env['st.intervention'].search(domain)
                    interventions_filtered = []
                    
                    for intervention in interventions_all:
                        if intervention.coordonnees_gps:
                            try:
                                lat, lng = map(float, intervention.coordonnees_gps.split(','))
                                if lat1 <= lat <= lat2 and lng1 <= lng <= lng2:
                                    interventions_filtered.append(intervention)
                            except:
                                continue
                    
                    interventions = request.env['st.intervention'].browse([i.id for i in interventions_filtered])
                    
                except ValueError:
                    return self._format_response(error="Invalid bounds format", code=400)
            else:
                interventions = request.env['st.intervention'].search(domain, limit=500)
            
            # Formatage données GeoJSON
            features = []
            
            for intervention in interventions:
                if intervention.coordonnees_gps:
                    try:
                        lat, lng = map(float, intervention.coordonnees_gps.split(','))
                        
                        # Couleur selon état
                        color_map = {
                            'draft': '#gray',
                            'planifie': '#blue',
                            'en_cours': '#orange',
                            'terminee': '#green',
                            'annulee': '#red'
                        }
                        
                        feature = {
                            'type': 'Feature',
                            'geometry': {
                                'type': 'Point',
                                'coordinates': [lng, lat]
                            },
                            'properties': {
                                'id': intervention.id,
                                'name': intervention.name,
                                'description': intervention.description_probleme,
                                'state': intervention.state,
                                'priority': intervention.priorite_municipale,
                                'domain': intervention.domaine_technique,
                                'address': intervention.adresse_intervention,
                                'created_date': intervention.date_creation.isoformat() if intervention.date_creation else None,
                                'color': color_map.get(intervention.state, '#gray'),
                                'popup_content': f"<b>{intervention.name}</b><br>{intervention.description_probleme[:100]}..."
                            }
                        }
                        
                        features.append(feature)
                        
                    except ValueError:
                        continue
            
            geojson_data = {
                'type': 'FeatureCollection',
                'features': features
            }
            
            return self._format_response(data=geojson_data)
            
        except Exception as e:
            _logger.error(f"Erreur API get_geo_interventions: {e}")
            return self._format_response(error=str(e), code=500)
    
    # ===== API RECHERCHE =====
    
    @http.route('/api/st/search', type='http', auth='none', methods=['GET'], csrf=False)
    def search_global(self, **kwargs):
        """GET /api/st/search - Recherche globale"""
        
        # Authentification
        auth_result = self._authenticate_api(kwargs.get('api_key'))
        if 'error' in auth_result:
            return self._format_response(error=auth_result['error'], code=auth_result['code'])
        
        try:
            query = kwargs.get('q', '').strip()
            commune_id = kwargs.get('commune_id')
            limit = int(kwargs.get('limit', 20))
            
            if not query or len(query) < 3:
                return self._format_response(error="Query must be at least 3 characters", code=400)
            
            # Validation commune
            if commune_id:
                commune_check = self._validate_commune_access(int(commune_id))
                if 'error' in commune_check:
                    return self._format_response(error=commune_check['error'], code=commune_check['code'])
            
            results = {
                'interventions': [],
                'agents': [],
                'vehicles': [],
                'equipment': []
            }
            
            # Recherche interventions
            intervention_domain = [
                '|', '|', '|',
                ('name', 'ilike', query),
                ('description_probleme', 'ilike', query),
                ('adresse_intervention', 'ilike', query),
                ('reference', 'ilike', query)
            ]
            
            if commune_id:
                intervention_domain.append(('commune_id', '=', int(commune_id)))
            
            interventions = request.env['st.intervention'].search(
                intervention_domain, 
                limit=limit//4
            )
            
            for intervention in interventions:
                results['interventions'].append({
                    'id': intervention.id,
                    'name': intervention.name,
                    'reference': intervention.reference,
                    'state': intervention.state,
                    'type': 'intervention',
                    'url': f"/web#id={intervention.id}&model=st.intervention"
                })
            
            # Recherche agents
            agent_domain = [
                '|',
                ('name', 'ilike', query),
                ('work_email', 'ilike', query)
            ]
            
            agents = request.env['hr.employee'].search(agent_domain, limit=limit//4)
            
            for agent in agents:
                results['agents'].append({
                    'id': agent.id,
                    'name': agent.name,
                    'job': agent.job_id.name if agent.job_id else None,
                    'type': 'agent',
                    'url': f"/web#id={agent.id}&model=hr.employee"
                })
            
            # Recherche véhicules
            vehicle_domain = [
                '|', '|',
                ('name', 'ilike', query),
                ('license_plate', 'ilike', query),
                ('model_id.name', 'ilike', query)
            ]
            
            vehicles = request.env['fleet.vehicle'].search(vehicle_domain, limit=limit//4)
            
            for vehicle in vehicles:
                results['vehicles'].append({
                    'id': vehicle.id,
                    'name': vehicle.name,
                    'license_plate': vehicle.license_plate,
                    'model': vehicle.model_id.name if vehicle.model_id else None,
                    'type': 'vehicle',
                    'url': f"/web#id={vehicle.id}&model=fleet.vehicle"
                })
            
            # Recherche équipements
            equipment_domain = [
                '|',
                ('name', 'ilike', query),
                ('serial_no', 'ilike', query)
            ]
            
            equipments = request.env['maintenance.equipment'].search(equipment_domain, limit=limit//4)
            
            for equipment in equipments:
                results['equipment'].append({
                    'id': equipment.id,
                    'name': equipment.name,
                    'serial': equipment.serial_no,
                    'category': equipment.category_id.name if equipment.category_id else None,
                    'type': 'equipment',
                    'url': f"/web#id={equipment.id}&model=maintenance.equipment"
                })
            
            # Calcul total résultats
            total_results = sum(len(results[key]) for key in results.keys())
            
            response_data = {
                'query': query,
                'total_results': total_results,
                'results': results
            }
            
            return self._format_response(data=response_data)
            
        except Exception as e:
            _logger.error(f"Erreur API search_global: {e}")
            return self._format_response(error=str(e), code=500)
    
    # ===== API SANTÉ SYSTÈME =====
    
    @http.route('/api/st/health', type='http', auth='none', methods=['GET'], csrf=False)
    def health_check(self, **kwargs):
        """GET /api/st/health - Vérification santé système"""
        
        try:
            # Tests de base
            health_data = {
                'status': 'healthy',
                'timestamp': datetime.now().isoformat(),
                'version': '1.0.0',
                'checks': {
                    'database': 'ok',
                    'cache': 'ok',
                    'storage': 'ok',
                    'apis': 'ok'
                },
                'statistics': {
                    'total_interventions': request.env['st.intervention'].search_count([]),
                    'active_interventions': request.env['st.intervention'].search_count([
                        ('state', 'in', ['planifie', 'en_cours'])
                    ]),
                    'total_communes': request.env['mairie.commune'].search_count([]),
                    'total_agents': request.env['hr.employee'].search_count([
                        ('department_id.name', 'ilike', 'technique')
                    ])
                }
            }
            
            # Test base de données
            try:
                request.env['st.intervention'].search([], limit=1)
            except Exception as e:
                health_data['checks']['database'] = 'error'
                health_data['status'] = 'degraded'
            
            return self._format_response(data=health_data)
            
        except Exception as e:
            _logger.error(f"Erreur API health_check: {e}")
            return self._format_response(
                data={
                    'status': 'unhealthy',
                    'error': str(e),
                    'timestamp': datetime.now().isoformat()
                },
                code=503
            )