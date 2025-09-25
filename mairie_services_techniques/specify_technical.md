# 📋 SPECIFY - SPÉCIFICATIONS TECHNIQUES MAIRIE_SERVICES_TECHNIQUES

## 🎯 SPÉCIFICATIONS TECHNIQUES DÉTAILLÉES

### **📊 Architecture Générale du Module**

```
MAIRIE_SERVICES_TECHNIQUES v18.0.1.0.0
├── 🏗️ INFRASTRUCTURE
│   ├── Manifest et Configuration
│   ├── Sécurité et Groupes Utilisateur
│   ├── Données de Base Sénégal
│   └── Séquences et Références
├── 🔧 MODÈLES MÉTIER
│   ├── Extensions Odoo (project, maintenance, fleet)
│   ├── Modèles Spécialisés (voirie, déchets, espaces verts)
│   ├── Workflows et États
│   └── Calculs et Contraintes
├── 🖥️ INTERFACE UTILISATEUR
│   ├── Vues Formulaires Spécialisées
│   ├── Vues Listes et Kanban
│   ├── Tableaux de Bord Temps Réel
│   └── Interface Mobile Terrain
├── 📊 INTÉGRATIONS
│   ├── SAMA MAIRIE (citoyen, fiscalité, RH)
│   ├── SIG et Géolocalisation
│   ├── Notifications et Alertes
│   └── API REST Externes
└── 📱 FONCTIONNALITÉS AVANCÉES
    ├── Intelligence Artificielle
    ├── Maintenance Prédictive
    ├── Optimisation Tournées
    └── Rapports Automatisés
```

---

## 🏗️ SPÉCIFICATIONS INFRASTRUCTURE

### **📋 Manifest du Module**

```python
# __manifest__.py
{
    'name': 'SAMA MAIRIE - Services Techniques',
    'version': '18.0.1.0.0',
    'category': 'Public Administration/Municipal Services',
    'summary': 'Gestion complète des services techniques municipaux sénégalais',
    'description': """
        Module complet pour la gestion des services techniques municipaux au Sénégal.
        
        Fonctionnalités principales:
        • Gestion voirie et éclairage public
        • Maintenance des infrastructures municipales
        • Gestion des déchets et collecte
        • Entretien des espaces verts
        • Signalisation urbaine
        • Interventions d'urgence
        • Interface mobile pour équipes terrain
        • Tableaux de bord temps réel
        • Intégration SIG et géolocalisation
        
        Spécialement adapté au contexte sénégalais avec:
        • Adaptation aux conditions climatiques
        • Intégration réglementation locale
        • Workflows municipaux spécialisés
        • Support multilingue français/wolof
    """,
    'author': 'SAMA Solutions',
    'website': 'https://sama-solutions.sn',
    'license': 'LGPL-3',
    'depends': [
        # Modules Odoo de base
        'base',
        'web',
        'mail',
        'portal',
        
        # Modules Odoo étendus
        'project',
        'maintenance',
        'fleet',
        'hr',
        'stock',
        'account',
        
        # Modules SAMA MAIRIE
        'mairie_citoyen',
        'mairie_fiscalite',
        'mairie_ressources_humaines_plus',
    ],
    'data': [
        # Sécurité
        'security/st_security_groups.xml',
        'security/st_security_rules.xml',
        'security/ir.model.access.csv',
        
        # Données de base
        'data/st_sequences.xml',
        'data/st_data_senegal.xml',
        'data/st_types_interventions.xml',
        'data/st_equipements_municipaux.xml',
        'data/st_zones_collecte.xml',
        
        # Vues principales
        'views/st_menus.xml',
        'views/st_project_views_inherit.xml',
        'views/st_maintenance_views_inherit.xml',
        'views/st_fleet_views_inherit.xml',
        
        # Vues spécialisées
        'views/st_voirie_views.xml',
        'views/st_dechets_views.xml',
        'views/st_espaces_verts_views.xml',
        'views/st_signalisation_views.xml',
        'views/st_urgence_views.xml',
        
        # Tableaux de bord
        'views/st_dashboard_views.xml',
        'views/st_reports_views.xml',
        
        # Interface mobile
        'views/st_mobile_views.xml',
    ],
    'demo': [
        'demo/st_demo_data.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'mairie_services_techniques/static/src/css/st_backend.css',
            'mairie_services_techniques/static/src/js/st_dashboard.js',
            'mairie_services_techniques/static/src/js/st_map_widget.js',
        ],
        'web.assets_frontend': [
            'mairie_services_techniques/static/src/css/st_frontend.css',
            'mairie_services_techniques/static/src/js/st_mobile.js',
        ],
    },
    'installable': True,
    'auto_install': False,
    'application': True,
    'sequence': 10,
    'post_init_hook': 'post_init_hook',
    'uninstall_hook': 'uninstall_hook',
}
```

### **🔒 Spécifications Sécurité**

