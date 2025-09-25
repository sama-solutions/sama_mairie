# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import datetime, timedelta
import logging

_logger = logging.getLogger(__name__)

class EnvEnergie(models.Model):
    """Transition énergétique municipale"""
    _name = 'env.energie'
    _description = 'Transition Énergétique Municipale'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'commune_id, name'
    
    # === IDENTIFICATION ===
    name = fields.Char('Nom Installation', required=True, tracking=True)
    code = fields.Char('Code Installation', size=20)
    commune_id = fields.Many2one('res.company', 'Commune', required=True, 
                                default=lambda self: self.env.company, tracking=True)
    batiment_id = fields.Many2one('env.batiment.municipal', 'Bâtiment Municipal')
    
    # === LOCALISATION ===
    coordonnees_gps = fields.Char('Coordonnées GPS', help="Format: latitude,longitude")
    latitude = fields.Float('Latitude', digits=(10,7))
    longitude = fields.Float('Longitude', digits=(10,7))
    adresse = fields.Char('Adresse')
    
    # === TYPE ÉNERGIE ===
    type_energie = fields.Selection([
        ('solaire_pv', 'Solaire Photovoltaïque'),
        ('solaire_thermique', 'Solaire Thermique'),
        ('eolien', 'Éolien'),
        ('biomasse', 'Biomasse'),
        ('hydraulique', 'Hydraulique'),
        ('geothermie', 'Géothermie'),
        ('biogaz', 'Biogaz'),
        ('hybride', 'Système Hybride')
    ], 'Type Énergie', required=True, tracking=True)
    
    sous_type = fields.Char('Sous-type', help="Précision technologie")
    
    # === CARACTÉRISTIQUES TECHNIQUES ===
    puissance_installee = fields.Float('Puissance Installée (kW)', digits=(10,2), required=True)
    puissance_nominale = fields.Float('Puissance Nominale (kW)', digits=(10,2))
    rendement = fields.Float('Rendement (%)', digits=(5,2), default=85.0)
    facteur_charge = fields.Float('Facteur de Charge (%)', digits=(5,2), default=25.0)
    
    # === PRODUCTION ÉNERGÉTIQUE ===
    production_annuelle = fields.Float('Production Annuelle (kWh)', digits=(12,2), 
                                      compute='_compute_production_annuelle', store=True)
    production_mensuelle = fields.Float('Production Mensuelle (kWh)', digits=(10,2))
    production_quotidienne = fields.Float('Production Quotidienne (kWh)', digits=(8,2))
    production_temps_reel = fields.Float('Production Temps Réel (kW)', digits=(8,2))
    
    # === CONSOMMATION ET AUTOCONSOMMATION ===
    consommation_avant = fields.Float('Consommation Avant (kWh/an)', digits=(12,2))
    consommation_apres = fields.Float('Consommation Après (kWh/an)', digits=(12,2))
    consommation_actuelle = fields.Float('Consommation Actuelle (kWh)', digits=(10,2))
    
    taux_autoconsommation = fields.Float('Taux Autoconsommation (%)', digits=(5,2),
                                        compute='_compute_taux_autoconsommation', store=True)
    surplus_injecte = fields.Float('Surplus Injecté Réseau (kWh)', digits=(10,2))
    
    # === ÉCONOMIES ===
    economies_kwh = fields.Float('Économies kWh', compute='_compute_economies', 
                                store=True, digits=(12,2))
    economies_fcfa = fields.Monetary('Économies FCFA', compute='_compute_economies_fcfa', 
                                    store=True, currency_field='currency_id')
    prix_kwh_senelec = fields.Float('Prix kWh SENELEC (FCFA)', default=125.0, digits=(8,2))
    
    # === COÛTS ET FINANCEMENT ===
    cout_installation = fields.Monetary('Coût Installation', currency_field='currency_id')
    cout_maintenance_annuel = fields.Monetary('Coût Maintenance Annuel', currency_field='currency_id')
    subventions_recues = fields.Monetary('Subventions Reçues', currency_field='currency_id')
    
    # === ROI ET RENTABILITÉ ===
    temps_retour_investissement = fields.Float('Temps Retour Investissement (années)', 
                                              compute='_compute_roi', store=True, digits=(4,1))
    roi_pourcentage = fields.Float('ROI (%)', compute='_compute_roi_pourcentage', 
                                  store=True, digits=(5,2))
    valeur_actuelle_nette = fields.Monetary('VAN (FCFA)', compute='_compute_van', 
                                           store=True, currency_field='currency_id')
    
    # === IMPACT ENVIRONNEMENTAL ===
    reduction_co2 = fields.Float('Réduction CO2 (tonnes/an)', digits=(10,2),
                                compute='_compute_impact_environnemental', store=True)
    equivalent_arbres = fields.Integer('Équivalent Arbres Plantés', 
                                      compute='_compute_equivalent_arbres', store=True)
    reduction_particules = fields.Float('Réduction Particules (kg/an)', digits=(8,2))
    
    # === INTÉGRATION SERVICES TECHNIQUES ===
    eclairage_ids = fields.One2many('st.point.lumineux', 'installation_energie_id', 
                                   'Points Lumineux ST')
    nb_points_lumineux = fields.Integer('Nombre Points Lumineux', 
                                       compute='_compute_nb_points_lumineux')
    
    maintenance_ids = fields.One2many('st.intervention', 'installation_energie_id', 
                                     'Interventions ST')
    nb_interventions = fields.Integer('Nombre Interventions', 
                                     compute='_compute_nb_interventions')
    
    # === MONITORING ET CAPTEURS ===
    capteurs_ids = fields.One2many('env.capteur.iot', 'installation_energie_id', 'Capteurs IoT')
    monitoring_actif = fields.Boolean('Monitoring Actif', default=True)
    frequence_releve = fields.Selection([
        ('temps_reel', 'Temps Réel'),
        ('horaire', 'Horaire'),
        ('quotidien', 'Quotidien'),
        ('hebdomadaire', 'Hebdomadaire')
    ], 'Fréquence Relevé', default='horaire')
    
    # === MÉTÉO ET CONDITIONS ===
    irradiation_solaire = fields.Float('Irradiation Solaire (kWh/m²/jour)', digits=(6,3))
    vitesse_vent_moyenne = fields.Float('Vitesse Vent Moyenne (m/s)', digits=(5,2))
    temperature_ambiante = fields.Float('Température Ambiante (°C)', digits=(4,1))
    
    # === ÉTAT ET MAINTENANCE ===
    state = fields.Selection([
        ('planifie', 'Planifié'),
        ('installation', 'En Installation'),
        ('operationnel', 'Opérationnel'),
        ('maintenance', 'Maintenance'),
        ('arret', 'Arrêt'),
        ('demantelement', 'Démantèlement')
    ], 'État', default='planifie', required=True, tracking=True)
    
    date_installation = fields.Date('Date Installation')
    date_mise_service = fields.Date('Date Mise en Service')
    date_derniere_maintenance = fields.Date('Dernière Maintenance')
    prochaine_maintenance = fields.Date('Prochaine Maintenance', 
                                       compute='_compute_prochaine_maintenance')
    
    # === PERFORMANCE ===
    performance_theorique = fields.Float('Performance Théorique (%)', default=100.0, digits=(5,2))
    performance_reelle = fields.Float('Performance Réelle (%)', digits=(5,2),
                                     compute='_compute_performance_reelle', store=True)
    disponibilite = fields.Float('Disponibilité (%)', digits=(5,2), default=95.0)
    
    # === CERTIFICATIONS ===
    certifications = fields.Text('Certifications')
    normes_respectees = fields.Text('Normes Respectées')
    
    # === SYSTÈME ===
    active = fields.Boolean('Actif', default=True)
    currency_id = fields.Many2one('res.currency', default=lambda self: self.env.company.currency_id)
    
    # === CONTRAINTES ===
    _sql_constraints = [
        ('puissance_positive', 'CHECK(puissance_installee > 0)', 
         'La puissance installée doit être positive.'),
        ('rendement_valide', 'CHECK(rendement > 0 AND rendement <= 100)', 
         'Le rendement doit être entre 0 et 100%.'),
        ('taux_autoconsommation_valide', 'CHECK(taux_autoconsommation >= 0 AND taux_autoconsommation <= 100)', 
         'Le taux d\'autoconsommation doit être entre 0 et 100%.'),
    ]
    
    # === MÉTHODES CALCULÉES ===
    @api.depends('puissance_installee', 'facteur_charge')
    def _compute_production_annuelle(self):
        for record in self:
            if record.puissance_installee > 0 and record.facteur_charge > 0:
                # Production = Puissance × Facteur de charge × 8760h
                record.production_annuelle = (record.puissance_installee * 
                                             record.facteur_charge / 100 * 8760)
            else:
                record.production_annuelle = 0.0
    
    @api.depends('production_annuelle', 'consommation_actuelle')
    def _compute_taux_autoconsommation(self):
        for record in self:
            if record.production_annuelle > 0:
                consommation = record.consommation_actuelle or record.consommation_apres
                if consommation > 0:
                    autoconsommation = min(record.production_annuelle, consommation)
                    record.taux_autoconsommation = (autoconsommation / record.production_annuelle) * 100
                else:
                    record.taux_autoconsommation = 0.0
            else:
                record.taux_autoconsommation = 0.0
    
    @api.depends('consommation_avant', 'consommation_apres')
    def _compute_economies(self):
        for record in self:
            record.economies_kwh = record.consommation_avant - record.consommation_apres
    
    @api.depends('economies_kwh', 'prix_kwh_senelec')
    def _compute_economies_fcfa(self):
        for record in self:
            record.economies_fcfa = record.economies_kwh * record.prix_kwh_senelec
    
    @api.depends('cout_installation', 'economies_fcfa')
    def _compute_roi(self):
        for record in self:
            if record.economies_fcfa > 0 and record.cout_installation > 0:
                record.temps_retour_investissement = record.cout_installation / record.economies_fcfa
            else:
                record.temps_retour_investissement = 0.0
    
    @api.depends('economies_fcfa', 'cout_installation')
    def _compute_roi_pourcentage(self):
        for record in self:
            if record.cout_installation > 0:
                # ROI annuel = (Économies annuelles / Coût installation) × 100
                record.roi_pourcentage = (record.economies_fcfa / record.cout_installation) * 100
            else:
                record.roi_pourcentage = 0.0
    
    @api.depends('economies_fcfa', 'cout_installation', 'cout_maintenance_annuel')
    def _compute_van(self):
        """Calcul Valeur Actuelle Nette sur 20 ans"""
        for record in self:
            if record.economies_fcfa > 0:
                taux_actualisation = 0.08  # 8% taux d'actualisation
                duree_vie = 20  # 20 ans durée de vie
                
                # Flux annuel net = Économies - Maintenance
                flux_annuel = record.economies_fcfa - record.cout_maintenance_annuel
                
                # Calcul VAN
                van = -record.cout_installation  # Investissement initial
                for annee in range(1, duree_vie + 1):
                    van += flux_annuel / ((1 + taux_actualisation) ** annee)
                
                record.valeur_actuelle_nette = van
            else:
                record.valeur_actuelle_nette = 0.0
    
    @api.depends('production_annuelle')
    def _compute_impact_environnemental(self):
        for record in self:
            if record.production_annuelle > 0:
                # Facteur émission électricité Sénégal: 0.6 kg CO2/kWh
                facteur_emission = 0.6
                record.reduction_co2 = (record.production_annuelle * facteur_emission) / 1000
            else:
                record.reduction_co2 = 0.0
    
    @api.depends('reduction_co2')
    def _compute_equivalent_arbres(self):
        for record in self:
            if record.reduction_co2 > 0:
                # 1 arbre absorbe environ 22 kg CO2/an
                absorption_arbre = 0.022  # tonnes CO2/an
                record.equivalent_arbres = int(record.reduction_co2 / absorption_arbre)
            else:
                record.equivalent_arbres = 0
    
    @api.depends('eclairage_ids')
    def _compute_nb_points_lumineux(self):
        for record in self:
            record.nb_points_lumineux = len(record.eclairage_ids)
    
    @api.depends('maintenance_ids')
    def _compute_nb_interventions(self):
        for record in self:
            record.nb_interventions = len(record.maintenance_ids)
    
    @api.depends('date_derniere_maintenance')
    def _compute_prochaine_maintenance(self):
        for record in self:
            if record.date_derniere_maintenance:
                # Maintenance préventive tous les 6 mois
                record.prochaine_maintenance = record.date_derniere_maintenance + timedelta(days=180)
            else:
                record.prochaine_maintenance = False
    
    @api.depends('production_temps_reel', 'puissance_installee')
    def _compute_performance_reelle(self):
        for record in self:
            if record.puissance_installee > 0 and record.production_temps_reel >= 0:
                record.performance_reelle = (record.production_temps_reel / record.puissance_installee) * 100
            else:
                record.performance_reelle = 0.0
    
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
    
    @api.onchange('type_energie')
    def _onchange_type_energie(self):
        """Mise à jour paramètres selon type énergie"""
        if self.type_energie == 'solaire_pv':
            self.facteur_charge = 20.0  # 20% pour solaire au Sénégal
            self.rendement = 18.0  # 18% rendement panneaux
        elif self.type_energie == 'eolien':
            self.facteur_charge = 30.0  # 30% pour éolien
            self.rendement = 35.0  # 35% rendement éolienne
        elif self.type_energie == 'biomasse':
            self.facteur_charge = 70.0  # 70% pour biomasse
            self.rendement = 25.0  # 25% rendement biomasse
    
    # === MÉTHODES MÉTIER ===
    def calculer_dimensionnement_optimal(self):
        """Calcul dimensionnement optimal installation"""
        self.ensure_one()
        
        if not self.consommation_avant:
            raise UserError(_("La consommation avant installation doit être renseignée."))
        
        # Dimensionnement pour couvrir 80% des besoins
        objectif_couverture = 0.8
        consommation_cible = self.consommation_avant * objectif_couverture
        
        # Calcul puissance nécessaire
        if self.facteur_charge > 0:
            puissance_necessaire = consommation_cible / (self.facteur_charge / 100 * 8760)
            
            self.write({
                'puissance_installee': puissance_necessaire,
                'puissance_nominale': puissance_necessaire * 1.2  # Marge 20%
            })
            
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Dimensionnement Calculé'),
                    'message': _('Puissance optimale: %.2f kW') % puissance_necessaire,
                    'type': 'success',
                    'sticky': False,
                }
            }
    
    def analyser_performance(self):
        """Analyse performance installation"""
        self.ensure_one()
        
        # Calcul écarts performance
        ecart_production = self.performance_reelle - self.performance_theorique
        
        # Analyse causes sous-performance
        causes_possibles = []
        if ecart_production < -10:
            causes_possibles.extend([
                "Encrassement panneaux/équipements",
                "Ombrage partiel",
                "Défaillance onduleur",
                "Conditions météo défavorables"
            ])
        
        # Recommandations
        recommandations = []
        if self.performance_reelle < 80:
            recommandations.extend([
                "Nettoyage équipements recommandé",
                "Vérification connexions électriques",
                "Contrôle onduleur/régulateur"
            ])
        
        if self.date_derniere_maintenance:
            jours_depuis_maintenance = (fields.Date.today() - self.date_derniere_maintenance).days
            if jours_depuis_maintenance > 180:
                recommandations.append("Maintenance préventive requise")
        
        # Mise à jour recommandations
        analyse = f"Performance actuelle: {self.performance_reelle:.1f}%\n"
        analyse += f"Écart théorique: {ecart_production:+.1f}%\n\n"
        
        if causes_possibles:
            analyse += "Causes possibles:\n" + "\n".join(f"• {cause}" for cause in causes_possibles) + "\n\n"
        
        if recommandations:
            analyse += "Recommandations:\n" + "\n".join(f"• {rec}" for rec in recommandations)
        
        self.message_post(
            body=f"Analyse performance effectuée:\n{analyse}",
            message_type='notification'
        )
        
        return analyse
    
    def planifier_maintenance_preventive(self):
        """Planification maintenance préventive"""
        self.ensure_one()
        
        if not self.prochaine_maintenance:
            raise UserError(_("Aucune date de maintenance planifiée."))
        
        # Création intervention ST
        intervention = self.env['st.intervention'].create({
            'name': f'Maintenance préventive {self.type_energie} - {self.name}',
            'commune_id': self.commune_id.id,
            'domaine_technique': 'energie',
            'type_intervention': 'preventive',
            'description': f'Maintenance préventive installation {self.type_energie}\n'
                          f'Puissance: {self.puissance_installee} kW\n'
                          f'Performance actuelle: {self.performance_reelle:.1f}%',
            'coordonnees_gps': self.coordonnees_gps,
            'date_prevue': self.prochaine_maintenance,
            'installation_energie_id': self.id
        })
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Intervention Créée'),
            'res_model': 'st.intervention',
            'res_id': intervention.id,
            'view_mode': 'form',
            'target': 'current',
        }
    
    def optimiser_autoconsommation(self):
        """Optimisation autoconsommation énergétique"""
        self.ensure_one()
        
        # Analyse profil consommation vs production
        optimisations = []
        
        if self.taux_autoconsommation < 70:
            optimisations.extend([
                "Décaler consommations énergivores aux heures de production",
                "Installer système stockage batterie",
                "Optimiser programmation équipements"
            ])
        
        if self.surplus_injecte > self.production_annuelle * 0.3:
            optimisations.extend([
                "Augmenter consommation locale",
                "Installer bornes recharge véhicules électriques",
                "Étendre installation à d'autres bâtiments"
            ])
        
        # Calcul potentiel économies
        if optimisations:
            gain_potentiel = self.surplus_injecte * self.prix_kwh_senelec * 0.5
            
            optimisation_text = "Optimisations recommandées:\n"
            optimisation_text += "\n".join(f"• {opt}" for opt in optimisations)
            optimisation_text += f"\n\nGain potentiel: {gain_potentiel:,.0f} FCFA/an"
            
            self.message_post(
                body=optimisation_text,
                message_type='notification'
            )
            
            return optimisation_text
    
    def generer_rapport_performance(self):
        """Génération rapport performance énergétique"""
        self.ensure_one()
        
        rapport = {
            'installation': self.name,
            'type_energie': self.type_energie,
            'puissance_installee': self.puissance_installee,
            'production_annuelle': self.production_annuelle,
            'economies_fcfa': self.economies_fcfa,
            'reduction_co2': self.reduction_co2,
            'roi_pourcentage': self.roi_pourcentage,
            'performance_reelle': self.performance_reelle,
            'taux_autoconsommation': self.taux_autoconsommation,
            'date_generation': fields.Datetime.now()
        }
        
        # Création rapport (à implémenter avec module reporting)
        return rapport
    
    def action_demarrer_production(self):
        """Démarrage production énergétique"""
        self.ensure_one()
        
        if self.state != 'installation':
            raise UserError(_("L'installation doit être en cours pour démarrer la production."))
        
        self.write({
            'state': 'operationnel',
            'date_mise_service': fields.Date.today()
        })
        
        # Notification démarrage
        self.message_post(
            body=f"Production énergétique démarrée - Puissance: {self.puissance_installee} kW",
            message_type='notification'
        )
    
    def action_arreter_production(self):
        """Arrêt production énergétique"""
        self.ensure_one()
        
        self.write({
            'state': 'arret',
            'production_temps_reel': 0.0
        })
        
        # Création intervention maintenance si nécessaire
        if not self.maintenance_ids.filtered(lambda m: m.state in ['planifie', 'en_cours']):
            self.planifier_maintenance_preventive()
    
    @api.model
    def cron_monitoring_performance(self):
        """Cron monitoring performance installations"""
        installations = self.search([
            ('state', '=', 'operationnel'),
            ('monitoring_actif', '=', True)
        ])
        
        for installation in installations:
            # Vérification performance
            if installation.performance_reelle < 70:
                installation.analyser_performance()
            
            # Vérification maintenance
            if (installation.prochaine_maintenance and 
                installation.prochaine_maintenance <= fields.Date.today()):
                installation.planifier_maintenance_preventive()
        
        _logger.info(f"Monitoring performance: {len(installations)} installations vérifiées")
    
    @api.model
    def cron_calcul_economies(self):
        """Cron calcul économies énergétiques"""
        installations = self.search([('state', '=', 'operationnel')])
        
        total_economies = 0
        total_co2 = 0
        
        for installation in installations:
            total_economies += installation.economies_fcfa
            total_co2 += installation.reduction_co2
        
        _logger.info(f"Économies totales: {total_economies:,.0f} FCFA, "
                    f"Réduction CO2: {total_co2:.1f} tonnes")


