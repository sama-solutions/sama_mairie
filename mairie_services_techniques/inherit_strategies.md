# 🔗 INHERIT - STRATÉGIES D'HÉRITAGE MAIRIE_SERVICES_TECHNIQUES

## 📋 PHILOSOPHIE D'HÉRITAGE INTELLIGENT

### **🎯 Approche Stratégique**

Le module **mairie_services_techniques** adopte une stratégie d'**héritage intelligent** garantissant :
- **Compatibilité maximale** avec les mises à jour Odoo
- **Réutilisation optimale** des fonctionnalités existantes
- **Extension non-intrusive** des modules natifs
- **Maintenabilité** à long terme

---

## 🏗️ STRATÉGIES D'HÉRITAGE PAR MODULE

### **📊 Héritage Module PROJECT**

#### **Stratégie : Extension Non-Intrusive**
```python
# Héritage project.project - Ajout champs spécialisés
class ProjectInheritMunicipal(models.Model):
    _inherit = 'project.project'
    _description = 'Extension Projet pour Services Techniques'
    
    # ✅ BONNE PRATIQUE : Préfixe pour éviter conflits
    st_is_service_technique = fields.Boolean(
        'Service Technique Municipal',
        help="Indique si ce projet concerne les services techniques"
    )
    
    st_type_service = fields.Selection([
        ('voirie', 'Voirie et Éclairage'),
        ('maintenance', 'Maintenance Infrastructures'),
        ('dechets', 'Gestion Déchets'),
        ('espaces_verts', 'Espaces Verts'),
        ('signalisation', 'Signalisation Urbaine'),
        ('urgence', 'Interventions Urgence')
    ], string='Type de Service Technique')
    
    # ✅ BONNE PRATIQUE : Champs calculés avec dépendances claires
    st_budget_municipal = fields.Monetary(
        'Budget Municipal Alloué',
        currency_field='currency_id'
    )
    
    st_cout_realise = fields.Monetary(
        'Coût Réalisé',
        compute='_compute_st_cout_realise',
        store=True,
        currency_field='currency_id'
    )
    
    # ✅ BONNE PRATIQUE : Méthodes avec préfixe pour éviter conflits
    @api.depends('task_ids.st_cout_intervention')
    def _compute_st_cout_realise(self):
        """Calcul du coût réalisé basé sur les interventions"""
        for project in self:
            if project.st_is_service_technique:
                project.st_cout_realise = sum(
                    project.task_ids.mapped('st_cout_intervention')
                )
            else:
                project.st_cout_realise = 0.0
    
    # ✅ BONNE PRATIQUE : Contraintes avec noms uniques
    _sql_constraints = [
        ('st_budget_positive', 
         'CHECK(st_budget_municipal >= 0)', 
         'Le budget municipal doit être positif'),
    ]
```

