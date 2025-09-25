# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
import logging
import math

_logger = logging.getLogger(__name__)

class EnvBiodiversite(models.Model):
    """Biodiversité urbaine et services écosystémiques"""
    _name = 'env.biodiversite'
    _description = 'Biodiversité Urbaine'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'commune_id, name'
    
    # === IDENTIFICATION ===
    name = fields.Char('Nom Site', required=True, tracking=True)
    code = fields.Char('Code Site', size=20)
    commune_id = fields.Many2one('res.company', 'Commune', required=True, 
                                default=lambda self: self.env.company, tracking=True)
    espace_vert_id = fields.Many2one('st.espace.vert', 'Espace Vert ST',
                                    help="Lien avec Services Techniques")
    
    # === LOCALISATION ===
    coordonnees_gps = fields.Char('Coordonnées GPS', help="Format: latitude,longitude")
    latitude = fields.Float('Latitude', digits=(10,7))
    longitude = fields.Float('Longitude', digits=(10,7))
    altitude = fields.Float('Altitude (m)', digits=(8,2))
    surface_totale = fields.Float('Surface Totale (m²)', digits=(10,2), required=True)
    
    adresse = fields.Char('Adresse')
    quartier = fields.Char('Quartier')
    arrondissement = fields.Char('Arrondissement')
    
    # === CLASSIFICATION ===
    type_espace = fields.Selection([
        ('parc', 'Parc Municipal'),
        ('jardin', 'Jardin Public'),
        ('foret_urbaine', 'Forêt Urbaine'),
        ('corridor_vert', 'Corridor Écologique'),
        ('toit_vert', 'Toiture Végétalisée'),
        ('jardin_partage', 'Jardin Partagé'),
        ('reserve_naturelle', 'Réserve Naturelle'),
        ('zone_humide', 'Zone Humide'),
        ('alignement', 'Alignement d\'Arbres')
    ], 'Type Espace', required=True, tracking=True)
    
    statut_protection = fields.Selection([
        ('public', 'Espace Public'),
        ('prive', 'Espace Privé'),
        ('protege', 'Zone Protégée'),
        ('classe', 'Site Classé')
    ], 'Statut Protection', default='public')
    
    # === INVENTAIRE VÉGÉTAL ===
    especes_ids = fields.One2many('env.espece.vegetale', 'biodiversite_id', 'Espèces Végétales')
    nombre_arbres = fields.Integer('Nombre Arbres', compute='_compute_nombre_arbres', store=True)
    nombre_arbustes = fields.Integer('Nombre Arbustes', compute='_compute_nombre_arbustes', store=True)
    nombre_especes = fields.Integer('Nombre Espèces', compute='_compute_nombre_especes', store=True)
    
    surface_vegetalisee = fields.Float('Surface Végétalisée (m²)', digits=(10,2))
    surface_engazonnee = fields.Float('Surface Engazonnée (m²)', digits=(10,2))
    surface_minerale = fields.Float('Surface Minérale (m²)', digits=(10,2))
    
    taux_vegetation = fields.Float('Taux Végétalisation (%)', compute='_compute_taux_vegetation', store=True)
    densite_arbres = fields.Float('Densité Arbres (arbres/ha)', compute='_compute_densite_arbres', store=True)
    
    # === SANTÉ ÉCOLOGIQUE ===
    indice_biodiversite = fields.Float('Indice Biodiversité', digits=(3,2), 
                                      help="Indice 0-10 richesse écologique")
    indice_shannon = fields.Float('Indice Shannon', digits=(4,3),
                                 help="Indice diversité Shannon-Weaver")
    
    etat_sanitaire = fields.Selection([
        ('excellent', 'Excellent'),
        ('bon', 'Bon'),
        ('moyen', 'Moyen'),
        ('degrade', 'Dégradé'),
        ('critique', 'Critique')
    ], 'État Sanitaire', default='bon', tracking=True)
    
    note_etat_sanitaire = fields.Float('Note État Sanitaire', digits=(3,1), 
                                      help="Note 0-10 état sanitaire")
    
    # === SERVICES ÉCOSYSTÉMIQUES ===
    captage_co2_annuel = fields.Float('Captage CO2 Annuel (tonnes)', digits=(8,2),
                                     compute='_compute_services_ecosystemiques', store=True)
    production_oxygene = fields.Float('Production O2 (kg/jour)', digits=(8,2),
                                     compute='_compute_services_ecosystemiques', store=True)
    regulation_temperature = fields.Float('Régulation Température (°C)', digits=(3,1),
                                         compute='_compute_services_ecosystemiques', store=True)
    retention_eau = fields.Float('Rétention Eau (litres)', digits=(10,2),
                                compute='_compute_services_ecosystemiques', store=True)
    filtration_air = fields.Float('Filtration Air (kg particules/an)', digits=(8,2),
                                 compute='_compute_services_ecosystemiques', store=True)
    
    valeur_economique_services = fields.Monetary('Valeur Économique Services (FCFA/an)', 
                                                 currency_field='currency_id',
                                                 compute='_compute_valeur_economique', store=True)
    
    # === BIODIVERSITÉ FAUNE ===
    especes_oiseaux = fields.Integer('Espèces Oiseaux Observées')
    especes_insectes = fields.Integer('Espèces Insectes Observées')
    especes_mammiferes = fields.Integer('Espèces Mammifères Observées')
    presence_pollinisateurs = fields.Boolean('Présence Pollinisateurs', default=True)
    
    # === GESTION ===
    plan_gestion_id = fields.Many2one('env.plan.gestion', 'Plan de Gestion')
    interventions_ids = fields.One2many('st.intervention', 'espace_vert_id', 'Interventions ST')
    nb_interventions = fields.Integer('Nombre Interventions', compute='_compute_nb_interventions')
    
    responsable_id = fields.Many2one('hr.employee', 'Responsable Site')
    equipe_entretien_ids = fields.Many2many('hr.employee', 'env_biodiversite_equipe_rel',
                                           'biodiversite_id', 'employee_id', 'Équipe Entretien')
    
    # === MONITORING ===
    frequence_monitoring = fields.Selection([
        ('mensuel', 'Mensuel'),
        ('trimestriel', 'Trimestriel'),
        ('semestriel', 'Semestriel'),
        ('annuel', 'Annuel')
    ], 'Fréquence Monitoring', default='trimestriel')
    
    derniere_evaluation = fields.Date('Dernière Évaluation')
    prochaine_evaluation = fields.Date('Prochaine Évaluation', compute='_compute_prochaine_evaluation')
    
    # === CLIMAT ET CONDITIONS ===
    exposition_soleil = fields.Selection([
        ('plein_soleil', 'Plein Soleil'),
        ('mi_ombre', 'Mi-ombre'),
        ('ombre', 'Ombre')
    ], 'Exposition Soleil', default='plein_soleil')
    
    type_sol = fields.Selection([
        ('argileux', 'Argileux'),
        ('sableux', 'Sableux'),
        ('limoneux', 'Limoneux'),
        ('lateritique', 'Latéritique')
    ], 'Type Sol', default='lateritique')
    
    ph_sol = fields.Float('pH Sol', digits=(3,1))
    humidite_sol = fields.Selection([
        ('sec', 'Sec'),
        ('normal', 'Normal'),
        ('humide', 'Humide')
    ], 'Humidité Sol', default='normal')
    
    # === MENACES ET PRESSIONS ===
    menaces_ids = fields.Many2many('env.menace.biodiversite', string='Menaces Identifiées')
    niveau_pression_urbaine = fields.Selection([
        ('faible', 'Faible'),
        ('modere', 'Modéré'),
        ('eleve', 'Élevé'),
        ('tres_eleve', 'Très Élevé')
    ], 'Pression Urbaine', default='modere')
    
    # === PROJETS ET AMÉLIORATION ===
    projets_amelioration_ids = fields.One2many('env.projet.biodiversite', 'biodiversite_id', 
                                              'Projets Amélioration')
    budget_annuel_entretien = fields.Monetary('Budget Annuel Entretien', currency_field='currency_id')
    
    # === SYSTÈME ===
    active = fields.Boolean('Actif', default=True)
    currency_id = fields.Many2one('res.currency', default=lambda self: self.env.company.currency_id)
    
    # === CONTRAINTES ===
    _sql_constraints = [
        ('surface_positive', 'CHECK(surface_totale > 0)', 
         'La surface totale doit être positive.'),
        ('indice_biodiversite_valide', 'CHECK(indice_biodiversite >= 0 AND indice_biodiversite <= 10)', 
         'L\'indice de biodiversité doit être entre 0 et 10.'),
        ('taux_vegetation_valide', 'CHECK(taux_vegetation >= 0 AND taux_vegetation <= 100)', 
         'Le taux de végétalisation doit être entre 0 et 100%.'),
    ]
    
    # === MÉTHODES CALCULÉES ===
    @api.depends('especes_ids')
    def _compute_nombre_arbres(self):
        for record in self:
            record.nombre_arbres = sum(
                espece.nombre_individus for espece in record.especes_ids 
                if espece.type_vegetal == 'arbre'
            )
    
    @api.depends('especes_ids')
    def _compute_nombre_arbustes(self):
        for record in self:
            record.nombre_arbustes = sum(
                espece.nombre_individus for espece in record.especes_ids 
                if espece.type_vegetal == 'arbuste'
            )
    
    @api.depends('especes_ids')
    def _compute_nombre_especes(self):
        for record in self:
            record.nombre_especes = len(record.especes_ids)
    
    @api.depends('surface_vegetalisee', 'surface_totale')
    def _compute_taux_vegetation(self):
        for record in self:
            if record.surface_totale > 0:
                record.taux_vegetation = (record.surface_vegetalisee / record.surface_totale) * 100
            else:
                record.taux_vegetation = 0.0
    
    @api.depends('nombre_arbres', 'surface_totale')
    def _compute_densite_arbres(self):
        for record in self:
            if record.surface_totale > 0:
                # Conversion m² en hectares
                surface_ha = record.surface_totale / 10000
                record.densite_arbres = record.nombre_arbres / surface_ha if surface_ha > 0 else 0.0
            else:
                record.densite_arbres = 0.0
    
    @api.depends('interventions_ids')
    def _compute_nb_interventions(self):
        for record in self:
            record.nb_interventions = len(record.interventions_ids)
    
    @api.depends('derniere_evaluation', 'frequence_monitoring')
    def _compute_prochaine_evaluation(self):
        for record in self:
            if record.derniere_evaluation:
                if record.frequence_monitoring == 'mensuel':
                    record.prochaine_evaluation = record.derniere_evaluation + timedelta(days=30)
                elif record.frequence_monitoring == 'trimestriel':
                    record.prochaine_evaluation = record.derniere_evaluation + timedelta(days=90)
                elif record.frequence_monitoring == 'semestriel':
                    record.prochaine_evaluation = record.derniere_evaluation + timedelta(days=180)
                elif record.frequence_monitoring == 'annuel':
                    record.prochaine_evaluation = record.derniere_evaluation + timedelta(days=365)
                else:
                    record.prochaine_evaluation = False
            else:
                record.prochaine_evaluation = False
    
    @api.depends('nombre_arbres', 'surface_totale', 'especes_ids')
    def _compute_services_ecosystemiques(self):
        """Calcul services écosystémiques selon méthodes scientifiques"""
        for record in self:
            # Captage CO2 (formule IPCC adaptée)
            biomasse_totale = 0.0
            for espece in record.especes_ids:
                if espece.type_vegetal == 'arbre':
                    # Estimation biomasse par arbre selon diamètre moyen
                    diametre_moyen = espece.diametre_moyen or 20.0  # cm
                    biomasse_arbre = 0.25 * (diametre_moyen ** 2.5)  # kg biomasse sèche
                    biomasse_totale += biomasse_arbre * espece.nombre_individus
            
            # CO2 séquestré = biomasse * 0.47 (carbone) * 3.67 (CO2/C)
            record.captage_co2_annuel = (biomasse_totale * 0.47 * 3.67) / 1000  # tonnes/an
            
            # Production oxygène (1 tonne CO2 = 727 kg O2)
            record.production_oxygene = (record.captage_co2_annuel * 727) / 365  # kg/jour
            
            # Régulation température (effet îlot de fraîcheur)
            if record.surface_totale > 0:
                # Réduction température proportionnelle à la couverture végétale
                couverture_vegetale = record.taux_vegetation / 100
                record.regulation_temperature = couverture_vegetale * 3.0  # max 3°C
            else:
                record.regulation_temperature = 0.0
            
            # Rétention eau (interception précipitations)
            if record.surface_vegetalisee > 0:
                # Précipitations moyennes Dakar: 500mm/an
                precipitation_annuelle = 500  # mm
                taux_interception = 0.25  # 25% interception moyenne
                record.retention_eau = record.surface_vegetalisee * precipitation_annuelle * taux_interception
            else:
                record.retention_eau = 0.0
            
            # Filtration air (capacité filtration particules)
            if record.nombre_arbres > 0:
                # Capacité filtration moyenne: 15 kg particules/arbre/an
                record.filtration_air = record.nombre_arbres * 15.0
            else:
                record.filtration_air = 0.0
    
    @api.depends('captage_co2_annuel', 'production_oxygene', 'regulation_temperature', 
                 'retention_eau', 'filtration_air')
    def _compute_valeur_economique(self):
        """Calcul valeur économique services écosystémiques"""
        for record in self:
            valeur_totale = 0.0
            
            # Valeur captage CO2 (prix carbone: 15 USD/tonne = 9000 FCFA/tonne)
            valeur_totale += record.captage_co2_annuel * 9000
            
            # Valeur régulation température (économies climatisation)
            if record.regulation_temperature > 0:
                # Économie estimée: 50 FCFA/m²/°C/an
                valeur_totale += record.surface_totale * record.regulation_temperature * 50
            
            # Valeur rétention eau (gestion eaux pluviales)
            if record.retention_eau > 0:
                # Coût évité gestion eaux pluviales: 2 FCFA/litre
                valeur_totale += record.retention_eau * 2
            
            # Valeur filtration air (santé publique)
            if record.filtration_air > 0:
                # Valeur santé publique: 1000 FCFA/kg particules filtrées
                valeur_totale += record.filtration_air * 1000
            
            record.valeur_economique_services = valeur_totale
    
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
    
    @api.onchange('surface_vegetalisee', 'surface_engazonnee', 'surface_minerale')
    def _onchange_surfaces(self):
        if self.surface_vegetalisee and self.surface_engazonnee and self.surface_minerale:
            total_surfaces = self.surface_vegetalisee + self.surface_engazonnee + self.surface_minerale
            if total_surfaces != self.surface_totale:
                self.surface_totale = total_surfaces
    
    # === MÉTHODES MÉTIER ===
    def calculer_indice_biodiversite(self):
        """Calcul indice biodiversité composite"""
        self.ensure_one()
        
        score = 0.0
        
        # Critère 1: Diversité espèces (30%)
        if self.nombre_especes > 0:
            # Score basé sur nombre d'espèces (max 20 espèces = score max)
            score_especes = min(self.nombre_especes / 20.0, 1.0) * 3.0
            score += score_especes
        
        # Critère 2: Densité végétale (25%)
        if self.densite_arbres > 0:
            # Score basé sur densité (max 100 arbres/ha = score max)
            score_densite = min(self.densite_arbres / 100.0, 1.0) * 2.5
            score += score_densite
        
        # Critère 3: Taux végétalisation (20%)
        score_vegetation = (self.taux_vegetation / 100.0) * 2.0
        score += score_vegetation
        
        # Critère 4: Présence faune (15%)
        score_faune = 0.0
        if self.especes_oiseaux > 0:
            score_faune += 0.5
        if self.especes_insectes > 0:
            score_faune += 0.5
        if self.presence_pollinisateurs:
            score_faune += 0.5
        score += score_faune
        
        # Critère 5: État sanitaire (10%)
        etat_scores = {
            'excellent': 1.0,
            'bon': 0.8,
            'moyen': 0.6,
            'degrade': 0.4,
            'critique': 0.2
        }
        score_etat = etat_scores.get(self.etat_sanitaire, 0.6) * 1.0
        score += score_etat
        
        self.indice_biodiversite = min(score, 10.0)
        
        return self.indice_biodiversite
    
    def calculer_indice_shannon(self):
        """Calcul indice diversité Shannon-Weaver"""
        self.ensure_one()
        
        if not self.especes_ids:
            self.indice_shannon = 0.0
            return 0.0
        
        total_individus = sum(espece.nombre_individus for espece in self.especes_ids)
        if total_individus == 0:
            self.indice_shannon = 0.0
            return 0.0
        
        shannon = 0.0
        for espece in self.especes_ids:
            if espece.nombre_individus > 0:
                proportion = espece.nombre_individus / total_individus
                shannon -= proportion * math.log(proportion)
        
        self.indice_shannon = shannon
        return shannon
    
    def evaluer_sante_ecologique(self):
        """Évaluation complète santé écologique"""
        self.ensure_one()
        
        # Calcul indices
        self.calculer_indice_biodiversite()
        self.calculer_indice_shannon()
        
        # Évaluation état sanitaire basé sur indices
        if self.indice_biodiversite >= 8.0:
            self.etat_sanitaire = 'excellent'
            self.note_etat_sanitaire = 9.0
        elif self.indice_biodiversite >= 6.0:
            self.etat_sanitaire = 'bon'
            self.note_etat_sanitaire = 7.0
        elif self.indice_biodiversite >= 4.0:
            self.etat_sanitaire = 'moyen'
            self.note_etat_sanitaire = 5.0
        elif self.indice_biodiversite >= 2.0:
            self.etat_sanitaire = 'degrade'
            self.note_etat_sanitaire = 3.0
        else:
            self.etat_sanitaire = 'critique'
            self.note_etat_sanitaire = 1.0
        
        # Mise à jour date évaluation
        self.derniere_evaluation = fields.Date.today()
        
        # Log évaluation
        self.message_post(
            body=f"Évaluation santé écologique - Indice biodiversité: {self.indice_biodiversite:.2f}, "
                 f"État: {dict(self._fields['etat_sanitaire'].selection)[self.etat_sanitaire]}"
        )
    
    def planifier_intervention_maintenance(self):
        """Planification intervention maintenance"""
        self.ensure_one()
        
        if not self.espace_vert_id:
            raise UserError(_("Aucun espace vert Services Techniques lié."))
        
        # Détermination type intervention selon état
        if self.etat_sanitaire in ['degrade', 'critique']:
            type_intervention = 'curative'
            priorite = '2'  # Urgente
        else:
            type_intervention = 'preventive'
            priorite = '1'  # Normale
        
        # Création intervention ST
        intervention = self.env['st.intervention'].create({
            'name': f'Maintenance biodiversité - {self.name}',
            'commune_id': self.commune_id.id,
            'domaine_technique': 'espaces_verts',
            'type_intervention': type_intervention,
            'description': f'Maintenance biodiversité - État: {self.etat_sanitaire}\n'
                          f'Indice biodiversité: {self.indice_biodiversite:.2f}',
            'coordonnees_gps': self.coordonnees_gps,
            'priority': priorite,
            'espace_vert_id': self.espace_vert_id.id
        })
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Intervention Créée'),
            'res_model': 'st.intervention',
            'res_id': intervention.id,
            'view_mode': 'form',
            'target': 'current',
        }
    
    def action_evaluer_maintenant(self):
        """Action évaluation immédiate"""
        self.ensure_one()
        self.evaluer_sante_ecologique()
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Évaluation Terminée'),
                'message': _('Santé écologique évaluée - Indice: %.2f') % self.indice_biodiversite,
                'type': 'success',
                'sticky': False,
            }
        }
    
    @api.model
    def cron_evaluation_sante_ecologique(self):
        """Cron évaluation santé écologique"""
        sites_a_evaluer = self.search([
            ('active', '=', True),
            ('prochaine_evaluation', '<=', fields.Date.today())
        ])
        
        for site in sites_a_evaluer:
            site.evaluer_sante_ecologique()
        
        _logger.info(f"Évaluation santé écologique: {len(sites_a_evaluer)} sites évalués")


