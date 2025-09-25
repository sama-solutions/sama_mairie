# -*- coding: utf-8 -*-

from odoo import http, fields, _
from odoo.http import request
import json
import logging
from datetime import datetime, timedelta

_logger = logging.getLogger(__name__)

class EnvApiDashboard(http.Controller):
    """API Dashboard Environnemental Temps Réel"""
    
    @http.route('/env/api/dashboard/data', type='json', auth='user', methods=['GET'])
    def get_dashboard_data(self, **kwargs):
        """Données complètes dashboard temps réel"""
        try:
            commune_id = request.env.user.company_id.id
            
            # Collecte données
            kpis = self._get_kpis(commune_id)
            charts_data = self._get_charts_data(commune_id)
            map_data = self._get_map_data(commune_id)
            sensors_data = self._get_sensors_data(commune_id)
            interventions_data = self._get_interventions_data(commune_id)
            alerts_data = self._get_alerts_data(commune_id)
            
            return {
                'status': 'success',
                'timestamp': fields.Datetime.now().isoformat(),
                'kpis': kpis,
                'charts': charts_data,
                'map_data': map_data,
                'sensors': sensors_data,
                'interventions': interventions_data,
                'alerts': alerts_data
            }
            
        except Exception as e:
            _logger.error(f"Erreur API dashboard: {e}")
            return {
                'status': 'error',
                'message': str(e)
            }
    
    def _get_kpis(self, commune_id):
        """KPI principaux temps réel"""
        # Qualité air moyenne dernière heure
        pollutions_air = request.env['env.pollution'].search([
            ('commune_id', '=', commune_id),
            ('type_pollution', '=', 'air'),
            ('date_mesure', '>=', fields.Datetime.now() - timedelta(hours=1))
        ])
        
        air_quality = 0
        if pollutions_air:
            air_quality = sum(pollutions_air.mapped('indice_numerique')) / len(pollutions_air)
        
        # Niveau déchets moyen
        conteneurs = request.env['env.conteneur'].search([
            ('zone_id.commune_id', '=', commune_id),
            ('state', '=', 'operationnel')
        ])
        
        waste_level = 0
        if conteneurs:
            waste_level = sum(conteneurs.mapped('niveau_actuel')) / len(conteneurs)
        
        # Production énergie aujourd'hui
        energies = request.env['env.energie'].search([
            ('commune_id', '=', commune_id),
            ('state', '=', 'operationnel')
        ])
        
        energy_production = sum(energies.mapped('production_quotidienne'))
        
        # Alertes actives
        alertes_pollution = request.env['env.pollution'].search_count([
            ('commune_id', '=', commune_id),
            ('alerte_active', '=', True)
        ])
        
        alertes_dechets = request.env['env.gestion.dechets'].search_count([
            ('commune_id', '=', commune_id),
            ('alerte_collecte', '=', True)
        ])
        
        active_alerts = alertes_pollution + alertes_dechets
        
        # Indicateurs performance
        dechets_mois = request.env['env.gestion.dechets'].search([
            ('commune_id', '=', commune_id),
            ('date_collecte', '>=', fields.Date.today().replace(day=1))
        ])
        
        recycling_rate = 0
        collection_efficiency = 0
        if dechets_mois:
            tonnage_total = sum(dechets_mois.mapped('tonnage_collecte'))
            tonnage_recycle = sum(dechets_mois.mapped('tonnage_recycle'))
            if tonnage_total > 0:
                recycling_rate = (tonnage_recycle / tonnage_total) * 100
            
            scores = dechets_mois.mapped('score_efficacite')
            if scores:
                collection_efficiency = (sum(scores) / len(scores)) * 10  # Conversion 0-10 vers 0-100
        
        # Impact environnemental
        co2_reduction = sum(energies.mapped('reduction_co2'))
        trees_equivalent = sum(energies.mapped('equivalent_arbres'))
        
        # Économies énergie
        renewable_production = sum(energies.mapped('production_quotidienne'))
        energy_savings = sum(energies.mapped('economies_fcfa')) / 30  # Moyenne journalière
        
        return {
            'air_quality': round(air_quality, 1),
            'waste_level': round(waste_level, 1),
            'energy_production': round(energy_production, 1),
            'active_alerts': active_alerts,
            'recycling_rate': round(recycling_rate, 1),
            'collection_efficiency': round(collection_efficiency, 1),
            'co2_reduction': round(co2_reduction, 2),
            'trees_equivalent': int(trees_equivalent),
            'renewable_production': round(renewable_production, 1),
            'energy_savings': round(energy_savings, 0)
        }
    
    def _get_charts_data(self, commune_id):
        """Données graphiques temps réel"""
        # Évolution qualité air 24h
        air_quality_data = self._get_air_quality_evolution(commune_id)
        
        # Niveaux conteneurs déchets
        waste_levels_data = self._get_waste_levels_data(commune_id)
        
        return {
            'air_quality': air_quality_data,
            'waste_levels': waste_levels_data
        }
    
    def _get_air_quality_evolution(self, commune_id):
        """Évolution qualité air 24 dernières heures"""
        # Données par heure
        labels = []
        data = []
        
        for i in range(24):
            heure_debut = fields.Datetime.now() - timedelta(hours=23-i)
            heure_fin = heure_debut + timedelta(hours=1)
            
            pollutions = request.env['env.pollution'].search([
                ('commune_id', '=', commune_id),
                ('type_pollution', '=', 'air'),
                ('date_mesure', '>=', heure_debut),
                ('date_mesure', '<', heure_fin)
            ])
            
            if pollutions:
                moyenne = sum(pollutions.mapped('indice_numerique')) / len(pollutions)
            else:
                moyenne = 0
            
            labels.append(heure_debut.strftime('%H:%M'))
            data.append(round(moyenne, 1))
        
        return {
            'labels': labels,
            'data': data
        }
    
    def _get_waste_levels_data(self, commune_id):
        """Niveaux conteneurs déchets par zone"""
        zones = request.env['st.zone.collecte'].search([
            ('commune_id', '=', commune_id)
        ])
        
        labels = []
        data = []
        
        for zone in zones[:10]:  # Limite 10 zones
            conteneurs = request.env['env.conteneur'].search([
                ('zone_id', '=', zone.id),
                ('state', '=', 'operationnel')
            ])
            
            if conteneurs:
                niveau_moyen = sum(conteneurs.mapped('niveau_actuel')) / len(conteneurs)
            else:
                niveau_moyen = 0
            
            labels.append(zone.name[:15])  # Limite longueur nom
            data.append(round(niveau_moyen, 1))
        
        return {
            'labels': labels,
            'data': data
        }
    
    def _get_map_data(self, commune_id):
        """Données cartographiques temps réel"""
        # Points pollution
        pollution_points = []
        pollutions_recentes = request.env['env.pollution'].search([
            ('commune_id', '=', commune_id),
            ('date_mesure', '>=', fields.Datetime.now() - timedelta(hours=2)),
            ('latitude', '!=', False),
            ('longitude', '!=', False)
        ], limit=50)
        
        for pollution in pollutions_recentes:
            pollution_points.append({
                'lat': pollution.latitude,
                'lng': pollution.longitude,
                'type': pollution.type_pollution,
                'value': pollution.valeur_mesuree,
                'unit': pollution.unite_mesure,
                'index': pollution.indice_numerique,
                'level': pollution.indice_numerique
            })
        
        # Conteneurs déchets
        waste_containers = []
        conteneurs = request.env['env.conteneur'].search([
            ('zone_id.commune_id', '=', commune_id),
            ('coordonnees_gps', '!=', False),
            ('state', '=', 'operationnel')
        ], limit=100)
        
        for conteneur in conteneurs:
            if conteneur.coordonnees_gps:
                try:
                    coords = conteneur.coordonnees_gps.split(',')
                    if len(coords) == 2:
                        waste_containers.append({
                            'lat': float(coords[0].strip()),
                            'lng': float(coords[1].strip()),
                            'name': conteneur.name,
                            'type': conteneur.type_conteneur,
                            'fill_level': conteneur.niveau_actuel
                        })
                except:
                    continue
        
        # Capteurs IoT
        sensors = []
        capteurs = request.env['env.capteur.iot'].search([
            ('commune_id', '=', commune_id),
            ('latitude', '!=', False),
            ('longitude', '!=', False)
        ], limit=100)
        
        for capteur in capteurs:
            # Détermination statut
            if capteur.derniere_communication:
                delai = (fields.Datetime.now() - capteur.derniere_communication).total_seconds() / 60
                if delai <= capteur.timeout_communication:
                    status = 'online'
                elif delai <= capteur.timeout_communication * 2:
                    status = 'warning'
                else:
                    status = 'offline'
            else:
                status = 'offline'
            
            sensors.append({
                'lat': capteur.latitude,
                'lng': capteur.longitude,
                'name': capteur.name,
                'type': capteur.type_capteur,
                'status': status,
                'battery': capteur.niveau_batterie or 0
            })
        
        return {
            'pollution': pollution_points,
            'waste_containers': waste_containers,
            'sensors': sensors
        }
    
    def _get_sensors_data(self, commune_id):
        """État capteurs IoT"""
        capteurs = request.env['env.capteur.iot'].search([
            ('commune_id', '=', commune_id)
        ])
        
        online = 0
        warning = 0
        offline = 0
        sensors_list = []
        
        for capteur in capteurs:
            # Détermination statut
            if capteur.derniere_communication:
                delai = (fields.Datetime.now() - capteur.derniere_communication).total_seconds() / 60
                if delai <= capteur.timeout_communication:
                    status = 'online'
                    online += 1
                elif delai <= capteur.timeout_communication * 2:
                    status = 'warning'
                    warning += 1
                else:
                    status = 'offline'
                    offline += 1
            else:
                status = 'offline'
                offline += 1
            
            sensors_list.append({
                'name': capteur.name,
                'type': capteur.type_capteur,
                'status': status,
                'battery': capteur.niveau_batterie or 0
            })
        
        return {
            'online': online,
            'warning': warning,
            'offline': offline,
            'total': len(capteurs),
            'list': sensors_list[:20]  # Limite affichage
        }
    
    def _get_interventions_data(self, commune_id):
        """Interventions récentes"""
        interventions = request.env['st.intervention'].search([
            ('commune_id', '=', commune_id),
            ('create_date', '>=', fields.Datetime.now() - timedelta(days=7))
        ], order='create_date desc', limit=10)
        
        interventions_data = []
        for intervention in interventions:
            priority_labels = {
                '0': 'Normale',
                '1': 'Élevée', 
                '2': 'Urgente',
                '3': 'Critique'
            }
            
            interventions_data.append({
                'name': intervention.name,
                'type': intervention.type_intervention,
                'domain': intervention.domaine_technique,
                'state': intervention.state,
                'date': intervention.create_date.strftime('%d/%m %H:%M'),
                'priority': intervention.priority,
                'priority_label': priority_labels.get(intervention.priority, 'Normale')
            })
        
        return interventions_data
    
    def _get_alerts_data(self, commune_id):
        """Alertes critiques actives"""
        alerts = []
        
        # Alertes pollution critique
        pollutions_critiques = request.env['env.pollution'].search([
            ('commune_id', '=', commune_id),
            ('niveau_alerte', 'in', ['urgence', 'critique']),
            ('alerte_active', '=', True)
        ])
        
        for pollution in pollutions_critiques:
            alerts.append({
                'type': 'pollution',
                'title': f'Pollution {pollution.type_pollution} critique',
                'description': f'Valeur: {pollution.valeur_mesuree} {pollution.unite_mesure} - '
                              f'Quartier: {pollution.quartier or "Non défini"}',
                'level': pollution.niveau_alerte,
                'timestamp': pollution.date_mesure.isoformat()
            })
        
        # Alertes collecte déchets urgente
        collectes_urgentes = request.env['env.gestion.dechets'].search([
            ('commune_id', '=', commune_id),
            ('alerte_collecte', '=', True),
            ('priority', 'in', ['2', '3'])
        ])
        
        for collecte in collectes_urgentes:
            alerts.append({
                'type': 'waste',
                'title': 'Collecte déchets urgente',
                'description': f'Niveau: {collecte.niveau_remplissage}% - '
                              f'Zone: {collecte.zone_collecte_id.name if collecte.zone_collecte_id else "Non définie"}',
                'level': 'urgence',
                'timestamp': collecte.create_date.isoformat()
            })
        
        # Capteurs défaillants
        capteurs_defaillants = request.env['env.capteur.iot'].search([
            ('commune_id', '=', commune_id),
            ('state', '=', 'defaillant')
        ])
        
        for capteur in capteurs_defaillants:
            alerts.append({
                'type': 'sensor',
                'title': 'Capteur IoT défaillant',
                'description': f'Capteur: {capteur.name} - Type: {capteur.type_capteur}',
                'level': 'alerte',
                'timestamp': capteur.write_date.isoformat()
            })
        
        # Tri par niveau criticité et date
        priority_order = {'critique': 3, 'urgence': 2, 'alerte': 1}
        alerts.sort(key=lambda x: (priority_order.get(x['level'], 0), x['timestamp']), reverse=True)
        
        return alerts[:10]  # Limite 10 alertes
    
    @http.route('/env/api/dashboard/kpi/<string:kpi_name>', type='json', auth='user', methods=['GET'])
    def get_specific_kpi(self, kpi_name, **kwargs):
        """KPI spécifique temps réel"""
        try:
            commune_id = request.env.user.company_id.id
            
            if kpi_name == 'air_quality':
                return self._get_air_quality_kpi(commune_id)
            elif kpi_name == 'waste_level':
                return self._get_waste_level_kpi(commune_id)
            elif kpi_name == 'energy_production':
                return self._get_energy_production_kpi(commune_id)
            elif kpi_name == 'active_alerts':
                return self._get_active_alerts_kpi(commune_id)
            else:
                return {'error': 'KPI non trouvé'}
                
        except Exception as e:
            _logger.error(f"Erreur KPI {kpi_name}: {e}")
            return {'error': str(e)}
    
    def _get_air_quality_kpi(self, commune_id):
        """KPI qualité air détaillé"""
        # Données dernière heure
        pollutions = request.env['env.pollution'].search([
            ('commune_id', '=', commune_id),
            ('type_pollution', '=', 'air'),
            ('date_mesure', '>=', fields.Datetime.now() - timedelta(hours=1))
        ])
        
        if not pollutions:
            return {'value': 0, 'status': 'no_data', 'trend': 'stable'}
        
        # Calcul moyenne et tendance
        indices = pollutions.mapped('indice_numerique')
        moyenne_actuelle = sum(indices) / len(indices)
        
        # Comparaison avec heure précédente
        pollutions_precedentes = request.env['env.pollution'].search([
            ('commune_id', '=', commune_id),
            ('type_pollution', '=', 'air'),
            ('date_mesure', '>=', fields.Datetime.now() - timedelta(hours=2)),
            ('date_mesure', '<', fields.Datetime.now() - timedelta(hours=1))
        ])
        
        if pollutions_precedentes:
            moyenne_precedente = sum(pollutions_precedentes.mapped('indice_numerique')) / len(pollutions_precedentes)
            if moyenne_actuelle > moyenne_precedente * 1.1:
                trend = 'up'
            elif moyenne_actuelle < moyenne_precedente * 0.9:
                trend = 'down'
            else:
                trend = 'stable'
        else:
            trend = 'stable'
        
        # Détermination statut
        if moyenne_actuelle >= 150:
            status = 'critical'
        elif moyenne_actuelle >= 100:
            status = 'bad'
        elif moyenne_actuelle >= 50:
            status = 'moderate'
        else:
            status = 'good'
        
        return {
            'value': round(moyenne_actuelle, 1),
            'status': status,
            'trend': trend,
            'count_measurements': len(pollutions),
            'max_value': max(indices),
            'min_value': min(indices)
        }
    
    @http.route('/env/api/dashboard/refresh', type='json', auth='user', methods=['POST'])
    def refresh_dashboard(self, **kwargs):
        """Actualisation forcée dashboard"""
        try:
            # Mise à jour KPI temps réel
            kpi_model = request.env['env.kpi.temps.reel']
            kpis = kpi_model.search([])
            
            for kpi in kpis:
                kpi.actualiser_kpi()
            
            return {
                'status': 'success',
                'message': 'Dashboard actualisé',
                'timestamp': fields.Datetime.now().isoformat()
            }
            
        except Exception as e:
            _logger.error(f"Erreur actualisation dashboard: {e}")
            return {
                'status': 'error',
                'message': str(e)
            }