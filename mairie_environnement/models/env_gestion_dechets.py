# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import datetime, timedelta
import logging
import json

_logger = logging.getLogger(__name__)

class EnvGestionDechets(models.Model):
    """Gestion déchets intelligente avec IoT"""
    _name = 'env.gestion.dechets'
    _description = 'Gestion Déchets Environnementale'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date_collecte desc, priority desc'
    
    # === IDENTIFICATION ===
    name = fields.Char('Référence', required=True, default=lambda self: _('Nouveau'), 
                      copy=False, readonly=True, tracking=True)
    commune_id = fields.Many2one('res.company', 'Commune', required=True, 
                                default=lambda self: self.env.company, tracking=True)
    zone_collecte_id = fields.Many2one('st.zone.collecte', 'Zone Collecte',
                                      help="Lien avec Services Techniques")
    
    # === CLASSIFICATION DÉCHETS ===
    type_dechet = fields.Selection([
        ('menagers', 'Déchets Ménagers'),
        ('recyclables', 'Déchets Recyclables'),
        ('organiques', 'Déchets Organiques'),
        ('dangereux', 'Déchets Dangereux'),
        ('encombrants', 'Déchets Encombrants'),
        ('verts', 'Déchets Verts'),
        ('electroniques', 'Déchets Électroniques'),
        ('medicaux', 'Déchets Médicaux')
    ], 'Type Déchet', required=True, tracking=True)
    
    sous_type = fields.Char('Sous-type', help="Précision type déchet")
    
    # === COLLECTE INTELLIGENTE ===
    frequence_collecte = fields.Selection([
        ('quotidienne', 'Quotidienne'),
        ('bi_hebdomadaire', 'Bi-hebdomadaire'),
        ('hebdomadaire', 'Hebdomadaire'),
        ('bi_mensuelle', 'Bi-mensuelle'),
        ('mensuelle', 'Mensuelle'),
        ('ponctuelle', 'Ponctuelle')
    ], 'Fréquence Collecte', default='hebdomadaire', required=True, tracking=True)
    
    date_collecte = fields.Datetime('Date Collecte', default=fields.Datetime.now, 
                                   required=True, tracking=True)
    date_prochaine_collecte = fields.Datetime('Prochaine Collecte', 
                                             compute='_compute_prochaine_collecte', store=True)
    
    # === MONITORING IOT ===
    capteur_niveau_id = fields.Many2one('env.capteur.iot', 'Capteur Niveau',
                                       domain=[('type_capteur', '=', 'niveau_dechet')])
    niveau_remplissage = fields.Float('Niveau Remplissage (%)', digits=(5,2),
                                     help="Niveau actuel conteneur")
    alerte_collecte = fields.Boolean('Alerte Collecte', compute='_compute_alerte_collecte', 
                                    store=True, help="Collecte urgente requise")
    seuil_alerte = fields.Float('Seuil Alerte (%)', default=80.0, digits=(5,2))
    
    # === GÉOLOCALISATION ===
    coordonnees_gps = fields.Char('Coordonnées GPS', help="Format: latitude,longitude")
    latitude = fields.Float('Latitude', digits=(10,7))
    longitude = fields.Float('Longitude', digits=(10,7))
    adresse = fields.Char('Adresse')
    quartier = fields.Char('Quartier')
    
    # === QUANTITÉS ET VALORISATION ===
    tonnage_collecte = fields.Float('Tonnage Collecté (kg)', digits=(10,2), tracking=True)
    tonnage_recycle = fields.Float('Tonnage Recyclé (kg)', digits=(10,2))
    tonnage_composte = fields.Float('Tonnage Composté (kg)', digits=(10,2))
    tonnage_valorise = fields.Float('Tonnage Valorisé Total (kg)', 
                                   compute='_compute_tonnage_valorise', store=True)
    
    taux_recyclage = fields.Float('Taux Recyclage (%)', compute='_compute_taux_recyclage', 
                                 store=True, digits=(5,2))
    taux_valorisation = fields.Float('Taux Valorisation (%)', compute='_compute_taux_valorisation', 
                                    store=True, digits=(5,2))
    
    revenus_valorisation = fields.Monetary('Revenus Valorisation', currency_field='currency_id')
    prix_unitaire_recyclage = fields.Monetary('Prix Unitaire Recyclage (FCFA/kg)', 
                                             currency_field='currency_id')
    
    # === COÛTS ET OPTIMISATION ===
    cout_collecte = fields.Monetary('Coût Collecte', currency_field='currency_id', tracking=True)
    cout_unitaire = fields.Monetary('Coût Unitaire (FCFA/kg)', compute='_compute_cout_unitaire',
                                   currency_field='currency_id')
    cout_transport = fields.Monetary('Coût Transport', currency_field='currency_id')
    cout_traitement = fields.Monetary('Coût Traitement', currency_field='currency_id')
    
    empreinte_carbone = fields.Float('Empreinte Carbone (kg CO2)', digits=(10,2),
                                    help="Émissions CO2 collecte et traitement")
    distance_parcourue = fields.Float('Distance Parcourue (km)', digits=(8,2))
    consommation_carburant = fields.Float('Consommation Carburant (L)', digits=(8,2))
    
    # === IA ET OPTIMISATION ===
    optimisation_ia = fields.Text('Recommandations IA')
    score_efficacite = fields.Float('Score Efficacité', digits=(3,2), 
                                   help="Score 0-10 efficacité collecte")
    prediction_remplissage = fields.Float('Prédiction Remplissage (%)', digits=(5,2),
                                         help="Prédiction IA niveau futur")
    
    # === WORKFLOW ===
    state = fields.Selection([
        ('planifie', 'Planifiée'),
        ('en_cours', 'En Cours'),
        ('collecte', 'Collectée'),
        ('traitement', 'En Traitement'),
        ('terminee', 'Terminée'),
        ('retard', 'En Retard'),
        ('annulee', 'Annulée')
    ], 'État', default='planifie', required=True, tracking=True)
    
    priority = fields.Selection([
        ('0', 'Normale'),
        ('1', 'Élevée'),
        ('2', 'Urgente'),
        ('3', 'Critique')
    ], 'Priorité', default='0', tracking=True)
    
    # === RELATIONS ===
    intervention_st_id = fields.Many2one('st.intervention', 'Intervention ST',
                                        help="Lien intervention Services Techniques")
    vehicule_id = fields.Many2one('fleet.vehicle', 'Véhicule')
    equipe_ids = fields.Many2many('hr.employee', 'env_dechets_equipe_rel',
                                 'dechet_id', 'employee_id', 'Équipe Collecte')
    
    conteneur_ids = fields.One2many('env.conteneur', 'gestion_dechet_id', 'Conteneurs')
    nb_conteneurs = fields.Integer('Nombre Conteneurs', compute='_compute_nb_conteneurs')
    
    # === QUALITÉ ET CONFORMITÉ ===
    conforme_reglementation = fields.Boolean('Conforme Réglementation', default=True)
    certificat_traitement = fields.Binary('Certificat Traitement')
    certificat_filename = fields.Char('Nom Certificat')
    
    # === MÉTÉO ET CONDITIONS ===
    conditions_meteo = fields.Selection([
        ('ensoleille', 'Ensoleillé'),
        ('nuageux', 'Nuageux'),
        ('pluvieux', 'Pluvieux'),
        ('venteux', 'Venteux')
    ], 'Conditions Météo')
    temperature = fields.Float('Température (°C)', digits=(4,1))
    
    # === SYSTÈME ===
    currency_id = fields.Many2one('res.currency', default=lambda self: self.env.company.currency_id)
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)
    
    # === CONTRAINTES ===
    _sql_constraints = [
        ('tonnage_positif', 'CHECK(tonnage_collecte >= 0)', 
         'Le tonnage collecté doit être positif.'),
        ('niveau_remplissage_valide', 'CHECK(niveau_remplissage >= 0 AND niveau_remplissage <= 100)', 
         'Le niveau de remplissage doit être entre 0 et 100%.'),
        ('seuil_alerte_valide', 'CHECK(seuil_alerte > 0 AND seuil_alerte <= 100)', 
         'Le seuil d\'alerte doit être entre 0 et 100%.'),
    ]
    
    # === MÉTHODES CALCULÉES ===
    @api.depends('date_collecte', 'frequence_collecte')
    def _compute_prochaine_collecte(self):
        for record in self:
            if record.date_collecte and record.frequence_collecte != 'ponctuelle':
                if record.frequence_collecte == 'quotidienne':
                    record.date_prochaine_collecte = record.date_collecte + timedelta(days=1)
                elif record.frequence_collecte == 'bi_hebdomadaire':
                    record.date_prochaine_collecte = record.date_collecte + timedelta(days=3.5)
                elif record.frequence_collecte == 'hebdomadaire':
                    record.date_prochaine_collecte = record.date_collecte + timedelta(weeks=1)
                elif record.frequence_collecte == 'bi_mensuelle':
                    record.date_prochaine_collecte = record.date_collecte + timedelta(days=15)
                elif record.frequence_collecte == 'mensuelle':
                    record.date_prochaine_collecte = record.date_collecte + timedelta(days=30)
                else:
                    record.date_prochaine_collecte = False
            else:
                record.date_prochaine_collecte = False
    
    @api.depends('niveau_remplissage', 'seuil_alerte')
    def _compute_alerte_collecte(self):
        for record in self:
            record.alerte_collecte = record.niveau_remplissage >= record.seuil_alerte
    
    @api.depends('tonnage_recycle', 'tonnage_composte')
    def _compute_tonnage_valorise(self):
        for record in self:
            record.tonnage_valorise = record.tonnage_recycle + record.tonnage_composte
    
    @api.depends('tonnage_collecte', 'tonnage_recycle')
    def _compute_taux_recyclage(self):
        for record in self:
            if record.tonnage_collecte > 0:
                record.taux_recyclage = (record.tonnage_recycle / record.tonnage_collecte) * 100
            else:
                record.taux_recyclage = 0.0
    
    @api.depends('tonnage_collecte', 'tonnage_valorise')
    def _compute_taux_valorisation(self):
        for record in self:
            if record.tonnage_collecte > 0:
                record.taux_valorisation = (record.tonnage_valorise / record.tonnage_collecte) * 100
            else:
                record.taux_valorisation = 0.0
    
    @api.depends('cout_collecte', 'tonnage_collecte')
    def _compute_cout_unitaire(self):
        for record in self:
            if record.tonnage_collecte > 0:
                record.cout_unitaire = record.cout_collecte / record.tonnage_collecte
            else:
                record.cout_unitaire = 0.0
    
    @api.depends('conteneur_ids')
    def _compute_nb_conteneurs(self):
        for record in self:
            record.nb_conteneurs = len(record.conteneur_ids)
    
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
    
    @api.onchange('tonnage_recycle', 'prix_unitaire_recyclage')
    def _onchange_revenus_valorisation(self):
        if self.tonnage_recycle and self.prix_unitaire_recyclage:
            self.revenus_valorisation = self.tonnage_recycle * self.prix_unitaire_recyclage
    
    # === MÉTHODES MÉTIER ===
    @api.model
    def create(self, vals):
        """Création avec numérotation automatique"""
        if vals.get('name', _('Nouveau')) == _('Nouveau'):
            vals['name'] = self.env['ir.sequence'].next_by_code('env.gestion.dechets') or _('Nouveau')
        return super().create(vals)
    
    def write(self, vals):
        """Modification avec validation"""
        # Validation coordonnées GPS
        if 'coordonnees_gps' in vals and vals['coordonnees_gps']:
            self._valider_coordonnees_gps(vals['coordonnees_gps'])
        
        result = super().write(vals)
        
        # Déclenchement alertes si nécessaire
        if 'niveau_remplissage' in vals:
            self._verifier_alertes_collecte()
        
        return result
    
    def _valider_coordonnees_gps(self, coordonnees):
        """Validation coordonnées GPS Sénégal"""
        try:
            coords = coordonnees.split(',')
            if len(coords) != 2:
                raise ValueError()
            lat, lon = float(coords[0].strip()), float(coords[1].strip())
            # Validation coordonnées Sénégal approximatives
            if not (12.0 <= lat <= 16.5 and -17.5 <= lon <= -11.0):
                raise ValidationError(_("Les coordonnées doivent être au Sénégal."))
        except (ValueError, IndexError):
            raise ValidationError(_("Format coordonnées invalide. Utilisez: latitude,longitude"))
    
    def _verifier_alertes_collecte(self):
        """Vérification et génération alertes collecte"""
        for record in self.filtered('alerte_collecte'):
            # Génération alerte si pas déjà en cours
            if record.state == 'planifie':
                record.generer_alerte_collecte()
    
    def generer_alerte_collecte(self):
        """Génération alerte collecte urgente"""
        self.ensure_one()
        
        # Mise à jour priorité
        self.priority = '2'  # Urgente
        
        # Création intervention ST si zone liée
        if self.zone_collecte_id:
            intervention = self.env['st.intervention'].create({
                'name': f'Collecte urgente déchets - {self.name}',
                'commune_id': self.commune_id.id,
                'domaine_technique': 'dechets',
                'type_intervention': 'urgente',
                'description': f'Collecte urgente requise - Niveau: {self.niveau_remplissage}%',
                'coordonnees_gps': self.coordonnees_gps,
                'priority': '2',
                'zone_collecte_id': self.zone_collecte_id.id
            })
            self.intervention_st_id = intervention.id
        
        # Notification équipes
        self._envoyer_notification_alerte()
        
        # Log
        self.message_post(
            body=f"Alerte collecte générée - Niveau: {self.niveau_remplissage}%",
            message_type='notification'
        )
    
    def _envoyer_notification_alerte(self):
        """Envoi notification alerte collecte"""
        # Recherche responsables déchets
        responsables = self.env['res.users'].search([
            ('groups_id', 'in', [self.env.ref('mairie_environnement.group_env_agent').id])
        ])
        
        if responsables:
            self.env['mail.mail'].create({
                'subject': f'Alerte Collecte Déchets - {self.name}',
                'body_html': f"""
                    <p>Alerte collecte déchets urgente :</p>
                    <ul>
                        <li>Zone: {self.zone_collecte_id.name if self.zone_collecte_id else 'Non définie'}</li>
                        <li>Type: {dict(self._fields['type_dechet'].selection)[self.type_dechet]}</li>
                        <li>Niveau: {self.niveau_remplissage}%</li>
                        <li>Adresse: {self.adresse or 'Non définie'}</li>
                    </ul>
                    <p>Action requise immédiatement.</p>
                """,
                'recipient_ids': [(6, 0, responsables.mapped('partner_id.id'))]
            }).send()
    
    def optimiser_tournee_ia(self):
        """Optimisation tournée avec IA"""
        self.ensure_one()
        
        # Recherche autres collectes à proximité
        collectes_proximite = self.search([
            ('id', '!=', self.id),
            ('state', '=', 'planifie'),
            ('commune_id', '=', self.commune_id.id),
            ('date_collecte', '>=', fields.Date.today()),
            ('date_collecte', '<=', fields.Date.today() + timedelta(days=7))
        ])
        
        if not collectes_proximite:
            self.optimisation_ia = "Aucune optimisation possible - collecte isolée"
            return
        
        # Algorithme simple d'optimisation (à améliorer avec ML)
        optimisations = []
        
        # Groupement par type de déchet
        meme_type = collectes_proximite.filtered(lambda c: c.type_dechet == self.type_dechet)
        if meme_type:
            optimisations.append(f"Grouper avec {len(meme_type)} collectes même type")
        
        # Optimisation géographique
        if self.latitude and self.longitude:
            collectes_proches = []
            for collecte in collectes_proximite:
                if collecte.latitude and collecte.longitude:
                    # Calcul distance approximative
                    distance = self._calculer_distance(
                        self.latitude, self.longitude,
                        collecte.latitude, collecte.longitude
                    )
                    if distance < 2.0:  # 2km
                        collectes_proches.append((collecte, distance))
            
            if collectes_proches:
                collectes_proches.sort(key=lambda x: x[1])
                optimisations.append(f"Itinéraire optimisé avec {len(collectes_proches)} collectes proches")
        
        # Optimisation véhicule
        if self.vehicule_id:
            meme_vehicule = collectes_proximite.filtered(lambda c: c.vehicule_id == self.vehicule_id)
            if meme_vehicule:
                optimisations.append(f"Optimiser tournée véhicule {self.vehicule_id.name}")
        
        self.optimisation_ia = "\n".join(optimisations) if optimisations else "Aucune optimisation identifiée"
        
        # Calcul score efficacité
        self._calculer_score_efficacite()
    
    def _calculer_distance(self, lat1, lon1, lat2, lon2):
        """Calcul distance entre deux points GPS (formule haversine simplifiée)"""
        import math
        
        # Conversion en radians
        lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
        
        # Formule haversine
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        
        # Rayon terre en km
        r = 6371
        return c * r
    
    def _calculer_score_efficacite(self):
        """Calcul score efficacité collecte"""
        score = 5.0  # Score de base
        
        # Bonus taux valorisation
        if self.taux_valorisation > 50:
            score += 2.0
        elif self.taux_valorisation > 30:
            score += 1.0
        
        # Bonus coût unitaire
        if self.cout_unitaire > 0:
            cout_moyen = 150.0  # FCFA/kg moyen estimé
            if self.cout_unitaire < cout_moyen * 0.8:
                score += 1.5
            elif self.cout_unitaire < cout_moyen:
                score += 0.5
        
        # Bonus empreinte carbone
        if self.empreinte_carbone > 0:
            empreinte_moyenne = 2.0  # kg CO2/kg déchet estimé
            if self.empreinte_carbone < empreinte_moyenne * 0.8:
                score += 1.0
        
        # Malus retard
        if self.state == 'retard':
            score -= 2.0
        
        self.score_efficacite = max(0.0, min(10.0, score))
    
    def action_demarrer_collecte(self):
        """Démarrage collecte"""
        self.ensure_one()
        if self.state != 'planifie':
            raise UserError(_("La collecte doit être planifiée pour être démarrée."))
        
        self.write({
            'state': 'en_cours',
            'date_collecte': fields.Datetime.now()
        })
        
        # Notification équipe
        if self.equipe_ids:
            self.message_post(
                body=f"Collecte démarrée par {self.env.user.name}",
                partner_ids=self.equipe_ids.mapped('user_id.partner_id.id')
            )
    
    def action_terminer_collecte(self):
        """Finalisation collecte"""
        self.ensure_one()
        if self.state not in ['en_cours', 'collecte']:
            raise UserError(_("La collecte doit être en cours pour être terminée."))
        
        self.write({
            'state': 'terminee',
            'niveau_remplissage': 0.0  # Conteneur vidé
        })
        
        # Calcul automatique score efficacité
        self._calculer_score_efficacite()
        
        # Planification prochaine collecte
        if self.frequence_collecte != 'ponctuelle':
            self._planifier_prochaine_collecte()
    
    def _planifier_prochaine_collecte(self):
        """Planification automatique prochaine collecte"""
        if self.date_prochaine_collecte:
            self.copy({
                'name': self.env['ir.sequence'].next_by_code('env.gestion.dechets'),
                'date_collecte': self.date_prochaine_collecte,
                'state': 'planifie',
                'tonnage_collecte': 0.0,
                'tonnage_recycle': 0.0,
                'tonnage_composte': 0.0,
                'cout_collecte': 0.0,
                'niveau_remplissage': 0.0,
                'intervention_st_id': False
            })
    
    @api.model
    def cron_verifier_alertes_collecte(self):
        """Cron vérification alertes collecte"""
        collectes_alerte = self.search([
            ('alerte_collecte', '=', True),
            ('state', '=', 'planifie')
        ])
        
        for collecte in collectes_alerte:
            collecte.generer_alerte_collecte()
        
        _logger.info(f"Vérification alertes collecte: {len(collectes_alerte)} alertes traitées")
    
    @api.model
    def cron_optimisation_tournees(self):
        """Cron optimisation tournées IA"""
        collectes_planifiees = self.search([
            ('state', '=', 'planifie'),
            ('date_collecte', '>=', fields.Date.today()),
            ('date_collecte', '<=', fields.Date.today() + timedelta(days=3))
        ])
        
        for collecte in collectes_planifiees:
            collecte.optimiser_tournee_ia()
        
        _logger.info(f"Optimisation tournées: {len(collectes_planifiees)} collectes optimisées")