class EnvEspeceVegetale(models.Model):
    """Espèces végétales inventaire biodiversité"""
    _name = 'env.espece.vegetale'
    _description = 'Espèce Végétale'
    _order = 'biodiversite_id, nom_scientifique'
    
    # === IDENTIFICATION ===
    nom_commun = fields.Char('Nom Commun', required=True)
    nom_scientifique = fields.Char('Nom Scientifique')
    nom_wolof = fields.Char('Nom Wolof')
    famille = fields.Char('Famille Botanique')
    
    biodiversite_id = fields.Many2one('env.biodiversite', 'Site Biodiversité', 
                                     required=True, ondelete='cascade')
    
    # === CARACTÉRISTIQUES ===
    type_vegetal = fields.Selection([
        ('arbre', 'Arbre'),
        ('arbuste', 'Arbuste'),
        ('herbacee', 'Herbacée'),
        ('graminee', 'Graminée'),
        ('liane', 'Liane')
    ], 'Type Végétal', required=True)
    
    origine = fields.Selection([
        ('indigene', 'Indigène'),
        ('endemique', 'Endémique'),
        ('introduite', 'Introduite'),
        ('invasive', 'Invasive')
    ], 'Origine', default='indigene')
    
    # === QUANTITÉ ===
    nombre_individus = fields.Integer('Nombre Individus', default=1)
    densite_m2 = fields.Float('Densité (individus/m²)', digits=(8,4))
    
    # === DIMENSIONS ===
    hauteur_moyenne = fields.Float('Hauteur Moyenne (m)', digits=(5,2))
    diametre_moyen = fields.Float('Diamètre Moyen (cm)', digits=(6,2))
    envergure_moyenne = fields.Float('Envergure Moyenne (m)', digits=(5,2))
    
    # === ÉTAT ===
    etat_sanitaire = fields.Selection([
        ('excellent', 'Excellent'),
        ('bon', 'Bon'),
        ('moyen', 'Moyen'),
        ('mauvais', 'Mauvais')
    ], 'État Sanitaire', default='bon')
    
    # === ÉCOLOGIE ===
    periode_floraison = fields.Char('Période Floraison')
    periode_fructification = fields.Char('Période Fructification')
    attire_pollinisateurs = fields.Boolean('Attire Pollinisateurs')
    attire_oiseaux = fields.Boolean('Attire Oiseaux')
    
    # === SERVICES ===
    ombrage = fields.Boolean('Fournit Ombrage')
    fixation_azote = fields.Boolean('Fixation Azote')
    resistance_secheresse = fields.Boolean('Résistance Sécheresse')
    croissance_rapide = fields.Boolean('Croissance Rapide')
    
    # === MENACES ===
    menaces = fields.Text('Menaces Identifiées')
    mesures_protection = fields.Text('Mesures Protection')
    
    # === CONTRAINTES ===
    _sql_constraints = [
        ('nombre_positif', 'CHECK(nombre_individus > 0)', 
         'Le nombre d\'individus doit être positif.'),
    ]


