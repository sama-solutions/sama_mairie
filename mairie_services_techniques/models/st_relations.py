# -*- coding: utf-8 -*-

from odoo import models, fields, api, tools, _
from odoo.exceptions import ValidationError
import logging

_logger = logging.getLogger(__name__)

class StInterventionPhoto(models.Model):
    """Photos d'interventions"""
    
    _name = 'st.intervention.photo'
    _description = 'Photo Intervention Technique'
    _order = 'date_prise desc'
    
    intervention_id = fields.Many2one(
        'st.intervention',
        'Intervention',
        required=True,
        ondelete='cascade'
    )
    
    type_photo = fields.Selection([
        ('avant', 'Avant Intervention'),
        ('pendant', 'Pendant Intervention'),
        ('apres', 'Après Intervention'),
        ('probleme', 'Problème Identifié'),
        ('solution', 'Solution Appliquée')
    ], string='Type Photo', required=True)
    
    image_data = fields.Binary(
        'Image',
        required=True
    )
    
    image_filename = fields.Char(
        'Nom Fichier'
    )
    
    description = fields.Text(
        'Description'
    )
    
    date_prise = fields.Datetime(
        'Date Prise',
        default=fields.Datetime.now,
        required=True
    )
    
    agent_id = fields.Many2one(
        'hr.employee',
        'Agent',
        help="Agent ayant pris la photo"
    )
    
    coordonnees_gps = fields.Text(
        'Coordonnées GPS',
        help="Coordonnées GPS où la photo a été prise"
    )
    
    taille_fichier = fields.Float(
        'Taille Fichier (MB)',
        compute='_compute_taille_fichier'
    )
    
    @api.depends('image_data')
    def _compute_taille_fichier(self):
        """Calcul taille fichier"""
        for photo in self:
            if photo.image_data:
                # Estimation taille (base64 encode ajoute ~33%)
                taille_bytes = len(photo.image_data) * 0.75
                photo.taille_fichier = taille_bytes / (1024 * 1024)  # MB
            else:
                photo.taille_fichier = 0.0


class StInterventionMateriel(models.Model):
    """Matériel utilisé dans les interventions"""
    
    _name = 'st.intervention.materiel'
    _description = 'Matériel Intervention'
    
    intervention_id = fields.Many2one(
        'st.intervention',
        'Intervention',
        required=True,
        ondelete='cascade'
    )
    
    materiel_id = fields.Many2one(
        'product.product',
        'Matériel',
        required=True,
        domain=[('type', '=', 'product')]
    )
    
    quantite = fields.Float(
        'Quantité',
        required=True,
        default=1.0
    )
    
    unite_mesure = fields.Char(
        'Unité Mesure',
        related='materiel_id.uom_id.name',
        readonly=True
    )
    
    prix_unitaire = fields.Monetary(
        'Prix Unitaire',
        currency_field='currency_id'
    )
    
    prix_total = fields.Monetary(
        'Prix Total',
        compute='_compute_prix_total',
        store=True,
        currency_field='currency_id'
    )
    
    fournisseur_id = fields.Many2one(
        'res.partner',
        'Fournisseur',
        domain=[('is_company', '=', True), ('supplier_rank', '>', 0)]
    )
    
    date_utilisation = fields.Date(
        'Date Utilisation',
        default=fields.Date.today
    )
    
    notes = fields.Text(
        'Notes'
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        'Devise',
        default=lambda self: self.env.company.currency_id
    )
    
    @api.depends('quantite', 'prix_unitaire')
    def _compute_prix_total(self):
        """Calcul prix total"""
        for ligne in self:
            ligne.prix_total = ligne.quantite * (ligne.prix_unitaire or 0.0)
    
    @api.onchange('materiel_id')
    def _onchange_materiel_id(self):
        """Mise à jour prix unitaire selon matériel"""
        if self.materiel_id:
            self.prix_unitaire = self.materiel_id.standard_price


