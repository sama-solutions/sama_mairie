# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import datetime, timedelta, date
import json
import logging

_logger = logging.getLogger(__name__)

class StDashboard(models.Model):
    """Modèle pour les tableaux de bord des services techniques"""
    
    _name = 'st.dashboard'
    _description = 'Tableau de Bord Services Techniques'
    _order = 'commune_id, type_dashboard'
    
    # ===== IDENTIFICATION =====
    name = fields.Char(
        'Nom Dashboard',
        required=True,
        help="Nom du tableau de bord"
    )
    
    type_dashboard = fields.Selection([
        ('operationnel', 'Opérationnel'),
        ('managerial', 'Managérial'),
        ('strategique', 'Stratégique'),
        ('citoyen', 'Citoyen'),
        ('mobile', 'Mobile Terrain')
    ], string='Type Dashboard', required=True, default='operationnel')
    
    commune_id = fields.Many2one(
        'mairie.commune',
        'Commune',
        required=True
    )
    
    # ===== CONFIGURATION =====
    periode_analyse = fields.Selection([
        ('jour', 'Journalier'),
        ('semaine', 'Hebdomadaire'),
        ('mois', 'Mensuel'),
        ('trimestre', 'Trimestriel'),
        ('annee', 'Annuel')
    ], string='Période Analyse', default='mois')
    
    auto_refresh = fields.Boolean(
        'Actualisation Automatique',
        default=True,
        help="Actualisation automatique des données"
    )
    
    refresh_interval = fields.Integer(
        'Intervalle Actualisation (minutes)',
        default=15,
        help="Intervalle d'actualisation en minutes"
    )
    
    # ===== DONNÉES CALCULÉES =====
    data_json = fields.Text(
        'Données JSON',
        help="Données du dashboard au format JSON"
    )
    
    last_update = fields.Datetime(
        'Dernière Mise à Jour',
        readonly=True
    )
    
    # ===== MÉTHODES DE CALCUL =====
    
    @api.model
    def get_dashboard_operationnel(self, commune_id=None):
        """Dashboard opérationnel temps réel"""
        domain = []
        if commune_id:
            domain.append(('commune_id', '=', commune_id))
        
        # Interventions en cours
        interventions_en_cours = self.env['st.intervention'].search_count([
            ('state', '=', 'en_cours')
        ] + domain)
        
        # Interventions urgentes
        interventions_urgentes = self.env['st.intervention'].search_count([
            ('priorite_municipale', 'in', ['urgente', 'critique']),
            ('state', 'in', ['draft', 'planifie', 'en_cours'])
        ] + domain)
        
        # Véhicules en mission
        vehicules_mission = self.env['fleet.vehicle'].search_count([
            ('fleet_is_municipal', '=', True),
            ('fleet_disponibilite', '=', 'en_mission')
        ])
        
        # Équipes actives
        equipes_actives = self.env['st.intervention'].search([
            ('state', '=', 'en_cours')
        ] + domain).mapped('equipe_chef_id')
        
        # Points lumineux défaillants
        eclairage_defaillant = self.env['st.point.lumineux'].search_count([
            ('etat_fonctionnel', 'in', ['defaillant', 'eteint', 'hors_service'])
        ] + (domain if commune_id else [])
        )
        
        # Tournées collecte du jour
        today = fields.Date.today()
        tournees_jour = self.env['st.tournee.collecte'].search_count([
            ('date_tournee', '=', today),
            ('statut', 'in', ['planifiee', 'en_cours'])
        ])
        
        # Alertes système
        alertes = self._get_alertes_operationnelles(commune_id)
        
        return {
            'kpi_temps_reel': {
                'interventions_en_cours': interventions_en_cours,
                'interventions_urgentes': interventions_urgentes,
                'vehicules_mission': vehicules_mission,
                'equipes_actives': len(equipes_actives),
                'eclairage_defaillant': eclairage_defaillant,
                'tournees_jour': tournees_jour
            },
            'alertes': alertes,
            'derniere_maj': fields.Datetime.now(),
            'type': 'operationnel'
        }
    
    @api.model
    def get_dashboard_managerial(self, commune_id=None, periode_jours=30):
        """Dashboard managérial avec KPI performance"""
        date_debut = fields.Date.today() - timedelta(days=periode_jours)
        domain = [('date_creation', '>=', date_debut)]
        if commune_id:
            domain.append(('commune_id', '=', commune_id))
        
        interventions = self.env['st.intervention'].search(domain)
        
        # KPI Performance
        total_interventions = len(interventions)
        interventions_terminees = len(interventions.filtered(lambda i: i.state == 'terminee'))
        taux_completion = (interventions_terminees / total_interventions * 100) if total_interventions > 0 else 0
        
        # Délais moyens
        interventions_avec_duree = interventions.filtered(lambda i: i.duree_reelle_heures > 0)
        duree_moyenne = sum(interventions_avec_duree.mapped('duree_reelle_heures')) / len(interventions_avec_duree) if interventions_avec_duree else 0
        
        # Coûts
        cout_total = sum(interventions.mapped('cout_total'))
        cout_moyen = cout_total / total_interventions if total_interventions > 0 else 0
        
        # Satisfaction
        interventions_avec_satisfaction = interventions.filtered(lambda i: i.satisfaction_citoyen)
        satisfaction_moyenne = sum(int(i.satisfaction_citoyen) for i in interventions_avec_satisfaction) / len(interventions_avec_satisfaction) if interventions_avec_satisfaction else 0
        
        # Répartition par domaine
        repartition_domaines = {}
        for domaine in ['voirie', 'maintenance', 'dechets', 'espaces_verts', 'signalisation']:
            count = len(interventions.filtered(lambda i: i.domaine_technique == domaine))
            repartition_domaines[domaine] = {
                'count': count,
                'percentage': (count / total_interventions * 100) if total_interventions > 0 else 0
            }
        
        # Tendances
        tendances = self._calculer_tendances(commune_id, periode_jours)
        
        # Performance équipes
        performance_equipes = self._analyser_performance_equipes(interventions)
        
        return {
            'kpi_performance': {
                'total_interventions': total_interventions,
                'taux_completion': round(taux_completion, 1),
                'duree_moyenne_heures': round(duree_moyenne, 1),
                'cout_total': cout_total,
                'cout_moyen': round(cout_moyen, 0),
                'satisfaction_moyenne': round(satisfaction_moyenne, 1)
            },
            'repartition_domaines': repartition_domaines,
            'tendances': tendances,
            'performance_equipes': performance_equipes,
            'periode': {
                'debut': date_debut,
                'fin': fields.Date.today(),
                'jours': periode_jours
            },
            'type': 'managerial'
        }
    
    @api.model
    def get_dashboard_strategique(self, commune_id=None, periode_mois=12):
        """Dashboard stratégique avec vision long terme"""
        date_debut = fields.Date.today() - timedelta(days=periode_mois*30)
        domain = [('date_creation', '>=', date_debut)]
        if commune_id:
            domain.append(('commune_id', '=', commune_id))
        
        # Évolution mensuelle
        evolution_mensuelle = self._calculer_evolution_mensuelle(commune_id, periode_mois)
        
        # ROI et efficacité
        roi_global = self._calculer_roi_global(commune_id, periode_mois)
        
        # Impact environnemental
        impact_environnemental = self._calculer_impact_environnemental(commune_id)
        
        # Prédictions et recommandations
        predictions = self._generer_predictions(commune_id)
        
        # Benchmarking
        benchmarking = self._calculer_benchmarking(commune_id)
        
        # Projets stratégiques
        projets_strategiques = self._analyser_projets_strategiques(commune_id)
        
        return {
            'evolution_mensuelle': evolution_mensuelle,
            'roi_global': roi_global,
            'impact_environnemental': impact_environnemental,
            'predictions': predictions,
            'benchmarking': benchmarking,
            'projets_strategiques': projets_strategiques,
            'periode_mois': periode_mois,
            'type': 'strategique'
        }
    
    @api.model
    def get_dashboard_citoyen(self, commune_id=None):
        """Dashboard public pour les citoyens"""
        domain = []
        if commune_id:
            domain.append(('commune_id', '=', commune_id))
        
        # Services disponibles
        services_disponibles = {
            'eclairage_public': self._get_taux_eclairage_fonctionnel(commune_id),
            'collecte_dechets': self._get_regularite_collecte(commune_id),
            'voirie': self._get_etat_voirie(commune_id),
            'espaces_verts': self._get_qualite_espaces_verts(commune_id)
        }
        
        # Interventions récentes
        interventions_recentes = self.env['st.intervention'].search([
            ('state', '=', 'terminee'),
            ('date_fin_reelle', '>=', fields.Datetime.now() - timedelta(days=7))
        ] + domain, limit=10)
        
        # Projets en cours
        projets_en_cours = self.env['project.project'].search([
            ('st_type_service', '!=', False),
            ('stage_id.name', 'not in', ['Terminé', 'Annulé'])
        ] + (domain if commune_id else []), limit=5)
        
        # Prochaines interventions planifiées
        prochaines_interventions = self.env['st.intervention'].search([
            ('state', '=', 'planifie'),
            ('date_planifiee', '>=', fields.Datetime.now()),
            ('date_planifiee', '<=', fields.Datetime.now() + timedelta(days=7))
        ] + domain, limit=10)
        
        return {
            'services_disponibles': services_disponibles,
            'interventions_recentes': [{
                'nom': i.name,
                'domaine': i.domaine_technique,
                'date_fin': i.date_fin_reelle,
                'quartier': i.quartier_id.name if i.quartier_id else '',
                'satisfaction': i.satisfaction_citoyen
            } for i in interventions_recentes],
            'projets_en_cours': [{
                'nom': p.name,
                'description': p.description,
                'avancement': p.st_avancement_pourcentage,
                'date_fin_prevue': p.date_end
            } for p in projets_en_cours],
            'prochaines_interventions': [{
                'nom': i.name,
                'domaine': i.domaine_technique,
                'date_planifiee': i.date_planifiee,
                'quartier': i.quartier_id.name if i.quartier_id else ''
            } for i in prochaines_interventions],
            'type': 'citoyen'
        }
    
    @api.model
    def get_dashboard_mobile(self, agent_id=None):
        """Dashboard mobile pour agents terrain"""
        domain = []
        if agent_id:
            domain.extend([
                '|',
                ('equipe_chef_id', '=', agent_id),
                ('agents_ids', 'in', [agent_id])
            ])
        
        # Interventions assignées
        mes_interventions = self.env['st.intervention'].search([
            ('state', 'in', ['planifie', 'en_cours'])
        ] + domain)
        
        # Interventions du jour
        today = fields.Date.today()
        interventions_jour = mes_interventions.filtered(
            lambda i: i.date_planifiee.date() == today
        )
        
        # Interventions urgentes à proximité
        if agent_id:
            agent = self.env['hr.employee'].browse(agent_id)
            # Logique géolocalisation à implémenter
            interventions_proximite = self.env['st.intervention'].search([
                ('priorite_municipale', 'in', ['urgente', 'critique']),
                ('state', 'in', ['draft', 'planifie']),
                ('commune_id', '=', agent.department_id.commune_id.id if agent.department_id else False)
            ], limit=5)
        else:
            interventions_proximite = []
        
        # Véhicule assigné
        vehicule_assigne = None
        if mes_interventions:
            vehicule_assigne = mes_interventions[0].vehicule_id
        
        # Matériel requis
        materiel_requis = []
        for intervention in interventions_jour:
            if intervention.materiel_requis:
                materiel_requis.append({
                    'intervention': intervention.name,
                    'materiel': intervention.materiel_requis
                })
        
        return {
            'mes_interventions': [{
                'id': i.id,
                'nom': i.name,
                'priorite': i.priorite_municipale,
                'date_planifiee': i.date_planifiee,
                'adresse': i.adresse_intervention,
                'coordonnees_gps': i.coordonnees_gps,
                'state': i.state,
                'duree_prevue': i.duree_prevue_heures
            } for i in mes_interventions],
            'interventions_jour': len(interventions_jour),
            'interventions_proximite': [{
                'id': i.id,
                'nom': i.name,
                'priorite': i.priorite_municipale,
                'adresse': i.adresse_intervention,
                'distance_km': i.distance_base_km
            } for i in interventions_proximite],
            'vehicule_assigne': {
                'nom': vehicule_assigne.name,
                'carburant': vehicule_assigne.fleet_niveau_carburant,
                'etat': vehicule_assigne.fleet_disponibilite
            } if vehicule_assigne else None,
            'materiel_requis': materiel_requis,
            'type': 'mobile'
        }
    
    # ===== MÉTHODES UTILITAIRES =====
    
    def _get_alertes_operationnelles(self, commune_id=None):
        """Récupérer alertes opérationnelles"""
        alertes = []
        
        # Interventions en retard
        interventions_retard = self.env['st.intervention'].search_count([
            ('date_planifiee', '<', fields.Datetime.now()),
            ('state', 'in', ['planifie', 'en_cours']),
            ('commune_id', '=', commune_id) if commune_id else ('id', '>', 0)
        ])
        
        if interventions_retard > 0:
            alertes.append({
                'type': 'warning',
                'titre': 'Interventions en Retard',
                'message': f'{interventions_retard} intervention(s) en retard',
                'action': 'st.intervention',
                'count': interventions_retard
            })
        
        # Véhicules en panne
        vehicules_panne = self.env['fleet.vehicle'].search_count([
            ('fleet_is_municipal', '=', True),
            ('fleet_disponibilite', '=', 'en_panne')
        ])
        
        if vehicules_panne > 0:
            alertes.append({
                'type': 'error',
                'titre': 'Véhicules en Panne',
                'message': f'{vehicules_panne} véhicule(s) en panne',
                'action': 'fleet.vehicle',
                'count': vehicules_panne
            })
        
        # Points lumineux défaillants
        eclairage_defaillant = self.env['st.point.lumineux'].search_count([
            ('etat_fonctionnel', 'in', ['defaillant', 'eteint']),
            ('commune_id', '=', commune_id) if commune_id else ('id', '>', 0)
        ])
        
        if eclairage_defaillant > 5:  # Seuil d'alerte
            alertes.append({
                'type': 'warning',
                'titre': 'Éclairage Défaillant',
                'message': f'{eclairage_defaillant} point(s) lumineux défaillant(s)',
                'action': 'st.point.lumineux',
                'count': eclairage_defaillant
            })
        
        return alertes
    
    def _calculer_tendances(self, commune_id, periode_jours):
        """Calculer tendances sur période"""
        # Période actuelle
        date_fin_actuelle = fields.Date.today()
        date_debut_actuelle = date_fin_actuelle - timedelta(days=periode_jours)
        
        # Période précédente
        date_fin_precedente = date_debut_actuelle
        date_debut_precedente = date_fin_precedente - timedelta(days=periode_jours)
        
        domain_base = [('commune_id', '=', commune_id)] if commune_id else []
        
        # Interventions période actuelle
        interventions_actuelles = self.env['st.intervention'].search_count([
            ('date_creation', '>=', date_debut_actuelle),
            ('date_creation', '<=', date_fin_actuelle)
        ] + domain_base)
        
        # Interventions période précédente
        interventions_precedentes = self.env['st.intervention'].search_count([
            ('date_creation', '>=', date_debut_precedente),
            ('date_creation', '<', date_fin_precedente)
        ] + domain_base)
        
        # Calcul tendance
        if interventions_precedentes > 0:
            tendance_interventions = ((interventions_actuelles - interventions_precedentes) / interventions_precedentes) * 100
        else:
            tendance_interventions = 0
        
        return {
            'interventions': {
                'actuelle': interventions_actuelles,
                'precedente': interventions_precedentes,
                'tendance_pct': round(tendance_interventions, 1),
                'direction': 'up' if tendance_interventions > 0 else 'down' if tendance_interventions < 0 else 'stable'
            }
        }
    
    def _analyser_performance_equipes(self, interventions):
        """Analyser performance des équipes"""
        performance = {}
        
        for intervention in interventions:
            chef = intervention.equipe_chef_id
            if chef:
                if chef.id not in performance:
                    performance[chef.id] = {
                        'nom': chef.name,
                        'interventions': 0,
                        'duree_totale': 0,
                        'cout_total': 0,
                        'satisfaction_totale': 0,
                        'nb_satisfaction': 0
                    }
                
                perf = performance[chef.id]
                perf['interventions'] += 1
                perf['duree_totale'] += intervention.duree_reelle_heures or 0
                perf['cout_total'] += intervention.cout_total or 0
                
                if intervention.satisfaction_citoyen:
                    perf['satisfaction_totale'] += int(intervention.satisfaction_citoyen)
                    perf['nb_satisfaction'] += 1
        
        # Calcul moyennes
        for chef_id, perf in performance.items():
            if perf['interventions'] > 0:
                perf['duree_moyenne'] = perf['duree_totale'] / perf['interventions']
                perf['cout_moyen'] = perf['cout_total'] / perf['interventions']
            
            if perf['nb_satisfaction'] > 0:
                perf['satisfaction_moyenne'] = perf['satisfaction_totale'] / perf['nb_satisfaction']
            else:
                perf['satisfaction_moyenne'] = 0
        
        # Top 5 équipes
        top_equipes = sorted(performance.values(), key=lambda x: x['interventions'], reverse=True)[:5]
        
        return top_equipes
    
    def _calculer_evolution_mensuelle(self, commune_id, periode_mois):
        """Calculer évolution mensuelle"""
        evolution = []
        
        for i in range(periode_mois):
            date_fin = fields.Date.today() - timedelta(days=i*30)
            date_debut = date_fin - timedelta(days=30)
            
            domain = [
                ('date_creation', '>=', date_debut),
                ('date_creation', '<', date_fin)
            ]
            if commune_id:
                domain.append(('commune_id', '=', commune_id))
            
            interventions = self.env['st.intervention'].search(domain)
            
            evolution.append({
                'mois': date_debut.strftime('%Y-%m'),
                'interventions': len(interventions),
                'cout_total': sum(interventions.mapped('cout_total')),
                'duree_moyenne': sum(interventions.mapped('duree_reelle_heures')) / len(interventions) if interventions else 0
            })
        
        return list(reversed(evolution))
    
    def _calculer_roi_global(self, commune_id, periode_mois):
        """Calculer ROI global"""
        # Simulation ROI (à adapter selon métriques réelles)
        return {
            'roi_pourcentage': 15.5,
            'economies_realisees': 2500000,  # FCFA
            'investissement_total': 15000000,  # FCFA
            'temps_retour_mois': 18
        }
    
    def _calculer_impact_environnemental(self, commune_id):
        """Calculer impact environnemental"""
        domain = [('commune_id', '=', commune_id)] if commune_id else []
        
        # Espaces verts
        espaces_verts = self.env['st.espace.vert'].search(domain)
        co2_capte = sum(espaces_verts.mapped('captation_co2_tonnes_an'))
        oxygene_produit = sum(espaces_verts.mapped('production_oxygene_kg_an'))
        
        # Points lumineux LED (économie énergie)
        points_led = self.env['st.point.lumineux'].search([
            ('type_luminaire', '=', 'led')
        ] + domain)
        
        return {
            'co2_capte_tonnes': co2_capte,
            'oxygene_produit_kg': oxygene_produit,
            'points_led': len(points_led),
            'economie_energie_kwh': len(points_led) * 100 * 12,  # Estimation
            'score_environnemental': min(100, (co2_capte * 10) + (len(points_led) * 0.1))
        }
    
    def _generer_predictions(self, commune_id):
        """Générer prédictions"""
        # Prédictions basées sur tendances (à améliorer avec ML)
        return {
            'interventions_mois_prochain': 45,
            'budget_requis': 3500000,
            'maintenance_preventive_due': 12,
            'recommandations': [
                'Augmenter maintenance préventive voirie',
                'Optimiser tournées collecte déchets',
                'Renforcer équipe éclairage public'
            ]
        }
    
    def _calculer_benchmarking(self, commune_id):
        """Calculer benchmarking avec autres communes"""
        # Simulation benchmarking
        return {
            'position_regionale': 3,
            'total_communes': 10,
            'score_global': 78.5,
            'meilleure_pratique': 'Gestion prédictive maintenance',
            'axe_amelioration': 'Délais intervention urgence'
        }
    
    def _analyser_projets_strategiques(self, commune_id):
        """Analyser projets stratégiques"""
        domain = [('commune_id', '=', commune_id)] if commune_id else []
        
        projets = self.env['project.project'].search([
            ('st_type_service', '!=', False),
            ('st_budget_municipal', '>', 1000000)  # Projets > 1M FCFA
        ] + domain)
        
        return [{
            'nom': p.name,
            'budget': p.st_budget_municipal,
            'avancement': p.st_avancement_pourcentage,
            'impact_strategique': p.st_impact_strategique or 'Moyen'
        } for p in projets]
    
    def _get_taux_eclairage_fonctionnel(self, commune_id):
        """Taux éclairage fonctionnel"""
        domain = [('commune_id', '=', commune_id)] if commune_id else []
        
        total_points = self.env['st.point.lumineux'].search_count(domain)
        points_fonctionnels = self.env['st.point.lumineux'].search_count([
            ('etat_fonctionnel', '=', 'fonctionnel')
        ] + domain)
        
        return (points_fonctionnels / total_points * 100) if total_points > 0 else 0
    
    def _get_regularite_collecte(self, commune_id):
        """Régularité collecte déchets"""
        domain = [('commune_id', '=', commune_id)] if commune_id else []
        
        zones = self.env['st.zone.collecte'].search(domain)
        if not zones:
            return 0
        
        regularite_moyenne = sum(zones.mapped('regularite_collecte')) / len(zones)
        return regularite_moyenne
    
    def _get_etat_voirie(self, commune_id):
        """État général voirie"""
        domain = [('commune_id', '=', commune_id)] if commune_id else []
        
        voies = self.env['st.voie'].search(domain)
        if not voies:
            return 0
        
        note_moyenne = sum(voies.mapped('note_etat')) / len(voies)
        return (note_moyenne / 10) * 100  # Conversion en pourcentage
    
    def _get_qualite_espaces_verts(self, commune_id):
        """Qualité espaces verts"""
        domain = [('commune_id', '=', commune_id)] if commune_id else []
        
        espaces = self.env['st.espace.vert'].search(domain)
        if not espaces:
            return 0
        
        note_moyenne = sum(espaces.mapped('note_etat')) / len(espaces)
        return (note_moyenne / 10) * 100  # Conversion en pourcentage
    
    # ===== MÉTHODES D'ACTION =====
    
    def action_actualiser_dashboard(self):
        """Actualiser les données du dashboard"""
        self.ensure_one()
        
        if self.type_dashboard == 'operationnel':
            data = self.get_dashboard_operationnel(self.commune_id.id)
        elif self.type_dashboard == 'managerial':
            data = self.get_dashboard_managerial(self.commune_id.id)
        elif self.type_dashboard == 'strategique':
            data = self.get_dashboard_strategique(self.commune_id.id)
        elif self.type_dashboard == 'citoyen':
            data = self.get_dashboard_citoyen(self.commune_id.id)
        else:
            data = {}
        
        self.write({
            'data_json': json.dumps(data, default=str),
            'last_update': fields.Datetime.now()
        })
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Dashboard Actualisé'),
                'message': _('Les données ont été mises à jour avec succès.'),
                'type': 'success',
                'sticky': False,
            }
        }
    
    @api.model
    def actualiser_tous_dashboards(self):
        """Actualiser tous les dashboards (appelé par cron)"""
        dashboards = self.search([('auto_refresh', '=', True)])
        
        for dashboard in dashboards:
            try:
                dashboard.action_actualiser_dashboard()
            except Exception as e:
                _logger.error(f"Erreur actualisation dashboard {dashboard.id}: {e}")
        
        return len(dashboards)
    
    # ===== MÉTHODES DE RECHERCHE =====
    
    @api.model
    def get_dashboard_data_api(self, type_dashboard, commune_id=None, **kwargs):
        """API pour récupérer données dashboard"""
        if type_dashboard == 'operationnel':
            return self.get_dashboard_operationnel(commune_id)
        elif type_dashboard == 'managerial':
            periode = kwargs.get('periode_jours', 30)
            return self.get_dashboard_managerial(commune_id, periode)
        elif type_dashboard == 'strategique':
            periode = kwargs.get('periode_mois', 12)
            return self.get_dashboard_strategique(commune_id, periode)
        elif type_dashboard == 'citoyen':
            return self.get_dashboard_citoyen(commune_id)
        elif type_dashboard == 'mobile':
            agent_id = kwargs.get('agent_id')
            return self.get_dashboard_mobile(agent_id)
        else:
            return {'error': 'Type dashboard non reconnu'}


