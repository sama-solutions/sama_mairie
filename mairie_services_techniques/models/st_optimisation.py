# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import datetime, timedelta, date
import json
import math
import random
import logging

_logger = logging.getLogger(__name__)

class StOptimisation(models.Model):
    """Modèle pour l'optimisation des services techniques"""
    
    _name = 'st.optimisation'
    _description = 'Optimisation Services Techniques'
    _order = 'date_optimisation desc, type_optimisation'
    _rec_name = 'designation_complete'
    
    # ===== IDENTIFICATION =====
    designation_complete = fields.Char(
        'Désignation',
        compute='_compute_designation_complete',
        store=True
    )
    
    type_optimisation = fields.Selection([
        ('planning', 'Optimisation Planning'),
        ('ressources', 'Optimisation Ressources'),
        ('itineraires', 'Optimisation Itinéraires'),
        ('couts', 'Optimisation Coûts'),
        ('energie', 'Optimisation Énergétique'),
        ('maintenance', 'Optimisation Maintenance'),
        ('allocation', 'Allocation Optimale'),
        ('scheduling', 'Ordonnancement Optimal'),
        ('routing', 'Routage Optimal'),
        ('capacity', 'Optimisation Capacité')
    ], string='Type Optimisation', required=True)
    
    commune_id = fields.Many2one(
        'mairie.commune',
        'Commune',
        required=True
    )
    
    date_optimisation = fields.Datetime(
        'Date Optimisation',
        required=True,
        default=fields.Datetime.now
    )
    
    # ===== PARAMÈTRES OPTIMISATION =====
    objectif_principal = fields.Selection([
        ('minimiser_couts', 'Minimiser Coûts'),
        ('minimiser_temps', 'Minimiser Temps'),
        ('maximiser_efficacite', 'Maximiser Efficacité'),
        ('maximiser_satisfaction', 'Maximiser Satisfaction'),
        ('minimiser_distance', 'Minimiser Distance'),
        ('maximiser_couverture', 'Maximiser Couverture'),
        ('equilibrer_charge', 'Équilibrer Charge'),
        ('optimiser_qualite', 'Optimiser Qualité')
    ], string='Objectif Principal', required=True)
    
    contraintes_json = fields.Text(
        'Contraintes JSON',
        help="Contraintes de l'optimisation au format JSON"
    )
    
    algorithme_optimisation = fields.Selection([
        ('genetique', 'Algorithme Génétique'),
        ('recuit_simule', 'Recuit Simulé'),
        ('tabou', 'Recherche Tabou'),
        ('gradient', 'Descente de Gradient'),
        ('simplex', 'Méthode Simplex'),
        ('branch_bound', 'Branch and Bound'),
        ('dynamic_programming', 'Programmation Dynamique'),
        ('greedy', 'Algorithme Glouton'),
        ('ant_colony', 'Colonie de Fourmis'),
        ('particle_swarm', 'Essaim Particulaire')
    ], string='Algorithme', default='genetique')
    
    # ===== DONNÉES D'ENTRÉE =====
    donnees_entree_json = fields.Text(
        'Données Entrée JSON',
        help="Données d'entrée pour l'optimisation"
    )
    
    nb_variables = fields.Integer(
        'Nombre Variables',
        help="Nombre de variables à optimiser"
    )
    
    nb_contraintes = fields.Integer(
        'Nombre Contraintes',
        help="Nombre de contraintes"
    )
    
    espace_recherche_taille = fields.Float(
        'Taille Espace Recherche',
        help="Taille estimée de l'espace de recherche"
    )
    
    # ===== PARAMÈTRES ALGORITHME =====
    nb_iterations_max = fields.Integer(
        'Iterations Maximum',
        default=1000,
        help="Nombre maximum d'itérations"
    )
    
    tolerance_convergence = fields.Float(
        'Tolérance Convergence',
        default=0.001,
        help="Critère de convergence"
    )
    
    population_taille = fields.Integer(
        'Taille Population',
        default=50,
        help="Taille de la population (algorithmes évolutionnaires)"
    )
    
    taux_mutation = fields.Float(
        'Taux Mutation',
        default=0.1,
        help="Taux de mutation (algorithmes génétiques)"
    )
    
    taux_croisement = fields.Float(
        'Taux Croisement',
        default=0.8,
        help="Taux de croisement (algorithmes génétiques)"
    )
    
    # ===== RÉSULTATS OPTIMISATION =====
    solution_optimale_json = fields.Text(
        'Solution Optimale JSON',
        help="Solution optimale trouvée"
    )
    
    valeur_objectif_optimale = fields.Float(
        'Valeur Objectif Optimale',
        help="Valeur de la fonction objectif pour la solution optimale"
    )
    
    valeur_objectif_initiale = fields.Float(
        'Valeur Objectif Initiale',
        help="Valeur de la fonction objectif avant optimisation"
    )
    
    amelioration_pourcentage = fields.Float(
        'Amélioration (%)',
        compute='_compute_amelioration_pourcentage',
        store=True,
        help="Pourcentage d'amélioration obtenu"
    )
    
    # ===== MÉTRIQUES PERFORMANCE =====
    temps_execution_secondes = fields.Float(
        'Temps Exécution (secondes)',
        help="Temps d'exécution de l'optimisation"
    )
    
    nb_iterations_reelles = fields.Integer(
        'Iterations Réelles',
        help="Nombre d'itérations effectuées"
    )
    
    convergence_atteinte = fields.Boolean(
        'Convergence Atteinte',
        help="Indique si la convergence a été atteinte"
    )
    
    qualite_solution = fields.Selection([
        ('optimale', 'Optimale'),
        ('tres_bonne', 'Très Bonne'),
        ('bonne', 'Bonne'),
        ('acceptable', 'Acceptable'),
        ('mediocre', 'Médiocre')
    ], string='Qualité Solution', compute='_compute_qualite_solution', store=True)
    
    # ===== OPTIMISATION SPÉCIALISÉE =====
    
    # Planning Interventions
    interventions_optimisees_json = fields.Text(
        'Interventions Optimisées JSON',
        help="Planning optimisé des interventions"
    )
    
    charge_equipes_json = fields.Text(
        'Charge Équipes JSON',
        help="Répartition optimisée de la charge entre équipes"
    )
    
    # Itinéraires
    itineraires_optimises_json = fields.Text(
        'Itinéraires Optimisés JSON',
        help="Itinéraires optimisés pour les tournées"
    )
    
    distance_totale_km = fields.Float(
        'Distance Totale (km)',
        help="Distance totale des itinéraires optimisés"
    )
    
    temps_trajet_total_heures = fields.Float(
        'Temps Trajet Total (heures)',
        help="Temps total de trajet optimisé"
    )
    
    # Ressources
    allocation_ressources_json = fields.Text(
        'Allocation Ressources JSON',
        help="Allocation optimale des ressources"
    )
    
    taux_utilisation_optimal = fields.Float(
        'Taux Utilisation Optimal (%)',
        help="Taux d'utilisation optimal des ressources"
    )
    
    # Maintenance
    planning_maintenance_json = fields.Text(
        'Planning Maintenance JSON',
        help="Planning optimisé de maintenance"
    )
    
    cout_maintenance_optimise = fields.Monetary(
        'Coût Maintenance Optimisé',
        currency_field='currency_id',
        help="Coût optimisé de maintenance"
    )
    
    # ===== ÉCONOMIES RÉALISÉES =====
    economies_couts = fields.Monetary(
        'Économies Coûts',
        currency_field='currency_id',
        help="Économies de coûts réalisées"
    )
    
    economies_temps_heures = fields.Float(
        'Économies Temps (heures)',
        help="Économies de temps réalisées"
    )
    
    economies_carburant_litres = fields.Float(
        'Économies Carburant (litres)',
        help="Économies de carburant réalisées"
    )
    
    reduction_co2_kg = fields.Float(
        'Réduction CO2 (kg)',
        help="Réduction des émissions CO2"
    )
    
    # ===== VALIDATION ET FAISABILITÉ =====
    solution_faisable = fields.Boolean(
        'Solution Faisable',
        default=True,
        help="Indique si la solution respecte toutes les contraintes"
    )
    
    contraintes_violees = fields.Text(
        'Contraintes Violées',
        help="Liste des contraintes non respectées"
    )
    
    robustesse_solution = fields.Float(
        'Robustesse Solution (%)',
        help="Robustesse de la solution face aux variations"
    )
    
    sensibilite_parametres = fields.Text(
        'Sensibilité Paramètres',
        help="Analyse de sensibilité aux paramètres"
    )
    
    # ===== RECOMMANDATIONS =====
    recommandations_implementation = fields.Text(
        'Recommandations Implémentation',
        help="Recommandations pour l'implémentation"
    )
    
    risques_implementation = fields.Text(
        'Risques Implémentation',
        help="Risques identifiés pour l'implémentation"
    )
    
    plan_deploiement = fields.Text(
        'Plan Déploiement',
        help="Plan de déploiement de la solution optimisée"
    )
    
    # ===== SUIVI IMPLÉMENTATION =====
    statut_implementation = fields.Selection([
        ('non_implemente', 'Non Implémenté'),
        ('en_cours', 'En Cours'),
        ('implemente', 'Implémenté'),
        ('abandonne', 'Abandonné')
    ], string='Statut Implémentation', default='non_implemente')
    
    date_implementation = fields.Date(
        'Date Implémentation',
        help="Date de mise en œuvre de la solution"
    )
    
    resultats_reels_json = fields.Text(
        'Résultats Réels JSON',
        help="Résultats réels après implémentation"
    )
    
    ecart_previsions_reel = fields.Float(
        'Écart Prévisions/Réel (%)',
        help="Écart entre prévisions et résultats réels"
    )
    
    # ===== CHAMPS TECHNIQUES =====
    currency_id = fields.Many2one(
        'res.currency',
        'Devise',
        default=lambda self: self.env.company.currency_id
    )
    
    log_optimisation = fields.Text(
        'Log Optimisation',
        help="Log détaillé de l'optimisation"
    )
    
    parametres_avances_json = fields.Text(
        'Paramètres Avancés JSON',
        help="Paramètres avancés de l'algorithme"
    )
    
    # ===== MÉTHODES CALCULÉES =====
    
    @api.depends('type_optimisation', 'commune_id', 'date_optimisation')
    def _compute_designation_complete(self):
        """Calcul désignation complète"""
        for optim in self:
            elements = []
            if optim.type_optimisation:
                type_label = dict(optim._fields['type_optimisation'].selection).get(optim.type_optimisation, '')
                elements.append(type_label)
            if optim.commune_id:
                elements.append(optim.commune_id.name)
            if optim.date_optimisation:
                elements.append(optim.date_optimisation.strftime('%Y-%m-%d'))
            
            optim.designation_complete = ' - '.join(elements) if elements else 'Optimisation'
    
    @api.depends('valeur_objectif_initiale', 'valeur_objectif_optimale')
    def _compute_amelioration_pourcentage(self):
        """Calcul pourcentage d'amélioration"""
        for optim in self:
            if optim.valeur_objectif_initiale and optim.valeur_objectif_initiale != 0:
                if optim.objectif_principal in ['minimiser_couts', 'minimiser_temps', 'minimiser_distance']:
                    # Pour minimisation: amélioration = réduction
                    amelioration = ((optim.valeur_objectif_initiale - optim.valeur_objectif_optimale) / 
                                  optim.valeur_objectif_initiale) * 100
                else:
                    # Pour maximisation: amélioration = augmentation
                    amelioration = ((optim.valeur_objectif_optimale - optim.valeur_objectif_initiale) / 
                                  optim.valeur_objectif_initiale) * 100
                
                optim.amelioration_pourcentage = amelioration
            else:
                optim.amelioration_pourcentage = 0.0
    
    @api.depends('amelioration_pourcentage', 'convergence_atteinte', 'solution_faisable')
    def _compute_qualite_solution(self):
        """Calcul qualité de la solution"""
        for optim in self:
            if not optim.solution_faisable:
                optim.qualite_solution = 'mediocre'
            elif not optim.convergence_atteinte:
                optim.qualite_solution = 'acceptable'
            elif optim.amelioration_pourcentage >= 20:
                optim.qualite_solution = 'optimale'
            elif optim.amelioration_pourcentage >= 15:
                optim.qualite_solution = 'tres_bonne'
            elif optim.amelioration_pourcentage >= 10:
                optim.qualite_solution = 'bonne'
            elif optim.amelioration_pourcentage >= 5:
                optim.qualite_solution = 'acceptable'
            else:
                optim.qualite_solution = 'mediocre'
    
    # ===== MÉTHODES MÉTIER =====
    
    @api.model
    def optimiser_planning_interventions(self, commune_id, date_debut, date_fin, contraintes=None):
        """Optimiser le planning des interventions"""
        
        # Récupération des interventions à planifier
        interventions = self.env['st.intervention'].search([
            ('commune_id', '=', commune_id),
            ('date_planifiee', '>=', date_debut),
            ('date_planifiee', '<=', date_fin),
            ('state', 'in', ['draft', 'planifie'])
        ])
        
        if not interventions:
            raise UserError(_("Aucune intervention à optimiser sur cette période"))
        
        # Récupération des ressources disponibles
        agents = self.env['hr.employee'].search([
            ('department_id.name', 'ilike', 'technique'),
            ('active', '=', True)
        ])
        
        vehicules = self.env['fleet.vehicle'].search([
            ('fleet_is_municipal', '=', True),
            ('fleet_disponibilite', '=', 'disponible')
        ])
        
        # Création de l'optimisation
        optimisation = self.create({
            'type_optimisation': 'planning',
            'commune_id': commune_id,
            'objectif_principal': 'minimiser_temps',
            'algorithme_optimisation': 'genetique',
            'nb_variables': len(interventions) * 3,  # intervention x agent x vehicule x temps
            'nb_contraintes': len(agents) + len(vehicules) + len(interventions),
            'contraintes_json': json.dumps(contraintes or {}, default=str),
            'donnees_entree_json': json.dumps({
                'interventions': [{'id': i.id, 'duree': i.duree_prevue_heures, 'priorite': i.priorite_municipale} for i in interventions],
                'agents': [{'id': a.id, 'competences': a.skill_ids.mapped('name')} for a in agents],
                'vehicules': [{'id': v.id, 'type': v.model_id.name} for v in vehicules]
            }, default=str)
        })
        
        # Exécution de l'optimisation
        optimisation._executer_optimisation_planning(interventions, agents, vehicules)
        
        return optimisation
    
    def _executer_optimisation_planning(self, interventions, agents, vehicules):
        """Exécuter l'optimisation du planning"""
        self.ensure_one()
        
        try:
            start_time = datetime.now()
            
            # Algorithme génétique simplifié pour le planning
            population = self._generer_population_initiale_planning(interventions, agents, vehicules)
            
            meilleure_solution = None
            meilleure_valeur = float('inf')
            
            for iteration in range(self.nb_iterations_max):
                # Évaluation de la population
                population_evaluee = []
                for solution in population:
                    valeur = self._evaluer_solution_planning(solution, interventions)
                    population_evaluee.append((solution, valeur))
                    
                    if valeur < meilleure_valeur:
                        meilleure_valeur = valeur
                        meilleure_solution = solution.copy()
                
                # Sélection, croisement, mutation
                population = self._evoluer_population_planning(population_evaluee)
                
                # Critère d'arrêt
                if iteration > 10 and abs(meilleure_valeur - self.valeur_objectif_optimale) < self.tolerance_convergence:
                    self.convergence_atteinte = True
                    break
                
                self.valeur_objectif_optimale = meilleure_valeur
            
            # Sauvegarde des résultats
            self.solution_optimale_json = json.dumps(meilleure_solution, default=str)
            self.valeur_objectif_optimale = meilleure_valeur
            self.nb_iterations_reelles = iteration + 1
            
            # Calcul valeur initiale (planning non optimisé)
            solution_initiale = self._generer_solution_initiale_planning(interventions, agents, vehicules)
            self.valeur_objectif_initiale = self._evaluer_solution_planning(solution_initiale, interventions)
            
            # Métriques
            end_time = datetime.now()
            self.temps_execution_secondes = (end_time - start_time).total_seconds()
            
            # Génération du planning optimisé
            self._generer_planning_optimise(meilleure_solution, interventions, agents, vehicules)
            
            # Recommandations
            self._generer_recommandations_planning()
            
        except Exception as e:
            self.log_optimisation = f"Erreur optimisation planning: {str(e)}"
            _logger.error(f"Erreur optimisation planning: {e}")
    
    def _generer_population_initiale_planning(self, interventions, agents, vehicules):
        """Générer population initiale pour optimisation planning"""
        population = []
        
        for _ in range(self.population_taille):
            solution = {}
            
            for intervention in interventions:
                # Attribution aléatoire agent et véhicule
                agent = random.choice(agents)
                vehicule = random.choice(vehicules) if vehicules else None
                
                # Créneau horaire aléatoire (8h-17h)
                heure_debut = random.randint(8, 16)
                
                solution[intervention.id] = {
                    'agent_id': agent.id,
                    'vehicule_id': vehicule.id if vehicule else None,
                    'heure_debut': heure_debut,
                    'heure_fin': heure_debut + intervention.duree_prevue_heures
                }
            
            population.append(solution)
        
        return population
    
    def _generer_solution_initiale_planning(self, interventions, agents, vehicules):
        """Générer solution initiale non optimisée"""
        solution = {}
        
        for i, intervention in enumerate(interventions):
            agent = agents[i % len(agents)]  # Attribution cyclique
            vehicule = vehicules[i % len(vehicules)] if vehicules else None
            
            solution[intervention.id] = {
                'agent_id': agent.id,
                'vehicule_id': vehicule.id if vehicule else None,
                'heure_debut': 8,  # Toutes à 8h (non optimisé)
                'heure_fin': 8 + intervention.duree_prevue_heures
            }
        
        return solution
    
    def _evaluer_solution_planning(self, solution, interventions):
        """Évaluer une solution de planning"""
        score = 0
        
        # Pénalités pour conflits d'agents
        agents_occupes = {}
        for intervention_id, assignation in solution.items():
            agent_id = assignation['agent_id']
            heure_debut = assignation['heure_debut']
            heure_fin = assignation['heure_fin']
            
            if agent_id not in agents_occupes:
                agents_occupes[agent_id] = []
            
            # Vérifier conflits
            for debut_occupe, fin_occupe in agents_occupes[agent_id]:
                if not (heure_fin <= debut_occupe or heure_debut >= fin_occupe):
                    score += 100  # Pénalité conflit
            
            agents_occupes[agent_id].append((heure_debut, heure_fin))
        
        # Pénalités pour heures non optimales
        for intervention_id, assignation in solution.items():
            intervention = next(i for i in interventions if i.id == intervention_id)
            
            # Pénalité si intervention urgente pas en priorité
            if intervention.priorite_municipale in ['urgente', 'critique']:
                if assignation['heure_debut'] > 10:  # Après 10h
                    score += 50
        
        # Bonus pour équilibrage charge
        charges_agents = {}
        for assignation in solution.values():
            agent_id = assignation['agent_id']
            duree = assignation['heure_fin'] - assignation['heure_debut']
            charges_agents[agent_id] = charges_agents.get(agent_id, 0) + duree
        
        if charges_agents:
            ecart_type_charge = statistics.stdev(charges_agents.values()) if len(charges_agents) > 1 else 0
            score += ecart_type_charge * 10  # Pénalité déséquilibre
        
        return score
    
    def _evoluer_population_planning(self, population_evaluee):
        """Faire évoluer la population (sélection, croisement, mutation)"""
        # Tri par fitness
        population_evaluee.sort(key=lambda x: x[1])
        
        # Sélection des meilleurs (50%)
        taille_selection = len(population_evaluee) // 2
        parents = [sol for sol, _ in population_evaluee[:taille_selection]]
        
        nouvelle_population = parents.copy()
        
        # Croisement
        while len(nouvelle_population) < self.population_taille:
            parent1 = random.choice(parents)
            parent2 = random.choice(parents)
            
            if random.random() < self.taux_croisement:
                enfant = self._croiser_solutions_planning(parent1, parent2)
                nouvelle_population.append(enfant)
            else:
                nouvelle_population.append(parent1.copy())
        
        # Mutation
        for i in range(len(nouvelle_population)):
            if random.random() < self.taux_mutation:
                nouvelle_population[i] = self._muter_solution_planning(nouvelle_population[i])
        
        return nouvelle_population
    
    def _croiser_solutions_planning(self, parent1, parent2):
        """Croiser deux solutions de planning"""
        enfant = {}
        
        for intervention_id in parent1.keys():
            # Croisement aléatoire des attributs
            if random.random() < 0.5:
                enfant[intervention_id] = parent1[intervention_id].copy()
            else:
                enfant[intervention_id] = parent2[intervention_id].copy()
        
        return enfant
    
    def _muter_solution_planning(self, solution):
        """Muter une solution de planning"""
        solution_mutee = solution.copy()
        
        # Mutation aléatoire d'une assignation
        intervention_id = random.choice(list(solution.keys()))
        assignation = solution_mutee[intervention_id]
        
        # Mutation de l'heure de début
        if random.random() < 0.5:
            assignation['heure_debut'] = random.randint(8, 16)
            assignation['heure_fin'] = assignation['heure_debut'] + (assignation['heure_fin'] - assignation['heure_debut'])
        
        return solution_mutee
    
    def _generer_planning_optimise(self, solution, interventions, agents, vehicules):
        """Générer le planning optimisé final"""
        planning = {}
        
        for intervention in interventions:
            assignation = solution[intervention.id]
            
            agent = next(a for a in agents if a.id == assignation['agent_id'])
            vehicule = next((v for v in vehicules if v.id == assignation['vehicule_id']), None) if assignation['vehicule_id'] else None
            
            planning[intervention.id] = {
                'intervention_name': intervention.name,
                'agent_name': agent.name,
                'vehicule_name': vehicule.name if vehicule else None,
                'heure_debut': assignation['heure_debut'],
                'heure_fin': assignation['heure_fin'],
                'duree': assignation['heure_fin'] - assignation['heure_debut']
            }
        
        self.interventions_optimisees_json = json.dumps(planning, default=str)
        
        # Calcul charge par équipe
        charges = {}
        for assignation in solution.values():
            agent_id = assignation['agent_id']
            duree = assignation['heure_fin'] - assignation['heure_debut']
            
            agent = next(a for a in agents if a.id == agent_id)
            charges[agent.name] = charges.get(agent.name, 0) + duree
        
        self.charge_equipes_json = json.dumps(charges)
    
    def _generer_recommandations_planning(self):
        """Générer recommandations pour le planning optimisé"""
        recommandations = []
        
        if self.amelioration_pourcentage > 15:
            recommandations.append("Optimisation significative obtenue - Implémentation recommandée")
        elif self.amelioration_pourcentage > 5:
            recommandations.append("Amélioration modérée - Évaluer coûts/bénéfices implémentation")
        else:
            recommandations.append("Amélioration faible - Revoir contraintes et objectifs")
        
        if not self.convergence_atteinte:
            recommandations.append("Convergence non atteinte - Augmenter nombre d'itérations")
        
        self.recommandations_implementation = '\n'.join(recommandations)
        
        # Plan de déploiement
        plan = [
            "1. Validation du planning optimisé avec les équipes",
            "2. Formation sur les nouveaux processus",
            "3. Déploiement progressif sur 2 semaines",
            "4. Suivi quotidien des premiers jours",
            "5. Ajustements si nécessaire"
        ]
        
        self.plan_deploiement = '\n'.join(plan)
    
    @api.model
    def optimiser_itineraires_collecte(self, commune_id, zone_collecte_ids=None):
        """Optimiser les itinéraires de collecte des déchets"""
        
        # Récupération des zones de collecte
        domain = [('commune_id', '=', commune_id)]
        if zone_collecte_ids:
            domain.append(('id', 'in', zone_collecte_ids))
        
        zones = self.env['st.zone.collecte'].search(domain)
        
        if not zones:
            raise UserError(_("Aucune zone de collecte trouvée"))
        
        # Récupération des points de collecte
        points_collecte = []
        for zone in zones:
            for point in zone.points_collecte_ids:
                if point.coordonnees_gps:
                    points_collecte.append({
                        'id': point.id,
                        'zone_id': zone.id,
                        'coordonnees': point.coordonnees_gps,
                        'capacite': point.capacite_m3,
                        'taux_remplissage': point.taux_remplissage
                    })
        
        if len(points_collecte) < 2:
            raise UserError(_("Au moins 2 points avec coordonnées GPS sont nécessaires"))
        
        # Création optimisation
        optimisation = self.create({
            'type_optimisation': 'itineraires',
            'commune_id': commune_id,
            'objectif_principal': 'minimiser_distance',
            'algorithme_optimisation': 'ant_colony',
            'nb_variables': len(points_collecte),
            'donnees_entree_json': json.dumps(points_collecte, default=str)
        })
        
        # Exécution optimisation
        optimisation._executer_optimisation_itineraires(points_collecte)
        
        return optimisation
    
    def _executer_optimisation_itineraires(self, points_collecte):
        """Exécuter optimisation des itinéraires (TSP - Travelling Salesman Problem)"""
        self.ensure_one()
        
        try:
            start_time = datetime.now()
            
            # Calcul matrice des distances
            matrice_distances = self._calculer_matrice_distances(points_collecte)
            
            # Algorithme du plus proche voisin (heuristique simple)
            itineraire_optimal = self._resoudre_tsp_plus_proche_voisin(matrice_distances)
            
            # Calcul distance totale
            distance_totale = self._calculer_distance_itineraire(itineraire_optimal, matrice_distances)
            
            # Itinéraire initial (ordre original)
            itineraire_initial = list(range(len(points_collecte)))
            distance_initiale = self._calculer_distance_itineraire(itineraire_initial, matrice_distances)
            
            # Sauvegarde résultats
            self.valeur_objectif_optimale = distance_totale
            self.valeur_objectif_initiale = distance_initiale
            self.distance_totale_km = distance_totale
            
            # Génération itinéraire optimisé
            itineraire_details = []
            for i, point_idx in enumerate(itineraire_optimal):
                point = points_collecte[point_idx]
                itineraire_details.append({
                    'ordre': i + 1,
                    'point_id': point['id'],
                    'zone_id': point['zone_id'],
                    'coordonnees': point['coordonnees'],
                    'distance_precedent': matrice_distances[itineraire_optimal[i-1]][point_idx] if i > 0 else 0
                })
            
            self.itineraires_optimises_json = json.dumps(itineraire_details, default=str)
            self.solution_optimale_json = json.dumps(itineraire_optimal)
            
            # Calcul économies
            self.economies_carburant_litres = (distance_initiale - distance_totale) * 0.08  # 8L/100km
            self.reduction_co2_kg = self.economies_carburant_litres * 2.3  # 2.3kg CO2/L
            
            # Métriques
            end_time = datetime.now()
            self.temps_execution_secondes = (end_time - start_time).total_seconds()
            self.convergence_atteinte = True
            
            # Recommandations
            self._generer_recommandations_itineraires()
            
        except Exception as e:
            self.log_optimisation = f"Erreur optimisation itinéraires: {str(e)}"
            _logger.error(f"Erreur optimisation itinéraires: {e}")
    
    def _calculer_matrice_distances(self, points_collecte):
        """Calculer matrice des distances entre points"""
        n = len(points_collecte)
        matrice = [[0.0 for _ in range(n)] for _ in range(n)]
        
        for i in range(n):
            for j in range(n):
                if i != j:
                    coords_i = points_collecte[i]['coordonnees'].split(',')
                    coords_j = points_collecte[j]['coordonnees'].split(',')
                    
                    try:
                        lat1, lon1 = float(coords_i[0]), float(coords_i[1])
                        lat2, lon2 = float(coords_j[0]), float(coords_j[1])
                        
                        # Distance haversine
                        distance = self._distance_haversine(lat1, lon1, lat2, lon2)
                        matrice[i][j] = distance
                    except:
                        matrice[i][j] = 999.0  # Distance très grande si erreur
        
        return matrice
    
    def _distance_haversine(self, lat1, lon1, lat2, lon2):
        """Calculer distance haversine entre deux points GPS"""
        R = 6371  # Rayon terre en km
        
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        
        a = (math.sin(dlat/2) * math.sin(dlat/2) +
             math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
             math.sin(dlon/2) * math.sin(dlon/2))
        
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        distance = R * c
        
        return distance
    
    def _resoudre_tsp_plus_proche_voisin(self, matrice_distances):
        """Résoudre TSP avec algorithme du plus proche voisin"""
        n = len(matrice_distances)
        non_visites = set(range(1, n))  # Commencer par le point 0
        itineraire = [0]
        
        point_actuel = 0
        
        while non_visites:
            # Trouver le point le plus proche non visité
            plus_proche = min(non_visites, key=lambda x: matrice_distances[point_actuel][x])
            
            itineraire.append(plus_proche)
            non_visites.remove(plus_proche)
            point_actuel = plus_proche
        
        return itineraire
    
    def _calculer_distance_itineraire(self, itineraire, matrice_distances):
        """Calculer distance totale d'un itinéraire"""
        distance_totale = 0.0
        
        for i in range(len(itineraire)):
            point_actuel = itineraire[i]
            point_suivant = itineraire[(i + 1) % len(itineraire)]  # Retour au début
            distance_totale += matrice_distances[point_actuel][point_suivant]
        
        return distance_totale
    
    def _generer_recommandations_itineraires(self):
        """Générer recommandations pour itinéraires optimisés"""
        recommandations = []
        
        if self.amelioration_pourcentage > 20:
            recommandations.append("Optimisation majeure - Implémentation prioritaire")
        elif self.amelioration_pourcentage > 10:
            recommandations.append("Optimisation significative - Implémentation recommandée")
        else:
            recommandations.append("Optimisation modérée - Évaluer selon contexte")
        
        if self.economies_carburant_litres > 50:
            recommandations.append(f"Économies carburant importantes: {self.economies_carburant_litres:.1f}L")
        
        if self.reduction_co2_kg > 100:
            recommandations.append(f"Impact environnemental positif: -{self.reduction_co2_kg:.1f}kg CO2")
        
        self.recommandations_implementation = '\n'.join(recommandations)
    
    # ===== MÉTHODES D'ACTION =====
    
    def action_implementer_solution(self):
        """Implémenter la solution optimisée"""
        self.ensure_one()
        
        if not self.solution_faisable:
            raise UserError(_("La solution n'est pas faisable et ne peut pas être implémentée"))
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Implémentation Solution Optimisée'),
            'res_model': 'st.optimisation.implementation',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_optimisation_id': self.id,
                'default_solution_json': self.solution_optimale_json
            }
        }
    
    def action_analyser_sensibilite(self):
        """Analyser la sensibilité de la solution"""
        self.ensure_one()
        
        # Analyse de sensibilité simplifiée
        sensibilite = {
            'parametres_critiques': [],
            'robustesse_globale': self.robustesse_solution or 75.0,
            'recommandations': []
        }
        
        if self.amelioration_pourcentage < 10:
            sensibilite['parametres_critiques'].append('Contraintes trop restrictives')
            sensibilite['recommandations'].append('Assouplir certaines contraintes')
        
        if not self.convergence_atteinte:
            sensibilite['parametres_critiques'].append('Paramètres algorithme')
            sensibilite['recommandations'].append('Augmenter nombre d\'itérations')
        
        self.sensibilite_parametres = json.dumps(sensibilite, default=str)
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Analyse Sensibilité'),
                'message': f'Robustesse: {sensibilite["robustesse_globale"]:.1f}%',
                'type': 'info',
                'sticky': True,
            }
        }
    
    def action_comparer_solutions(self):
        """Comparer avec d'autres solutions"""
        self.ensure_one()
        
        # Recherche d'autres optimisations similaires
        autres_optimisations = self.search([
            ('type_optimisation', '=', self.type_optimisation),
            ('commune_id', '=', self.commune_id.id),
            ('id', '!=', self.id)
        ], limit=5, order='date_optimisation desc')
        
        comparaison = {
            'solution_actuelle': {
                'valeur_objectif': self.valeur_objectif_optimale,
                'amelioration': self.amelioration_pourcentage,
                'qualite': self.qualite_solution
            },
            'autres_solutions': []
        }
        
        for autre in autres_optimisations:
            comparaison['autres_solutions'].append({
                'date': autre.date_optimisation.strftime('%Y-%m-%d'),
                'valeur_objectif': autre.valeur_objectif_optimale,
                'amelioration': autre.amelioration_pourcentage,
                'qualite': autre.qualite_solution
            })
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Comparaison Solutions'),
            'res_model': 'st.optimisation.comparaison',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_optimisation_id': self.id,
                'default_comparaison_json': json.dumps(comparaison, default=str)
            }
        }
    
    # ===== CONTRAINTES =====
    
    @api.constrains('nb_iterations_max')
    def _check_iterations_max(self):
        """Vérifier nombre d'itérations maximum"""
        for optim in self:
            if optim.nb_iterations_max < 10 or optim.nb_iterations_max > 10000:
                raise ValidationError(_("Le nombre d'itérations doit être compris entre 10 et 10000."))
    
    @api.constrains('taux_mutation', 'taux_croisement')
    def _check_taux_genetique(self):
        """Vérifier taux algorithme génétique"""
        for optim in self:
            if not (0 <= optim.taux_mutation <= 1):
                raise ValidationError(_("Le taux de mutation doit être compris entre 0 et 1."))
            if not (0 <= optim.taux_croisement <= 1):
                raise ValidationError(_("Le taux de croisement doit être compris entre 0 et 1."))