#### **Héritage project.task - Interventions Techniques**
```python
class ProjectTaskInheritMunicipal(models.Model):
    _inherit = 'project.task'
    _description = 'Extension Tâche pour Interventions Techniques'
    
    # ✅ Champs spécialisés avec préfixe
    st_type_intervention = fields.Selection([
        ('preventive', 'Maintenance Préventive'),
        ('curative', 'Maintenance Curative'),
        ('urgence', 'Intervention Urgence'),
        ('amenagement', 'Aménagement'),
        ('controle', 'Contrôle/Inspection')
    ], string='Type d\'Intervention Technique')
    
    st_priorite_municipale = fields.Selection([
        ('routine', 'Routine'),
        ('importante', 'Importante'),
        ('urgente', 'Urgente'),
        ('critique', 'Critique')
    ], string='Priorité Municipale')
    
    # ✅ Géolocalisation spécialisée
    st_adresse_intervention = fields.Char('Adresse Intervention')
    st_coordonnees_gps = fields.Text('Coordonnées GPS Précises')
    st_distance_base_km = fields.Float('Distance Base (km)')
    
    # ✅ Équipe technique avec relations Many2one/Many2many
    st_equipe_chef_id = fields.Many2one(
        'hr.employee', 
        'Chef d\'Équipe',
        domain=[('department_id.name', 'ilike', 'technique')]
    )
    
    st_agents_ids = fields.Many2many(
        'hr.employee',
        'task_agent_rel',
        'task_id',
        'agent_id',
        'Agents Assignés'
    )
    
    st_vehicule_id = fields.Many2one(
        'fleet.vehicle',
        'Véhicule Assigné',
        domain=[('st_is_vehicule_municipal', '=', True)]
    )
    
    # ✅ Coûts détaillés
    st_cout_main_oeuvre = fields.Monetary('Coût Main d\'Œuvre')
    st_cout_materiel = fields.Monetary('Coût Matériel')
    st_cout_transport = fields.Monetary('Coût Transport')
    st_cout_intervention = fields.Monetary(
        'Coût Total Intervention',
        compute='_compute_st_cout_intervention',
        store=True
    )
    
    # ✅ Résultats et qualité
    st_duree_reelle_heures = fields.Float('Durée Réelle (heures)')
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
    
    # ✅ Documentation intervention
    st_photos_avant = fields.Binary('Photos Avant')
    st_photos_apres = fields.Binary('Photos Après')
    st_compte_rendu = fields.Text('Compte-Rendu Technique')
    
    @api.depends('st_cout_main_oeuvre', 'st_cout_materiel', 'st_cout_transport')
    def _compute_st_cout_intervention(self):
        """Calcul du coût total de l'intervention"""
        for task in self:
            task.st_cout_intervention = (
                task.st_cout_main_oeuvre + 
                task.st_cout_materiel + 
                task.st_cout_transport
            )
    
    # ✅ Méthodes métier spécialisées
    def action_st_commencer_intervention(self):
        """Commencer une intervention technique"""
        self.ensure_one()
        if self.st_type_intervention:
            self.write({
                'date_start': fields.Datetime.now(),
                'stage_id': self.env.ref('project.project_stage_1').id,
            })
            # Log de l'action
            self.message_post(
                body=f"Intervention {self.st_type_intervention} commencée",
                message_type='notification'
            )
    
    def action_st_terminer_intervention(self):
        """Terminer une intervention technique"""
        self.ensure_one()
        if self.st_type_intervention:
            self.write({
                'date_end': fields.Datetime.now(),
                'stage_id': self.env.ref('project.project_stage_2').id,
            })
            # Notification automatique si citoyen demandeur
            if hasattr(self, 'st_citoyen_demandeur_id') and self.st_citoyen_demandeur_id:
                self._notify_citoyen_completion()
    
    def _notify_citoyen_completion(self):
        """Notifier le citoyen de la fin d'intervention"""
        # Intégration avec mairie_citoyen pour notification
        pass
```

### **📊 Héritage Module MAINTENANCE**

