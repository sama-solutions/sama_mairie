# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
import logging
import json

_logger = logging.getLogger(__name__)

class EnvCartographie(models.Model):
    """Cartographie SIG environnementale"""
    _name = 'env.cartographie'
    _description = 'Cartographie SIG Environnementale'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'commune_id, name'
    
    # === IDENTIFICATION ===
    name = fields.Char('Nom Carte', required=True, tracking=True)
    commune_id = fields.Many2one('res.company', 'Commune', required=True, 
                                default=lambda self: self.env.company)
    
    # === TYPE CARTOGRAPHIE ===
    type_carte = fields.Selection([
        ('pollution_air', 'Pollution Atmosphérique'),
        ('pollution_bruit', 'Pollution Sonore'),
        ('biodiversite', 'Biodiversité'),
        ('dechets', 'Gestion Déchets'),
        ('energie', 'Installations Énergie'),
        ('capteurs', 'Réseau Capteurs'),
        ('risques', 'Risques Environnementaux'),
        ('composite', 'Carte Composite')
    ], 'Type Carte', required=True, tracking=True)
    
    # === DONNÉES GÉOGRAPHIQUES ===
    emprise_geographique = fields.Text('Emprise Géographique (GeoJSON)')
    centre_latitude = fields.Float('Centre Latitude', digits=(10,7))
    centre_longitude = fields.Float('Centre Longitude', digits=(10,7))
    zoom_defaut = fields.Integer('Zoom Défaut', default=12)
    
    # === COUCHES CARTOGRAPHIQUES ===
    couches_ids = fields.One2many('env.couche.cartographique', 'carte_id', 'Couches')
    nb_couches = fields.Integer('Nombre Couches', compute='_compute_nb_couches')
    
    # === STYLE ET RENDU ===
    style_json = fields.Text('Style JSON')
    legende = fields.Text('Légende')
    couleurs_palette = fields.Char('Palette Couleurs', default='#00ff00,#ffff00,#ff8000,#ff0000')
    
    # === DONNÉES TEMPS RÉEL ===
    temps_reel = fields.Boolean('Temps Réel', default=False)
    frequence_maj = fields.Integer('Fréquence MAJ (minutes)', default=15)
    derniere_maj = fields.Datetime('Dernière MAJ')
    
    # === ACCÈS ET PARTAGE ===
    public = fields.Boolean('Public', default=True)
    url_partage = fields.Char('URL Partage', compute='_compute_url_partage')
    
    # === SYSTÈME ===
    active = fields.Boolean('Actif', default=True)
    
    @api.depends('couches_ids')
    def _compute_nb_couches(self):
        for record in self:
            record.nb_couches = len(record.couches_ids)
    
    @api.depends('id', 'public')
    def _compute_url_partage(self):
        for record in self:
            if record.id and record.public:
                base_url = self.env['ir.config_parameter'].sudo().get_param('web.base.url')
                record.url_partage = f"{base_url}/env/carte/{record.id}"
            else:
                record.url_partage = False
    
    def generer_carte_pollution(self):
        """Génération carte pollution temps réel"""
        self.ensure_one()
        
        # Récupération données pollution récentes
        pollutions = self.env['env.pollution'].search([
            ('commune_id', '=', self.commune_id.id),
            ('date_mesure', '>=', fields.Datetime.now() - timedelta(hours=24)),
            ('latitude', '!=', False),
            ('longitude', '!=', False)
        ])
        
        # Génération GeoJSON
        features = []
        for pollution in pollutions:
            feature = {
                "type": "Feature",
                "geometry": {
                    "type": "Point",
                    "coordinates": [pollution.longitude, pollution.latitude]
                },
                "properties": {
                    "type_pollution": pollution.type_pollution,
                    "valeur": pollution.valeur_mesuree,
                    "unite": pollution.unite_mesure,
                    "indice": pollution.indice_numerique,
                    "niveau_alerte": pollution.niveau_alerte,
                    "date_mesure": pollution.date_mesure.isoformat()
                }
            }
            features.append(feature)
        
        geojson = {
            "type": "FeatureCollection",
            "features": features
        }
        
        # Mise à jour carte
        self.write({
            'emprise_geographique': json.dumps(geojson),
            'derniere_maj': fields.Datetime.now()
        })
        
        return geojson


class EnvCoucheCartographique(models.Model):
    """Couches cartographiques"""
    _name = 'env.couche.cartographique'
    _description = 'Couche Cartographique'
    _order = 'carte_id, ordre'
    
    # === IDENTIFICATION ===
    name = fields.Char('Nom Couche', required=True)
    carte_id = fields.Many2one('env.cartographie', 'Carte', required=True, ondelete='cascade')
    ordre = fields.Integer('Ordre', default=10)
    
    # === TYPE COUCHE ===
    type_couche = fields.Selection([
        ('points', 'Points'),
        ('lignes', 'Lignes'),
        ('polygones', 'Polygones'),
        ('raster', 'Raster'),
        ('heatmap', 'Carte de Chaleur')
    ], 'Type Couche', required=True)
    
    # === DONNÉES ===
    source_donnees = fields.Selection([
        ('pollution', 'Données Pollution'),
        ('capteurs', 'Capteurs IoT'),
        ('biodiversite', 'Sites Biodiversité'),
        ('dechets', 'Points Collecte'),
        ('energie', 'Installations Énergie')
    ], 'Source Données', required=True)
    
    donnees_geojson = fields.Text('Données GeoJSON')
    
    # === STYLE ===
    couleur = fields.Char('Couleur', default='#0000ff')
    opacite = fields.Float('Opacité', default=0.7, digits=(3,2))
    taille = fields.Integer('Taille', default=5)
    
    # === VISIBILITÉ ===
    visible = fields.Boolean('Visible', default=True)
    zoom_min = fields.Integer('Zoom Min', default=1)
    zoom_max = fields.Integer('Zoom Max', default=20)