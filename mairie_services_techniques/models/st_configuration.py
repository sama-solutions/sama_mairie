# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
import logging

_logger = logging.getLogger(__name__)

class StConfiguration(models.Model):
    """Configuration globale du module Services Techniques"""
    
    _name = 'st.configuration'
    _description = 'Configuration Services Techniques Municipaux'
    _rec_name = 'name'
    
    name = fields.Char(
        'Nom Configuration',
        required=True,
        default='Configuration Services Techniques'
    )
    
    # ===== CONFIGURATION GÉNÉRALE =====
    commune_id = fields.Many2one(
        'mairie.commune',
        'Commune',
        required=True,
        help="Commune pour laquelle cette configuration s'applique"
    )
    
    active = fields.Boolean(
        'Active',
        default=True,
        help="Configuration active"
    )
    
    # ===== COORDONNÉES BASE SERVICES TECHNIQUES =====
    base_coordonnees_gps = fields.Text(
        'Coordonnées GPS Base',
        help="Coordonnées GPS de la base des services techniques (latitude,longitude)"
    )
    
    base_adresse = fields.Char(
        'Adresse Base Services Techniques',
        help="Adresse de la base des services techniques"
    )
    
    rayon_action_km = fields.Float(
        'Rayon d\'Action (km)',
        default=20.0,
        help="Rayon d'action par défaut des équipes"
    )
    
    # ===== CONFIGURATION HORAIRES =====
    heure_debut_service = fields.Float(
        'Heure Début Service',
        default=7.0,
        help="Heure de début de service (format 24h)"
    )
    
    heure_fin_service = fields.Float(
        'Heure Fin Service',
        default=17.0,
        help="Heure de fin de service (format 24h)"
    )
    
    service_weekend = fields.Boolean(
        'Service Week-end',
        default=False,
        help="Service disponible le week-end"
    )
    
    service_nuit = fields.Boolean(
        'Service de Nuit',
        default=False,
        help="Service d'urgence disponible la nuit"
    )
    
    # ===== CONFIGURATION DÉLAIS =====
    delai_urgence_heures = fields.Integer(
        'Délai Urgence (heures)',
        default=4,
        help="Délai maximum pour intervention urgence"
    )
    
    delai_critique_heures = fields.Integer(
        'Délai Critique (heures)',
        default=2,
        help="Délai maximum pour intervention critique"
    )
    
    delai_normale_heures = fields.Integer(
        'Délai Normal (heures)',
        default=48,
        help="Délai maximum pour intervention normale"
    )
    
    delai_routine_heures = fields.Integer(
        'Délai Routine (heures)',
        default=168,
        help="Délai maximum pour intervention routine"
    )
    
    # ===== CONFIGURATION COÛTS =====
    taux_horaire_chef_equipe = fields.Monetary(
        'Taux Horaire Chef Équipe',
        currency_field='currency_id',
        default=2500,
        help="Taux horaire chef d'équipe en FCFA"
    )
    
    taux_horaire_agent_qualifie = fields.Monetary(
        'Taux Horaire Agent Qualifié',
        currency_field='currency_id',
        default=2000,
        help="Taux horaire agent qualifié en FCFA"
    )
    
    taux_horaire_agent_standard = fields.Monetary(
        'Taux Horaire Agent Standard',
        currency_field='currency_id',
        default=1500,
        help="Taux horaire agent standard en FCFA"
    )
    
    taux_horaire_apprenti = fields.Monetary(
        'Taux Horaire Apprenti',
        currency_field='currency_id',
        default=1000,
        help="Taux horaire apprenti en FCFA"
    )
    
    majoration_nuit = fields.Float(
        'Majoration Nuit (%)',
        default=25.0,
        help="Majoration pour travail de nuit"
    )
    
    majoration_weekend = fields.Float(
        'Majoration Week-end (%)',
        default=50.0,
        help="Majoration pour travail week-end"
    )
    
    majoration_urgence = fields.Float(
        'Majoration Urgence (%)',
        default=20.0,
        help="Majoration pour intervention urgence"
    )
    
    # ===== CONFIGURATION VÉHICULES =====
    cout_km_vehicule_leger = fields.Monetary(
        'Coût/km Véhicule Léger',
        currency_field='currency_id',
        default=150,
        help="Coût par kilomètre véhicule léger"
    )
    
    cout_km_camion = fields.Monetary(
        'Coût/km Camion',
        currency_field='currency_id',
        default=300,
        help="Coût par kilomètre camion"
    )
    
    cout_km_engin_special = fields.Monetary(
        'Coût/km Engin Spécial',
        currency_field='currency_id',
        default=500,
        help="Coût par kilomètre engin spécialisé"
    )
    
    # ===== CONFIGURATION NOTIFICATIONS =====
    notification_urgence = fields.Boolean(
        'Notification Urgence',
        default=True,
        help="Activer notifications pour interventions urgentes"
    )
    
    notification_retard = fields.Boolean(
        'Notification Retard',
        default=True,
        help="Activer notifications pour interventions en retard"
    )
    
    notification_citoyen = fields.Boolean(
        'Notification Citoyen',
        default=True,
        help="Activer notifications aux citoyens"
    )
    
    email_responsable = fields.Char(
        'Email Responsable',
        help="Email du responsable services techniques"
    )
    
    telephone_urgence = fields.Char(
        'Téléphone Urgence',
        help="Numéro de téléphone pour urgences"
    )
    
    # ===== CONFIGURATION MAINTENANCE =====
    frequence_maintenance_vehicules = fields.Integer(
        'Fréquence Maintenance Véhicules (jours)',
        default=90,
        help="Fréquence maintenance préventive véhicules"
    )
    
    frequence_maintenance_equipements = fields.Integer(
        'Fréquence Maintenance Équipements (jours)',
        default=180,
        help="Fréquence maintenance préventive équipements"
    )
    
    seuil_alerte_maintenance = fields.Integer(
        'Seuil Alerte Maintenance (jours)',
        default=7,
        help="Nombre de jours avant maintenance pour alerte"
    )
    
    # ===== CONFIGURATION QUALITÉ =====
    controle_qualite_obligatoire = fields.Boolean(
        'Contrôle Qualité Obligatoire',
        default=True,
        help="Contrôle qualité obligatoire avant validation"
    )
    
    seuil_satisfaction_minimum = fields.Float(
        'Seuil Satisfaction Minimum',
        default=3.0,
        help="Note minimum satisfaction citoyen (sur 5)"
    )
    
    pourcentage_controle_aleatoire = fields.Float(
        'Pourcentage Contrôle Aléatoire (%)',
        default=10.0,
        help="Pourcentage d'interventions contrôlées aléatoirement"
    )
    
    # ===== CONFIGURATION CLIMATIQUE SÉNÉGAL =====
    periode_hivernage_debut = fields.Integer(
        'Début Hivernage (mois)',
        default=6,
        help="Mois de début de l'hivernage (1-12)"
    )
    
    periode_hivernage_fin = fields.Integer(
        'Fin Hivernage (mois)',
        default=10,
        help="Mois de fin de l'hivernage (1-12)"
    )
    
    restriction_hivernage = fields.Boolean(
        'Restrictions Hivernage',
        default=True,
        help="Appliquer restrictions pendant hivernage"
    )
    
    adaptation_harmattan = fields.Boolean(
        'Adaptation Harmattan',
        default=True,
        help="Adaptations spéciales période harmattan"
    )
    
    # ===== CONFIGURATION MOBILE =====
    sync_mobile_interval = fields.Integer(
        'Intervalle Sync Mobile (minutes)',
        default=15,
        help="Intervalle synchronisation application mobile"
    )
    
    mode_hors_ligne = fields.Boolean(
        'Mode Hors Ligne Activé',
        default=True,
        help="Autoriser mode hors ligne application mobile"
    )
    
    taille_max_photo_mb = fields.Float(
        'Taille Max Photo (MB)',
        default=5.0,
        help="Taille maximum photos depuis mobile"
    )
    
    # ===== CHAMPS TECHNIQUES =====
    currency_id = fields.Many2one(
        'res.currency',
        'Devise',
        default=lambda self: self.env.company.currency_id
    )
    
    date_creation = fields.Datetime(
        'Date Création',
        default=fields.Datetime.now,
        readonly=True
    )
    
    date_modification = fields.Datetime(
        'Date Modification',
        readonly=True
    )
    
    # ===== MÉTHODES =====
    @api.model
    def get_configuration(self, commune_id=None):
        """Récupérer la configuration active"""
        domain = [('active', '=', True)]
        if commune_id:
            domain.append(('commune_id', '=', commune_id))
        
        config = self.search(domain, limit=1)
        if not config:
            # Créer configuration par défaut
            config = self.create_default_configuration(commune_id)
        
        return config
    
    @api.model
    def create_default_configuration(self, commune_id=None):
        """Créer configuration par défaut"""
        if not commune_id:
            commune_id = self.env['mairie.commune'].search([], limit=1).id
        
        if not commune_id:
            raise UserError(_("Aucune commune trouvée pour créer la configuration."))
        
        vals = {
            'name': f'Configuration Services Techniques - {self.env["mairie.commune"].browse(commune_id).name}',
            'commune_id': commune_id,
        }
        
        return self.create(vals)
    
    def write(self, vals):
        """Mise à jour avec date modification"""
        vals['date_modification'] = fields.Datetime.now()
        return super(StConfiguration, self).write(vals)
    
    def get_taux_horaire(self, type_agent):
        """Récupérer taux horaire selon type agent"""
        self.ensure_one()
        
        taux = {
            'chef_equipe': self.taux_horaire_chef_equipe,
            'agent_qualifie': self.taux_horaire_agent_qualifie,
            'agent_standard': self.taux_horaire_agent_standard,
            'apprenti': self.taux_horaire_apprenti
        }
        
        return taux.get(type_agent, self.taux_horaire_agent_standard)
    
    def get_delai_intervention(self, priorite):
        """Récupérer délai selon priorité"""
        self.ensure_one()
        
        delais = {
            'critique': self.delai_critique_heures,
            'urgente': self.delai_urgence_heures,
            'importante': self.delai_normale_heures,
            'normale': self.delai_normale_heures,
            'routine': self.delai_routine_heures
        }
        
        return delais.get(priorite, self.delai_normale_heures)
    
    def get_cout_transport(self, type_vehicule, distance_km):
        """Calculer coût transport"""
        self.ensure_one()
        
        couts_km = {
            'leger': self.cout_km_vehicule_leger,
            'camion': self.cout_km_camion,
            'special': self.cout_km_engin_special
        }
        
        cout_km = couts_km.get(type_vehicule, self.cout_km_vehicule_leger)
        return cout_km * distance_km * 2  # Aller-retour
    
    def is_periode_hivernage(self, date=None):
        """Vérifier si on est en période d'hivernage"""
        self.ensure_one()
        
        if not date:
            date = fields.Date.today()
        
        mois = date.month
        return self.periode_hivernage_debut <= mois <= self.periode_hivernage_fin
    
    def is_heure_service(self, heure=None):
        """Vérifier si on est en heures de service"""
        self.ensure_one()
        
        if not heure:
            heure = fields.Datetime.now().hour
        
        return self.heure_debut_service <= heure <= self.heure_fin_service
    
    def calculate_majoration(self, date_intervention, priorite='normale'):
        """Calculer majoration selon contexte"""
        self.ensure_one()
        
        majoration = 0.0
        
        # Majoration nuit
        if not self.is_heure_service(date_intervention.hour):
            majoration += self.majoration_nuit
        
        # Majoration week-end
        if date_intervention.weekday() >= 5:  # Samedi/Dimanche
            majoration += self.majoration_weekend
        
        # Majoration urgence
        if priorite in ['urgente', 'critique']:
            majoration += self.majoration_urgence
        
        return majoration
    
    @api.model
    def setup_initial_data(self):
        """Configuration initiale du module"""
        _logger.info("Configuration initiale Services Techniques...")
        
        # Créer configuration pour chaque commune
        communes = self.env['mairie.commune'].search([])
        for commune in communes:
            existing = self.search([('commune_id', '=', commune.id)])
            if not existing:
                self.create_default_configuration(commune.id)
                _logger.info(f"Configuration créée pour {commune.name}")
    
    @api.model
    def cleanup_data(self):
        """Nettoyage données avant désinstallation"""
        _logger.info("Nettoyage données Services Techniques...")
        # Logique de nettoyage si nécessaire
    
    # ===== CONTRAINTES =====
    @api.constrains('heure_debut_service', 'heure_fin_service')
    def _check_heures_service(self):
        """Vérifier cohérence heures service"""
        for config in self:
            if config.heure_debut_service >= config.heure_fin_service:
                raise ValidationError(_("L'heure de fin doit être postérieure à l'heure de début."))
            
            if not (0 <= config.heure_debut_service <= 24) or not (0 <= config.heure_fin_service <= 24):
                raise ValidationError(_("Les heures doivent être comprises entre 0 et 24."))
    
    @api.constrains('periode_hivernage_debut', 'periode_hivernage_fin')
    def _check_periode_hivernage(self):
        """Vérifier période hivernage"""
        for config in self:
            if not (1 <= config.periode_hivernage_debut <= 12) or not (1 <= config.periode_hivernage_fin <= 12):
                raise ValidationError(_("Les mois doivent être compris entre 1 et 12."))
    
    @api.constrains('taux_horaire_chef_equipe', 'taux_horaire_agent_qualifie', 'taux_horaire_agent_standard', 'taux_horaire_apprenti')
    def _check_taux_horaires(self):
        """Vérifier cohérence taux horaires"""
        for config in self:
            if config.taux_horaire_chef_equipe < config.taux_horaire_agent_qualifie:
                raise ValidationError(_("Le taux chef d'équipe doit être supérieur à celui de l'agent qualifié."))
            
            if config.taux_horaire_agent_qualifie < config.taux_horaire_agent_standard:
                raise ValidationError(_("Le taux agent qualifié doit être supérieur à celui de l'agent standard."))
            
            if config.taux_horaire_agent_standard < config.taux_horaire_apprenti:
                raise ValidationError(_("Le taux agent standard doit être supérieur à celui de l'apprenti."))
    
    @api.constrains('delai_critique_heures', 'delai_urgence_heures', 'delai_normale_heures', 'delai_routine_heures')
    def _check_delais_coherence(self):
        """Vérifier cohérence délais"""
        for config in self:
            if not (config.delai_critique_heures < config.delai_urgence_heures < config.delai_normale_heures < config.delai_routine_heures):
                raise ValidationError(_("Les délais doivent être croissants : critique < urgence < normale < routine."))