class EnvBatimentMunicipal(models.Model):
    """Bâtiments municipaux pour énergie"""
    _name = 'env.batiment.municipal'
    _description = 'Bâtiment Municipal'
    _order = 'commune_id, name'
    
    # === IDENTIFICATION ===
    name = fields.Char('Nom Bâtiment', required=True)
    commune_id = fields.Many2one('res.company', 'Commune', required=True)
    
    # === CARACTÉRISTIQUES ===
    type_batiment = fields.Selection([
        ('mairie', 'Mairie'),
        ('ecole', 'École'),
        ('centre_sante', 'Centre de Santé'),
        ('bibliotheque', 'Bibliothèque'),
        ('marche', 'Marché'),
        ('stade', 'Stade'),
        ('autre', 'Autre')
    ], 'Type Bâtiment', required=True)
    
    surface_m2 = fields.Float('Surface (m²)', digits=(10,2))
    annee_construction = fields.Integer('Année Construction')
    
    # === LOCALISATION ===
    coordonnees_gps = fields.Char('Coordonnées GPS')
    adresse = fields.Char('Adresse')
    
    # === CONSOMMATION ===
    consommation_annuelle = fields.Float('Consommation Annuelle (kWh)', digits=(12,2))
    facture_annuelle = fields.Monetary('Facture Annuelle', currency_field='currency_id')
    
    # === INSTALLATIONS ÉNERGIE ===
    installations_ids = fields.One2many('env.energie', 'batiment_id', 'Installations Énergie')
    nb_installations = fields.Integer('Nombre Installations', compute='_compute_nb_installations')
    
    # === SYSTÈME ===
    currency_id = fields.Many2one('res.currency', default=lambda self: self.env.company.currency_id)
    
    @api.depends('installations_ids')
    def _compute_nb_installations(self):
        for record in self:
            record.nb_installations = len(record.installations_ids)