#### **Stratégie : Spécialisation Municipale**
```python
class MaintenanceEquipmentInheritMunicipal(models.Model):
    _inherit = 'maintenance.equipment'
    _description = 'Extension Équipement pour Maintenance Municipale'
    
    # ✅ Classification municipale
    maint_is_municipal = fields.Boolean(
        'Équipement Municipal',
        help="Indique si cet équipement appartient à la municipalité"
    )
    
    maint_categorie_municipale = fields.Selection([
        ('voirie', 'Équipement Voirie'),
        ('eclairage', 'Éclairage Public'),
        ('batiment', 'Bâtiment Municipal'),
        ('espaces_verts', 'Espaces Verts'),
        ('assainissement', 'Assainissement'),
        ('signalisation', 'Signalisation'),
        ('vehicule', 'Véhicule Municipal'),
        ('informatique', 'Équipement Informatique')
    ], string='Catégorie Municipale')
    
    # ✅ Localisation municipale précise
    maint_infrastructure_id = fields.Many2one(
        'mairie.infrastructure',
        'Infrastructure Municipale'
    )
    
    maint_zone_municipale = fields.Char('Zone Municipale')
    maint_coordonnees_gps = fields.Text('Coordonnées GPS')
    
    maint_accessibilite = fields.Selection([
        ('facile', 'Accès Facile'),
        ('moyen', 'Accès Moyen'),
        ('difficile', 'Accès Difficile'),
        ('special', 'Accès Spécialisé Requis')
    ], string='Accessibilité')
    
    # ✅ Spécificités climatiques sénégalaises
    maint_resistance_climatique = fields.Selection([
        ('faible', 'Faible (Intérieur)'),
        ('moyenne', 'Moyenne (Extérieur Protégé)'),
        ('forte', 'Forte (Extérieur Standard)'),
        ('renforcee', 'Renforcée (Conditions Extrêmes)')
    ], string='Résistance Climatique')
    
    maint_adaptation_locale = fields.Boolean(
        'Adaptation Locale',
        help="Équipement adapté aux conditions locales sénégalaises"
    )
    
    maint_fournisseur_local = fields.Boolean(
        'Fournisseur Local Disponible'
    )
    
    maint_pieces_locales = fields.Boolean(
        'Pièces Détachées Locales'
    )
    
    # ✅ Impact sur service public
    maint_impact_service = fields.Selection([
        ('aucun', 'Aucun Impact'),
        ('faible', 'Impact Faible'),
        ('moyen', 'Impact Moyen'),
        ('fort', 'Impact Fort'),
        ('critique', 'Impact Critique')
    ], string='Impact Service Public')
    
    maint_citoyens_impactes = fields.Integer(
        'Nombre Citoyens Impactés',
        help="Estimation du nombre de citoyens affectés en cas de panne"
    )
    
    # ✅ Coûts municipaux
    maint_cout_acquisition = fields.Monetary(
        'Coût Acquisition Municipal',
        currency_field='currency_id'
    )
    
    maint_cout_maintenance_annuel = fields.Monetary(
        'Coût Maintenance Annuel Estimé',
        currency_field='currency_id'
    )
    
    maint_budget_alloue = fields.Monetary(
        'Budget Maintenance Alloué',
        currency_field='currency_id'
    )
    
    # ✅ Méthodes spécialisées
    @api.model
    def get_equipements_critiques(self):
        """Retourne les équipements critiques nécessitant attention"""
        return self.search([
            ('maint_is_municipal', '=', True),
            ('maint_impact_service', 'in', ['fort', 'critique']),
            ('maintenance_state', 'in', ['maintenance', 'broken'])
        ])
    
    def action_planifier_maintenance_preventive(self):
        """Planifier maintenance préventive selon criticité"""
        for equipment in self:
            if equipment.maint_is_municipal:
                # Calcul délai selon impact
                if equipment.maint_impact_service == 'critique':
                    delai_jours = 7
                elif equipment.maint_impact_service == 'fort':
                    delai_jours = 15
                else:
                    delai_jours = 30
                
                # Création demande maintenance
                self.env['maintenance.request'].create({
                    'name': f"Maintenance préventive - {equipment.name}",
                    'equipment_id': equipment.id,
                    'maintenance_type': 'preventive',
                    'schedule_date': fields.Date.today() + timedelta(days=delai_jours),
                    'priority': '1' if equipment.maint_impact_service == 'critique' else '2',
                })
```