#### **Groupes Utilisateur**
```xml
<!-- security/st_security_groups.xml -->
<odoo>
    <data noupdate="1">
        
        <!-- Catégorie Services Techniques -->
        <record id="module_category_services_techniques" model="ir.module.category">
            <field name="name">Services Techniques Municipaux</field>
            <field name="description">Gestion des services techniques municipaux</field>
            <field name="sequence">20</field>
        </record>
        
        <!-- Groupe Employé Services Techniques -->
        <record id="group_st_employee" model="res.groups">
            <field name="name">Employé Services Techniques</field>
            <field name="category_id" ref="module_category_services_techniques"/>
            <field name="comment">Accès lecture aux informations services techniques</field>
        </record>
        
        <!-- Groupe Agent Terrain -->
        <record id="group_st_agent_terrain" model="res.groups">
            <field name="name">Agent Terrain</field>
            <field name="category_id" ref="module_category_services_techniques"/>
            <field name="implied_ids" eval="[(4, ref('group_st_employee'))]"/>
            <field name="comment">Accès mobile et saisie interventions terrain</field>
        </record>
        
        <!-- Groupe Superviseur -->
        <record id="group_st_supervisor" model="res.groups">
            <field name="name">Superviseur Services Techniques</field>
            <field name="category_id" ref="module_category_services_techniques"/>
            <field name="implied_ids" eval="[(4, ref('group_st_agent_terrain'))]"/>
            <field name="comment">Gestion équipes et planification interventions</field>
        </record>
        
        <!-- Groupe Chef de Service -->
        <record id="group_st_manager" model="res.groups">
            <field name="name">Chef Services Techniques</field>
            <field name="category_id" ref="module_category_services_techniques"/>
            <field name="implied_ids" eval="[(4, ref('group_st_supervisor'))]"/>
            <field name="comment">Gestion complète services techniques</field>
        </record>
        
        <!-- Groupe Administrateur -->
        <record id="group_st_admin" model="res.groups">
            <field name="name">Administrateur Services Techniques</field>
            <field name="category_id" ref="module_category_services_techniques"/>
            <field name="implied_ids" eval="[(4, ref('group_st_manager'))]"/>
            <field name="comment">Configuration et administration complète</field>
        </record>
        
    </data>
</odoo>
```

#### **Règles de Sécurité**
```xml
<!-- security/st_security_rules.xml -->
<odoo>
    <data noupdate="1">
        
        <!-- Règle Interventions - Agent Terrain -->
        <record id="rule_st_intervention_agent" model="ir.rule">
            <field name="name">Interventions Agent Terrain</field>
            <field name="model_id" ref="project.model_project_task"/>
            <field name="domain_force">[
                '|',
                ('st_equipe_chef_id', '=', user.employee_id.id),
                ('st_agents_ids', 'in', [user.employee_id.id])
            ]</field>
            <field name="groups" eval="[(4, ref('group_st_agent_terrain'))]"/>
            <field name="perm_read" eval="True"/>
            <field name="perm_write" eval="True"/>
            <field name="perm_create" eval="False"/>
            <field name="perm_unlink" eval="False"/>
        </record>
        
        <!-- Règle Équipements - Département -->
        <record id="rule_st_equipment_department" model="ir.rule">
            <field name="name">Équipements par Département</field>
            <field name="model_id" ref="maintenance.model_maintenance_equipment"/>
            <field name="domain_force">[
                ('maint_infrastructure_id.commune_id', '=', user.employee_id.department_id.commune_id.id)
            ]</field>
            <field name="groups" eval="[(4, ref('group_st_supervisor'))]"/>
            <field name="perm_read" eval="True"/>
            <field name="perm_write" eval="True"/>
            <field name="perm_create" eval="True"/>
            <field name="perm_unlink" eval="False"/>
        </record>
        
        <!-- Règle Véhicules - Service -->
        <record id="rule_st_vehicle_service" model="ir.rule">
            <field name="name">Véhicules par Service</field>
            <field name="model_id" ref="fleet.model_fleet_vehicle"/>
            <field name="domain_force">[
                ('fleet_service_affectation', '=', user.employee_id.department_id.name.lower())
            ]</field>
            <field name="groups" eval="[(4, ref('group_st_agent_terrain'))]"/>
            <field name="perm_read" eval="True"/>
            <field name="perm_write" eval="False"/>
            <field name="perm_create" eval="False"/>
            <field name="perm_unlink" eval="False"/>
        </record>
        
    </data>
</odoo>
```

---

## 🔧 SPÉCIFICATIONS MODÈLES MÉTIER

### **📊 Modèle Principal : Intervention Technique**

