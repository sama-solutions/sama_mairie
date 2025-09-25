# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import datetime, timedelta
import logging
import json

_logger = logging.getLogger(__name__)

class EnvCapteurIot(models.Model):
    """Capteurs IoT environnementaux"""
    _name = 'env.capteur.iot'
    _description = 'Capteur IoT Environnemental'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'commune_id, type_capteur, name'
    
    # === IDENTIFICATION ===
    name = fields.Char('Nom Capteur', required=True, tracking=True)
    reference = fields.Char('Référence Technique', required=True, size=50)
    numero_serie = fields.Char('Numéro Série', size=100)
    commune_id = fields.Many2one('res.company', 'Commune', required=True, 
                                default=lambda self: self.env.company)
    
    # === TYPE ET FONCTION ===
    type_capteur = fields.Selection([
        ('niveau_dechet', 'Niveau Déchets'),
        ('qualite_air', 'Qualité Air'),
        ('pollution_sonore', 'Pollution Sonore'),
        ('qualite_eau', 'Qualité Eau'),
        ('pollution_sol', 'Pollution Sol'),
        ('meteo', 'Météorologique'),
        ('energie', 'Production Énergie'),
        ('eclairage', 'Éclairage Public'),
        ('trafic', 'Trafic Routier'),
        ('multi_parametres', 'Multi-paramètres')
    ], 'Type Capteur', required=True, tracking=True)
    
    sous_type = fields.Char('Sous-type', help="Précision type capteur")
    
    # === LOCALISATION ===
    coordonnees_gps = fields.Char('Coordonnées GPS', help="Format: latitude,longitude")
    latitude = fields.Float('Latitude', digits=(10,7))
    longitude = fields.Float('Longitude', digits=(10,7))
    altitude = fields.Float('Altitude (m)', digits=(8,2))
    adresse = fields.Char('Adresse')
    zone_couverture = fields.Float('Zone Couverture (m)', digits=(8,2), default=100.0)
    
    # === RELATIONS ===
    station_id = fields.Many2one('env.station.mesure', 'Station Mesure')
    installation_energie_id = fields.Many2one('env.energie', 'Installation Énergie')
    conteneur_id = fields.Many2one('env.conteneur', 'Conteneur')
    
    # === CONFIGURATION TECHNIQUE ===
    marque = fields.Char('Marque')
    modele = fields.Char('Modèle')
    version_firmware = fields.Char('Version Firmware')
    
    protocole_communication = fields.Selection([
        ('mqtt', 'MQTT'),
        ('http', 'HTTP/REST'),
        ('lorawan', 'LoRaWAN'),
        ('sigfox', 'Sigfox'),
        ('nb_iot', 'NB-IoT'),
        ('wifi', 'WiFi'),
        ('bluetooth', 'Bluetooth'),
        ('zigbee', 'ZigBee')
    ], 'Protocole Communication', default='mqtt', required=True)
    
    adresse_ip = fields.Char('Adresse IP')
    port_communication = fields.Integer('Port Communication', default=1883)
    topic_mqtt = fields.Char('Topic MQTT')
    cle_api = fields.Char('Clé API')
    
    # === PARAMÈTRES MESURE ===
    frequence_mesure = fields.Integer('Fréquence Mesure (minutes)', default=5)
    precision_mesure = fields.Float('Précision (%)', digits=(5,2), default=95.0)
    plage_mesure_min = fields.Float('Plage Mesure Min', digits=(10,4))
    plage_mesure_max = fields.Float('Plage Mesure Max', digits=(10,4))
    unite_mesure = fields.Char('Unité Mesure')
    
    # === PARAMÈTRES SPÉCIFIQUES ===
    # Qualité air
    mesure_pm25 = fields.Boolean('Mesure PM2.5')
    mesure_pm10 = fields.Boolean('Mesure PM10')
    mesure_no2 = fields.Boolean('Mesure NO2')
    mesure_o3 = fields.Boolean('Mesure O3')
    mesure_co = fields.Boolean('Mesure CO')
    mesure_so2 = fields.Boolean('Mesure SO2')
    
    # Qualité eau
    mesure_ph = fields.Boolean('Mesure pH')
    mesure_turbidite = fields.Boolean('Mesure Turbidité')
    mesure_conductivite = fields.Boolean('Mesure Conductivité')
    mesure_oxygene = fields.Boolean('Mesure Oxygène Dissous')
    
    # Météo
    mesure_temperature = fields.Boolean('Mesure Température')
    mesure_humidite = fields.Boolean('Mesure Humidité')
    mesure_pression = fields.Boolean('Mesure Pression')
    mesure_vent = fields.Boolean('Mesure Vent')
    mesure_precipitation = fields.Boolean('Mesure Précipitation')
    
    # === ALIMENTATION ===
    type_alimentation = fields.Selection([
        ('secteur', 'Secteur 220V'),
        ('batterie', 'Batterie'),
        ('solaire', 'Solaire'),
        ('hybride', 'Hybride')
    ], 'Type Alimentation', default='batterie')
    
    niveau_batterie = fields.Float('Niveau Batterie (%)', digits=(5,2))
    autonomie_batterie = fields.Integer('Autonomie Batterie (jours)')
    tension_alimentation = fields.Float('Tension Alimentation (V)', digits=(5,2))
    
    # === ÉTAT ET MONITORING ===
    state = fields.Selection([
        ('inactif', 'Inactif'),
        ('actif', 'Actif'),
        ('maintenance', 'Maintenance'),
        ('defaillant', 'Défaillant'),
        ('hors_service', 'Hors Service')
    ], 'État', default='inactif', required=True, tracking=True)
    
    derniere_mesure = fields.Datetime('Dernière Mesure')
    derniere_communication = fields.Datetime('Dernière Communication')
    prochaine_maintenance = fields.Date('Prochaine Maintenance')
    
    # === QUALITÉ SIGNAL ===
    qualite_signal = fields.Float('Qualité Signal (%)', digits=(5,2))
    rssi = fields.Integer('RSSI (dBm)', help="Received Signal Strength Indicator")
    snr = fields.Float('SNR (dB)', digits=(5,2), help="Signal to Noise Ratio")
    
    # === DONNÉES ===
    donnees_ids = fields.One2many('env.donnee.iot', 'capteur_id', 'Données Collectées')
    nb_mesures = fields.Integer('Nombre Mesures', compute='_compute_nb_mesures')
    nb_mesures_24h = fields.Integer('Mesures 24h', compute='_compute_nb_mesures_24h')
    
    # === ALERTES ===
    alertes_actives = fields.Boolean('Alertes Actives', default=True)
    seuil_alerte_batterie = fields.Float('Seuil Alerte Batterie (%)', default=20.0)
    seuil_alerte_signal = fields.Float('Seuil Alerte Signal (%)', default=30.0)
    timeout_communication = fields.Integer('Timeout Communication (minutes)', default=30)
    
    # === MAINTENANCE ===
    date_installation = fields.Date('Date Installation')
    date_derniere_maintenance = fields.Date('Dernière Maintenance')
    duree_vie_estimee = fields.Integer('Durée Vie Estimée (mois)', default=60)
    
    interventions_ids = fields.One2many('st.intervention', 'capteur_id', 'Interventions')
    nb_interventions = fields.Integer('Nombre Interventions', compute='_compute_nb_interventions')
    
    # === COÛTS ===
    cout_acquisition = fields.Monetary('Coût Acquisition', currency_field='currency_id')
    cout_installation = fields.Monetary('Coût Installation', currency_field='currency_id')
    cout_maintenance_annuel = fields.Monetary('Coût Maintenance Annuel', currency_field='currency_id')
    
    # === SYSTÈME ===
    active = fields.Boolean('Actif', default=True)
    currency_id = fields.Many2one('res.currency', default=lambda self: self.env.company.currency_id)
    
    # === CONTRAINTES ===
    _sql_constraints = [
        ('reference_unique', 'UNIQUE(reference)', 
         'La référence technique doit être unique.'),
        ('frequence_positive', 'CHECK(frequence_mesure > 0)', 
         'La fréquence de mesure doit être positive.'),
        ('precision_valide', 'CHECK(precision_mesure > 0 AND precision_mesure <= 100)', 
         'La précision doit être entre 0 et 100%.'),
        ('niveau_batterie_valide', 'CHECK(niveau_batterie >= 0 AND niveau_batterie <= 100)', 
         'Le niveau de batterie doit être entre 0 et 100%.'),
    ]
    
    # === MÉTHODES CALCULÉES ===
    @api.depends('donnees_ids')
    def _compute_nb_mesures(self):
        for record in self:
            record.nb_mesures = len(record.donnees_ids)
    
    @api.depends('donnees_ids.timestamp')
    def _compute_nb_mesures_24h(self):
        for record in self:
            limite_24h = fields.Datetime.now() - timedelta(hours=24)
            mesures_24h = record.donnees_ids.filtered(
                lambda d: d.timestamp >= limite_24h
            )
            record.nb_mesures_24h = len(mesures_24h)
    
    @api.depends('interventions_ids')
    def _compute_nb_interventions(self):
        for record in self:
            record.nb_interventions = len(record.interventions_ids)
    
    # === MÉTHODES ONCHANGE ===
    @api.onchange('coordonnees_gps')
    def _onchange_coordonnees_gps(self):
        if self.coordonnees_gps:
            try:
                coords = self.coordonnees_gps.split(',')
                if len(coords) == 2:
                    self.latitude = float(coords[0].strip())
                    self.longitude = float(coords[1].strip())
            except (ValueError, IndexError):
                pass
    
    @api.onchange('type_capteur')
    def _onchange_type_capteur(self):
        """Configuration automatique selon type capteur"""
        if self.type_capteur == 'qualite_air':
            self.mesure_pm25 = True
            self.mesure_pm10 = True
            self.mesure_no2 = True
            self.unite_mesure = 'µg/m³'
            self.frequence_mesure = 5
        elif self.type_capteur == 'pollution_sonore':
            self.unite_mesure = 'dB'
            self.plage_mesure_min = 30.0
            self.plage_mesure_max = 120.0
            self.frequence_mesure = 1
        elif self.type_capteur == 'niveau_dechet':
            self.unite_mesure = '%'
            self.plage_mesure_min = 0.0
            self.plage_mesure_max = 100.0
            self.frequence_mesure = 60
        elif self.type_capteur == 'meteo':
            self.mesure_temperature = True
            self.mesure_humidite = True
            self.mesure_pression = True
            self.frequence_mesure = 10
    
    # === MÉTHODES MÉTIER ===
    def activer_capteur(self):
        """Activation capteur IoT"""
        self.ensure_one()
        
        if self.state == 'actif':
            raise UserError(_("Le capteur est déjà actif."))
        
        # Vérification configuration
        if not self.coordonnees_gps:
            raise UserError(_("Les coordonnées GPS doivent être définies."))
        
        if not self.protocole_communication:
            raise UserError(_("Le protocole de communication doit être défini."))
        
        self.write({
            'state': 'actif',
            'derniere_communication': fields.Datetime.now()
        })
        
        # Test communication initial
        self.tester_communication()
        
        self.message_post(
            body=f"Capteur activé - Type: {self.type_capteur}",
            message_type='notification'
        )
    
    def desactiver_capteur(self):
        """Désactivation capteur IoT"""
        self.ensure_one()
        
        self.write({
            'state': 'inactif',
            'derniere_communication': False
        })
        
        self.message_post(
            body="Capteur désactivé",
            message_type='notification'
        )
    
    def tester_communication(self):
        """Test communication capteur"""
        self.ensure_one()
        
        try:
            # Simulation test communication
            if self.protocole_communication == 'mqtt':
                resultat = self._tester_mqtt()
            elif self.protocole_communication == 'http':
                resultat = self._tester_http()
            else:
                resultat = {'success': True, 'message': 'Test simulé réussi'}
            
            if resultat['success']:
                self.write({
                    'derniere_communication': fields.Datetime.now(),
                    'qualite_signal': 85.0
                })
                
                return {
                    'type': 'ir.actions.client',
                    'tag': 'display_notification',
                    'params': {
                        'title': _('Test Communication'),
                        'message': _('Communication réussie avec le capteur.'),
                        'type': 'success',
                        'sticky': False,
                    }
                }
            else:
                self.state = 'defaillant'
                raise UserError(_("Échec communication: %s") % resultat['message'])
                
        except Exception as e:
            self.state = 'defaillant'
            raise UserError(_("Erreur test communication: %s") % str(e))
    
    def _tester_mqtt(self):
        """Test communication MQTT"""
        # Implémentation test MQTT
        return {'success': True, 'message': 'MQTT OK'}
    
    def _tester_http(self):
        """Test communication HTTP"""
        # Implémentation test HTTP
        return {'success': True, 'message': 'HTTP OK'}
    
    def collecter_donnees(self, donnees_brutes):
        """Collecte données capteur"""
        self.ensure_one()
        
        try:
            # Validation données
            donnees_validees = self._valider_donnees(donnees_brutes)
            
            # Création enregistrement données
            for donnee in donnees_validees:
                self.env['env.donnee.iot'].create({
                    'capteur_id': self.id,
                    'timestamp': donnee.get('timestamp', fields.Datetime.now()),
                    'valeur': donnee['valeur'],
                    'unite': donnee.get('unite', self.unite_mesure),
                    'qualite_signal': donnee.get('qualite_signal', self.qualite_signal),
                    'donnees_brutes': json.dumps(donnee)
                })
            
            # Mise à jour statut capteur
            self.write({
                'derniere_mesure': fields.Datetime.now(),
                'derniere_communication': fields.Datetime.now()
            })
            
            # Vérification alertes
            self._verifier_alertes(donnees_validees)
            
            return len(donnees_validees)
            
        except Exception as e:
            _logger.error(f"Erreur collecte données capteur {self.reference}: {e}")
            self.state = 'defaillant'
            raise
    
    def _valider_donnees(self, donnees_brutes):
        """Validation données capteur"""
        donnees_validees = []
        
        for donnee in donnees_brutes:
            valeur = donnee.get('valeur')
            
            # Validation plage mesure
            if (self.plage_mesure_min and valeur < self.plage_mesure_min) or \
               (self.plage_mesure_max and valeur > self.plage_mesure_max):
                _logger.warning(f"Valeur hors plage capteur {self.reference}: {valeur}")
                continue
            
            # Validation cohérence temporelle
            timestamp = donnee.get('timestamp')
            if timestamp and timestamp > fields.Datetime.now():
                _logger.warning(f"Timestamp futur capteur {self.reference}: {timestamp}")
                continue
            
            donnees_validees.append(donnee)
        
        return donnees_validees
    
    def _verifier_alertes(self, donnees):
        """Vérification alertes capteur"""
        # Alerte batterie faible
        if (self.niveau_batterie and 
            self.niveau_batterie <= self.seuil_alerte_batterie):
            self._generer_alerte_batterie()
        
        # Alerte signal faible
        if (self.qualite_signal and 
            self.qualite_signal <= self.seuil_alerte_signal):
            self._generer_alerte_signal()
        
        # Alerte timeout communication
        if self.derniere_communication:
            delai = (fields.Datetime.now() - self.derniere_communication).total_seconds() / 60
            if delai > self.timeout_communication:
                self._generer_alerte_timeout()
    
    def _generer_alerte_batterie(self):
        """Génération alerte batterie faible"""
        self.message_post(
            body=f"⚠️ ALERTE: Batterie faible ({self.niveau_batterie:.1f}%)",
            message_type='notification'
        )
        
        # Création intervention maintenance
        self._creer_intervention_maintenance('Remplacement batterie capteur')
    
    def _generer_alerte_signal(self):
        """Génération alerte signal faible"""
        self.message_post(
            body=f"⚠️ ALERTE: Signal faible ({self.qualite_signal:.1f}%)",
            message_type='notification'
        )
    
    def _generer_alerte_timeout(self):
        """Génération alerte timeout communication"""
        self.state = 'defaillant'
        self.message_post(
            body="🚨 ALERTE: Perte communication capteur",
            message_type='notification'
        )
        
        # Création intervention urgente
        self._creer_intervention_maintenance('Vérification communication capteur', urgente=True)
    
    def _creer_intervention_maintenance(self, description, urgente=False):
        """Création intervention maintenance capteur"""
        intervention = self.env['st.intervention'].create({
            'name': f'Maintenance capteur {self.type_capteur} - {self.name}',
            'commune_id': self.commune_id.id,
            'domaine_technique': 'iot',
            'type_intervention': 'urgente' if urgente else 'curative',
            'description': description,
            'coordonnees_gps': self.coordonnees_gps,
            'priority': '2' if urgente else '1',
            'capteur_id': self.id
        })
        
        return intervention
    
    def calibrer_capteur(self):
        """Calibrage capteur"""
        self.ensure_one()
        
        if self.state != 'actif':
            raise UserError(_("Le capteur doit être actif pour être calibré."))
        
        # Procédure calibrage (à implémenter selon type capteur)
        self.write({
            'state': 'maintenance',
            'date_derniere_maintenance': fields.Date.today()
        })
        
        # Simulation calibrage
        self.write({
            'state': 'actif',
            'precision_mesure': 95.0
        })
        
        self.message_post(
            body="Calibrage capteur effectué",
            message_type='notification'
        )
    
    def generer_rapport_performance(self):
        """Génération rapport performance capteur"""
        self.ensure_one()
        
        # Calcul métriques performance
        if self.donnees_ids:
            nb_mesures_attendues = (24 * 60) / self.frequence_mesure  # Mesures/jour
            taux_disponibilite = (self.nb_mesures_24h / nb_mesures_attendues) * 100
        else:
            taux_disponibilite = 0.0
        
        rapport = {
            'capteur': self.name,
            'type': self.type_capteur,
            'etat': self.state,
            'nb_mesures_24h': self.nb_mesures_24h,
            'taux_disponibilite': taux_disponibilite,
            'niveau_batterie': self.niveau_batterie,
            'qualite_signal': self.qualite_signal,
            'derniere_mesure': self.derniere_mesure,
            'nb_interventions': self.nb_interventions
        }
        
        return rapport
    
    @api.model
    def cron_monitoring_capteurs(self):
        """Cron monitoring capteurs IoT"""
        capteurs_actifs = self.search([('state', '=', 'actif')])
        
        for capteur in capteurs_actifs:
            # Vérification timeout communication
            if capteur.derniere_communication:
                delai = (fields.Datetime.now() - capteur.derniere_communication).total_seconds() / 60
                if delai > capteur.timeout_communication:
                    capteur._generer_alerte_timeout()
            
            # Vérification batterie
            if (capteur.niveau_batterie and 
                capteur.niveau_batterie <= capteur.seuil_alerte_batterie):
                capteur._generer_alerte_batterie()
        
        _logger.info(f"Monitoring capteurs: {len(capteurs_actifs)} capteurs vérifiés")
    
    @api.model
    def cron_maintenance_preventive(self):
        """Cron maintenance préventive capteurs"""
        capteurs_maintenance = self.search([
            ('state', '=', 'actif'),
            ('prochaine_maintenance', '<=', fields.Date.today())
        ])
        
        for capteur in capteurs_maintenance:
            capteur._creer_intervention_maintenance('Maintenance préventive programmée')
        
        _logger.info(f"Maintenance préventive: {len(capteurs_maintenance)} interventions créées")