class StInterventionCoutDetail(models.Model):
    """Détail des coûts d'intervention"""
    
    _name = 'st.intervention.cout.detail'
    _description = 'Détail Coût Intervention'
    
    intervention_id = fields.Many2one(
        'st.intervention',
        'Intervention',
        required=True,
        ondelete='cascade'
    )
    
    type_cout = fields.Selection([
        ('main_oeuvre', 'Main d\'Œuvre'),
        ('materiel', 'Matériel'),
        ('transport', 'Transport'),
        ('equipement', 'Équipement'),
        ('sous_traitance', 'Sous-Traitance'),
        ('autre', 'Autre')
    ], string='Type Coût', required=True)
    
    description = fields.Char(
        'Description',
        required=True
    )
    
    quantite = fields.Float(
        'Quantité',
        default=1.0
    )
    
    prix_unitaire = fields.Monetary(
        'Prix Unitaire',
        currency_field='currency_id'
    )
    
    montant = fields.Monetary(
        'Montant',
        compute='_compute_montant',
        store=True,
        currency_field='currency_id'
    )
    
    agent_id = fields.Many2one(
        'hr.employee',
        'Agent Concerné',
        help="Agent concerné pour coût main d'œuvre"
    )
    
    heures_travaillees = fields.Float(
        'Heures Travaillées',
        help="Nombre d'heures pour coût main d'œuvre"
    )
    
    taux_horaire = fields.Monetary(
        'Taux Horaire',
        currency_field='currency_id',
        help="Taux horaire pour coût main d'œuvre"
    )
    
    date_cout = fields.Date(
        'Date Coût',
        default=fields.Date.today
    )
    
    facture_id = fields.Many2one(
        'account.move',
        'Facture',
        help="Facture associée si applicable"
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        'Devise',
        default=lambda self: self.env.company.currency_id
    )
    
    @api.depends('quantite', 'prix_unitaire', 'heures_travaillees', 'taux_horaire')
    def _compute_montant(self):
        """Calcul montant selon type"""
        for ligne in self:
            if ligne.type_cout == 'main_oeuvre' and ligne.heures_travaillees and ligne.taux_horaire:
                ligne.montant = ligne.heures_travaillees * ligne.taux_horaire
            else:
                ligne.montant = ligne.quantite * (ligne.prix_unitaire or 0.0)


class StInterventionAgent(models.Model):
    """Relation agents-interventions avec détails"""
    
    _name = 'st.intervention.agent'
    _description = 'Agent Intervention'
    
    intervention_id = fields.Many2one(
        'st.intervention',
        'Intervention',
        required=True,
        ondelete='cascade'
    )
    
    agent_id = fields.Many2one(
        'hr.employee',
        'Agent',
        required=True,
        domain=[('department_id.name', 'ilike', 'technique')]
    )
    
    role = fields.Selection([
        ('chef_equipe', 'Chef d\'Équipe'),
        ('agent_principal', 'Agent Principal'),
        ('agent_support', 'Agent Support'),
        ('apprenti', 'Apprenti'),
        ('specialiste', 'Spécialiste')
    ], string='Rôle', required=True)
    
    heures_travaillees = fields.Float(
        'Heures Travaillées',
        help="Heures réellement travaillées par cet agent"
    )
    
    taux_horaire = fields.Monetary(
        'Taux Horaire',
        currency_field='currency_id',
        compute='_compute_taux_horaire',
        store=True
    )
    
    cout_agent = fields.Monetary(
        'Coût Agent',
        compute='_compute_cout_agent',
        store=True,
        currency_field='currency_id'
    )
    
    competences_utilisees = fields.Text(
        'Compétences Utilisées'
    )
    
    evaluation_performance = fields.Selection([
        ('1', 'Insuffisant'),
        ('2', 'Passable'),
        ('3', 'Bien'),
        ('4', 'Très Bien'),
        ('5', 'Excellent')
    ], string='Évaluation Performance')
    
    notes = fields.Text(
        'Notes'
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        'Devise',
        default=lambda self: self.env.company.currency_id
    )
    
    @api.depends('role', 'agent_id')
    def _compute_taux_horaire(self):
        """Calcul taux horaire selon rôle"""
        for ligne in self:
            config = self.env['st.configuration'].get_configuration()
            if config:
                if ligne.role == 'chef_equipe':
                    ligne.taux_horaire = config.taux_horaire_chef_equipe
                elif ligne.role in ['agent_principal', 'specialiste']:
                    ligne.taux_horaire = config.taux_horaire_agent_qualifie
                elif ligne.role == 'agent_support':
                    ligne.taux_horaire = config.taux_horaire_agent_standard
                elif ligne.role == 'apprenti':
                    ligne.taux_horaire = config.taux_horaire_apprenti
                else:
                    ligne.taux_horaire = config.taux_horaire_agent_standard
            else:
                ligne.taux_horaire = 1500  # Valeur par défaut
    
    @api.depends('heures_travaillees', 'taux_horaire')
    def _compute_cout_agent(self):
        """Calcul coût agent"""
        for ligne in self:
            ligne.cout_agent = (ligne.heures_travaillees or 0.0) * (ligne.taux_horaire or 0.0)