```python
# models/st_intervention.py
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import datetime, timedelta
import logging

_logger = logging.getLogger(__name__)

class StIntervention(models.Model):
    """Modèle principal pour les interventions techniques municipales"""
    
    _name = 'st.intervention'
    _description = 'Intervention Technique Municipale'
    _inherit = ['mail.thread', 'mail.activity.mixin', 'portal.mixin']
    _order = 'date_creation desc, priorite_municipale desc'
    _rec_name = 'numero_intervention'
    
    # ===== CHAMPS IDENTIFICATION =====
    numero_intervention = fields.Char(
        'Numéro Intervention',
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _('Nouveau'),
        tracking=True
    )
    
    name = fields.Char(
        'Titre Intervention',
        required=True,
        tracking=True,
        help="Titre court décrivant l'intervention"
    )
    
    description = fields.Text(
        'Description Détaillée',
        required=True,
        tracking=True,
        help="Description complète du problème ou de l'intervention à réaliser"
    )
    
    # ===== CLASSIFICATION =====
    type_intervention = fields.Selection([
        ('preventive', 'Maintenance Préventive'),
        ('curative', 'Maintenance Curative'),
        ('urgence', 'Intervention Urgence'),
        ('amenagement', 'Aménagement'),
        ('controle', 'Contrôle/Inspection'),
        ('nettoyage', 'Nettoyage'),
        ('reparation', 'Réparation'),
        ('installation', 'Installation')
    ], string='Type Intervention', required=True, tracking=True)
    
    domaine_technique = fields.Selection([
        ('voirie', 'Voirie et Éclairage'),
        ('maintenance', 'Maintenance Infrastructures'),
        ('dechets', 'Gestion Déchets'),
        ('espaces_verts', 'Espaces Verts'),
        ('signalisation', 'Signalisation Urbaine'),
        ('assainissement', 'Assainissement'),
        ('batiment', 'Bâtiments Municipaux'),
        ('equipement', 'Équipements Publics')
    ], string='Domaine Technique', required=True, tracking=True)
    
    priorite_municipale = fields.Selection([
        ('routine', 'Routine'),
        ('normale', 'Normale'),
        ('importante', 'Importante'),
        ('urgente', 'Urgente'),
        ('critique', 'Critique')
    ], string='Priorité Municipale', required=True, default='normale', tracking=True)
    
    # ===== LOCALISATION =====
    commune_id = fields.Many2one(
        'mairie.commune',
        'Commune',
        required=True,
        default=lambda self: self.env.user.employee_id.department_id.commune_id
    )
    
    quartier_id = fields.Many2one(
        'mairie.quartier',
        'Quartier',
        domain="[('commune_id', '=', commune_id)]"
    )
    
    adresse_intervention = fields.Char(
        'Adresse Intervention',
        required=True,
        help="Adresse précise de l'intervention"
    )
    
    coordonnees_gps = fields.Text(
        'Coordonnées GPS',
        help="Coordonnées GPS au format latitude,longitude"
    )
    
    distance_base_km = fields.Float(
        'Distance Base (km)',
        compute='_compute_distance_base',
        store=True,
        help="Distance depuis la base des services techniques"
    )
    
    # ===== PLANIFICATION =====
    date_creation = fields.Datetime(
        'Date Création',
        default=fields.Datetime.now,
        readonly=True,
        tracking=True
    )
    
    date_planifiee = fields.Datetime(
        'Date Planifiée',
        required=True,
        tracking=True,
        help="Date et heure prévues pour l'intervention"
    )
    
    date_debut_reelle = fields.Datetime(
        'Début Réel',
        tracking=True,
        help="Date et heure réelles de début d'intervention"
    )
    
    date_fin_reelle = fields.Datetime(
        'Fin Réelle',
        tracking=True,
        help="Date et heure réelles de fin d'intervention"
    )
    
    duree_prevue_heures = fields.Float(
        'Durée Prévue (heures)',
        default=2.0,
        help="Durée estimée de l'intervention en heures"
    )
    
    duree_reelle_heures = fields.Float(
        'Durée Réelle (heures)',
        compute='_compute_duree_reelle',
        store=True,
        help="Durée réelle de l'intervention calculée automatiquement"
    )
    
    # ===== ÉQUIPE ET RESSOURCES =====
    equipe_chef_id = fields.Many2one(
        'hr.employee',
        'Chef d\'Équipe',
        required=True,
        domain=[('department_id.name', 'ilike', 'technique')],
        tracking=True
    )
    
    agents_ids = fields.Many2many(
        'hr.employee',
        'st_intervention_agent_rel',
        'intervention_id',
        'agent_id',
        'Agents Assignés',
        domain=[('department_id.name', 'ilike', 'technique')]
    )
    
    vehicule_id = fields.Many2one(
        'fleet.vehicle',
        'Véhicule Assigné',
        domain=[('fleet_is_municipal', '=', True), ('fleet_disponibilite', '=', 'disponible')],
        tracking=True
    )
    
    materiel_requis = fields.Text(
        'Matériel Requis',
        help="Liste du matériel nécessaire pour l'intervention"
    )
    
    # ===== COÛTS =====
    cout_main_oeuvre = fields.Monetary(
        'Coût Main d\'Œuvre',
        currency_field='currency_id',
        help="Coût de la main d'œuvre (heures × taux horaire)"
    )
    
    cout_materiel = fields.Monetary(
        'Coût Matériel',
        currency_field='currency_id',
        help="Coût des matériaux et fournitures utilisés"
    )
    
    cout_transport = fields.Monetary(
        'Coût Transport',
        currency_field='currency_id',
        help="Coût du transport (carburant, usure véhicule)"
    )
    
    cout_total = fields.Monetary(
        'Coût Total',
        compute='_compute_cout_total',
        store=True,
        currency_field='currency_id',
        help="Coût total de l'intervention"
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        'Devise',
        default=lambda self: self.env.company.currency_id
    )
    
    # ===== ÉTAT ET WORKFLOW =====
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('planifie', 'Planifiée'),
        ('en_cours', 'En Cours'),
        ('suspendue', 'Suspendue'),
        ('terminee', 'Terminée'),
        ('validee', 'Validée'),
        ('annulee', 'Annulée')
    ], string='État', default='draft', tracking=True)
    
    # ===== RÉSULTATS =====
    intervention_reussie = fields.Boolean(
        'Intervention Réussie',
        help="Indique si l'intervention a été menée à bien"
    )
    
    qualite_execution = fields.Selection([
        ('excellente', 'Excellente'),
        ('bonne', 'Bonne'),
        ('moyenne', 'Moyenne'),
        ('insuffisante', 'Insuffisante')
    ], string='Qualité Exécution')
    
    satisfaction_citoyen = fields.Selection([
        ('1', 'Très Insatisfait'),
        ('2', 'Insatisfait'),
        ('3', 'Neutre'),
        ('4', 'Satisfait'),
        ('5', 'Très Satisfait')
    ], string='Satisfaction Citoyen')
    
    compte_rendu = fields.Text(
        'Compte-Rendu',
        help="Compte-rendu détaillé de l'intervention réalisée"
    )
    
    photos_avant = fields.Binary('Photos Avant')
    photos_apres = fields.Binary('Photos Après')
    
    # ===== RELATIONS =====
    signalement_id = fields.Many2one(
        'mairie.signalement',
        'Signalement Origine',
        help="Signalement citoyen à l'origine de cette intervention"
    )
    
    citoyen_demandeur_id = fields.Many2one(
        'mairie.citoyen',
        'Citoyen Demandeur',
        related='signalement_id.citoyen_id',
        store=True
    )
    
    equipement_id = fields.Many2one(
        'maintenance.equipment',
        'Équipement Concerné',
        help="Équipement municipal concerné par l'intervention"
    )
    
    voie_id = fields.Many2one(
        'st.voie',
        'Voie Concernée',
        help="Voie municipale concernée par l'intervention"
    )
    
    # ===== MÉTHODES CALCULÉES =====
    @api.depends('coordonnees_gps')
    def _compute_distance_base(self):
        """Calcul de la distance depuis la base des services techniques"""
        # Coordonnées base services techniques (à configurer)
        base_lat, base_lon = 14.6928, -17.4467  # Dakar par défaut
        
        for intervention in self:
            if intervention.coordonnees_gps:
                try:
                    coords = intervention.coordonnees_gps.split(',')
                    if len(coords) == 2:
                        lat = float(coords[0].strip())
                        lon = float(coords[1].strip())
                        
                        # Calcul distance haversine simplifié
                        import math
                        dlat = math.radians(lat - base_lat)
                        dlon = math.radians(lon - base_lon)
                        a = (math.sin(dlat/2) * math.sin(dlat/2) + 
                             math.cos(math.radians(base_lat)) * math.cos(math.radians(lat)) * 
                             math.sin(dlon/2) * math.sin(dlon/2))
                        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
                        distance = 6371 * c  # Rayon terre en km
                        
                        intervention.distance_base_km = round(distance, 2)
                    else:
                        intervention.distance_base_km = 0.0
                except:
                    intervention.distance_base_km = 0.0
            else:
                intervention.distance_base_km = 0.0
    
    @api.depends('date_debut_reelle', 'date_fin_reelle')
    def _compute_duree_reelle(self):
        """Calcul de la durée réelle d'intervention"""
        for intervention in self:
            if intervention.date_debut_reelle and intervention.date_fin_reelle:
                delta = intervention.date_fin_reelle - intervention.date_debut_reelle
                intervention.duree_reelle_heures = delta.total_seconds() / 3600
            else:
                intervention.duree_reelle_heures = 0.0
    
    @api.depends('cout_main_oeuvre', 'cout_materiel', 'cout_transport')
    def _compute_cout_total(self):
        """Calcul du coût total d'intervention"""
        for intervention in self:
            intervention.cout_total = (
                intervention.cout_main_oeuvre + 
                intervention.cout_materiel + 
                intervention.cout_transport
            )
    
    # ===== MÉTHODES MÉTIER =====
    @api.model
    def create(self, vals):
        """Création avec numéro automatique"""
        if vals.get('numero_intervention', _('Nouveau')) == _('Nouveau'):
            vals['numero_intervention'] = self.env['ir.sequence'].next_by_code(
                'st.intervention'
            ) or _('Nouveau')
        
        intervention = super().create(vals)
        
        # Notification automatique selon priorité
        if intervention.priorite_municipale in ['urgente', 'critique']:
            intervention._notify_urgence()
        
        return intervention
    
    def write(self, vals):
        """Mise à jour avec logique métier"""
        # Vérification changement d'état
        if 'state' in vals:
            for intervention in self:
                intervention._validate_state_change(vals['state'])
        
        result = super().write(vals)
        
        # Actions post-modification
        if 'state' in vals:
            for intervention in self:
                intervention._post_state_change(vals['state'])
        
        return result
    
    def _validate_state_change(self, new_state):
        """Validation des changements d'état"""
        valid_transitions = {
            'draft': ['planifie', 'annulee'],
            'planifie': ['en_cours', 'suspendue', 'annulee'],
            'en_cours': ['terminee', 'suspendue'],
            'suspendue': ['en_cours', 'annulee'],
            'terminee': ['validee'],
            'validee': [],
            'annulee': []
        }
        
        if new_state not in valid_transitions.get(self.state, []):
            raise ValidationError(
                _("Transition d'état non autorisée de '%s' vers '%s'") % 
                (dict(self._fields['state'].selection)[self.state], 
                 dict(self._fields['state'].selection)[new_state])
            )
    
    def _post_state_change(self, new_state):
        """Actions après changement d'état"""
        if new_state == 'en_cours':
            self.date_debut_reelle = fields.Datetime.now()
            if self.vehicule_id:
                self.vehicule_id.fleet_disponibilite = 'en_mission'
        
        elif new_state == 'terminee':
            self.date_fin_reelle = fields.Datetime.now()
            if self.vehicule_id:
                self.vehicule_id.fleet_disponibilite = 'disponible'
            
            # Notification citoyen si applicable
            if self.citoyen_demandeur_id:
                self._notify_citoyen_completion()
        
        elif new_state == 'validee':
            # Mise à jour statistiques
            self._update_performance_stats()
    
    def _notify_urgence(self):
        """Notification en cas d'urgence"""
        # Notification équipe de direction
        users_to_notify = self.env['res.users'].search([
            ('groups_id', 'in', [self.env.ref('mairie_services_techniques.group_st_manager').id])
        ])
        
        for user in users_to_notify:
            self.activity_schedule(
                'mail.mail_activity_data_todo',
                user_id=user.id,
                summary=f"Intervention {self.priorite_municipale}: {self.name}",
                note=f"Intervention {self.priorite_municipale} créée: {self.description}"
            )
    
    def _notify_citoyen_completion(self):
        """Notification citoyen de fin d'intervention"""
        if self.citoyen_demandeur_id:
            message = f"""
            Bonjour {self.citoyen_demandeur_id.name},
            
            Votre signalement concernant "{self.name}" a été traité.
            
            Intervention terminée le: {self.date_fin_reelle.strftime('%d/%m/%Y à %H:%M')}
            Durée: {self.duree_reelle_heures:.1f} heures
            
            Compte-rendu: {self.compte_rendu or 'Intervention réalisée avec succès'}
            
            Merci de votre signalement.
            
            Services Techniques - Mairie de {self.commune_id.name}
            """
            
            # Envoi via système de notification mairie_citoyen
            self.env['mairie.notification'].create({
                'citoyen_id': self.citoyen_demandeur_id.id,
                'titre': f"Intervention terminée - {self.name}",
                'message': message,
                'type_notification': 'intervention_terminee',
                'intervention_id': self.id
            })
    
    def _update_performance_stats(self):
        """Mise à jour des statistiques de performance"""
        # Calcul indicateurs performance
        if self.duree_reelle_heures and self.duree_prevue_heures:
            ecart_duree = abs(self.duree_reelle_heures - self.duree_prevue_heures)
            respect_delai = ecart_duree <= (self.duree_prevue_heures * 0.2)  # 20% tolérance
            
            # Enregistrement dans historique performance
            self.env['st.performance.historique'].create({
                'intervention_id': self.id,
                'date_intervention': self.date_fin_reelle,
                'duree_prevue': self.duree_prevue_heures,
                'duree_reelle': self.duree_reelle_heures,
                'respect_delai': respect_delai,
                'cout_total': self.cout_total,
                'satisfaction_citoyen': int(self.satisfaction_citoyen) if self.satisfaction_citoyen else 0,
                'qualite_execution': self.qualite_execution,
                'domaine_technique': self.domaine_technique,
                'commune_id': self.commune_id.id
            })
    
    # ===== ACTIONS UTILISATEUR =====
    def action_planifier(self):
        """Planifier l'intervention"""
        self.ensure_one()
        if not self.equipe_chef_id:
            raise UserError(_("Veuillez assigner un chef d'équipe avant de planifier"))
        
        self.state = 'planifie'
        self.message_post(body=_("Intervention planifiée"))
    
    def action_commencer(self):
        """Commencer l'intervention"""
        self.ensure_one()
        if not self.agents_ids:
            raise UserError(_("Veuillez assigner au moins un agent avant de commencer"))
        
        self.state = 'en_cours'
        self.message_post(body=_("Intervention commencée"))
    
    def action_terminer(self):
        """Terminer l'intervention"""
        self.ensure_one()
        if not self.compte_rendu:
            raise UserError(_("Veuillez saisir un compte-rendu avant de terminer"))
        
        self.state = 'terminee'
        self.intervention_reussie = True
        self.message_post(body=_("Intervention terminée"))
    
    def action_valider(self):
        """Valider l'intervention"""
        self.ensure_one()
        if self.state != 'terminee':
            raise UserError(_("Seules les interventions terminées peuvent être validées"))
        
        self.state = 'validee'
        self.message_post(body=_("Intervention validée"))
    
    def action_suspendre(self):
        """Suspendre l'intervention"""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Suspendre Intervention'),
            'res_model': 'st.intervention.suspend.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_intervention_id': self.id}
        }
    
    def action_annuler(self):
        """Annuler l'intervention"""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Annuler Intervention'),
            'res_model': 'st.intervention.cancel.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_intervention_id': self.id}
        }
    
    # ===== CONTRAINTES =====
    @api.constrains('date_planifiee', 'date_debut_reelle', 'date_fin_reelle')
    def _check_dates_coherence(self):
        """Vérification cohérence des dates"""
        for intervention in self:
            if intervention.date_debut_reelle and intervention.date_fin_reelle:
                if intervention.date_fin_reelle <= intervention.date_debut_reelle:
                    raise ValidationError(
                        _("La date de fin doit être postérieure à la date de début")
                    )
            
            if intervention.date_planifiee and intervention.date_planifiee < fields.Datetime.now():
                if intervention.state == 'draft':
                    raise ValidationError(
                        _("La date planifiée ne peut pas être dans le passé")
                    )
    
    @api.constrains('cout_main_oeuvre', 'cout_materiel', 'cout_transport')
    def _check_couts_positifs(self):
        """Vérification que les coûts sont positifs"""
        for intervention in self:
            if any(cout < 0 for cout in [intervention.cout_main_oeuvre, 
                                       intervention.cout_materiel, 
                                       intervention.cout_transport]):
                raise ValidationError(_("Les coûts doivent être positifs"))
    
    # ===== MÉTHODES UTILITAIRES =====
    @api.model
    def get_interventions_urgentes(self):
        """Retourne les interventions urgentes en cours"""
        return self.search([
            ('priorite_municipale', 'in', ['urgente', 'critique']),
            ('state', 'in', ['planifie', 'en_cours'])
        ])
    
    @api.model
    def get_interventions_retard(self):
        """Retourne les interventions en retard"""
        return self.search([
            ('date_planifiee', '<', fields.Datetime.now()),
            ('state', 'in', ['draft', 'planifie'])
        ])
    
    def get_duree_moyenne_domaine(self):
        """Calcule la durée moyenne par domaine technique"""
        self.env.cr.execute("""
            SELECT domaine_technique, AVG(duree_reelle_heures)
            FROM st_intervention
            WHERE state = 'validee' AND duree_reelle_heures > 0
            GROUP BY domaine_technique
        """)
        return dict(self.env.cr.fetchall())
```