class StTypeIntervention(models.Model):
    """Types d'interventions prédéfinis"""
    
    _name = 'st.type.intervention'
    _description = 'Type d\'Intervention Technique'
    _order = 'domaine, name'
    
    name = fields.Char(
        'Nom Type Intervention',
        required=True
    )
    
    code = fields.Char(
        'Code',
        required=True
    )
    
    domaine = fields.Selection([
        ('voirie', 'Voirie et Éclairage'),
        ('maintenance', 'Maintenance Infrastructures'),
        ('dechets', 'Gestion Déchets'),
        ('espaces_verts', 'Espaces Verts'),
        ('signalisation', 'Signalisation Urbaine'),
        ('urgence', 'Interventions Urgence'),
        ('assainissement', 'Assainissement'),
        ('batiment', 'Bâtiments Municipaux')
    ], string='Domaine', required=True)
    
    type_intervention = fields.Selection([
        ('preventive', 'Maintenance Préventive'),
        ('curative', 'Maintenance Curative'),
        ('urgence', 'Intervention Urgence'),
        ('amenagement', 'Aménagement'),
        ('controle', 'Contrôle/Inspection')
    ], string='Type', required=True)
    
    duree_estimee = fields.Float(
        'Durée Estimée (heures)',
        default=2.0
    )
    
    cout_moyen = fields.Monetary(
        'Coût Moyen',
        currency_field='currency_id'
    )
    
    materiel_requis = fields.Text(
        'Matériel Requis'
    )
    
    competences_requises = fields.Text(
        'Compétences Requises'
    )
    
    priorite_defaut = fields.Selection([
        ('routine', 'Routine'),
        ('normale', 'Normale'),
        ('importante', 'Importante'),
        ('urgente', 'Urgente'),
        ('critique', 'Critique')
    ], string='Priorité par Défaut', default='normale')
    
    active = fields.Boolean(
        'Actif',
        default=True
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        'Devise',
        default=lambda self: self.env.company.currency_id
    )
    
    _sql_constraints = [
        ('code_unique', 'UNIQUE(code)', 'Le code doit être unique.'),
    ]