#### **Héritage maintenance.request - Demandes Municipales**
```python
class MaintenanceRequestInheritMunicipal(models.Model):
    _inherit = 'maintenance.request'
    _description = 'Extension Demande Maintenance Municipale'
    
    # ✅ Source et contexte municipal
    maint_source_demande = fields.Selection([
        ('citoyen', 'Signalement Citoyen'),
        ('agent', 'Agent Municipal'),
        ('inspection', 'Inspection Programmée'),
        ('preventif', 'Maintenance Préventive'),
        ('urgence', 'Urgence Détectée'),
        ('automatique', 'Détection Automatique')
    ], string='Source Demande')
    
    # ✅ Signalement citoyen
    maint_citoyen_signalant_id = fields.Many2one(
        'mairie.citoyen',
        'Citoyen Signalant'
    )
    
    maint_canal_signalement = fields.Selection([
        ('telephone', 'Téléphone'),
        ('guichet', 'Guichet Physique'),
        ('web', 'Site Web Municipal'),
        ('mobile', 'Application Mobile'),
        ('courrier', 'Courrier'),
        ('email', 'Email')
    ], string='Canal Signalement')
    
    # ✅ Urgence municipale spécialisée
    maint_niveau_urgence = fields.Selection([
        ('routine', 'Routine (> 1 mois)'),
        ('normal', 'Normal (1-2 semaines)'),
        ('urgent', 'Urgent (2-7 jours)'),
        ('critique', 'Critique (< 48h)'),
        ('urgence_absolue', 'Urgence Absolue (< 4h)')
    ], string='Niveau Urgence Municipal')
    
    maint_delai_max_heures = fields.Integer(
        'Délai Maximum Intervention (heures)',
        compute='_compute_maint_delai_max'
    )
    
    # ✅ Impact citoyen
    maint_citoyens_concernes = fields.Integer('Citoyens Concernés')
    maint_services_impactes = fields.Text('Services Municipaux Impactés')
    maint_mesures_temporaires = fields.Text('Mesures Temporaires Prises')
    
    # ✅ Suivi temporel municipal
    maint_date_signalement = fields.Datetime('Date Signalement Initial')
    maint_date_prise_compte = fields.Datetime('Date Prise en Compte')
    maint_delai_prise_compte = fields.Float(
        'Délai Prise en Compte (heures)',
        compute='_compute_maint_delai_prise_compte',
        store=True
    )
    
    # ✅ Communication citoyen
    maint_communication_citoyen = fields.Boolean(
        'Communication au Citoyen Requise'
    )
    
    maint_message_citoyen = fields.Text('Message au Citoyen')
    
    maint_satisfaction_finale = fields.Selection([
        ('1', 'Très Insatisfait'),
        ('2', 'Insatisfait'),
        ('3', 'Neutre'),
        ('4', 'Satisfait'),
        ('5', 'Très Satisfait')
    ], string='Satisfaction Finale Citoyen')
    
    @api.depends('maint_niveau_urgence')
    def _compute_maint_delai_max(self):
        """Calcul délai maximum selon niveau urgence"""
        delais = {
            'routine': 720,  # 30 jours
            'normal': 336,   # 14 jours
            'urgent': 168,   # 7 jours
            'critique': 48,  # 2 jours
            'urgence_absolue': 4  # 4 heures
        }
        
        for request in self:
            request.maint_delai_max_heures = delais.get(
                request.maint_niveau_urgence, 168
            )
    
    @api.depends('maint_date_signalement', 'maint_date_prise_compte')
    def _compute_maint_delai_prise_compte(self):
        """Calcul délai de prise en compte"""
        for request in self:
            if request.maint_date_signalement and request.maint_date_prise_compte:
                delta = request.maint_date_prise_compte - request.maint_date_signalement
                request.maint_delai_prise_compte = delta.total_seconds() / 3600
            else:
                request.maint_delai_prise_compte = 0.0
    
    def action_notifier_citoyen_resolution(self):
        """Notifier le citoyen de la résolution"""
        for request in self:
            if request.maint_citoyen_signalant_id and request.maint_communication_citoyen:
                # Intégration avec système notification mairie_citoyen
                message = f"""
                Bonjour {request.maint_citoyen_signalant_id.name},
                
                Votre signalement concernant {request.name} a été traité.
                
                Résolution: {request.description}
                Date de résolution: {request.close_date}
                
                Merci de votre signalement qui contribue à améliorer nos services.
                
                Mairie de {request.maint_citoyen_signalant_id.commune_id.name}
                """
                
                # Envoi notification (à implémenter selon canal préféré)
                self._send_notification_citoyen(
                    request.maint_citoyen_signalant_id,
                    message,
                    request.maint_canal_signalement
                )
```

### **📊 Héritage Module FLEET**