class StInterventionEquipement(models.Model):
    """Relation interventions-équipements avec détails"""
    
    _name = 'st.intervention.equipement'
    _description = 'Équipement Intervention'
    
    intervention_id = fields.Many2one(
        'st.intervention',
        'Intervention',
        required=True,
        ondelete='cascade'
    )
    
    equipement_id = fields.Many2one(
        'maintenance.equipment',
        'Équipement',
        required=True,
        domain=[('maint_is_municipal', '=', True)]
    )
    
    type_utilisation = fields.Selection([
        ('maintenance', 'Maintenance'),
        ('utilisation', 'Utilisation'),
        ('reparation', 'Réparation'),
        ('installation', 'Installation')
    ], string='Type Utilisation', required=True)
    
    duree_utilisation_heures = fields.Float(
        'Durée Utilisation (heures)'
    )
    
    cout_utilisation = fields.Monetary(
        'Coût Utilisation',
        currency_field='currency_id',
        help="Coût d'utilisation de l'équipement"
    )
    
    etat_avant = fields.Selection([
        ('excellent', 'Excellent'),
        ('bon', 'Bon'),
        ('moyen', 'Moyen'),
        ('mauvais', 'Mauvais')
    ], string='État Avant')
    
    etat_apres = fields.Selection([
        ('excellent', 'Excellent'),
        ('bon', 'Bon'),
        ('moyen', 'Moyen'),
        ('mauvais', 'Mauvais')
    ], string='État Après')
    
    problemes_detectes = fields.Text(
        'Problèmes Détectés'
    )
    
    maintenance_requise = fields.Boolean(
        'Maintenance Requise',
        help="Indique si l'équipement nécessite une maintenance"
    )
    
    notes = fields.Text(
        'Notes'
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        'Devise',
        default=lambda self: self.env.company.currency_id
    )


# ===== EXTENSIONS POUR INDEX ET PERFORMANCE =====
def init_database_indexes():
    """Création d'index pour optimiser les performances"""
    
    def create_index_if_not_exists(cr, table, columns, index_name):
        """Créer index si n'existe pas"""
        cr.execute(f"""
            SELECT 1 FROM pg_indexes 
            WHERE tablename = '{table}' AND indexname = '{index_name}'
        """)
        if not cr.fetchone():
            cr.execute(f"CREATE INDEX {index_name} ON {table} ({columns})")
            _logger.info(f"Index {index_name} créé sur {table}")
    
    # Index pour recherches fréquentes
    indexes = [
        ('st_intervention', 'state, priorite_municipale, date_planifiee', 'st_intervention_search_idx'),
        ('st_intervention', 'domaine_technique, commune_id', 'st_intervention_domain_idx'),
        ('st_intervention', 'date_creation, date_planifiee', 'st_intervention_dates_idx'),
        ('st_intervention', 'equipe_chef_id, state', 'st_intervention_chef_idx'),
        ('st_intervention', 'coordonnees_gps', 'st_intervention_gps_idx'),
        ('maintenance_equipment', 'maint_is_municipal, maint_categorie_municipale', 'equipment_municipal_idx'),
        ('fleet_vehicle', 'fleet_is_municipal, fleet_disponibilite', 'vehicle_municipal_idx'),
        ('project_project', 'st_is_service_technique, st_commune_principale_id', 'project_st_idx'),
        ('project_task', 'st_domaine_technique, st_priorite_municipale', 'task_st_idx'),
    ]
    
    return indexes


# ===== CONTRAINTES GLOBALES =====
class StConstraints(models.AbstractModel):
    """Contraintes globales du module"""
    
    _name = 'st.constraints'
    _description = 'Contraintes Services Techniques'
    
    @api.model
    def check_data_integrity(self):
        """Vérification intégrité des données"""
        errors = []
        
        # Vérifier interventions sans équipe
        interventions_sans_equipe = self.env['st.intervention'].search([
            ('state', 'in', ['planifie', 'en_cours']),
            ('agents_ids', '=', False)
        ])
        if interventions_sans_equipe:
            errors.append(f"{len(interventions_sans_equipe)} interventions sans équipe assignée")
        
        # Vérifier véhicules sans responsable
        vehicules_sans_responsable = self.env['fleet.vehicle'].search([
            ('fleet_is_municipal', '=', True),
            ('fleet_responsable_vehicule_id', '=', False)
        ])
        if vehicules_sans_responsable:
            errors.append(f"{len(vehicules_sans_responsable)} véhicules municipaux sans responsable")
        
        # Vérifier équipements sans localisation
        equipements_sans_localisation = self.env['maintenance.equipment'].search([
            ('maint_is_municipal', '=', True),
            ('maint_coordonnees_gps', '=', False),
            ('maint_zone_municipale', '=', False)
        ])
        if equipements_sans_localisation:
            errors.append(f"{len(equipements_sans_localisation)} équipements sans localisation")
        
        return errors
    
    @api.model
    def fix_data_issues(self):
        """Correction automatique des problèmes de données"""
        fixes = []
        
        # Assigner chef d'équipe par défaut aux interventions
        interventions_sans_chef = self.env['st.intervention'].search([
            ('state', 'in', ['draft', 'planifie']),
            ('equipe_chef_id', '=', False)
        ])
        
        chef_defaut = self.env['hr.employee'].search([
            ('department_id.name', 'ilike', 'technique')
        ], limit=1)
        
        if chef_defaut and interventions_sans_chef:
            interventions_sans_chef.write({'equipe_chef_id': chef_defaut.id})
            fixes.append(f"Chef d'équipe assigné à {len(interventions_sans_chef)} interventions")
        
        return fixes
    
    @api.model
    def validate_configuration(self):
        """Validation configuration globale"""
        issues = []
        
        # Vérifier configuration par commune
        communes = self.env['mairie.commune'].search([])
        for commune in communes:
            config = self.env['st.configuration'].search([('commune_id', '=', commune.id)], limit=1)
            if not config:
                issues.append(f"Aucune configuration pour la commune {commune.name}")
        
        # Vérifier séquences
        sequences_requises = [
            'st.intervention',
            'st.voie',
            'st.point.lumineux',
            'st.zone.collecte'
        ]
        
        for seq_code in sequences_requises:
            seq = self.env['ir.sequence'].search([('code', '=', seq_code)], limit=1)
            if not seq:
                issues.append(f"Séquence manquante: {seq_code}")
        
        return issues


