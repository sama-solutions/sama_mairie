# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import datetime, timedelta
import logging

_logger = logging.getLogger(__name__)

class ProjectInheritMunicipal(models.Model):
    """Extension du modèle project.project pour les services techniques municipaux"""
    
    _inherit = 'project.project'
    _description = 'Extension Projet pour Services Techniques Municipaux'
    
    # ===== SPÉCIFICITÉS MUNICIPALES =====
    st_is_service_technique = fields.Boolean(
        'Service Technique Municipal',
        default=False,
        help="Indique si ce projet concerne les services techniques municipaux"
    )
    
    st_type_service = fields.Selection([
        ('voirie', 'Voirie et Éclairage Public'),
        ('maintenance', 'Maintenance des Infrastructures'),
        ('dechets', 'Gestion des Déchets'),
        ('espaces_verts', 'Espaces Verts et Jardins'),
        ('signalisation', 'Signalisation Urbaine'),
        ('urgence', 'Interventions d\'Urgence'),
        ('assainissement', 'Assainissement'),
        ('batiment', 'Bâtiments Municipaux')
    ], string='Type de Service Technique', tracking=True)
    
    st_domaine_principal = fields.Selection([
        ('infrastructure', 'Infrastructure'),
        ('environnement', 'Environnement'),
        ('securite', 'Sécurité Publique'),
        ('social', 'Service Social'),
        ('administratif', 'Administratif')
    ], string='Domaine Principal')
    
    # ===== GÉOLOCALISATION =====
    st_zone_intervention = fields.Char(
        'Zone d\'Intervention',
        help="Zone géographique principale d'intervention"
    )
    
    st_coordonnees_gps = fields.Text(
        'Coordonnées GPS',
        help="Coordonnées GPS de la zone d'intervention (latitude,longitude)"
    )
    
    st_rayon_action_km = fields.Float(
        'Rayon d\'Action (km)',
        default=5.0,
        help="Rayon d'action en kilomètres autour du point central"
    )
    
    st_communes_concernees = fields.Many2many(
        'mairie.commune',
        'project_commune_rel',
        'project_id',
        'commune_id',
        'Communes Concernées'
    )
    
    st_quartiers_concernees = fields.Many2many(
        'mairie.quartier',
        'project_quartier_rel',
        'project_id',
        'quartier_id',
        'Quartiers Concernés'
    )
    
    # ===== BUDGET MUNICIPAL =====
    st_budget_municipal = fields.Monetary(
        'Budget Municipal Alloué',
        currency_field='currency_id',
        help="Budget total alloué par la municipalité pour ce projet"
    )
    
    st_cout_realise = fields.Monetary(
        'Coût Réalisé',
        compute='_compute_cout_realise',
        store=True,
        currency_field='currency_id',
        help="Coût total réalisé basé sur les interventions"
    )
    
    st_ecart_budgetaire = fields.Monetary(
        'Écart Budgétaire',
        compute='_compute_ecart_budgetaire',
        store=True,
        currency_field='currency_id',
        help="Différence entre budget alloué et coût réalisé"
    )
    
    st_pourcentage_consomme = fields.Float(
        'Pourcentage Budget Consommé (%)',
        compute='_compute_pourcentage_consomme',
        store=True,
        help="Pourcentage du budget municipal consommé"
    )
    
    # ===== SPÉCIFICITÉS SÉNÉGALAISES =====
    st_saison_execution = fields.Selection([
        ('seche', 'Saison Sèche (Novembre-Mai)'),
        ('hivernage', 'Hivernage (Juin-Octobre)'),
        ('toute_annee', 'Toute l\'Année')
    ], string='Période d\'Exécution Optimale', default='toute_annee')
    
    st_contraintes_climatiques = fields.Text(
        'Contraintes Climatiques',
        help="Contraintes liées au climat sénégalais (pluies, harmattan, etc.)"
    )
    
    st_materiel_local_requis = fields.Boolean(
        'Matériel Local Requis',
        default=True,
        help="Indique si le projet nécessite du matériel disponible localement"
    )
    
    st_competences_locales = fields.Text(
        'Compétences Locales Requises',
        help="Compétences spécifiques disponibles localement"
    )
    
    # ===== INTÉGRATION SAMA MAIRIE =====
    st_commune_principale_id = fields.Many2one(
        'mairie.commune',
        'Commune Principale',
        help="Commune principale responsable du projet"
    )
    
    st_citoyen_demandeur_id = fields.Many2one(
        'mairie.citoyen',
        'Citoyen Demandeur',
        help="Citoyen à l'origine de la demande (si applicable)"
    )
    
    st_signalement_origine_id = fields.Many2one(
        'mairie.signalement',
        'Signalement d\'Origine',
        help="Signalement citoyen à l'origine du projet"
    )
    
    # ===== PLANIFICATION ET SUIVI =====
    st_date_debut_prevue = fields.Date(
        'Date Début Prévue',
        tracking=True
    )
    
    st_date_fin_prevue = fields.Date(
        'Date Fin Prévue',
        tracking=True
    )
    
    st_duree_prevue_jours = fields.Integer(
        'Durée Prévue (jours)',
        compute='_compute_duree_prevue',
        store=True
    )
    
    st_avancement_reel = fields.Float(
        'Avancement Réel (%)',
        compute='_compute_avancement_reel',
        store=True,
        help="Avancement réel basé sur les tâches terminées"
    )
    
    # ===== ÉQUIPE ET RESSOURCES =====
    st_chef_projet_id = fields.Many2one(
        'hr.employee',
        'Chef de Projet',
        domain=[('department_id.name', 'ilike', 'technique')],
        tracking=True
    )
    
    st_equipe_principale_ids = fields.Many2many(
        'hr.employee',
        'project_equipe_rel',
        'project_id',
        'employee_id',
        'Équipe Principale',
        domain=[('department_id.name', 'ilike', 'technique')]
    )
    
    st_vehicules_assignes_ids = fields.Many2many(
        'fleet.vehicle',
        'project_vehicule_rel',
        'project_id',
        'vehicle_id',
        'Véhicules Assignés',
        domain=[('fleet_is_municipal', '=', True)]
    )
    
    st_equipements_requis_ids = fields.Many2many(
        'maintenance.equipment',
        'project_equipment_rel',
        'project_id',
        'equipment_id',
        'Équipements Requis',
        domain=[('maint_is_municipal', '=', True)]
    )
    
    # ===== IMPACT ET BÉNÉFICIAIRES =====
    st_nombre_beneficiaires = fields.Integer(
        'Nombre de Bénéficiaires Estimé',
        help="Nombre estimé de citoyens bénéficiant du projet"
    )
    
    st_impact_environnemental = fields.Selection([
        ('positif', 'Impact Positif'),
        ('neutre', 'Impact Neutre'),
        ('negatif_faible', 'Impact Négatif Faible'),
        ('negatif_moyen', 'Impact Négatif Moyen')
    ], string='Impact Environnemental', default='neutre')
    
    st_impact_social = fields.Selection([
        ('tres_positif', 'Très Positif'),
        ('positif', 'Positif'),
        ('neutre', 'Neutre'),
        ('negatif', 'Négatif')
    ], string='Impact Social', default='positif')
    
    # ===== MÉTHODES CALCULÉES =====
    @api.depends('task_ids.st_cout_intervention')
    def _compute_cout_realise(self):
        """Calcul du coût réalisé basé sur les interventions"""
        for project in self:
            if project.st_is_service_technique:
                cout_total = 0.0
                for task in project.task_ids:
                    if hasattr(task, 'st_cout_intervention'):
                        cout_total += task.st_cout_intervention or 0.0
                project.st_cout_realise = cout_total
            else:
                project.st_cout_realise = 0.0
    
    @api.depends('st_budget_municipal', 'st_cout_realise')
    def _compute_ecart_budgetaire(self):
        """Calcul de l'écart budgétaire"""
        for project in self:
            project.st_ecart_budgetaire = (project.st_budget_municipal or 0.0) - (project.st_cout_realise or 0.0)
    
    @api.depends('st_budget_municipal', 'st_cout_realise')
    def _compute_pourcentage_consomme(self):
        """Calcul du pourcentage de budget consommé"""
        for project in self:
            if project.st_budget_municipal and project.st_budget_municipal > 0:
                project.st_pourcentage_consomme = (project.st_cout_realise / project.st_budget_municipal) * 100
            else:
                project.st_pourcentage_consomme = 0.0
    
    @api.depends('st_date_debut_prevue', 'st_date_fin_prevue')
    def _compute_duree_prevue(self):
        """Calcul de la durée prévue en jours"""
        for project in self:
            if project.st_date_debut_prevue and project.st_date_fin_prevue:
                delta = project.st_date_fin_prevue - project.st_date_debut_prevue
                project.st_duree_prevue_jours = delta.days + 1
            else:
                project.st_duree_prevue_jours = 0
    
    @api.depends('task_ids.stage_id')
    def _compute_avancement_reel(self):
        """Calcul de l'avancement réel basé sur les tâches"""
        for project in self:
            if project.task_ids:
                total_tasks = len(project.task_ids)
                completed_tasks = len(project.task_ids.filtered(lambda t: t.stage_id.is_closed))
                project.st_avancement_reel = (completed_tasks / total_tasks) * 100 if total_tasks > 0 else 0.0
            else:
                project.st_avancement_reel = 0.0
    
    # ===== MÉTHODES MÉTIER =====
    def action_st_planifier_projet(self):
        """Planifier le projet avec validation des prérequis"""
        self.ensure_one()
        
        # Vérifications prérequis
        if not self.st_chef_projet_id:
            raise UserError(_("Veuillez assigner un chef de projet avant la planification."))
        
        if not self.st_budget_municipal or self.st_budget_municipal <= 0:
            raise UserError(_("Veuillez définir un budget municipal valide."))
        
        if not self.st_commune_principale_id:
            raise UserError(_("Veuillez sélectionner la commune principale."))
        
        # Mise à jour du statut
        self.write({
            'stage_id': self.env.ref('project.project_stage_1').id,  # En cours
            'date_start': fields.Date.today()
        })
        
        # Notification équipe
        self._notify_equipe_planification()
        
        # Log de l'action
        self.message_post(
            body=_("Projet planifié avec succès. Chef de projet: %s") % self.st_chef_projet_id.name,
            message_type='notification'
        )
    
    def action_st_valider_budget(self):
        """Valider le budget du projet"""
        self.ensure_one()
        
        if not self.st_budget_municipal or self.st_budget_municipal <= 0:
            raise UserError(_("Le budget municipal doit être supérieur à zéro."))
        
        # Vérification cohérence avec budget communal
        if self.st_commune_principale_id:
            budget_disponible = self._get_budget_disponible_commune()
            if self.st_budget_municipal > budget_disponible:
                raise UserError(
                    _("Le budget demandé (%(demande)s) dépasse le budget disponible de la commune (%(disponible)s).") % {
                        'demande': self.st_budget_municipal,
                        'disponible': budget_disponible
                    }
                )
        
        self.message_post(
            body=_("Budget validé: %s FCFA") % self.st_budget_municipal,
            message_type='notification'
        )
    
    def action_st_generer_interventions(self):
        """Générer les interventions types pour le projet"""
        self.ensure_one()
        
        if not self.st_type_service:
            raise UserError(_("Veuillez sélectionner le type de service avant de générer les interventions."))
        
        # Récupération des types d'interventions selon le service
        types_interventions = self.env['st.type.intervention'].search([
            ('domaine', '=', self.st_type_service)
        ])
        
        interventions_creees = 0
        for type_intervention in types_interventions:
            # Création intervention basée sur le type
            intervention_vals = {
                'name': f"{self.name} - {type_intervention.name}",
                'project_id': self.id,
                'st_type_intervention': type_intervention.type_intervention,
                'st_domaine_technique': type_intervention.domaine,
                'st_priorite_municipale': type_intervention.priorite_defaut,
                'st_duree_prevue_heures': type_intervention.duree_estimee,
                'st_cout_materiel': type_intervention.cout_moyen,
                'st_materiel_requis': type_intervention.materiel_requis,
                'st_commune_id': self.st_commune_principale_id.id,
                'date_deadline': fields.Date.today() + timedelta(days=7)
            }
            
            self.env['project.task'].create(intervention_vals)
            interventions_creees += 1
        
        self.message_post(
            body=_("%(nb)s interventions générées automatiquement.") % {'nb': interventions_creees},
            message_type='notification'
        )
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Interventions Générées'),
                'message': _('%s interventions ont été créées pour ce projet.') % interventions_creees,
                'type': 'success',
                'sticky': False,
            }
        }
    
    def _notify_equipe_planification(self):
        """Notifier l'équipe de la planification du projet"""
        if self.st_chef_projet_id and self.st_chef_projet_id.work_email:
            template = self.env.ref('mairie_services_techniques.email_template_projet_planifie', raise_if_not_found=False)
            if template:
                template.send_mail(self.id, force_send=True)
    
    def _get_budget_disponible_commune(self):
        """Récupérer le budget disponible de la commune"""
        if not self.st_commune_principale_id:
            return 0.0
        
        # Intégration avec mairie_fiscalite si disponible
        if 'mairie.budget' in self.env:
            budgets = self.env['mairie.budget'].search([
                ('commune_id', '=', self.st_commune_principale_id.id),
                ('poste_budgetaire', 'like', 'services_techniques'),
                ('annee', '=', fields.Date.today().year)
            ])
            return sum(budgets.mapped('montant_disponible'))
        
        return 1000000.0  # Valeur par défaut
    
    # ===== CONTRAINTES =====
    @api.constrains('st_budget_municipal')
    def _check_budget_positif(self):
        """Vérifier que le budget est positif"""
        for project in self:
            if project.st_is_service_technique and project.st_budget_municipal and project.st_budget_municipal < 0:
                raise ValidationError(_("Le budget municipal doit être positif."))
    
    @api.constrains('st_date_debut_prevue', 'st_date_fin_prevue')
    def _check_dates_coherence(self):
        """Vérifier la cohérence des dates"""
        for project in self:
            if project.st_date_debut_prevue and project.st_date_fin_prevue:
                if project.st_date_fin_prevue < project.st_date_debut_prevue:
                    raise ValidationError(_("La date de fin doit être postérieure à la date de début."))
    
    @api.constrains('st_rayon_action_km')
    def _check_rayon_action(self):
        """Vérifier que le rayon d'action est raisonnable"""
        for project in self:
            if project.st_rayon_action_km and (project.st_rayon_action_km < 0 or project.st_rayon_action_km > 100):
                raise ValidationError(_("Le rayon d'action doit être compris entre 0 et 100 km."))
    
    # ===== MÉTHODES UTILITAIRES =====
    @api.model
    def get_projets_services_techniques(self, commune_id=None):
        """Récupérer les projets services techniques d'une commune"""
        domain = [('st_is_service_technique', '=', True)]
        if commune_id:
            domain.append(('st_commune_principale_id', '=', commune_id))
        
        return self.search(domain)
    
    def get_interventions_en_retard(self):
        """Récupérer les interventions en retard pour ce projet"""
        self.ensure_one()
        return self.task_ids.filtered(
            lambda t: t.date_deadline and t.date_deadline < fields.Date.today() and not t.stage_id.is_closed
        )
    
    def get_statistiques_projet(self):
        """Récupérer les statistiques du projet"""
        self.ensure_one()
        
        total_interventions = len(self.task_ids)
        interventions_terminees = len(self.task_ids.filtered(lambda t: t.stage_id.is_closed))
        interventions_en_cours = len(self.task_ids.filtered(lambda t: not t.stage_id.is_closed and t.date_start))
        interventions_planifiees = len(self.task_ids.filtered(lambda t: not t.date_start))
        
        return {
            'total_interventions': total_interventions,
            'interventions_terminees': interventions_terminees,
            'interventions_en_cours': interventions_en_cours,
            'interventions_planifiees': interventions_planifiees,
            'taux_completion': (interventions_terminees / total_interventions * 100) if total_interventions > 0 else 0,
            'budget_consomme': self.st_pourcentage_consomme,
            'ecart_budgetaire': self.st_ecart_budgetaire
        }