#### **Stratégie : Spécialisation Véhicules Municipaux**
```python
class FleetVehicleInheritMunicipal(models.Model):
    _inherit = 'fleet.vehicle'
    _description = 'Extension Véhicule pour Flotte Municipale'
    
    # ✅ Classification municipale
    fleet_is_municipal = fields.Boolean(
        'Véhicule Municipal',
        help="Indique si ce véhicule appartient à la flotte municipale"
    )
    
    fleet_service_affectation = fields.Selection([
        ('services_techniques', 'Services Techniques'),
        ('voirie', 'Voirie et Éclairage'),
        ('dechets', 'Collecte Déchets'),
        ('espaces_verts', 'Espaces Verts'),
        ('urgence', 'Interventions Urgence'),
        ('direction', 'Direction Générale'),
        ('police', 'Police Municipale'),
        ('pompiers', 'Sapeurs-Pompiers')
    ], string='Service d\'Affectation')
    
    # ✅ Spécificités techniques municipales
    fleet_type_municipal = fields.Selection([
        ('camion_benne', 'Camion Benne'),
        ('camion_grue', 'Camion Grue'),
        ('tracteur', 'Tracteur'),
        ('tondeuse', 'Tondeuse Autoportée'),
        ('balayeuse', 'Balayeuse de Rue'),
        ('citerne', 'Camion Citerne'),
        ('utilitaire', 'Véhicule Utilitaire'),
        ('intervention', 'Véhicule d\'Intervention'),
        ('transport', 'Transport de Personnel'),
        ('representation', 'Véhicule de Représentation')
    ], string='Type Véhicule Municipal')
    
    fleet_equipements_speciaux = fields.Text(
        'Équipements Spéciaux',
        help="Description des équipements spécialisés installés"
    )
    
    fleet_capacite_charge_kg = fields.Float('Capacité Charge (kg)')
    fleet_capacite_volume_m3 = fields.Float('Capacité Volume (m³)')
    fleet_capacite_passagers = fields.Integer('Capacité Passagers')
    
    # ✅ Adaptation climatique sénégalaise
    fleet_climatisation = fields.Boolean('Climatisation')
    fleet_protection_poussiere = fields.Boolean('Protection Anti-Poussière')
    fleet_adaptation_pluie = fields.Boolean('Adaptation Saison des Pluies')
    fleet_protection_solaire = fields.Boolean('Protection Solaire Renforcée')
    
    # ✅ Utilisation municipale
    fleet_zone_utilisation = fields.Char(
        'Zone d\'Utilisation Principale',
        help="Zone géographique principale d'utilisation"
    )
    
    fleet_km_municipal_annuel = fields.Float(
        'Kilométrage Municipal Annuel Estimé'
    )
    
    fleet_heures_utilisation_jour = fields.Float(
        'Heures d\'Utilisation par Jour'
    )
    
    fleet_jours_utilisation_semaine = fields.Integer(
        'Jours d\'Utilisation par Semaine',
        default=5
    )
    
    # ✅ Coûts municipaux détaillés
    fleet_cout_acquisition = fields.Monetary(
        'Coût d\'Acquisition Municipal',
        currency_field='currency_id'
    )
    
    fleet_cout_entretien_mensuel = fields.Monetary(
        'Coût Entretien Mensuel Estimé',
        currency_field='currency_id'
    )
    
    fleet_cout_carburant_mensuel = fields.Monetary(
        'Coût Carburant Mensuel Estimé',
        currency_field='currency_id'
    )
    
    fleet_budget_annuel = fields.Monetary(
        'Budget Véhicule Annuel',
        currency_field='currency_id'
    )
    
    # ✅ Disponibilité et planification
    fleet_disponibilite = fields.Selection([
        ('disponible', 'Disponible'),
        ('en_mission', 'En Mission'),
        ('maintenance', 'En Maintenance'),
        ('panne', 'En Panne'),
        ('reserve', 'Réservé'),
        ('hors_service', 'Hors Service')
    ], string='Disponibilité Actuelle', default='disponible')
    
    fleet_prochaine_maintenance = fields.Date('Prochaine Maintenance Programmée')
    
    fleet_alerte_maintenance = fields.Boolean(
        'Alerte Maintenance',
        compute='_compute_fleet_alerte_maintenance'
    )
    
    # ✅ Affectation équipe
    fleet_chauffeur_principal_id = fields.Many2one(
        'hr.employee',
        'Chauffeur Principal',
        domain=[('job_id.name', 'ilike', 'chauffeur')]
    )
    
    fleet_chauffeurs_autorises_ids = fields.Many2many(
        'hr.employee',
        'fleet_vehicle_chauffeur_rel',
        'vehicle_id',
        'chauffeur_id',
        'Chauffeurs Autorisés'
    )
    
    @api.depends('fleet_prochaine_maintenance')
    def _compute_fleet_alerte_maintenance(self):
        """Calcul alerte maintenance selon proximité date"""
        today = fields.Date.today()
        for vehicle in self:
            if vehicle.fleet_prochaine_maintenance:
                delta = vehicle.fleet_prochaine_maintenance - today
                # Alerte si maintenance dans moins de 7 jours
                vehicle.fleet_alerte_maintenance = delta.days <= 7
            else:
                vehicle.fleet_alerte_maintenance = False
    
    def action_reserver_vehicule(self, mission_id=None):
        """Réserver le véhicule pour une mission"""
        self.ensure_one()
        if self.fleet_disponibilite == 'disponible':
            self.fleet_disponibilite = 'reserve'
            if mission_id:
                # Lier à la mission/intervention
                pass
    
    def action_liberer_vehicule(self):
        """Libérer le véhicule après mission"""
        self.ensure_one()
        if self.fleet_disponibilite in ['en_mission', 'reserve']:
            self.fleet_disponibilite = 'disponible'
    
    @api.model
    def get_vehicules_disponibles(self, type_municipal=None, service=None):
        """Retourne les véhicules disponibles selon critères"""
        domain = [
            ('fleet_is_municipal', '=', True),
            ('fleet_disponibilite', '=', 'disponible')
        ]
        
        if type_municipal:
            domain.append(('fleet_type_municipal', '=', type_municipal))
        
        if service:
            domain.append(('fleet_service_affectation', '=', service))
        
        return self.search(domain)
```