---

## 🖥️ SPÉCIFICATIONS INTERFACE UTILISATEUR

### **📋 Vue Formulaire Principale**

```xml
<!-- views/st_intervention_views.xml -->
<odoo>
    
    <!-- Vue formulaire intervention -->
    <record id="st_intervention_view_form" model="ir.ui.view">
        <field name="name">st.intervention.form</field>
        <field name="model">st.intervention</field>
        <field name="arch" type="xml">
            <form string="Intervention Technique">
                <header>
                    <!-- Boutons d'action selon état -->
                    <button name="action_planifier" 
                            string="Planifier" 
                            type="object" 
                            class="btn-primary"
                            attrs="{'invisible': [('state', '!=', 'draft')]}"/>
                    
                    <button name="action_commencer" 
                            string="Commencer" 
                            type="object" 
                            class="btn-success"
                            attrs="{'invisible': [('state', '!=', 'planifie')]}"/>
                    
                    <button name="action_terminer" 
                            string="Terminer" 
                            type="object" 
                            class="btn-success"
                            attrs="{'invisible': [('state', '!=', 'en_cours')]}"/>
                    
                    <button name="action_valider" 
                            string="Valider" 
                            type="object" 
                            class="btn-primary"
                            attrs="{'invisible': [('state', '!=', 'terminee')]}"/>
                    
                    <button name="action_suspendre" 
                            string="Suspendre" 
                            type="object" 
                            class="btn-warning"
                            attrs="{'invisible': [('state', 'not in', ['planifie', 'en_cours'])]}"/>
                    
                    <button name="action_annuler" 
                            string="Annuler" 
                            type="object" 
                            class="btn-secondary"
                            attrs="{'invisible': [('state', 'in', ['terminee', 'validee', 'annulee'])]}"/>
                    
                    <!-- Barre d'état -->
                    <field name="state" widget="statusbar" 
                           statusbar_visible="draft,planifie,en_cours,terminee,validee"/>
                </header>
                
                <sheet>
                    <!-- Boutons statistiques -->
                    <div class="oe_button_box" name="button_box">
                        <button class="oe_stat_button" icon="fa-clock-o">
                            <div class="o_field_widget o_stat_info">
                                <span class="o_stat_value">
                                    <field name="duree_reelle_heures" widget="float_time"/>
                                </span>
                                <span class="o_stat_text">Durée Réelle</span>
                            </div>
                        </button>
                        
                        <button class="oe_stat_button" icon="fa-money" 
                                attrs="{'invisible': [('cout_total', '=', 0)]}">
                            <div class="o_field_widget o_stat_info">
                                <span class="o_stat_value">
                                    <field name="cout_total" widget="monetary"/>
                                </span>
                                <span class="o_stat_text">Coût Total</span>
                            </div>
                        </button>
                        
                        <button class="oe_stat_button" icon="fa-map-marker" 
                                attrs="{'invisible': [('distance_base_km', '=', 0)]}">
                            <div class="o_field_widget o_stat_info">
                                <span class="o_stat_value">
                                    <field name="distance_base_km"/>
                                </span>
                                <span class="o_stat_text">km de la base</span>
                            </div>
                        </button>
                        
                        <button name="action_view_map" 
                                type="object" 
                                class="oe_stat_button" 
                                icon="fa-globe"
                                attrs="{'invisible': [('coordonnees_gps', '=', False)]}">
                            <div class="o_field_widget o_stat_info">
                                <span class="o_stat_text">Voir sur Carte</span>
                            </div>
                        </button>
                    </div>
                    
                    <!-- Alertes visuelles -->
                    <div class="alert alert-danger" role="alert" 
                         attrs="{'invisible': [('priorite_municipale', '!=', 'critique')]}">
                        <strong>🚨 INTERVENTION CRITIQUE !</strong> 
                        Cette intervention nécessite une attention immédiate.
                    </div>
                    
                    <div class="alert alert-warning" role="alert" 
                         attrs="{'invisible': [('priorite_municipale', '!=', 'urgente')]}">
                        <strong>⚠️ INTERVENTION URGENTE !</strong> 
                        Cette intervention doit être traitée rapidement.
                    </div>
                    
                    <!-- Titre principal -->
                    <div class="oe_title">
                        <h1>
                            <field name="numero_intervention" readonly="1"/>
                        </h1>
                        <h2>
                            <field name="name" placeholder="Titre de l'intervention"/>
                        </h2>
                    </div>
                    
                    <!-- Informations principales -->
                    <group>
                        <group string="Classification">
                            <field name="type_intervention" widget="radio" options="{'horizontal': false}"/>
                            <field name="domaine_technique"/>
                            <field name="priorite_municipale" widget="priority"/>
                        </group>
                        
                        <group string="Localisation">
                            <field name="commune_id" options="{'no_create': True}"/>
                            <field name="quartier_id" options="{'no_create': True}"/>
                            <field name="adresse_intervention"/>
                            <field name="coordonnees_gps" widget="gps_coordinates"/>
                        </group>
                    </group>
                    
                    <!-- Description -->
                    <group string="Description">
                        <field name="description" nolabel="1" placeholder="Description détaillée du problème ou de l'intervention à réaliser"/>
                    </group>
                    
                    <!-- Onglets détaillés -->
                    <notebook>
                        <!-- Planification -->
                        <page string="Planification" name="planification">
                            <group>
                                <group string="Dates">
                                    <field name="date_creation" readonly="1"/>
                                    <field name="date_planifiee"/>
                                    <field name="duree_prevue_heures" widget="float_time"/>
                                </group>
                                
                                <group string="Dates Réelles" 
                                       attrs="{'invisible': [('state', 'in', ['draft', 'planifie'])]}">
                                    <field name="date_debut_reelle" readonly="1"/>
                                    <field name="date_fin_reelle" readonly="1"/>
                                    <field name="duree_reelle_heures" readonly="1" widget="float_time"/>
                                </group>
                            </group>
                        </page>
                        
                        <!-- Équipe et Ressources -->
                        <page string="Équipe et Ressources" name="equipe">
                            <group>
                                <group string="Équipe">
                                    <field name="equipe_chef_id" options="{'no_create': True}"/>
                                    <field name="agents_ids" widget="many2many_tags" options="{'no_create': True}"/>
                                </group>
                                
                                <group string="Ressources">
                                    <field name="vehicule_id" options="{'no_create': True}"/>
                                </group>
                            </group>
                            
                            <group string="Matériel Requis">
                                <field name="materiel_requis" nolabel="1" placeholder="Liste du matériel nécessaire"/>
                            </group>
                        </page>
                        
                        <!-- Coûts -->
                        <page string="Coûts" name="couts">
                            <group>
                                <group string="Détail des Coûts">
                                    <field name="cout_main_oeuvre" widget="monetary"/>
                                    <field name="cout_materiel" widget="monetary"/>
                                    <field name="cout_transport" widget="monetary"/>
                                </group>
                                
                                <group string="Total">
                                    <field name="cout_total" readonly="1" widget="monetary" class="oe_subtotal_footer"/>
                                    <field name="currency_id" invisible="1"/>
                                </group>
                            </group>
                        </page>
                        
                        <!-- Résultats -->
                        <page string="Résultats" name="resultats" 
                              attrs="{'invisible': [('state', 'in', ['draft', 'planifie'])]}">
                            <group>
                                <group string="Qualité">
                                    <field name="intervention_reussie" widget="boolean_toggle"/>
                                    <field name="qualite_execution"/>
                                    <field name="satisfaction_citoyen" widget="priority"/>
                                </group>
                                
                                <group string="Documentation">
                                    <field name="photos_avant" widget="image" class="oe_avatar"/>
                                    <field name="photos_apres" widget="image" class="oe_avatar"/>
                                </group>
                            </group>
                            
                            <group string="Compte-Rendu">
                                <field name="compte_rendu" nolabel="1" placeholder="Compte-rendu détaillé de l'intervention"/>
                            </group>
                        </page>
                        
                        <!-- Relations -->
                        <page string="Relations" name="relations">
                            <group>
                                <group string="Origine">
                                    <field name="signalement_id" options="{'no_create': True}"/>
                                    <field name="citoyen_demandeur_id" readonly="1"/>
                                </group>
                                
                                <group string="Éléments Concernés">
                                    <field name="equipement_id" options="{'no_create': True}"/>
                                    <field name="voie_id" options="{'no_create': True}"/>
                                </group>
                            </group>
                        </page>
                    </notebook>
                </sheet>
                
                <!-- Chatter pour suivi -->
                <div class="oe_chatter">
                    <field name="message_follower_ids"/>
                    <field name="activity_ids"/>
                    <field name="message_ids"/>
                </div>
            </form>
        </field>
    </record>
    
</odoo>
```