class EnvMenaceBiodiversite(models.Model):
    """Menaces biodiversité urbaine"""
    _name = 'env.menace.biodiversite'
    _description = 'Menace Biodiversité'
    
    name = fields.Char('Nom Menace', required=True)
    description = fields.Text('Description')
    
    type_menace = fields.Selection([
        ('pollution', 'Pollution'),
        ('urbanisation', 'Urbanisation'),
        ('climat', 'Changement Climatique'),
        ('espece_invasive', 'Espèce Invasive'),
        ('maladie', 'Maladie'),
        ('vandalisme', 'Vandalisme'),
        ('surfrequentation', 'Surfréquentation')
    ], 'Type Menace', required=True)
    
    niveau_gravite = fields.Selection([
        ('faible', 'Faible'),
        ('modere', 'Modéré'),
        ('eleve', 'Élevé'),
        ('critique', 'Critique')
    ], 'Niveau Gravité', default='modere')
    
    mesures_prevention = fields.Text('Mesures Prévention')


class EnvProjetBiodiversite(models.Model):
    """Projets amélioration biodiversité"""
    _name = 'env.projet.biodiversite'
    _description = 'Projet Biodiversité'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    
    name = fields.Char('Nom Projet', required=True)
    biodiversite_id = fields.Many2one('env.biodiversite', 'Site', required=True)
    
    type_projet = fields.Selection([
        ('plantation', 'Plantation'),
        ('restauration', 'Restauration'),
        ('amenagement', 'Aménagement'),
        ('protection', 'Protection'),
        ('sensibilisation', 'Sensibilisation')
    ], 'Type Projet', required=True)
    
    description = fields.Text('Description')
    objectifs = fields.Text('Objectifs')
    
    date_debut = fields.Date('Date Début')
    date_fin = fields.Date('Date Fin')
    budget = fields.Monetary('Budget', currency_field='currency_id')
    
    state = fields.Selection([
        ('planifie', 'Planifié'),
        ('en_cours', 'En Cours'),
        ('termine', 'Terminé'),
        ('annule', 'Annulé')
    ], 'État', default='planifie')
    
    currency_id = fields.Many2one('res.currency', default=lambda self: self.env.company.currency_id)