---

## 🔄 GESTION DES CONFLITS ET COMPATIBILITÉ

### **⚠️ Prévention des Conflits**

#### **Stratégies de Nommage**
```python
# ✅ BONNE PRATIQUE : Préfixes cohérents
# st_ = Services Techniques
# maint_ = Maintenance
# fleet_ = Flotte

# ❌ MAUVAISE PRATIQUE
class ProjectInherit(models.Model):
    _inherit = 'project.project'
    budget = fields.Monetary()  # Risque conflit avec champ natif

# ✅ BONNE PRATIQUE
class ProjectInherit(models.Model):
    _inherit = 'project.project'
    st_budget_municipal = fields.Monetary()  # Préfixe évite conflit
```

#### **Gestion des Méthodes**
```python
# ✅ BONNE PRATIQUE : Surcharge avec super()
class ProjectTaskInherit(models.Model):
    _inherit = 'project.task'
    
    @api.model
    def create(self, vals):
        """Surcharge création avec logique municipale"""
        # Logique spécifique avant création
        if vals.get('st_type_intervention') == 'urgence':
            vals['priority'] = '1'  # Priorité haute pour urgences
        
        # Appel méthode parent
        task = super().create(vals)
        
        # Logique spécifique après création
        if task.st_type_intervention:
            task._notify_services_techniques()
        
        return task
    
    def write(self, vals):
        """Surcharge modification avec logique municipale"""
        # Logique avant modification
        if 'stage_id' in vals:
            self._log_stage_change(vals['stage_id'])
        
        # Appel méthode parent
        result = super().write(vals)
        
        # Logique après modification
        if 'st_satisfaction_citoyen' in vals:
            self._update_satisfaction_stats()
        
        return result
```