class StTypeEquipement(models.Model):
    """Types d'équipements municipaux"""
    
    _name = 'st.type.equipement'
    _description = 'Type d\'Équipement Municipal'
    _order = 'categorie, name'
    
    name = fields.Char(
        'Nom Type Équipement',
        required=True
    )
    
    code = fields.Char(
        'Code',
        required=True
    )
    
    categorie = fields.Selection([
        ('voirie', 'Voirie'),
        ('eclairage', 'Éclairage'),
        ('batiment', 'Bâtiment'),
        ('espaces_verts', 'Espaces Verts'),
        ('assainissement', 'Assainissement'),
        ('signalisation', 'Signalisation'),
        ('vehicule', 'Véhicule'),
        ('informatique', 'Informatique'),
        ('mobilier', 'Mobilier Urbain'),
        ('securite', 'Sécurité')
    ], string='Catégorie', required=True)
    
    description = fields.Text(
        'Description'
    )
    
    duree_vie_moyenne = fields.Integer(
        'Durée Vie Moyenne (années)',
        default=10
    )
    
    cout_maintenance_annuel = fields.Monetary(
        'Coût Maintenance Annuel',
        currency_field='currency_id'
    )
    
    frequence_maintenance = fields.Selection([
        ('mensuelle', 'Mensuelle'),
        ('trimestrielle', 'Trimestrielle'),
        ('semestrielle', 'Semestrielle'),
        ('annuelle', 'Annuelle')
    ], string='Fréquence Maintenance', default='trimestrielle')
    
    active = fields.Boolean(
        'Actif',
        default=True
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        'Devise',
        default=lambda self: self.env.company.currency_id
    )
    
    _sql_constraints = [
        ('code_unique', 'UNIQUE(code)', 'Le code doit être unique.'),
    ]


