# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
import logging

_logger = logging.getLogger(__name__)

class EnvStIntegration(models.Model):
    """Intégration Services Techniques"""
    _name = 'env.st.integration'
    _description = 'Intégration Services Techniques Environnement'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    
    # === IDENTIFICATION ===
    name = fields.Char('Nom Intégration', required=True)
    commune_id = fields.Many2one('res.company', 'Commune', required=True)
    
    # === SYNCHRONISATION ===
    sync_espaces_verts = fields.Boolean('Sync Espaces Verts', default=True)
    sync_collecte_dechets = fields.Boolean('Sync Collecte Déchets', default=True)
    sync_eclairage = fields.Boolean('Sync Éclairage', default=True)
    sync_interventions = fields.Boolean('Sync Interventions', default=True)
    
    # === STATUT ===
    derniere_sync = fields.Datetime('Dernière Synchronisation')
    nb_erreurs_sync = fields.Integer('Erreurs Synchronisation')
    
    def synchroniser_espaces_verts(self):
        """Synchronisation bidirectionnelle espaces verts ST ↔ Biodiversité"""
        try:
            # ST → Environnement
            espaces_st = self.env['st.espace.vert'].search([
                ('commune_id', '=', self.commune_id.id)
            ])
            
            for espace in espaces_st:
                biodiversite = self.env['env.biodiversite'].search([
                    ('espace_vert_id', '=', espace.id)
                ], limit=1)
                
                if not biodiversite:
                    # Création site biodiversité
                    self.env['env.biodiversite'].create({
                        'name': espace.name,
                        'commune_id': self.commune_id.id,
                        'espace_vert_id': espace.id,
                        'coordonnees_gps': espace.coordonnees_gps,
                        'surface_totale': espace.surface,
                        'type_espace': 'parc' if 'parc' in espace.name.lower() else 'jardin'
                    })
            
            # Environnement → ST
            biodiversites = self.env['env.biodiversite'].search([
                ('commune_id', '=', self.commune_id.id),
                ('espace_vert_id', '=', False)
            ])
            
            for bio in biodiversites:
                if bio.coordonnees_gps:
                    # Création espace vert ST
                    espace_st = self.env['st.espace.vert'].create({
                        'name': bio.name,
                        'commune_id': self.commune_id.id,
                        'coordonnees_gps': bio.coordonnees_gps,
                        'surface': bio.surface_totale,
                        'type_espace': bio.type_espace
                    })
                    bio.espace_vert_id = espace_st.id
            
            self.derniere_sync = fields.Datetime.now()
            _logger.info("Synchronisation espaces verts réussie")
            
        except Exception as e:
            self.nb_erreurs_sync += 1
            _logger.error(f"Erreur synchronisation espaces verts: {e}")
            raise UserError(_("Erreur synchronisation: %s") % str(e))


# Extension modèles Services Techniques
class StEspaceVert(models.Model):
    _inherit = 'st.espace.vert'
    
    # Champs environnementaux
    biodiversite_id = fields.Many2one('env.biodiversite', 'Site Biodiversité')
    indice_ecologique = fields.Float('Indice Écologique', related='biodiversite_id.indice_biodiversite')
    services_ecosystemiques = fields.Text('Services Écosystémiques', 
                                         related='biodiversite_id.valeur_economique_services')


class StIntervention(models.Model):
    _inherit = 'st.intervention'
    
    # Relations environnementales
    pollution_id = fields.Many2one('env.pollution', 'Pollution Liée')
    capteur_id = fields.Many2one('env.capteur.iot', 'Capteur IoT')
    installation_energie_id = fields.Many2one('env.energie', 'Installation Énergie')
    
    # Type intervention environnementale
    domaine_environnemental = fields.Selection([
        ('dechets', 'Gestion Déchets'),
        ('pollution', 'Dépollution'),
        ('biodiversite', 'Biodiversité'),
        ('energie', 'Énergie'),
        ('iot', 'Maintenance IoT')
    ], 'Domaine Environnemental')


class StPointLumineux(models.Model):
    _inherit = 'st.point.lumineux'
    
    # Intégration énergie
    installation_energie_id = fields.Many2one('env.energie', 'Installation Énergie')
    consommation_kwh = fields.Float('Consommation (kWh)', digits=(8,2))
    type_ampoule = fields.Selection([
        ('led', 'LED'),
        ('sodium', 'Sodium'),
        ('mercure', 'Mercure'),
        ('halogene', 'Halogène')
    ], 'Type Ampoule', default='led')


class StZoneCollecte(models.Model):
    _inherit = 'st.zone.collecte'
    
    # Relations déchets
    gestion_dechets_ids = fields.One2many('env.gestion.dechets', 'zone_collecte_id', 'Gestion Déchets')
    conteneurs_ids = fields.One2many('env.conteneur', 'zone_id', 'Conteneurs')
    
    # Statistiques
    tonnage_moyen_mensuel = fields.Float('Tonnage Moyen Mensuel (kg)', 
                                        compute='_compute_tonnage_moyen')
    taux_remplissage_moyen = fields.Float('Taux Remplissage Moyen (%)', 
                                         compute='_compute_taux_remplissage')
    
    @api.depends('gestion_dechets_ids.tonnage_collecte')
    def _compute_tonnage_moyen(self):
        for record in self:
            if record.gestion_dechets_ids:
                record.tonnage_moyen_mensuel = sum(record.gestion_dechets_ids.mapped('tonnage_collecte')) / 12
            else:
                record.tonnage_moyen_mensuel = 0.0
    
    @api.depends('conteneurs_ids.niveau_actuel')
    def _compute_taux_remplissage(self):
        for record in self:
            if record.conteneurs_ids:
                record.taux_remplissage_moyen = sum(record.conteneurs_ids.mapped('niveau_actuel')) / len(record.conteneurs_ids)
            else:
                record.taux_remplissage_moyen = 0.0