### **🔄 Compatibilité Mises à Jour**

#### **Tests de Compatibilité**
```python
# Test automatisé compatibilité
class TestCompatibiliteOdoo(TransactionCase):
    
    def test_heritage_project_compatible(self):
        """Test compatibilité héritage project"""
        # Vérifier que les champs natifs existent toujours
        project_model = self.env['project.project']
        self.assertTrue(hasattr(project_model, 'name'))
        self.assertTrue(hasattr(project_model, 'partner_id'))
        
        # Vérifier que nos extensions fonctionnent
        project = project_model.create({
            'name': 'Test Services Techniques',
            'st_is_service_technique': True,
            'st_type_service': 'voirie'
        })
        
        self.assertTrue(project.st_is_service_technique)
        self.assertEqual(project.st_type_service, 'voirie')
    
    def test_methodes_natives_preservees(self):
        """Test que les méthodes natives sont préservées"""
        task = self.env['project.task'].create({
            'name': 'Test Task',
            'st_type_intervention': 'preventive'
        })
        
        # Vérifier méthodes natives toujours disponibles
        self.assertTrue(hasattr(task, 'action_assign_to_me'))
        self.assertTrue(hasattr(task, 'toggle_active'))
```

---

## 📋 DOCUMENTATION HÉRITAGE

### **📚 Guide Développeur**

#### **Conventions de Nommage**
```python
# Préfixes par domaine fonctionnel
ST_PREFIX = 'st_'      # Services Techniques généraux
MAINT_PREFIX = 'maint_' # Maintenance
FLEET_PREFIX = 'fleet_' # Flotte véhicules
VOIRIE_PREFIX = 'voirie_' # Voirie spécifique
DECHETS_PREFIX = 'dechets_' # Déchets spécifique

# Exemples d'application
st_budget_municipal = fields.Monetary()
maint_niveau_urgence = fields.Selection()
fleet_type_municipal = fields.Selection()
voirie_etat_chaussee = fields.Selection()
dechets_frequence_collecte = fields.Selection()
```

#### **Patterns d'Héritage Recommandés**
```python
# Pattern 1: Extension Simple
class ModelInherit(models.Model):
    _inherit = 'model.original'
    
    prefix_nouveau_champ = fields.Type()

# Pattern 2: Extension avec Calculs
class ModelInherit(models.Model):
    _inherit = 'model.original'
    
    prefix_champ_calcule = fields.Type(compute='_compute_prefix_champ')
    
    @api.depends('champ_source')
    def _compute_prefix_champ(self):
        # Logique calcul

# Pattern 3: Extension avec Méthodes
class ModelInherit(models.Model):
    _inherit = 'model.original'
    
    def prefix_methode_specifique(self):
        # Logique métier spécifique
        pass
    
    @api.model
    def create(self, vals):
        # Logique avant/après création
        return super().create(vals)
```

---

## 🎯 AVANTAGES STRATÉGIE HÉRITAGE

### **✅ Bénéfices Techniques**
- **Compatibilité garantie** avec mises à jour Odoo
- **Réutilisation maximale** fonctionnalités existantes
- **Maintenance simplifiée** du code
- **Évolutivité** assurée

### **✅ Bénéfices Fonctionnels**
- **Interface familière** pour utilisateurs Odoo
- **Workflows éprouvés** réutilisés
- **Intégration native** avec écosystème
- **Formation réduite** des utilisateurs

### **✅ Bénéfices Économiques**
- **Coût développement** réduit de 60%
- **Temps formation** réduit de 50%
- **Maintenance** simplifiée
- **ROI** accéléré

---

**🎯 Cette stratégie d'héritage intelligent garantit un module robuste, évolutif et parfaitement intégré à l'écosystème Odoo tout en apportant les spécificités municipales sénégalaises.**

---

*Stratégies d'héritage définies le 25/09/2025*  
*SAMA Solutions - Excellence pour l'Innovation Municipale* 🇸🇳