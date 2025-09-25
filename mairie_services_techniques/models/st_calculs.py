# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import datetime, timedelta
import math
import statistics
import logging

_logger = logging.getLogger(__name__)

class StCalculsAvances(models.AbstractModel):
    """Méthodes de calculs avancés pour les services techniques"""
    
    _name = 'st.calculs.avances'
    _description = 'Calculs Avancés Services Techniques'
    
    # ===== CALCULS GÉOGRAPHIQUES =====
    @api.model
    def calculate_distance_haversine(self, lat1, lon1, lat2, lon2):
        """Calcul distance haversine entre deux points GPS (en km)"""
        if not all([lat1, lon1, lat2, lon2]):
            return 0.0
        
        try:
            R = 6371  # Rayon de la Terre en km
            
            # Conversion en radians
            lat1_rad = math.radians(float(lat1))
            lon1_rad = math.radians(float(lon1))
            lat2_rad = math.radians(float(lat2))
            lon2_rad = math.radians(float(lon2))
            
            # Différences
            dlat = lat2_rad - lat1_rad
            dlon = lon2_rad - lon1_rad
            
            # Formule haversine
            a = (math.sin(dlat/2) ** 2 + 
                 math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon/2) ** 2)
            c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
            
            distance = R * c
            return round(distance, 2)
            
        except (ValueError, TypeError):
            return 0.0
    
    @api.model
    def calculate_zone_coverage(self, centre_lat, centre_lon, rayon_km, points_list):
        """Calcul pourcentage de couverture d'une zone"""
        if not points_list:
            return 0.0
        
        points_couverts = 0
        for point in points_list:
            try:
                lat, lon = map(float, point.split(','))
                distance = self.calculate_distance_haversine(centre_lat, centre_lon, lat, lon)
                if distance <= rayon_km:
                    points_couverts += 1
            except:
                continue
        
        return (points_couverts / len(points_list)) * 100 if points_list else 0.0
    
    @api.model
    def optimize_route(self, points_gps, depot_gps=None):
        """Optimisation simple d'itinéraire (algorithme du plus proche voisin)"""
        if len(points_gps) <= 1:
            return points_gps
        
        try:
            # Point de départ (dépôt ou premier point)
            if depot_gps:
                current = depot_gps
                remaining = points_gps.copy()
            else:
                current = points_gps[0]
                remaining = points_gps[1:]
            
            route = [current]
            
            # Algorithme du plus proche voisin
            while remaining:
                current_coords = current.split(',')
                current_lat, current_lon = map(float, current_coords)
                
                distances = []
                for point in remaining:
                    point_coords = point.split(',')
                    point_lat, point_lon = map(float, point_coords)
                    distance = self.calculate_distance_haversine(
                        current_lat, current_lon, point_lat, point_lon
                    )
                    distances.append((distance, point))
                
                # Prendre le plus proche
                distances.sort(key=lambda x: x[0])
                next_point = distances[0][1]
                
                route.append(next_point)
                remaining.remove(next_point)
                current = next_point
            
            return route
            
        except Exception as e:
            _logger.error(f"Erreur optimisation route: {e}")
            return points_gps
    
    # ===== CALCULS TEMPORELS =====
    @api.model
    def calculate_working_hours(self, date_debut, date_fin, config=None):
        """Calcul heures ouvrables entre deux dates"""
        if not date_debut or not date_fin:
            return 0.0
        
        if not config:
            config = self.env['st.configuration'].get_configuration()
        
        if not config:
            return (date_fin - date_debut).total_seconds() / 3600
        
        total_hours = 0.0
        current_date = date_debut.date()
        end_date = date_fin.date()
        
        while current_date <= end_date:
            # Vérifier si jour ouvrable
            is_weekend = current_date.weekday() >= 5
            if is_weekend and not config.service_weekend:
                current_date += timedelta(days=1)
                continue
            
            # Calculer heures pour ce jour
            if current_date == date_debut.date() and current_date == end_date:
                # Même jour
                start_hour = max(date_debut.hour + date_debut.minute/60, config.heure_debut_service)
                end_hour = min(date_fin.hour + date_fin.minute/60, config.heure_fin_service)
                day_hours = max(0, end_hour - start_hour)
            elif current_date == date_debut.date():
                # Premier jour
                start_hour = max(date_debut.hour + date_debut.minute/60, config.heure_debut_service)
                day_hours = max(0, config.heure_fin_service - start_hour)
            elif current_date == end_date:
                # Dernier jour
                end_hour = min(date_fin.hour + date_fin.minute/60, config.heure_fin_service)
                day_hours = max(0, end_hour - config.heure_debut_service)
            else:
                # Jour complet
                day_hours = config.heure_fin_service - config.heure_debut_service
            
            total_hours += day_hours
            current_date += timedelta(days=1)
        
        return total_hours
    
    @api.model
    def calculate_delay_penalty(self, date_prevue, date_reelle, priorite='normale'):
        """Calcul pénalité retard selon priorité"""
        if not date_prevue or not date_reelle or date_reelle <= date_prevue:
            return 0.0
        
        retard_heures = (date_reelle - date_prevue).total_seconds() / 3600
        
        # Coefficients de pénalité selon priorité
        coefficients = {
            'critique': 10.0,
            'urgente': 5.0,
            'importante': 2.0,
            'normale': 1.0,
            'routine': 0.5
        }
        
        coefficient = coefficients.get(priorite, 1.0)
        penalite = retard_heures * coefficient
        
        return min(penalite, 100.0)  # Pénalité max 100
    
    # ===== CALCULS FINANCIERS =====
    @api.model
    def calculate_cost_main_oeuvre(self, agents_data, duree_heures, date_intervention=None, config=None):
        """Calcul détaillé coût main d'œuvre"""
        if not agents_data or not duree_heures:
            return 0.0
        
        if not config:
            config = self.env['st.configuration'].get_configuration()
        
        cout_total = 0.0
        
        for agent_data in agents_data:
            # Récupération données agent
            if isinstance(agent_data, dict):
                role = agent_data.get('role', 'agent_standard')
                heures = agent_data.get('heures', duree_heures)
            else:
                # Fallback si données simples
                role = 'agent_standard'
                heures = duree_heures
            
            # Taux horaire de base
            taux_base = config.get_taux_horaire(role) if config else 1500
            
            # Calcul majorations
            majoration_total = 0.0
            if date_intervention and config:
                majoration_total = config.calculate_majoration(date_intervention)
            
            # Coût agent
            taux_final = taux_base * (1 + majoration_total / 100)
            cout_agent = heures * taux_final
            cout_total += cout_agent
        
        return cout_total
    
    @api.model
    def calculate_cost_transport(self, distance_km, type_vehicule='leger', config=None):
        """Calcul coût transport selon distance et type véhicule"""
        if not distance_km:
            return 0.0
        
        if not config:
            config = self.env['st.configuration'].get_configuration()
        
        if config:
            cout_km = config.get_cout_transport(type_vehicule, 1)  # Coût par km
            return cout_km * distance_km
        else:
            # Coûts par défaut
            couts_defaut = {
                'leger': 150,
                'camion': 300,
                'special': 500
            }
            return couts_defaut.get(type_vehicule, 150) * distance_km
    
    @api.model
    def calculate_roi_intervention(self, cout_intervention, benefices_estimes, duree_vie_annees=5):
        """Calcul ROI d'une intervention"""
        if not cout_intervention or cout_intervention <= 0:
            return 0.0
        
        if not benefices_estimes or benefices_estimes <= 0:
            return -100.0  # Perte totale
        
        benefices_totaux = benefices_estimes * duree_vie_annees
        roi = ((benefices_totaux - cout_intervention) / cout_intervention) * 100
        
        return round(roi, 2)
    
    # ===== CALCULS STATISTIQUES =====
    @api.model
    def calculate_performance_stats(self, interventions):
        """Calcul statistiques performance d'un ensemble d'interventions"""
        if not interventions:
            return {}
        
        # Données de base
        durees_prevues = [i.duree_prevue_heures for i in interventions if i.duree_prevue_heures]
        durees_reelles = [i.duree_reelle_heures for i in interventions if i.duree_reelle_heures]
        couts = [i.cout_total for i in interventions if i.cout_total]
        notes = [i.note_globale for i in interventions if i.note_globale]
        
        stats = {
            'nombre_interventions': len(interventions),
            'interventions_terminees': len([i for i in interventions if i.state == 'terminee']),
            'taux_completion': 0.0,
            'duree_moyenne_prevue': 0.0,
            'duree_moyenne_reelle': 0.0,
            'ecart_duree_moyen': 0.0,
            'cout_moyen': 0.0,
            'cout_total': sum(couts),
            'note_moyenne': 0.0,
            'taux_satisfaction': 0.0
        }
        
        # Calculs statistiques
        if stats['nombre_interventions'] > 0:
            stats['taux_completion'] = (stats['interventions_terminees'] / stats['nombre_interventions']) * 100
        
        if durees_prevues:
            stats['duree_moyenne_prevue'] = statistics.mean(durees_prevues)
        
        if durees_reelles:
            stats['duree_moyenne_reelle'] = statistics.mean(durees_reelles)
        
        if durees_prevues and durees_reelles:
            ecarts = [r - p for r, p in zip(durees_reelles, durees_prevues) if r and p]
            if ecarts:
                stats['ecart_duree_moyen'] = statistics.mean(ecarts)
        
        if couts:
            stats['cout_moyen'] = statistics.mean(couts)
        
        if notes:
            stats['note_moyenne'] = statistics.mean(notes)
        
        # Taux satisfaction (interventions avec note >= 7/10)
        interventions_satisfaisantes = [i for i in interventions if i.note_globale and i.note_globale >= 7.0]
        if notes:
            stats['taux_satisfaction'] = (len(interventions_satisfaisantes) / len(notes)) * 100
        
        return stats
    
    @api.model
    def calculate_trend_analysis(self, data_points, periods):
        """Analyse de tendance sur une série de données"""
        if len(data_points) < 2 or len(data_points) != len(periods):
            return {'trend': 'stable', 'slope': 0.0, 'correlation': 0.0}
        
        try:
            # Calcul régression linéaire simple
            n = len(data_points)
            sum_x = sum(range(n))
            sum_y = sum(data_points)
            sum_xy = sum(i * data_points[i] for i in range(n))
            sum_x2 = sum(i * i for i in range(n))
            
            # Pente
            slope = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x * sum_x)
            
            # Coefficient de corrélation
            mean_x = sum_x / n
            mean_y = sum_y / n
            
            numerator = sum((i - mean_x) * (data_points[i] - mean_y) for i in range(n))
            denominator_x = sum((i - mean_x) ** 2 for i in range(n))
            denominator_y = sum((data_points[i] - mean_y) ** 2 for i in range(n))
            
            if denominator_x * denominator_y > 0:
                correlation = numerator / math.sqrt(denominator_x * denominator_y)
            else:
                correlation = 0.0
            
            # Détermination tendance
            if abs(slope) < 0.1:
                trend = 'stable'
            elif slope > 0:
                trend = 'croissante'
            else:
                trend = 'decroissante'
            
            return {
                'trend': trend,
                'slope': round(slope, 4),
                'correlation': round(correlation, 4)
            }
            
        except Exception as e:
            _logger.error(f"Erreur analyse tendance: {e}")
            return {'trend': 'stable', 'slope': 0.0, 'correlation': 0.0}
    
    # ===== CALCULS PRÉDICTIFS =====
    @api.model
    def predict_maintenance_needs(self, equipement_id, horizon_jours=90):
        """Prédiction besoins maintenance basée sur historique"""
        equipement = self.env['maintenance.equipment'].browse(equipement_id)
        if not equipement.exists():
            return {}
        
        # Historique demandes maintenance
        historique = self.env['maintenance.request'].search([
            ('equipment_id', '=', equipement_id),
            ('request_date', '>=', fields.Date.today() - timedelta(days=365))
        ]).sorted('request_date')
        
        if len(historique) < 2:
            return {'prediction': 'insufficient_data', 'probability': 0.0}
        
        # Calcul intervalles entre maintenances
        intervalles = []
        for i in range(1, len(historique)):
            delta = (historique[i].request_date - historique[i-1].request_date).days
            intervalles.append(delta)
        
        if not intervalles:
            return {'prediction': 'no_pattern', 'probability': 0.0}
        
        # Intervalle moyen
        intervalle_moyen = statistics.mean(intervalles)
        
        # Dernière maintenance
        derniere_maintenance = historique[-1].request_date
        jours_depuis = (fields.Date.today() - derniere_maintenance).days
        
        # Probabilité maintenance dans horizon
        if jours_depuis >= intervalle_moyen:
            probabilite = min(100.0, (jours_depuis / intervalle_moyen) * 100)
            prediction = 'maintenance_due'
        elif jours_depuis + horizon_jours >= intervalle_moyen:
            probabilite = ((jours_depuis + horizon_jours) / intervalle_moyen) * 100
            prediction = 'maintenance_soon'
        else:
            probabilite = (jours_depuis / intervalle_moyen) * 50
            prediction = 'maintenance_ok'
        
        return {
            'prediction': prediction,
            'probability': round(probabilite, 1),
            'intervalle_moyen': round(intervalle_moyen, 1),
            'jours_depuis_derniere': jours_depuis,
            'prochaine_maintenance_estimee': derniere_maintenance + timedelta(days=int(intervalle_moyen))
        }
    
    @api.model
    def estimate_intervention_duration(self, type_intervention, domaine, complexite='moyen'):
        """Estimation durée intervention basée sur historique"""
        # Recherche interventions similaires
        domain = [
            ('type_intervention', '=', type_intervention),
            ('domaine_technique', '=', domaine),
            ('state', '=', 'terminee'),
            ('duree_reelle_heures', '>', 0)
        ]
        
        if complexite != 'moyen':
            domain.append(('niveau_complexite', '=', complexite))
        
        interventions_similaires = self.env['st.intervention'].search(domain, limit=50)
        
        if not interventions_similaires:
            # Valeurs par défaut selon type
            durees_defaut = {
                'preventive': 2.0,
                'curative': 4.0,
                'urgence': 3.0,
                'amenagement': 8.0,
                'controle': 1.0
            }
            return durees_defaut.get(type_intervention, 3.0)
        
        # Calcul statistiques
        durees = [i.duree_reelle_heures for i in interventions_similaires]
        
        duree_moyenne = statistics.mean(durees)
        duree_mediane = statistics.median(durees)
        
        # Ajustement selon complexité
        facteurs_complexite = {
            'simple': 0.7,
            'moyen': 1.0,
            'complexe': 1.5,
            'tres_complexe': 2.0
        }
        
        facteur = facteurs_complexite.get(complexite, 1.0)
        duree_estimee = duree_moyenne * facteur
        
        return {
            'duree_estimee': round(duree_estimee, 1),
            'duree_moyenne_historique': round(duree_moyenne, 1),
            'duree_mediane_historique': round(duree_mediane, 1),
            'nombre_references': len(interventions_similaires),
            'facteur_complexite': facteur
        }
    
    # ===== CALCULS OPTIMISATION =====
    @api.model
    def optimize_team_allocation(self, interventions_ids, agents_disponibles_ids):
        """Optimisation allocation équipes aux interventions"""
        interventions = self.env['st.intervention'].browse(interventions_ids)
        agents = self.env['hr.employee'].browse(agents_disponibles_ids)
        
        if not interventions or not agents:
            return {}
        
        # Matrice compétences agents
        competences_agents = {}
        for agent in agents:
            # Simulation compétences (à adapter selon modèle RH)
            competences_agents[agent.id] = {
                'voirie': 0.8,
                'maintenance': 0.7,
                'dechets': 0.6,
                'espaces_verts': 0.9,
                'signalisation': 0.5
            }
        
        # Algorithme d'allocation simple
        allocations = []
        agents_libres = list(agents.ids)
        
        # Trier interventions par priorité
        interventions_triees = interventions.sorted(
            key=lambda i: {'critique': 5, 'urgente': 4, 'importante': 3, 'normale': 2, 'routine': 1}.get(i.priorite_municipale, 2),
            reverse=True
        )
        
        for intervention in interventions_triees:
            if not agents_libres:
                break
            
            # Trouver meilleur agent pour cette intervention
            scores = []
            for agent_id in agents_libres:
                competence = competences_agents.get(agent_id, {}).get(intervention.domaine_technique, 0.5)
                # Distance (simulation)
                distance_score = 1.0  # À calculer selon localisation
                
                score_total = competence * 0.7 + distance_score * 0.3
                scores.append((score_total, agent_id))
            
            if scores:
                scores.sort(reverse=True)
                meilleur_agent = scores[0][1]
                
                allocations.append({
                    'intervention_id': intervention.id,
                    'agent_id': meilleur_agent,
                    'score': scores[0][0]
                })
                
                agents_libres.remove(meilleur_agent)
        
        return allocations
    
    @api.model
    def calculate_workload_balance(self, agents_ids, periode_jours=30):
        """Calcul équilibrage charge de travail"""
        agents = self.env['hr.employee'].browse(agents_ids)
        date_debut = fields.Date.today()
        date_fin = date_debut + timedelta(days=periode_jours)
        
        charges = {}
        
        for agent in agents:
            # Interventions assignées
            interventions = self.env['st.intervention'].search([
                ('agents_ids', 'in', [agent.id]),
                ('date_planifiee', '>=', date_debut),
                ('date_planifiee', '<=', date_fin),
                ('state', 'in', ['planifie', 'en_cours'])
            ])
            
            charge_totale = sum(interventions.mapped('duree_prevue_heures'))
            
            charges[agent.id] = {
                'agent_name': agent.name,
                'charge_heures': charge_totale,
                'nb_interventions': len(interventions),
                'charge_moyenne_jour': charge_totale / periode_jours
            }
        
        # Calcul déséquilibre
        if charges:
            charges_list = [c['charge_heures'] for c in charges.values()]
            charge_moyenne = statistics.mean(charges_list)
            ecart_type = statistics.stdev(charges_list) if len(charges_list) > 1 else 0
            
            coefficient_variation = (ecart_type / charge_moyenne * 100) if charge_moyenne > 0 else 0
            
            return {
                'charges_agents': charges,
                'charge_moyenne': charge_moyenne,
                'ecart_type': ecart_type,
                'coefficient_variation': coefficient_variation,
                'equilibre': 'bon' if coefficient_variation < 20 else 'moyen' if coefficient_variation < 40 else 'mauvais'
            }
        
        return {'charges_agents': {}, 'equilibre': 'aucune_donnee'}