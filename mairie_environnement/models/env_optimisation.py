# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
import logging
import math
from datetime import datetime, timedelta

_logger = logging.getLogger(__name__)

class EnvOptimisation(models.Model):
    """Optimisation IA tournées et processus environnementaux"""
    _name = 'env.optimisation'
    _description = 'Optimisation Environnementale IA'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    
    # === IDENTIFICATION ===
    name = fields.Char('Nom Optimisation', required=True)
    commune_id = fields.Many2one('res.company', 'Commune', required=True)
    
    # === TYPE OPTIMISATION ===
    type_optimisation = fields.Selection([
        ('tournee_dechets', 'Tournée Déchets'),
        ('maintenance_capteurs', 'Maintenance Capteurs'),
        ('collecte_intelligente', 'Collecte Intelligente'),
        ('energie_distribution', 'Distribution Énergie'),
        ('intervention_pollution', 'Intervention Pollution')
    ], 'Type Optimisation', required=True)
    
    # === PARAMÈTRES ===
    date_optimisation = fields.Date('Date Optimisation', default=fields.Date.today)
    algorithme = fields.Selection([
        ('nearest_neighbor', 'Plus Proche Voisin'),
        ('genetic', 'Algorithme Génétique'),
        ('ant_colony', 'Colonie Fourmis'),
        ('simulated_annealing', 'Recuit Simulé'),
        ('machine_learning', 'Machine Learning')
    ], 'Algorithme', default='nearest_neighbor')
    
    # === RÉSULTATS ===
    distance_avant = fields.Float('Distance Avant (km)', digits=(8,2))
    distance_apres = fields.Float('Distance Après (km)', digits=(8,2))
    reduction_distance = fields.Float('Réduction Distance (%)', compute='_compute_reduction', store=True)
    
    temps_avant = fields.Float('Temps Avant (heures)', digits=(6,2))
    temps_apres = fields.Float('Temps Après (heures)', digits=(6,2))
    reduction_temps = fields.Float('Réduction Temps (%)', compute='_compute_reduction', store=True)
    
    cout_avant = fields.Monetary('Coût Avant', currency_field='currency_id')
    cout_apres = fields.Monetary('Coût Après', currency_field='currency_id')
    economies = fields.Monetary('Économies', compute='_compute_economies', store=True, currency_field='currency_id')
    
    # === ITINÉRAIRE ===
    points_ids = fields.One2many('env.point.optimisation', 'optimisation_id', 'Points Itinéraire')
    nb_points = fields.Integer('Nombre Points', compute='_compute_nb_points')
    
    # === QUALITÉ SOLUTION ===
    score_optimisation = fields.Float('Score Optimisation', digits=(5,2))
    iterations = fields.Integer('Itérations Algorithme')
    temps_calcul = fields.Float('Temps Calcul (sec)', digits=(6,2))
    
    # === SYSTÈME ===
    currency_id = fields.Many2one('res.currency', default=lambda self: self.env.company.currency_id)
    
    @api.depends('distance_avant', 'distance_apres', 'temps_avant', 'temps_apres')
    def _compute_reduction(self):
        for record in self:
            if record.distance_avant > 0:
                record.reduction_distance = ((record.distance_avant - record.distance_apres) / record.distance_avant) * 100
            else:
                record.reduction_distance = 0.0
                
            if record.temps_avant > 0:
                record.reduction_temps = ((record.temps_avant - record.temps_apres) / record.temps_avant) * 100
            else:
                record.reduction_temps = 0.0
    
    @api.depends('cout_avant', 'cout_apres')
    def _compute_economies(self):
        for record in self:
            record.economies = record.cout_avant - record.cout_apres
    
    @api.depends('points_ids')
    def _compute_nb_points(self):
        for record in self:
            record.nb_points = len(record.points_ids)
    
    def optimiser_tournee_dechets(self, collectes_ids):
        """Optimisation tournée collecte déchets"""
        self.ensure_one()
        
        if not collectes_ids:
            raise UserError(_("Aucune collecte à optimiser."))
        
        collectes = self.env['env.gestion.dechets'].browse(collectes_ids)
        
        # Validation données GPS
        collectes_valides = collectes.filtered(lambda c: c.latitude and c.longitude)
        if len(collectes_valides) < 2:
            raise UserError(_("Au moins 2 collectes avec coordonnées GPS requises."))
        
        # Calcul itinéraire initial
        itineraire_initial = self._calculer_itineraire_initial(collectes_valides)
        distance_initiale = self._calculer_distance_totale(itineraire_initial)
        
        # Optimisation selon algorithme
        if self.algorithme == 'nearest_neighbor':
            itineraire_optimise = self._optimiser_plus_proche_voisin(collectes_valides)
        elif self.algorithme == 'genetic':
            itineraire_optimise = self._optimiser_algorithme_genetique(collectes_valides)
        else:
            itineraire_optimise = self._optimiser_plus_proche_voisin(collectes_valides)
        
        distance_optimisee = self._calculer_distance_totale(itineraire_optimise)
        
        # Sauvegarde résultats
        self.write({
            'distance_avant': distance_initiale,
            'distance_apres': distance_optimisee,
            'temps_avant': distance_initiale / 30,  # 30 km/h vitesse moyenne
            'temps_apres': distance_optimisee / 30,
            'cout_avant': distance_initiale * 500,  # 500 FCFA/km
            'cout_apres': distance_optimisee * 500,
            'score_optimisation': ((distance_initiale - distance_optimisee) / distance_initiale) * 100
        })
        
        # Création points optimisés
        self.points_ids.unlink()
        for i, collecte in enumerate(itineraire_optimise):
            self.env['env.point.optimisation'].create({
                'optimisation_id': self.id,
                'collecte_id': collecte.id,
                'ordre': i + 1,
                'latitude': collecte.latitude,
                'longitude': collecte.longitude,
                'temps_arrivee_estime': self._calculer_temps_arrivee(i, itineraire_optimise)
            })
        
        # Mise à jour collectes avec ordre optimisé
        for i, collecte in enumerate(itineraire_optimise):
            collecte.write({
                'optimisation_ia': f"Ordre optimisé: {i+1}/{len(itineraire_optimise)}",
                'score_efficacite': self.score_optimisation / 10  # Score 0-10
            })
        
        return {
            'distance_reduction': self.reduction_distance,
            'time_reduction': self.reduction_temps,
            'cost_savings': self.economies,
            'optimized_route': [{'id': p.collecte_id.id, 'order': p.ordre} for p in self.points_ids]
        }
    
    def _calculer_itineraire_initial(self, collectes):
        """Calcul itinéraire initial (ordre création)"""
        return collectes.sorted('create_date')
    
    def _calculer_distance_totale(self, itineraire):
        """Calcul distance totale itinéraire"""
        if len(itineraire) < 2:
            return 0.0
        
        distance_totale = 0.0
        for i in range(len(itineraire) - 1):
            distance_totale += self._calculer_distance_haversine(
                itineraire[i].latitude, itineraire[i].longitude,
                itineraire[i+1].latitude, itineraire[i+1].longitude
            )
        
        return distance_totale
    
    def _calculer_distance_haversine(self, lat1, lon1, lat2, lon2):
        """Calcul distance haversine entre deux points GPS"""
        # Conversion en radians
        lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
        
        # Formule haversine
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        
        # Rayon terre en km
        r = 6371
        return c * r
    
    def _optimiser_plus_proche_voisin(self, collectes):
        """Algorithme plus proche voisin"""
        if not collectes:
            return collectes
        
        # Point de départ (premier point)
        itineraire = [collectes[0]]
        points_restants = list(collectes[1:])
        
        while points_restants:
            point_actuel = itineraire[-1]
            
            # Recherche point le plus proche
            distances = []
            for point in points_restants:
                distance = self._calculer_distance_haversine(
                    point_actuel.latitude, point_actuel.longitude,
                    point.latitude, point.longitude
                )
                distances.append((distance, point))
            
            # Sélection plus proche
            distances.sort(key=lambda x: x[0])
            plus_proche = distances[0][1]
            
            itineraire.append(plus_proche)
            points_restants.remove(plus_proche)
        
        return itineraire
    
    def _optimiser_algorithme_genetique(self, collectes):
        """Algorithme génétique simplifié"""
        # Implémentation simplifiée pour démonstration
        # En production, utiliser bibliothèque spécialisée
        
        population_size = min(50, len(collectes) * 2)
        generations = 100
        
        # Population initiale
        population = []
        collectes_list = list(collectes)
        
        for _ in range(population_size):
            import random
            individu = collectes_list.copy()
            random.shuffle(individu)
            population.append(individu)
        
        # Évolution
        for generation in range(generations):
            # Évaluation fitness
            fitness_scores = []
            for individu in population:
                distance = self._calculer_distance_totale(individu)
                fitness = 1 / (1 + distance)  # Fitness inversement proportionnel à distance
                fitness_scores.append((fitness, individu))
            
            # Sélection meilleurs
            fitness_scores.sort(key=lambda x: x[0], reverse=True)
            elite = [ind for _, ind in fitness_scores[:population_size//2]]
            
            # Nouvelle génération
            nouvelle_population = elite.copy()
            
            # Croisement et mutation
            while len(nouvelle_population) < population_size:
                import random
                parent1 = random.choice(elite)
                parent2 = random.choice(elite)
                enfant = self._croiser_itineraires(parent1, parent2)
                enfant = self._muter_itineraire(enfant)
                nouvelle_population.append(enfant)
            
            population = nouvelle_population
        
        # Retour meilleur individu
        fitness_scores = []
        for individu in population:
            distance = self._calculer_distance_totale(individu)
            fitness_scores.append((distance, individu))
        
        fitness_scores.sort(key=lambda x: x[0])
        return fitness_scores[0][1]
    
    def _croiser_itineraires(self, parent1, parent2):
        """Croisement deux itinéraires"""
        import random
        
        if len(parent1) <= 2:
            return parent1
        
        # Croisement ordre (OX)
        start = random.randint(0, len(parent1) - 2)
        end = random.randint(start + 1, len(parent1))
        
        enfant = [None] * len(parent1)
        enfant[start:end] = parent1[start:end]
        
        # Complétion avec parent2
        pointer = 0
        for i in range(len(parent1)):
            if enfant[i] is None:
                while parent2[pointer] in enfant:
                    pointer += 1
                enfant[i] = parent2[pointer]
                pointer += 1
        
        return enfant
    
    def _muter_itineraire(self, itineraire):
        """Mutation itinéraire"""
        import random
        
        if len(itineraire) <= 2 or random.random() > 0.1:  # 10% chance mutation
            return itineraire
        
        # Échange deux points aléatoires
        i, j = random.sample(range(len(itineraire)), 2)
        itineraire[i], itineraire[j] = itineraire[j], itineraire[i]
        
        return itineraire
    
    def _calculer_temps_arrivee(self, index, itineraire):
        """Calcul temps arrivée estimé"""
        if index == 0:
            return fields.Datetime.now()
        
        # Temps cumulé depuis début
        temps_cumule = 0
        for i in range(index):
            distance = self._calculer_distance_haversine(
                itineraire[i].latitude, itineraire[i].longitude,
                itineraire[i+1].latitude, itineraire[i+1].longitude
            )
            temps_cumule += (distance / 30) * 60  # 30 km/h en minutes
            temps_cumule += 15  # 15 min temps collecte
        
        return fields.Datetime.now() + timedelta(minutes=temps_cumule)
    
    def optimiser_maintenance_capteurs(self, capteurs_ids):
        """Optimisation maintenance capteurs IoT"""
        self.ensure_one()
        
        capteurs = self.env['env.capteur.iot'].browse(capteurs_ids)
        capteurs_maintenance = capteurs.filtered(
            lambda c: c.prochaine_maintenance and c.prochaine_maintenance <= fields.Date.today() + timedelta(days=7)
        )
        
        if not capteurs_maintenance:
            return {'message': 'Aucun capteur nécessitant maintenance'}
        
        # Groupement par proximité géographique
        groupes = self._grouper_capteurs_proximite(capteurs_maintenance)
        
        # Optimisation tournées maintenance
        tournees_optimisees = []
        for groupe in groupes:
            if len(groupe) > 1:
                tournee = self._optimiser_plus_proche_voisin(groupe)
                tournees_optimisees.append(tournee)
            else:
                tournees_optimisees.append(groupe)
        
        # Création interventions groupées
        for i, tournee in enumerate(tournees_optimisees):
            intervention = self.env['st.intervention'].create({
                'name': f'Maintenance capteurs IoT - Tournée {i+1}',
                'commune_id': self.commune_id.id,
                'domaine_technique': 'iot',
                'type_intervention': 'preventive',
                'description': f'Maintenance groupée {len(tournee)} capteurs',
                'priority': '1'
            })
            
            for capteur in tournee:
                capteur.write({
                    'state': 'maintenance',
                    'prochaine_maintenance': fields.Date.today() + timedelta(days=30)
                })
        
        return {
            'tournees_creees': len(tournees_optimisees),
            'capteurs_traites': len(capteurs_maintenance),
            'economies_estimees': len(capteurs_maintenance) * 5000  # 5000 FCFA/capteur
        }
    
    def _grouper_capteurs_proximite(self, capteurs, rayon_km=2.0):
        """Groupement capteurs par proximité géographique"""
        groupes = []
        capteurs_restants = list(capteurs.filtered(lambda c: c.latitude and c.longitude))
        
        while capteurs_restants:
            groupe_actuel = [capteurs_restants.pop(0)]
            
            # Recherche capteurs proches
            i = 0
            while i < len(capteurs_restants):
                capteur = capteurs_restants[i]
                
                # Vérification proximité avec groupe
                proche = False
                for capteur_groupe in groupe_actuel:
                    distance = self._calculer_distance_haversine(
                        capteur.latitude, capteur.longitude,
                        capteur_groupe.latitude, capteur_groupe.longitude
                    )
                    if distance <= rayon_km:
                        proche = True
                        break
                
                if proche:
                    groupe_actuel.append(capteurs_restants.pop(i))
                else:
                    i += 1
            
            groupes.append(groupe_actuel)
        
        return groupes


class EnvPointOptimisation(models.Model):
    """Points itinéraire optimisé"""
    _name = 'env.point.optimisation'
    _description = 'Point Optimisation Itinéraire'
    _order = 'optimisation_id, ordre'
    
    # === IDENTIFICATION ===
    optimisation_id = fields.Many2one('env.optimisation', 'Optimisation', required=True, ondelete='cascade')
    ordre = fields.Integer('Ordre', required=True)
    
    # === POINT ===
    collecte_id = fields.Many2one('env.gestion.dechets', 'Collecte Déchets')
    capteur_id = fields.Many2one('env.capteur.iot', 'Capteur IoT')
    
    # === LOCALISATION ===
    latitude = fields.Float('Latitude', digits=(10,7))
    longitude = fields.Float('Longitude', digits=(10,7))
    
    # === TIMING ===
    temps_arrivee_estime = fields.Datetime('Temps Arrivée Estimé')
    duree_intervention = fields.Integer('Durée Intervention (min)', default=15)
    
    # === DISTANCE ===
    distance_precedent = fields.Float('Distance Précédent (km)', digits=(8,2))
    distance_cumule = fields.Float('Distance Cumulée (km)', digits=(8,2))