class StDashboardWidget(models.Model):
    """Modèle pour les widgets de dashboard"""
    
    _name = 'st.dashboard.widget'
    _description = 'Widget Dashboard'
    _order = 'dashboard_id, sequence'
    
    dashboard_id = fields.Many2one(
        'st.dashboard',
        'Dashboard',
        required=True,
        ondelete='cascade'
    )
    
    name = fields.Char(
        'Nom Widget',
        required=True
    )
    
    type_widget = fields.Selection([
        ('kpi', 'KPI'),
        ('chart_line', 'Graphique Ligne'),
        ('chart_bar', 'Graphique Barres'),
        ('chart_pie', 'Graphique Secteurs'),
        ('table', 'Tableau'),
        ('map', 'Carte'),
        ('gauge', 'Jauge'),
        ('alert', 'Alerte')
    ], string='Type Widget', required=True)
    
    sequence = fields.Integer(
        'Séquence',
        default=10
    )
    
    size_x = fields.Integer(
        'Largeur',
        default=4,
        help="Largeur en colonnes (1-12)"
    )
    
    size_y = fields.Integer(
        'Hauteur',
        default=3,
        help="Hauteur en lignes"
    )
    
    config_json = fields.Text(
        'Configuration JSON',
        help="Configuration spécifique du widget"
    )
    
    data_source = fields.Char(
        'Source Données',
        help="Méthode ou requête pour récupérer les données"
    )
    
    refresh_auto = fields.Boolean(
        'Actualisation Auto',
        default=True
    )
    
    visible = fields.Boolean(
        'Visible',
        default=True
    )