class EnvConteneur(models.Model):
    """Conteneurs déchets avec IoT"""
    _name = 'env.conteneur'
    _description = 'Conteneur Déchets'
    _order = 'zone_id, name'
    
    # === IDENTIFICATION ===
    name = fields.Char('Référence Conteneur', required=True)
    gestion_dechet_id = fields.Many2one('env.gestion.dechets', 'Gestion Déchets')
    zone_id = fields.Many2one('st.zone.collecte', 'Zone')
    
    # === CARACTÉRISTIQUES ===
    type_conteneur = fields.Selection([
        ('bac_roulant', 'Bac Roulant'),
        ('conteneur_enterre', 'Conteneur Enterré'),
        ('benne', 'Benne'),
        ('compacteur', 'Compacteur')
    ], 'Type Conteneur', required=True)
    
    capacite = fields.Float('Capacité (L)', required=True, digits=(8,1))
    materiau = fields.Selection([
        ('plastique', 'Plastique'),
        ('metal', 'Métal'),
        ('composite', 'Composite')
    ], 'Matériau', default='plastique')
    
    # === LOCALISATION ===
    coordonnees_gps = fields.Char('Coordonnées GPS')
    adresse = fields.Char('Adresse')
    
    # === IOT ===
    capteur_id = fields.Many2one('env.capteur.iot', 'Capteur IoT')
    niveau_actuel = fields.Float('Niveau Actuel (%)', digits=(5,2))
    derniere_mesure = fields.Datetime('Dernière Mesure')
    
    # === ÉTAT ===
    state = fields.Selection([
        ('operationnel', 'Opérationnel'),
        ('maintenance', 'Maintenance'),
        ('hors_service', 'Hors Service')
    ], 'État', default='operationnel')
    
    date_installation = fields.Date('Date Installation')
    date_derniere_maintenance = fields.Date('Dernière Maintenance')
    
    def action_vider_conteneur(self):
        """Action vidage conteneur"""
        self.write({
            'niveau_actuel': 0.0,
            'derniere_mesure': fields.Datetime.now()
        })
        
        # Mise à jour gestion déchets liée
        if self.gestion_dechet_id:
            self.gestion_dechet_id.niveau_remplissage = 0.0