---

## 📱 SPÉCIFICATIONS INTERFACE MOBILE

### **📱 Application Mobile Agents Terrain**

```javascript
// static/src/js/st_mobile_app.js
odoo.define('mairie_services_techniques.MobileApp', function (require) {
    'use strict';
    
    const AbstractAction = require('web.AbstractAction');
    const core = require('web.core');
    const rpc = require('web.rpc');
    const QWeb = core.qweb;
    
    const StMobileApp = AbstractAction.extend({
        template: 'StMobileApp',
        
        events: {
            'click .st-intervention-card': '_onInterventionClick',
            'click .st-start-intervention': '_onStartIntervention',
            'click .st-complete-intervention': '_onCompleteIntervention',
            'click .st-take-photo': '_onTakePhoto',
            'click .st-sync-data': '_onSyncData',
        },
        
        init: function (parent, action) {
            this._super.apply(this, arguments);
            this.interventions = [];
            this.currentPosition = null;
            this.offlineMode = false;
        },
        
        start: function () {
            const self = this;
            return this._super().then(function () {
                self._initializeGeolocation();
                self._loadInterventions();
                self._setupOfflineMode();
            });
        },
        
        _initializeGeolocation: function () {
            const self = this;
            if (navigator.geolocation) {
                navigator.geolocation.getCurrentPosition(
                    function (position) {
                        self.currentPosition = {
                            latitude: position.coords.latitude,
                            longitude: position.coords.longitude
                        };
                        self._updateLocationDisplay();
                    },
                    function (error) {
                        console.warn('Géolocalisation non disponible:', error);
                    }
                );
            }
        },
        
        _loadInterventions: function () {
            const self = this;
            const agentId = this.getSession().employee_id;
            
            return rpc.query({
                model: 'st.intervention',
                method: 'search_read',
                args: [[
                    ['agents_ids', 'in', [agentId]],
                    ['state', 'in', ['planifie', 'en_cours']],
                    ['date_planifiee', '>=', moment().format('YYYY-MM-DD')]
                ]],
                fields: [
                    'numero_intervention', 'name', 'description',
                    'type_intervention', 'priorite_municipale',
                    'adresse_intervention', 'coordonnees_gps',
                    'date_planifiee', 'duree_prevue_heures',
                    'state', 'equipe_chef_id'
                ]
            }).then(function (interventions) {
                self.interventions = interventions;
                self._renderInterventions();
            });
        },
        
        _renderInterventions: function () {
            const $container = this.$('.st-interventions-container');
            $container.empty();
            
            this.interventions.forEach(intervention => {
                const $card = $(QWeb.render('StInterventionCard', {
                    intervention: intervention,
                    currentPosition: this.currentPosition
                }));
                $container.append($card);
            });
        },
        
        _onInterventionClick: function (event) {
            const interventionId = $(event.currentTarget).data('intervention-id');
            this._showInterventionDetails(interventionId);
        },
        
        _showInterventionDetails: function (interventionId) {
            const intervention = this.interventions.find(i => i.id === interventionId);
            if (!intervention) return;
            
            const $modal = $(QWeb.render('StInterventionModal', {
                intervention: intervention
            }));
            
            $modal.modal('show');
            this.$el.append($modal);
        },
        
        _onStartIntervention: function (event) {
            const interventionId = $(event.currentTarget).data('intervention-id');
            const self = this;
            
            return rpc.query({
                model: 'st.intervention',
                method: 'action_commencer',
                args: [[interventionId]]
            }).then(function () {
                self._loadInterventions();
                self._showNotification('Intervention commencée', 'success');
            });
        },
        
        _onCompleteIntervention: function (event) {
            const interventionId = $(event.currentTarget).data('intervention-id');
            this._showCompletionForm(interventionId);
        },
        
        _showCompletionForm: function (interventionId) {
            const $form = $(QWeb.render('StCompletionForm', {
                interventionId: interventionId
            }));
            
            $form.modal('show');
            this.$el.append($form);
        },
        
        _onTakePhoto: function (event) {
            const type = $(event.currentTarget).data('photo-type'); // 'avant' ou 'apres'
            
            if (navigator.camera) {
                // Cordova camera plugin
                const options = {
                    quality: 75,
                    destinationType: Camera.DestinationType.DATA_URL,
                    sourceType: Camera.PictureSourceType.CAMERA,
                    encodingType: Camera.EncodingType.JPEG,
                    targetWidth: 800,
                    targetHeight: 600
                };
                
                navigator.camera.getPicture(
                    (imageData) => this._savePhoto(type, imageData),
                    (error) => this._showNotification('Erreur photo: ' + error, 'error'),
                    options
                );
            } else {
                // Fallback pour navigateur web
                const input = document.createElement('input');
                input.type = 'file';
                input.accept = 'image/*';
                input.capture = 'camera';
                
                input.onchange = (e) => {
                    const file = e.target.files[0];
                    if (file) {
                        const reader = new FileReader();
                        reader.onload = (e) => this._savePhoto(type, e.target.result);
                        reader.readAsDataURL(file);
                    }
                };
                
                input.click();
            }
        },
        
        _savePhoto: function (type, imageData) {
            // Sauvegarde locale en mode hors ligne
            const photos = JSON.parse(localStorage.getItem('st_photos') || '{}');
            const photoId = Date.now() + '_' + type;
            
            photos[photoId] = {
                type: type,
                data: imageData,
                timestamp: new Date().toISOString()
            };
            
            localStorage.setItem('st_photos', JSON.stringify(photos));
            this._showNotification('Photo sauvegardée', 'success');
        },
        
        _onSyncData: function () {
            if (navigator.onLine) {
                this._syncOfflineData();
            } else {
                this._showNotification('Pas de connexion internet', 'warning');
            }
        },
        
        _syncOfflineData: function () {
            const self = this;
            
            // Synchronisation des photos
            const photos = JSON.parse(localStorage.getItem('st_photos') || '{}');
            const syncPromises = [];
            
            Object.keys(photos).forEach(photoId => {
                const photo = photos[photoId];
                const promise = rpc.query({
                    model: 'st.intervention.photo',
                    method: 'create',
                    args: [{
                        intervention_id: photo.interventionId,
                        type_photo: photo.type,
                        image_data: photo.data,
                        date_prise: photo.timestamp
                    }]
                });
                syncPromises.push(promise);
            });
            
            Promise.all(syncPromises).then(function () {
                localStorage.removeItem('st_photos');
                self._loadInterventions();
                self._showNotification('Synchronisation terminée', 'success');
            }).catch(function (error) {
                self._showNotification('Erreur synchronisation: ' + error, 'error');
            });
        },
        
        _setupOfflineMode: function () {
            const self = this;
            
            window.addEventListener('online', function () {
                self.offlineMode = false;
                self._updateConnectionStatus();
                self._syncOfflineData();
            });
            
            window.addEventListener('offline', function () {
                self.offlineMode = true;
                self._updateConnectionStatus();
            });
        },
        
        _updateConnectionStatus: function () {
            const $status = this.$('.st-connection-status');
            if (this.offlineMode) {
                $status.removeClass('online').addClass('offline').text('Hors ligne');
            } else {
                $status.removeClass('offline').addClass('online').text('En ligne');
            }
        },
        
        _updateLocationDisplay: function () {
            if (this.currentPosition) {
                const $location = this.$('.st-current-location');
                $location.text(
                    `${this.currentPosition.latitude.toFixed(6)}, ${this.currentPosition.longitude.toFixed(6)}`
                );
            }
        },
        
        _showNotification: function (message, type) {
            const $notification = $(`
                <div class="alert alert-${type} alert-dismissible fade show" role="alert">
                    ${message}
                    <button type="button" class="close" data-dismiss="alert">
                        <span>&times;</span>
                    </button>
                </div>
            `);
            
            this.$('.st-notifications').append($notification);
            
            setTimeout(() => {
                $notification.alert('close');
            }, 5000);
        }
    });
    
    core.action_registry.add('st_mobile_app', StMobileApp);
    
    return StMobileApp;
});
```