class EnvPlanGestion(models.Model):
    """Plans gestion biodiversité"""
    _name = 'env.plan.gestion'
    _description = 'Plan Gestion Biodiversité'
    
    name = fields.Char('Nom Plan', required=True)
    description = fields.Text('Description')
    
    type_plan = fields.Selection([
        ('conservation', 'Conservation'),
        ('restauration', 'Restauration'),
        ('amenagement', 'Aménagement'),
        ('entretien', 'Entretien')
    ], 'Type Plan', required=True)
    
    date_debut = fields.Date('Date Début')
    date_fin = fields.Date('Date Fin')
    
    actions_ids = fields.One2many('env.action.gestion', 'plan_id', 'Actions')
    
    responsable_id = fields.Many2one('hr.employee', 'Responsable')
    budget = fields.Monetary('Budget', currency_field='currency_id')
    currency_id = fields.Many2one('res.currency', default=lambda self: self.env.company.currency_id)


class EnvActionGestion(models.Model):
    """Actions plan gestion"""
    _name = 'env.action.gestion'
    _description = 'Action Gestion'
    
    name = fields.Char('Action', required=True)
    plan_id = fields.Many2one('env.plan.gestion', 'Plan', required=True)
    
    type_action = fields.Selection([
        ('plantation', 'Plantation'),
        ('taille', 'Taille'),
        ('arrosage', 'Arrosage'),
        ('fertilisation', 'Fertilisation'),
        ('traitement', 'Traitement'),
        ('nettoyage', 'Nettoyage')
    ], 'Type Action', required=True)
    
    frequence = fields.Selection([
        ('ponctuelle', 'Ponctuelle'),
        ('hebdomadaire', 'Hebdomadaire'),
        ('mensuelle', 'Mensuelle'),
        ('trimestrielle', 'Trimestrielle'),
        ('annuelle', 'Annuelle')
    ], 'Fréquence', default='ponctuelle')
    
    periode_optimale = fields.Char('Période Optimale')
    cout_unitaire = fields.Monetary('Coût Unitaire', currency_field='currency_id')
    currency_id = fields.Many2one('res.currency', default=lambda self: self.env.company.currency_id)