class StZoneClimatique(models.Model):
    """Zones climatiques du Sénégal"""
    
    _name = 'st.zone.climatique'
    _description = 'Zone Climatique Sénégal'
    
    name = fields.Char(
        'Nom Zone',
        required=True
    )
    
    code = fields.Char(
        'Code',
        required=True
    )
    
    description = fields.Text(
        'Description'
    )
    
    temperature_moyenne = fields.Float(
        'Température Moyenne (°C)'
    )
    
    pluviometrie_annuelle = fields.Float(
        'Pluviométrie Annuelle (mm)'
    )
    
    saison_seche_debut = fields.Integer(
        'Début Saison Sèche (mois)'
    )
    
    saison_seche_fin = fields.Integer(
        'Fin Saison Sèche (mois)'
    )
    
    contraintes_specifiques = fields.Text(
        'Contraintes Spécifiques'
    )
    
    active = fields.Boolean(
        'Actif',
        default=True
    )
    
    _sql_constraints = [
        ('code_unique', 'UNIQUE(code)', 'Le code doit être unique.'),
    ]


class StPrioriteMunicipale(models.Model):
    """Niveaux de priorité municipale"""
    
    _name = 'st.priorite.municipale'
    _description = 'Priorité Municipale'
    _order = 'niveau'
    
    name = fields.Char(
        'Nom Priorité',
        required=True
    )
    
    code = fields.Char(
        'Code',
        required=True
    )
    
    niveau = fields.Integer(
        'Niveau',
        required=True,
        help="Niveau de priorité (1=plus faible, 5=plus élevé)"
    )
    
    delai_max_heures = fields.Integer(
        'Délai Maximum (heures)',
        required=True
    )
    
    couleur = fields.Char(
        'Couleur',
        help="Couleur d'affichage (format hex)"
    )
    
    description = fields.Text(
        'Description'
    )
    
    active = fields.Boolean(
        'Actif',
        default=True
    )
    
    _sql_constraints = [
        ('code_unique', 'UNIQUE(code)', 'Le code doit être unique.'),
        ('niveau_unique', 'UNIQUE(niveau)', 'Le niveau doit être unique.'),
    ]