# ===== TRIGGERS ET AUTOMATISATIONS =====
class StTriggers(models.AbstractModel):
    """Triggers et automatisations"""
    
    _name = 'st.triggers'
    _description = 'Triggers Services Techniques'
    
    @api.model
    def auto_assign_priority(self, intervention_id):
        """Attribution automatique de priorité"""
        intervention = self.env['st.intervention'].browse(intervention_id)
        
        if not intervention.exists():
            return
        
        # Logique attribution priorité selon critères
        score = 0
        
        # Critère 1: Source signalement citoyen
        if intervention.citoyen_demandeur_id:
            score += 10
        
        # Critère 2: Équipement critique
        if intervention.equipement_concerne_id and intervention.equipement_concerne_id.maint_impact_service == 'critique':
            score += 20
        
        # Critère 3: Domaine sensible
        if intervention.domaine_technique in ['urgence', 'voirie']:
            score += 15
        
        # Critère 4: Zone sensible
        if intervention.quartier_id and 'centre' in intervention.quartier_id.name.lower():
            score += 10
        
        # Attribution priorité selon score
        if score >= 35:
            priorite = 'critique'
        elif score >= 25:
            priorite = 'urgente'
        elif score >= 15:
            priorite = 'importante'
        else:
            priorite = 'normale'
        
        if intervention.priorite_municipale != priorite:
            intervention.priorite_municipale = priorite
            intervention.message_post(
                body=f"Priorité automatiquement ajustée à '{priorite}' (score: {score})",
                message_type='notification'
            )
    
    @api.model
    def auto_schedule_maintenance(self):
        """Planification automatique maintenance préventive"""
        # Équipements nécessitant maintenance
        equipements = self.env['maintenance.equipment'].search([
            ('maint_is_municipal', '=', True),
            ('maint_alerte_maintenance', '=', True)
        ])
        
        for equipement in equipements:
            # Vérifier qu'il n'y a pas déjà une demande
            demande_existante = self.env['maintenance.request'].search([
                ('equipment_id', '=', equipement.id),
                ('maintenance_type', '=', 'preventive'),
                ('stage_id.done', '=', False)
            ], limit=1)
            
            if not demande_existante:
                equipement.action_planifier_maintenance_preventive()
    
    @api.model
    def auto_update_vehicle_status(self):
        """Mise à jour automatique statut véhicules"""
        # Véhicules en mission avec intervention terminée
        vehicules_mission = self.env['fleet.vehicle'].search([
            ('fleet_disponibilite', '=', 'en_mission')
        ])
        
        for vehicule in vehicules_mission:
            # Chercher intervention en cours
            intervention = self.env['st.intervention'].search([
                ('vehicule_id', '=', vehicule.id),
                ('state', '=', 'en_cours')
            ], limit=1)
            
            if not intervention:
                # Aucune intervention en cours, libérer véhicule
                vehicule.write({
                    'fleet_disponibilite': 'disponible',
                    'fleet_mission_actuelle': False,
                    'fleet_conducteur_actuel_id': False
                })


# ===== INITIALISATION MODULE =====
def init_module_relations():
    """Initialisation relations et contraintes du module"""
    _logger.info("Initialisation relations Services Techniques...")
    
    # Création des index de performance
    indexes = init_database_indexes()
    
    # Note: Les index seront créés lors de l'installation via SQL
    _logger.info(f"{len(indexes)} index de performance définis")
    
    return True