class StOptimisationImplementation(models.TransientModel):
    """Wizard pour l'implémentation des solutions optimisées"""
    
    _name = 'st.optimisation.implementation'
    _description = 'Implémentation Solution Optimisée'
    
    optimisation_id = fields.Many2one(
        'st.optimisation',
        'Optimisation',
        required=True
    )
    
    solution_json = fields.Text(
        'Solution JSON',
        required=True
    )
    
    date_implementation = fields.Date(
        'Date Implémentation',
        required=True,
        default=fields.Date.today
    )
    
    mode_implementation = fields.Selection([
        ('immediat', 'Immédiat'),
        ('progressif', 'Progressif'),
        ('test', 'Test Pilote')
    ], string='Mode Implémentation', required=True, default='progressif')
    
    duree_test_jours = fields.Integer(
        'Durée Test (jours)',
        default=7,
        help="Durée du test pilote en jours"
    )
    
    notes_implementation = fields.Text(
        'Notes Implémentation'
    )
    
    def action_implementer(self):
        """Implémenter la solution"""
        self.ensure_one()
        
        # Mise à jour de l'optimisation
        self.optimisation_id.write({
            'statut_implementation': 'en_cours',
            'date_implementation': self.date_implementation
        })
        
        # Traitement selon le type d'optimisation
        if self.optimisation_id.type_optimisation == 'planning':
            self._implementer_planning_optimise()
        elif self.optimisation_id.type_optimisation == 'itineraires':
            self._implementer_itineraires_optimises()
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Implémentation Lancée'),
                'message': _('La solution optimisée est en cours d\'implémentation.'),
                'type': 'success',
                'sticky': False,
            }
        }
    
    def _implementer_planning_optimise(self):
        """Implémenter le planning optimisé"""
        if not self.optimisation_id.interventions_optimisees_json:
            return
        
        planning = json.loads(self.optimisation_id.interventions_optimisees_json)
        
        # Mise à jour des interventions avec le planning optimisé
        for intervention_id, assignation in planning.items():
            intervention = self.env['st.intervention'].browse(int(intervention_id))
            
            if intervention.exists():
                # Calcul nouvelle date/heure planifiée
                nouvelle_date = self.date_implementation
                nouvelle_datetime = datetime.combine(
                    nouvelle_date,
                    datetime.min.time().replace(hour=int(assignation['heure_debut']))
                )
                
                intervention.write({
                    'date_planifiee': nouvelle_datetime,
                    'duree_prevue_heures': assignation['duree']
                })
    
    def _implementer_itineraires_optimises(self):
        """Implémenter les itinéraires optimisés"""
        if not self.optimisation_id.itineraires_optimises_json:
            return
        
        itineraires = json.loads(self.optimisation_id.itineraires_optimises_json)
        
        # Création des tournées optimisées
        for zone_id in set(point['zone_id'] for point in itineraires):
            points_zone = [p for p in itineraires if p['zone_id'] == zone_id]
            
            # Création tournée pour cette zone
            tournee = self.env['st.tournee.collecte'].create({
                'zone_id': zone_id,
                'date_tournee': self.date_implementation,
                'itineraire_optimise': '\n'.join(f"{p['ordre']}. Point {p['point_id']}" for p in points_zone),
                'statut': 'planifiee'
            })