class EnvDonneeIot(models.Model):
    """Données collectées capteurs IoT"""
    _name = 'env.donnee.iot'
    _description = 'Donnée IoT Environnementale'
    _order = 'timestamp desc'
    
    # === IDENTIFICATION ===
    capteur_id = fields.Many2one('env.capteur.iot', 'Capteur', required=True, ondelete='cascade')
    timestamp = fields.Datetime('Timestamp', required=True, index=True)
    
    # === DONNÉES ===
    valeur = fields.Float('Valeur', digits=(12,6), required=True)
    unite = fields.Char('Unité')
    
    # === QUALITÉ ===
    qualite_signal = fields.Float('Qualité Signal (%)', digits=(5,2))
    donnees_brutes = fields.Text('Données Brutes JSON')
    validee = fields.Boolean('Validée', default=True)
    
    # === MÉTADONNÉES ===
    date_creation = fields.Datetime('Date Création', default=fields.Datetime.now, readonly=True)
    
    # === CONTRAINTES ===
    _sql_constraints = [
        ('timestamp_capteur_unique', 'UNIQUE(capteur_id, timestamp)', 
         'Une seule mesure par capteur et timestamp.'),
    ]
    
    def valider_donnee(self):
        """Validation manuelle donnée"""
        self.validee = True
    
    def invalider_donnee(self):
        """Invalidation donnée"""
        self.validee = False