class ProjectTaskInheritMunicipal(models.Model):
    """Extension du modèle project.task pour les interventions techniques municipales"""
    
    _inherit = 'project.task'
    _description = 'Extension Tâche pour Interventions Techniques Municipales'
    
    # ===== CLASSIFICATION INTERVENTION =====
    st_type_intervention = fields.Selection([
        ('preventive', 'Maintenance Préventive'),
        ('curative', 'Maintenance Curative'),
        ('urgence', 'Intervention d\'Urgence'),
        ('amenagement', 'Aménagement'),
        ('controle', 'Contrôle/Inspection'),
        ('nettoyage', 'Nettoyage'),
        ('reparation', 'Réparation'),
        ('installation', 'Installation'),
        ('renovation', 'Rénovation')
    ], string='Type d\'Intervention Technique', tracking=True)
    
    st_domaine_technique = fields.Selection([
        ('voirie', 'Voirie et Éclairage'),
        ('maintenance', 'Maintenance Infrastructures'),
        ('dechets', 'Gestion Déchets'),
        ('espaces_verts', 'Espaces Verts'),
        ('signalisation', 'Signalisation Urbaine'),
        ('urgence', 'Interventions Urgence'),
        ('assainissement', 'Assainissement'),
        ('batiment', 'Bâtiments Municipaux')
    ], string='Domaine Technique', required=True, tracking=True)
    
    st_priorite_municipale = fields.Selection([
        ('routine', 'Routine'),
        ('normale', 'Normale'),
        ('importante', 'Importante'),
        ('urgente', 'Urgente'),
        ('critique', 'Critique')
    ], string='Priorité Municipale', required=True, default='normale', tracking=True)
    
    # ===== GÉOLOCALISATION PRÉCISE =====
    st_adresse_intervention = fields.Char(
        'Adresse Intervention',
        required=True,
        help="Adresse précise de l'intervention"
    )
    
    st_coordonnees_gps = fields.Text(
        'Coordonnées GPS Précises',
        help="Coordonnées GPS au format latitude,longitude"
    )
    
    st_distance_base_km = fields.Float(
        'Distance Base (km)',
        compute='_compute_distance_base',
        store=True,
        help="Distance depuis la base des services techniques"
    )
    
    st_commune_id = fields.Many2one(
        'mairie.commune',
        'Commune',
        required=True,
        default=lambda self: self.env.user.employee_id.department_id.commune_id
    )
    
    st_quartier_id = fields.Many2one(
        'mairie.quartier',
        'Quartier',
        domain="[('commune_id', '=', st_commune_id)]"
    )
    
    # ===== ÉQUIPE ET MATÉRIEL =====
    st_equipe_chef_id = fields.Many2one(
        'hr.employee',
        'Chef d\'Équipe',
        required=True,
        domain=[('department_id.name', 'ilike', 'technique')],
        tracking=True
    )
    
    st_agents_ids = fields.Many2many(
        'hr.employee',
        'task_agent_rel',
        'task_id',
        'agent_id',
        'Agents Assignés',
        domain=[('department_id.name', 'ilike', 'technique')]
    )
    
    st_vehicule_id = fields.Many2one(
        'fleet.vehicle',
        'Véhicule Assigné',
        domain=[('fleet_is_municipal', '=', True), ('fleet_disponibilite', '=', 'disponible')],
        tracking=True
    )
    
    st_materiel_requis = fields.Text(
        'Matériel Requis',
        help="Liste du matériel nécessaire pour l'intervention"
    )
    
    st_equipements_ids = fields.Many2many(
        'maintenance.equipment',
        'task_equipment_rel',
        'task_id',
        'equipment_id',
        'Équipements Utilisés',
        domain=[('maint_is_municipal', '=', True)]
    )
    
    # ===== COÛTS DÉTAILLÉS =====
    st_cout_main_oeuvre = fields.Monetary(
        'Coût Main d\'Œuvre',
        currency_field='currency_id',
        help="Coût de la main d'œuvre (heures × taux horaire)"
    )
    
    st_cout_materiel = fields.Monetary(
        'Coût Matériel',
        currency_field='currency_id',
        help="Coût des matériaux et fournitures utilisés"
    )
    
    st_cout_transport = fields.Monetary(
        'Coût Transport',
        currency_field='currency_id',
        help="Coût du transport (carburant, usure véhicule)"
    )
    
    st_cout_intervention = fields.Monetary(
        'Coût Total Intervention',
        compute='_compute_cout_intervention',
        store=True,
        currency_field='currency_id',
        help="Coût total de l'intervention"
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        'Devise',
        default=lambda self: self.env.company.currency_id
    )
    
    # ===== PLANIFICATION ET EXÉCUTION =====
    st_duree_prevue_heures = fields.Float(
        'Durée Prévue (heures)',
        default=2.0,
        help="Durée estimée de l'intervention en heures"
    )
    
    st_date_debut_reelle = fields.Datetime(
        'Début Réel',
        tracking=True,
        help="Date et heure réelles de début d'intervention"
    )
    
    st_date_fin_reelle = fields.Datetime(
        'Fin Réelle',
        tracking=True,
        help="Date et heure réelles de fin d'intervention"
    )
    
    st_duree_reelle_heures = fields.Float(
        'Durée Réelle (heures)',
        compute='_compute_duree_reelle',
        store=True,
        help="Durée réelle de l'intervention calculée automatiquement"
    )
    
    # ===== RÉSULTATS ET QUALITÉ =====
    st_intervention_reussie = fields.Boolean(
        'Intervention Réussie',
        help="Indique si l'intervention a été menée à bien"
    )
    
    st_qualite_execution = fields.Selection([
        ('excellente', 'Excellente'),
        ('bonne', 'Bonne'),
        ('moyenne', 'Moyenne'),
        ('insuffisante', 'Insuffisante')
    ], string='Qualité Exécution')
    
    st_satisfaction_citoyen = fields.Selection([
        ('1', 'Très Insatisfait'),
        ('2', 'Insatisfait'),
        ('3', 'Neutre'),
        ('4', 'Satisfait'),
        ('5', 'Très Satisfait')
    ], string='Satisfaction Citoyen')
    
    st_compte_rendu = fields.Text(
        'Compte-Rendu Technique',
        help="Compte-rendu détaillé de l'intervention réalisée"
    )
    
    st_photos_avant = fields.Binary('Photos Avant')
    st_photos_apres = fields.Binary('Photos Après')
    
    st_problemes_rencontres = fields.Text(
        'Problèmes Rencontrés',
        help="Description des difficultés rencontrées pendant l'intervention"
    )
    
    st_recommandations = fields.Text(
        'Recommandations',
        help="Recommandations pour éviter la récurrence du problème"
    )
    
    # ===== RELATIONS SAMA MAIRIE =====
    st_signalement_id = fields.Many2one(
        'mairie.signalement',
        'Signalement Origine',
        help="Signalement citoyen à l'origine de cette intervention"
    )
    
    st_citoyen_demandeur_id = fields.Many2one(
        'mairie.citoyen',
        'Citoyen Demandeur',
        related='st_signalement_id.citoyen_id',
        store=True
    )
    
    st_equipement_concerne_id = fields.Many2one(
        'maintenance.equipment',
        'Équipement Concerné',
        help="Équipement municipal concerné par l'intervention"
    )
    
    # ===== MÉTHODES CALCULÉES =====
    @api.depends('st_coordonnees_gps')
    def _compute_distance_base(self):
        """Calcul de la distance depuis la base des services techniques"""
        # Coordonnées base services techniques (à configurer par commune)
        base_lat, base_lon = 14.6928, -17.4467  # Dakar par défaut
        
        for task in self:
            if task.st_coordonnees_gps:
                try:
                    coords = task.st_coordonnees_gps.split(',')
                    if len(coords) == 2:
                        lat = float(coords[0].strip())
                        lon = float(coords[1].strip())
                        
                        # Calcul distance haversine
                        import math
                        dlat = math.radians(lat - base_lat)
                        dlon = math.radians(lon - base_lon)
                        a = (math.sin(dlat/2) * math.sin(dlat/2) + 
                             math.cos(math.radians(base_lat)) * math.cos(math.radians(lat)) * 
                             math.sin(dlon/2) * math.sin(dlon/2))
                        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
                        distance = 6371 * c  # Rayon terre en km
                        
                        task.st_distance_base_km = round(distance, 2)
                    else:
                        task.st_distance_base_km = 0.0
                except:
                    task.st_distance_base_km = 0.0
            else:
                task.st_distance_base_km = 0.0
    
    @api.depends('st_date_debut_reelle', 'st_date_fin_reelle')
    def _compute_duree_reelle(self):
        """Calcul de la durée réelle d'intervention"""
        for task in self:
            if task.st_date_debut_reelle and task.st_date_fin_reelle:
                delta = task.st_date_fin_reelle - task.st_date_debut_reelle
                task.st_duree_reelle_heures = delta.total_seconds() / 3600
            else:
                task.st_duree_reelle_heures = 0.0
    
    @api.depends('st_cout_main_oeuvre', 'st_cout_materiel', 'st_cout_transport')
    def _compute_cout_intervention(self):
        """Calcul du coût total d'intervention"""
        for task in self:
            task.st_cout_intervention = (
                (task.st_cout_main_oeuvre or 0.0) + 
                (task.st_cout_materiel or 0.0) + 
                (task.st_cout_transport or 0.0)
            )
    
    # ===== MÉTHODES MÉTIER =====
    def action_st_commencer_intervention(self):
        """Commencer l'intervention technique"""
        self.ensure_one()
        
        if not self.st_agents_ids:
            raise UserError(_("Veuillez assigner au moins un agent avant de commencer l'intervention."))
        
        if not self.st_equipe_chef_id:
            raise UserError(_("Veuillez assigner un chef d'équipe."))
        
        # Vérifier disponibilité véhicule
        if self.st_vehicule_id and self.st_vehicule_id.fleet_disponibilite != 'disponible':
            raise UserError(_("Le véhicule assigné n'est pas disponible."))
        
        # Mise à jour statuts
        self.write({
            'st_date_debut_reelle': fields.Datetime.now(),
            'stage_id': self.env.ref('project.project_stage_1').id,  # En cours
        })
        
        # Réserver le véhicule
        if self.st_vehicule_id:
            self.st_vehicule_id.fleet_disponibilite = 'en_mission'
        
        # Notification
        self.message_post(
            body=_("Intervention commencée par l'équipe de %s") % self.st_equipe_chef_id.name,
            message_type='notification'
        )
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Intervention Commencée'),
                'message': _('L\'intervention a été commencée avec succès.'),
                'type': 'success',
                'sticky': False,
            }
        }
    
    def action_st_terminer_intervention(self):
        """Terminer l'intervention technique"""
        self.ensure_one()
        
        if not self.st_compte_rendu:
            raise UserError(_("Veuillez saisir un compte-rendu avant de terminer l'intervention."))
        
        # Mise à jour statuts
        self.write({
            'st_date_fin_reelle': fields.Datetime.now(),
            'stage_id': self.env.ref('project.project_stage_2').id,  # Terminé
            'st_intervention_reussie': True
        })
        
        # Libérer le véhicule
        if self.st_vehicule_id:
            self.st_vehicule_id.fleet_disponibilite = 'disponible'
        
        # Notification citoyen si applicable
        if self.st_citoyen_demandeur_id:
            self._notify_citoyen_completion()
        
        # Mise à jour statistiques performance
        self._update_performance_stats()
        
        self.message_post(
            body=_("Intervention terminée avec succès. Durée: %s heures") % self.st_duree_reelle_heures,
            message_type='notification'
        )
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Intervention Terminée'),
                'message': _('L\'intervention a été terminée avec succès.'),
                'type': 'success',
                'sticky': False,
            }
        }
    
    def _notify_citoyen_completion(self):
        """Notifier le citoyen de la fin d'intervention"""
        if self.st_citoyen_demandeur_id:
            template = self.env.ref('mairie_services_techniques.email_template_intervention_terminee_citoyen', raise_if_not_found=False)
            if template:
                template.send_mail(self.id, force_send=True)
    
    def _update_performance_stats(self):
        """Mise à jour des statistiques de performance"""
        # Intégration avec module performance si disponible
        if 'st.performance' in self.env:
            self.env['st.performance'].create({
                'intervention_id': self.id,
                'date_intervention': self.st_date_fin_reelle,
                'duree_prevue': self.st_duree_prevue_heures,
                'duree_reelle': self.st_duree_reelle_heures,
                'cout_total': self.st_cout_intervention,
                'satisfaction_citoyen': int(self.st_satisfaction_citoyen) if self.st_satisfaction_citoyen else 0,
                'qualite_execution': self.st_qualite_execution,
                'domaine_technique': self.st_domaine_technique,
                'commune_id': self.st_commune_id.id
            })
    
    # ===== CONTRAINTES =====
    @api.constrains('st_cout_main_oeuvre', 'st_cout_materiel', 'st_cout_transport')
    def _check_couts_positifs(self):
        """Vérification que les coûts sont positifs"""
        for task in self:
            if any(cout < 0 for cout in [task.st_cout_main_oeuvre or 0, 
                                       task.st_cout_materiel or 0, 
                                       task.st_cout_transport or 0]):
                raise ValidationError(_("Les coûts doivent être positifs."))
    
    @api.constrains('st_date_debut_reelle', 'st_date_fin_reelle')
    def _check_dates_coherence(self):
        """Vérification cohérence des dates"""
        for task in self:
            if task.st_date_debut_reelle and task.st_date_fin_reelle:
                if task.st_date_fin_reelle <= task.st_date_debut_reelle:
                    raise ValidationError(_("La date de fin doit être postérieure à la date de début."))
    
    # ===== MÉTHODES UTILITAIRES =====
    @api.model
    def get_interventions_urgentes(self):
        """Retourne les interventions urgentes en cours"""
        return self.search([
            ('st_priorite_municipale', 'in', ['urgente', 'critique']),
            ('stage_id.is_closed', '=', False)
        ])
    
    @api.model
    def get_interventions_retard(self):
        """Retourne les interventions en retard"""
        return self.search([
            ('date_deadline', '<', fields.Date.today()),
            ('stage_id.is_closed', '=', False)
        ])
    
    def get_duree_moyenne_domaine(self):
        """Calcule la durée moyenne par domaine technique"""
        self.env.cr.execute("""
            SELECT st_domaine_technique, AVG(st_duree_reelle_heures)
            FROM project_task
            WHERE st_duree_reelle_heures > 0 AND stage_id IN (
                SELECT id FROM project_task_type WHERE is_closed = true
            )
            GROUP BY st_domaine_technique
        """)
        return dict(self.env.cr.fetchall())