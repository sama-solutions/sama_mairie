# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
import logging

_logger = logging.getLogger(__name__)

class EnvConfiguration(models.Model):
    """Configuration système environnemental municipal"""
    _name = 'env.configuration'
    _description = 'Configuration Environnement Municipal'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'commune_id, name'
    
    # === IDENTIFICATION ===
    name = fields.Char('Nom Configuration', required=True, tracking=True)
    commune_id = fields.Many2one('res.company', 'Commune', required=True, 
                                default=lambda self: self.env.company)
    active = fields.Boolean('Actif', default=True, tracking=True)
    
    # === CONFIGURATION GÉNÉRALE ===
    timezone = fields.Selection([
        ('Africa/Dakar', 'Dakar (GMT+0)'),
        ('UTC', 'UTC (GMT+0)')
    ], 'Fuseau Horaire', default='Africa/Dakar', required=True)
    
    langue_principale = fields.Selection([
        ('fr_FR', 'Français'),
        ('wo_SN', 'Wolof'),
        ('en_US', 'Anglais')
    ], 'Langue Principale', default='fr_FR', required=True)
    
    langues_secondaires = fields.Selection([
        ('wo_SN', 'Wolof'),
        ('en_US', 'Anglais'),
        ('ar_SA', 'Arabe')
    ], 'Langues Secondaires')
    
    # === CONFIGURATION POLLUTION ===
    seuil_alerte_pm25 = fields.Float('Seuil Alerte PM2.5 (µg/m³)', 
                                     default=25.0, digits=(8,2),
                                     help="Norme OMS: 15 µg/m³, Sénégal: 25 µg/m³")
    
    seuil_urgence_pm25 = fields.Float('Seuil Urgence PM2.5 (µg/m³)', 
                                      default=50.0, digits=(8,2))
    
    seuil_alerte_pm10 = fields.Float('Seuil Alerte PM10 (µg/m³)', 
                                     default=50.0, digits=(8,2),
                                     help="Norme OMS: 45 µg/m³, Sénégal: 50 µg/m³")
    
    seuil_urgence_pm10 = fields.Float('Seuil Urgence PM10 (µg/m³)', 
                                      default=100.0, digits=(8,2))
    
    seuil_alerte_no2 = fields.Float('Seuil Alerte NO2 (µg/m³)', 
                                    default=40.0, digits=(8,2),
                                    help="Norme OMS: 25 µg/m³, UE: 40 µg/m³")
    
    seuil_alerte_o3 = fields.Float('Seuil Alerte O3 (µg/m³)', 
                                   default=120.0, digits=(8,2),
                                   help="Norme UE: 120 µg/m³")
    
    seuil_alerte_bruit = fields.Float('Seuil Alerte Bruit (dB)', 
                                     default=55.0, digits=(5,1),
                                     help="Norme OMS jour: 55 dB, nuit: 40 dB")
    
    # === CONFIGURATION DÉCHETS ===
    objectif_recyclage = fields.Float('Objectif Taux Recyclage (%)', 
                                     default=40.0, digits=(5,2),
                                     help="Objectif municipal recyclage")
    
    seuil_alerte_conteneur = fields.Float('Seuil Alerte Conteneur (%)', 
                                         default=80.0, digits=(5,2),
                                         help="Niveau remplissage déclenchant collecte")
    
    frequence_collecte_defaut = fields.Selection([
        ('quotidienne', 'Quotidienne'),
        ('bi_hebdomadaire', 'Bi-hebdomadaire'),
        ('hebdomadaire', 'Hebdomadaire'),
        ('bi_mensuelle', 'Bi-mensuelle')
    ], 'Fréquence Collecte Défaut', default='hebdomadaire')
    
    # === CONFIGURATION ÉNERGIE ===
    objectif_reduction_co2 = fields.Float('Objectif Réduction CO2 (%)', 
                                         default=30.0, digits=(5,2),
                                         help="Objectif réduction émissions municipales")
    
    objectif_energies_renouvelables = fields.Float('Objectif Énergies Renouvelables (%)', 
                                                   default=30.0, digits=(5,2),
                                                   help="Part énergies renouvelables bâtiments municipaux")
    
    prix_kwh_senelec = fields.Float('Prix kWh SENELEC (FCFA)', 
                                   default=125.0, digits=(8,2),
                                   help="Prix électricité SENELEC")
    
    # === CONFIGURATION IOT ===
    frequence_mesure_iot = fields.Integer('Fréquence Mesure IoT (minutes)', 
                                         default=5,
                                         help="Intervalle collecte données capteurs")
    
    timeout_capteur = fields.Integer('Timeout Capteur (minutes)', 
                                    default=30,
                                    help="Délai avant alerte capteur inactif")
    
    protocole_iot_defaut = fields.Selection([
        ('mqtt', 'MQTT'),
        ('http', 'HTTP/REST'),
        ('lorawan', 'LoRaWAN'),
        ('sigfox', 'Sigfox')
    ], 'Protocole IoT Défaut', default='mqtt')
    
    # === CONFIGURATION NOTIFICATIONS ===
    notifications_sms = fields.Boolean('Notifications SMS', default=True)
    notifications_email = fields.Boolean('Notifications Email', default=True)
    notifications_push = fields.Boolean('Notifications Push', default=True)
    
    delai_escalade_alerte = fields.Integer('Délai Escalade Alerte (minutes)', 
                                          default=60,
                                          help="Délai avant escalade alerte non traitée")
    
    # === CONFIGURATION REPORTING ===
    frequence_rapport_pollution = fields.Selection([
        ('quotidien', 'Quotidien'),
        ('hebdomadaire', 'Hebdomadaire'),
        ('mensuel', 'Mensuel')
    ], 'Fréquence Rapport Pollution', default='hebdomadaire')
    
    frequence_rapport_dechets = fields.Selection([
        ('hebdomadaire', 'Hebdomadaire'),
        ('mensuel', 'Mensuel'),
        ('trimestriel', 'Trimestriel')
    ], 'Fréquence Rapport Déchets', default='mensuel')
    
    # === CONFIGURATION GÉOGRAPHIQUE ===
    coordonnees_centre_ville = fields.Char('Coordonnées Centre Ville',
                                          help="Format: latitude,longitude")
    
    rayon_surveillance_km = fields.Float('Rayon Surveillance (km)', 
                                        default=10.0, digits=(8,2),
                                        help="Rayon surveillance environnementale")
    
    # === MÉTADONNÉES ===
    date_creation = fields.Datetime('Date Création', default=fields.Datetime.now, readonly=True)
    date_modification = fields.Datetime('Dernière Modification', readonly=True)
    utilisateur_creation = fields.Many2one('res.users', 'Créé par', 
                                          default=lambda self: self.env.user, readonly=True)
    utilisateur_modification = fields.Many2one('res.users', 'Modifié par', readonly=True)
    
    # === CONTRAINTES ===
    _sql_constraints = [
        ('unique_commune', 'UNIQUE(commune_id)', 
         'Une seule configuration par commune autorisée.'),
        ('seuil_pm25_positif', 'CHECK(seuil_alerte_pm25 > 0)', 
         'Le seuil PM2.5 doit être positif.'),
        ('seuil_pm10_positif', 'CHECK(seuil_alerte_pm10 > 0)', 
         'Le seuil PM10 doit être positif.'),
        ('objectif_recyclage_valide', 'CHECK(objectif_recyclage >= 0 AND objectif_recyclage <= 100)', 
         'L\'objectif recyclage doit être entre 0 et 100%.'),
        ('rayon_surveillance_positif', 'CHECK(rayon_surveillance_km > 0)', 
         'Le rayon de surveillance doit être positif.'),
    ]
    
    # === MÉTHODES ===
    @api.model
    def create(self, vals):
        """Création avec validation"""
        result = super().create(vals)
        result._valider_configuration()
        return result
    
    def write(self, vals):
        """Modification avec validation"""
        vals['date_modification'] = fields.Datetime.now()
        vals['utilisateur_modification'] = self.env.user.id
        result = super().write(vals)
        self._valider_configuration()
        return result
    
    def _valider_configuration(self):
        """Validation configuration environnementale"""
        for record in self:
            # Validation seuils pollution
            if record.seuil_urgence_pm25 <= record.seuil_alerte_pm25:
                raise ValidationError(_("Le seuil d'urgence PM2.5 doit être supérieur au seuil d'alerte."))
            
            if record.seuil_urgence_pm10 <= record.seuil_alerte_pm10:
                raise ValidationError(_("Le seuil d'urgence PM10 doit être supérieur au seuil d'alerte."))
            
            # Validation coordonnées
            if record.coordonnees_centre_ville:
                try:
                    coords = record.coordonnees_centre_ville.split(',')
                    if len(coords) != 2:
                        raise ValueError()
                    lat, lon = float(coords[0].strip()), float(coords[1].strip())
                    # Validation coordonnées Sénégal approximatives
                    if not (12.0 <= lat <= 16.5 and -17.5 <= lon <= -11.0):
                        raise ValidationError(_("Les coordonnées doivent être au Sénégal."))
                except (ValueError, IndexError):
                    raise ValidationError(_("Format coordonnées invalide. Utilisez: latitude,longitude"))
    
    @api.model
    def get_configuration(self, commune_id=None):
        """Récupération configuration commune"""
        if not commune_id:
            commune_id = self.env.company.id
        
        config = self.search([('commune_id', '=', commune_id)], limit=1)
        if not config:
            # Création configuration par défaut
            config = self.create({
                'name': f'Configuration {self.env.company.name}',
                'commune_id': commune_id
            })
        return config
    
    def get_seuil_pollution(self, type_pollution, niveau='alerte'):
        """Récupération seuil pollution"""
        self.ensure_one()
        seuil_map = {
            'pm25': {
                'alerte': self.seuil_alerte_pm25,
                'urgence': self.seuil_urgence_pm25
            },
            'pm10': {
                'alerte': self.seuil_alerte_pm10,
                'urgence': self.seuil_urgence_pm10
            },
            'no2': {
                'alerte': self.seuil_alerte_no2,
                'urgence': self.seuil_alerte_no2 * 2
            },
            'o3': {
                'alerte': self.seuil_alerte_o3,
                'urgence': self.seuil_alerte_o3 * 1.5
            },
            'bruit': {
                'alerte': self.seuil_alerte_bruit,
                'urgence': self.seuil_alerte_bruit + 10
            }
        }
        return seuil_map.get(type_pollution, {}).get(niveau, 0.0)
    
    def action_test_configuration(self):
        """Test configuration système"""
        self.ensure_one()
        try:
            # Test validation
            self._valider_configuration()
            
            # Test coordonnées si définies
            if self.coordonnees_centre_ville:
                coords = self.coordonnees_centre_ville.split(',')
                lat, lon = float(coords[0].strip()), float(coords[1].strip())
                _logger.info(f"Configuration testée avec succès - Coordonnées: {lat}, {lon}")
            
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Test Configuration'),
                    'message': _('Configuration validée avec succès.'),
                    'type': 'success',
                    'sticky': False,
                }
            }
        except Exception as e:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Erreur Configuration'),
                    'message': str(e),
                    'type': 'danger',
                    'sticky': True,
                }
            }
    
    def action_reset_defauts(self):
        """Réinitialisation valeurs par défaut"""
        self.ensure_one()
        defaults = {
            'seuil_alerte_pm25': 25.0,
            'seuil_urgence_pm25': 50.0,
            'seuil_alerte_pm10': 50.0,
            'seuil_urgence_pm10': 100.0,
            'seuil_alerte_no2': 40.0,
            'seuil_alerte_o3': 120.0,
            'seuil_alerte_bruit': 55.0,
            'objectif_recyclage': 40.0,
            'seuil_alerte_conteneur': 80.0,
            'objectif_reduction_co2': 30.0,
            'objectif_energies_renouvelables': 30.0,
            'prix_kwh_senelec': 125.0,
            'frequence_mesure_iot': 5,
            'timeout_capteur': 30,
        }
        self.write(defaults)
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Réinitialisation'),
                'message': _('Configuration réinitialisée aux valeurs par défaut.'),
                'type': 'info',
                'sticky': False,
            }
        }