class EnvReseauIot(models.Model):
    """Réseau IoT environnemental"""
    _name = 'env.reseau.iot'
    _description = 'Réseau IoT Environnemental'
    
    # === IDENTIFICATION ===
    name = fields.Char('Nom Réseau', required=True)
    commune_id = fields.Many2one('res.company', 'Commune', required=True)
    
    # === CONFIGURATION ===
    type_reseau = fields.Selection([
        ('lorawan', 'LoRaWAN'),
        ('sigfox', 'Sigfox'),
        ('nb_iot', 'NB-IoT'),
        ('wifi', 'WiFi Municipal'),
        ('hybride', 'Hybride')
    ], 'Type Réseau', required=True)
    
    # === COUVERTURE ===
    zone_couverture = fields.Text('Zone Couverture')
    nb_gateways = fields.Integer('Nombre Gateways')
    
    # === CAPTEURS ===
    capteurs_ids = fields.One2many('env.capteur.iot', 'reseau_id', 'Capteurs')
    nb_capteurs = fields.Integer('Nombre Capteurs', compute='_compute_nb_capteurs')
    
    # === PERFORMANCE ===
    disponibilite = fields.Float('Disponibilité (%)', digits=(5,2))
    debit_moyen = fields.Float('Débit Moyen (kbps)', digits=(8,2))
    
    @api.depends('capteurs_ids')
    def _compute_nb_capteurs(self):
        for record in self:
            record.nb_capteurs = len(record.capteurs_ids)