---

## 🎯 SPÉCIFICATIONS PERFORMANCE

### **📊 Objectifs de Performance**

| Métrique | Objectif | Mesure |
|----------|----------|---------|
| **Temps de réponse API** | < 300ms | Moyenne sur 1000 requêtes |
| **Chargement interface** | < 2s | Page principale |
| **Synchronisation mobile** | < 5s | 100 interventions |
| **Recherche géographique** | < 500ms | Rayon 10km |
| **Génération rapports** | < 10s | Rapport mensuel |
| **Disponibilité système** | > 99.5% | 24h/7j |

### **🔧 Optimisations Techniques**

```python
# Optimisations base de données
class StIntervention(models.Model):
    _name = 'st.intervention'
    
    # Index pour recherches fréquentes
    _sql_constraints = [
        ('unique_numero', 'UNIQUE(numero_intervention)', 'Numéro intervention unique'),
    ]
    
    def init(self):
        """Création d'index pour optimisation"""
        tools.create_index(
            self._cr, 'st_intervention_search_idx',
            self._table, ['state', 'priorite_municipale', 'date_planifiee']
        )
        
        tools.create_index(
            self._cr, 'st_intervention_geo_idx',
            self._table, ['commune_id', 'quartier_id']
        )
    
    @api.model
    def search_optimized(self, domain, limit=None):
        """Recherche optimisée avec cache"""
        cache_key = str(domain) + str(limit)
        cached_result = self.env.cache.get(cache_key)
        
        if cached_result:
            return cached_result
        
        result = self.search(domain, limit=limit)
        self.env.cache.set(cache_key, result, timeout=300)  # 5 min
        
        return result
```

---

**🎯 Ces spécifications techniques détaillées établissent les fondements solides pour développer un module révolutionnaire de gestion des services techniques municipaux, optimisé pour le contexte sénégalais.**

---

*Spécifications techniques définies le 25/09/2025*  
*SAMA Solutions - Excellence pour l'Innovation Municipale* 🇸🇳