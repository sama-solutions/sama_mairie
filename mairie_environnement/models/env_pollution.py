# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import datetime, timedelta
import logging
import json

_logger = logging.getLogger(__name__)

class EnvPollution(models.Model):
    """Monitoring pollution environnementale temps réel"""
    _name = 'env.pollution'
    _description = 'Monitoring Pollution Environnementale'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date_mesure desc, niveau_alerte desc'
    
    # === IDENTIFICATION ===
    name = fields.Char('Référence Mesure', required=True, default=lambda self: _('Nouveau'),
                      copy=False, readonly=True)
    commune_id = fields.Many2one('res.company', 'Commune', required=True, 
                                default=lambda self: self.env.company, tracking=True)
    station_mesure_id = fields.Many2one('env.station.mesure', 'Station Mesure')
    capteur_id = fields.Many2one('env.capteur.iot', 'Capteur IoT')
    
    # === LOCALISATION ===
    coordonnees_gps = fields.Char('Coordonnées GPS', help="Format: latitude,longitude")
    latitude = fields.Float('Latitude', digits=(10,7))
    longitude = fields.Float('Longitude', digits=(10,7))
    altitude = fields.Float('Altitude (m)', digits=(8,2))
    adresse = fields.Char('Adresse')
    quartier = fields.Char('Quartier')
    
    # === TYPE POLLUTION ===
    type_pollution = fields.Selection([
        ('air', 'Pollution Atmosphérique'),
        ('eau', 'Pollution Hydrique'),
        ('sol', 'Pollution Sols'),
        ('bruit', 'Pollution Sonore'),
        ('lumineuse', 'Pollution Lumineuse'),
        ('visuelle', 'Pollution Visuelle'),
        ('olfactive', 'Pollution Olfactive')
    ], 'Type Pollution', required=True, tracking=True)
    
    sous_type = fields.Char('Sous-type Pollution', help="Précision type pollution")
    
    # === MESURES TEMPORELLES ===
    date_mesure = fields.Datetime('Date Mesure', default=fields.Datetime.now, 
                                 required=True, tracking=True)
    duree_mesure = fields.Integer('Durée Mesure (minutes)', default=5)
    
    # === VALEUR PRINCIPALE ===
    valeur_mesuree = fields.Float('Valeur Mesurée', digits=(10,4), required=True, tracking=True)
    unite_mesure = fields.Char('Unité Mesure', required=True)
    
    # === PARAMÈTRES SPÉCIFIQUES AIR ===
    pm25 = fields.Float('PM2.5 (µg/m³)', digits=(8,2), 
                       help="Particules fines diamètre < 2.5 µm")
    pm10 = fields.Float('PM10 (µg/m³)', digits=(8,2),
                       help="Particules diamètre < 10 µm")
    no2 = fields.Float('NO2 (µg/m³)', digits=(8,2),
                      help="Dioxyde d'azote")
    o3 = fields.Float('O3 (µg/m³)', digits=(8,2),
                     help="Ozone troposphérique")
    co = fields.Float('CO (mg/m³)', digits=(8,2),
                     help="Monoxyde de carbone")
    so2 = fields.Float('SO2 (µg/m³)', digits=(8,2),
                      help="Dioxyde de soufre")
    nh3 = fields.Float('NH3 (µg/m³)', digits=(8,2),
                      help="Ammoniac")
    
    # === PARAMÈTRES SPÉCIFIQUES EAU ===
    ph_eau = fields.Float('pH', digits=(3,1))
    turbidite = fields.Float('Turbidité (NTU)', digits=(8,2))
    conductivite = fields.Float('Conductivité (µS/cm)', digits=(8,2))
    oxygene_dissous = fields.Float('Oxygène Dissous (mg/L)', digits=(6,2))
    dbo5 = fields.Float('DBO5 (mg/L)', digits=(6,2), help="Demande Biologique Oxygène")
    dco = fields.Float('DCO (mg/L)', digits=(6,2), help="Demande Chimique Oxygène")
    nitrates = fields.Float('Nitrates (mg/L)', digits=(6,2))
    phosphates = fields.Float('Phosphates (mg/L)', digits=(6,2))
    
    # === PARAMÈTRES SPÉCIFIQUES SOL ===
    ph_sol = fields.Float('pH Sol', digits=(3,1))
    metaux_lourds = fields.Float('Métaux Lourds (mg/kg)', digits=(8,2))
    hydrocarbures = fields.Float('Hydrocarbures (mg/kg)', digits=(8,2))
    pesticides = fields.Float('Pesticides (mg/kg)', digits=(8,2))
    
    # === PARAMÈTRES SPÉCIFIQUES BRUIT ===
    niveau_bruit_db = fields.Float('Niveau Bruit (dB)', digits=(5,1))
    frequence_dominante = fields.Float('Fréquence Dominante (Hz)', digits=(8,1))
    type_bruit = fields.Selection([
        ('trafic', 'Trafic Routier'),
        ('aerien', 'Trafic Aérien'),
        ('industriel', 'Industriel'),
        ('chantier', 'Chantier'),
        ('commercial', 'Commercial'),
        ('domestique', 'Domestique')
    ], 'Type Bruit')
    
    # === QUALITÉ ET SEUILS ===
    seuil_info = fields.Float('Seuil Information', digits=(10,4))
    seuil_alerte = fields.Float('Seuil Alerte', digits=(10,4))
    seuil_urgence = fields.Float('Seuil Urgence', digits=(10,4))
    
    indice_qualite = fields.Selection([
        ('excellent', 'Excellent (0-25)'),
        ('bon', 'Bon (26-50)'),
        ('moyen', 'Moyen (51-75)'),
        ('mauvais', 'Mauvais (76-100)'),
        ('tres_mauvais', 'Très Mauvais (>100)'),
        ('dangereux', 'Dangereux (>150)')
    ], 'Indice Qualité', compute='_compute_indice_qualite', store=True)
    
    indice_numerique = fields.Float('Indice Numérique', compute='_compute_indice_numerique', 
                                   store=True, digits=(5,1))
    
    # === ALERTES ===
    alerte_active = fields.Boolean('Alerte Active', compute='_compute_alerte_active', store=True)
    niveau_alerte = fields.Selection([
        ('info', 'Information'),
        ('attention', 'Attention'),
        ('alerte', 'Alerte'),
        ('urgence', 'Urgence'),
        ('critique', 'Critique')
    ], 'Niveau Alerte', compute='_compute_niveau_alerte', store=True, tracking=True)
    
    alerte_envoyee = fields.Boolean('Alerte Envoyée', default=False)
    date_alerte = fields.Datetime('Date Alerte')
    
    # === CONDITIONS MÉTÉOROLOGIQUES ===
    temperature = fields.Float('Température (°C)', digits=(4,1))
    humidite = fields.Float('Humidité (%)', digits=(5,2))
    pression_atmospherique = fields.Float('Pression (hPa)', digits=(7,2))
    vitesse_vent = fields.Float('Vitesse Vent (km/h)', digits=(5,1))
    direction_vent = fields.Float('Direction Vent (°)', digits=(5,1))
    precipitation = fields.Float('Précipitation (mm)', digits=(6,2))
    
    # === SOURCES POLLUTION ===
    source_principale = fields.Selection([
        ('trafic', 'Trafic Routier'),
        ('industrie', 'Industrie'),
        ('domestique', 'Domestique'),
        ('agriculture', 'Agriculture'),
        ('naturelle', 'Naturelle'),
        ('inconnue', 'Inconnue')
    ], 'Source Principale')
    
    sources_secondaires = fields.Text('Sources Secondaires')
    
    # === ACTIONS ET INTERVENTIONS ===
    actions_correctives = fields.Text('Actions Correctives')
    interventions_ids = fields.One2many('st.intervention', 'pollution_id', 'Interventions ST')
    nb_interventions = fields.Integer('Nombre Interventions', compute='_compute_nb_interventions')
    
    recommandations = fields.Text('Recommandations')
    mesures_urgence = fields.Text('Mesures d\'Urgence')
    
    # === IMPACT SANTÉ ===
    impact_sante = fields.Selection([
        ('negligeable', 'Négligeable'),
        ('faible', 'Faible'),
        ('modere', 'Modéré'),
        ('eleve', 'Élevé'),
        ('severe', 'Sévère')
    ], 'Impact Santé', compute='_compute_impact_sante', store=True)
    
    populations_sensibles = fields.Boolean('Populations Sensibles Affectées')
    recommandations_sante = fields.Text('Recommandations Santé')
    
    # === VALIDATION ET QUALITÉ ===
    donnee_validee = fields.Boolean('Donnée Validée', default=False)
    validee_par = fields.Many2one('res.users', 'Validée par')
    date_validation = fields.Datetime('Date Validation')
    
    qualite_donnee = fields.Selection([
        ('excellente', 'Excellente'),
        ('bonne', 'Bonne'),
        ('moyenne', 'Moyenne'),
        ('douteuse', 'Douteuse'),
        ('invalide', 'Invalide')
    ], 'Qualité Donnée', default='bonne')
    
    # === DONNÉES PUBLIQUES ===
    public = fields.Boolean('Donnée Publique', default=True,
                           help="Visible sur portail citoyen")
    diffusion_autorisee = fields.Boolean('Diffusion Autorisée', default=True)
    
    # === SYSTÈME ===
    active = fields.Boolean('Actif', default=True)
    
    # === CONTRAINTES ===
    _sql_constraints = [
        ('valeur_positive', 'CHECK(valeur_mesuree >= 0)', 
         'La valeur mesurée doit être positive.'),
        ('duree_positive', 'CHECK(duree_mesure > 0)', 
         'La durée de mesure doit être positive.'),
        ('pm25_positif', 'CHECK(pm25 >= 0)', 'PM2.5 doit être positif.'),
        ('pm10_positif', 'CHECK(pm10 >= 0)', 'PM10 doit être positif.'),
        ('niveau_bruit_valide', 'CHECK(niveau_bruit_db >= 0 AND niveau_bruit_db <= 200)', 
         'Le niveau de bruit doit être entre 0 et 200 dB.'),
    ]
    
    # === MÉTHODES CALCULÉES ===
    @api.depends('valeur_mesuree', 'type_pollution', 'pm25', 'pm10', 'no2', 'o3', 'niveau_bruit_db')
    def _compute_indice_qualite(self):
        for record in self:
            indice = record._calculer_indice_qualite()
            if indice <= 25:
                record.indice_qualite = 'excellent'
            elif indice <= 50:
                record.indice_qualite = 'bon'
            elif indice <= 75:
                record.indice_qualite = 'moyen'
            elif indice <= 100:
                record.indice_qualite = 'mauvais'
            elif indice <= 150:
                record.indice_qualite = 'tres_mauvais'
            else:
                record.indice_qualite = 'dangereux'
    
    @api.depends('valeur_mesuree', 'type_pollution', 'pm25', 'pm10', 'no2', 'o3', 'niveau_bruit_db')
    def _compute_indice_numerique(self):
        for record in self:
            record.indice_numerique = record._calculer_indice_qualite()
    
    @api.depends('valeur_mesuree', 'seuil_alerte', 'seuil_urgence')
    def _compute_alerte_active(self):
        for record in self:
            record.alerte_active = (record.seuil_alerte > 0 and 
                                   record.valeur_mesuree >= record.seuil_alerte)
    
    @api.depends('valeur_mesuree', 'seuil_info', 'seuil_alerte', 'seuil_urgence', 'indice_numerique')
    def _compute_niveau_alerte(self):
        for record in self:
            if record.seuil_urgence > 0 and record.valeur_mesuree >= record.seuil_urgence:
                record.niveau_alerte = 'urgence'
            elif record.seuil_alerte > 0 and record.valeur_mesuree >= record.seuil_alerte:
                record.niveau_alerte = 'alerte'
            elif record.seuil_info > 0 and record.valeur_mesuree >= record.seuil_info:
                record.niveau_alerte = 'attention'
            elif record.indice_numerique > 150:
                record.niveau_alerte = 'critique'
            else:
                record.niveau_alerte = 'info'
    
    @api.depends('interventions_ids')
    def _compute_nb_interventions(self):
        for record in self:
            record.nb_interventions = len(record.interventions_ids)
    
    @api.depends('indice_numerique', 'type_pollution')
    def _compute_impact_sante(self):
        for record in self:
            if record.indice_numerique <= 25:
                record.impact_sante = 'negligeable'
            elif record.indice_numerique <= 50:
                record.impact_sante = 'faible'
            elif record.indice_numerique <= 75:
                record.impact_sante = 'modere'
            elif record.indice_numerique <= 100:
                record.impact_sante = 'eleve'
            else:
                record.impact_sante = 'severe'
    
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
    
    @api.onchange('type_pollution')
    def _onchange_type_pollution(self):
        """Mise à jour seuils selon type pollution et configuration"""
        if self.type_pollution:
            config = self.env['env.configuration'].get_configuration(self.commune_id.id)
            
            if self.type_pollution == 'air':
                self.seuil_alerte = config.seuil_alerte_pm25
                self.seuil_urgence = config.seuil_urgence_pm25
                self.unite_mesure = 'µg/m³'
            elif self.type_pollution == 'bruit':
                self.seuil_alerte = config.seuil_alerte_bruit
                self.seuil_urgence = config.seuil_alerte_bruit + 10
                self.unite_mesure = 'dB'
            elif self.type_pollution == 'eau':
                self.unite_mesure = 'mg/L'
            elif self.type_pollution == 'sol':
                self.unite_mesure = 'mg/kg'
    
    # === MÉTHODES MÉTIER ===
    @api.model
    def create(self, vals):
        """Création avec numérotation automatique"""
        if vals.get('name', _('Nouveau')) == _('Nouveau'):
            vals['name'] = self.env['ir.sequence'].next_by_code('env.pollution') or _('Nouveau')
        
        result = super().create(vals)
        
        # Vérification alertes immédiate
        result._verifier_alertes()
        
        return result
    
    def write(self, vals):
        """Modification avec vérification alertes"""
        result = super().write(vals)
        
        # Vérification alertes si valeur modifiée
        if 'valeur_mesuree' in vals or any(param in vals for param in ['pm25', 'pm10', 'no2', 'o3']):
            self._verifier_alertes()
        
        return result
    
    def _calculer_indice_qualite(self):
        """Calcul indice qualité selon normes OMS/UE/Sénégal"""
        self.ensure_one()
        
        if self.type_pollution == 'air':
            # Calcul indice air composite
            indices = []
            
            if self.pm25 > 0:
                # Norme OMS PM2.5: 15 µg/m³ annuel, 45 µg/m³ 24h
                indice_pm25 = (self.pm25 / 15.0) * 50
                indices.append(indice_pm25)
            
            if self.pm10 > 0:
                # Norme OMS PM10: 45 µg/m³ annuel, 90 µg/m³ 24h
                indice_pm10 = (self.pm10 / 45.0) * 50
                indices.append(indice_pm10)
            
            if self.no2 > 0:
                # Norme OMS NO2: 25 µg/m³ annuel
                indice_no2 = (self.no2 / 25.0) * 50
                indices.append(indice_no2)
            
            if self.o3 > 0:
                # Norme UE O3: 120 µg/m³ 8h
                indice_o3 = (self.o3 / 120.0) * 50
                indices.append(indice_o3)
            
            if self.co > 0:
                # Norme OMS CO: 10 mg/m³ 8h
                indice_co = (self.co / 10.0) * 50
                indices.append(indice_co)
            
            # Indice = maximum des polluants
            return max(indices) if indices else 0.0
            
        elif self.type_pollution == 'bruit':
            # Calcul indice bruit
            if self.niveau_bruit_db > 0:
                # Norme OMS: 55 dB jour, 40 dB nuit
                seuil_reference = 55.0
                return (self.niveau_bruit_db / seuil_reference) * 50
            
        elif self.type_pollution == 'eau':
            # Calcul indice eau composite (simplifié)
            indices = []
            
            if self.ph_eau > 0:
                # pH optimal: 6.5-8.5
                if 6.5 <= self.ph_eau <= 8.5:
                    indice_ph = 25
                else:
                    indice_ph = abs(self.ph_eau - 7.5) * 20
                indices.append(indice_ph)
            
            if self.oxygene_dissous > 0:
                # Oxygène dissous optimal: >6 mg/L
                if self.oxygene_dissous >= 6:
                    indice_o2 = 25
                else:
                    indice_o2 = 100 - (self.oxygene_dissous / 6.0) * 75
                indices.append(indice_o2)
            
            return max(indices) if indices else 0.0
        
        # Indice générique basé sur valeur mesurée
        return min(self.valeur_mesuree, 200.0)
    
    def _verifier_alertes(self):
        """Vérification et génération alertes pollution"""
        for record in self.filtered('alerte_active'):
            if not record.alerte_envoyee:
                record.generer_alerte_pollution()
    
    def generer_alerte_pollution(self):
        """Génération alerte pollution"""
        self.ensure_one()
        
        # Marquage alerte envoyée
        self.write({
            'alerte_envoyee': True,
            'date_alerte': fields.Datetime.now()
        })
        
        # Création intervention ST si nécessaire
        if self.niveau_alerte in ['alerte', 'urgence', 'critique']:
            self._creer_intervention_urgence()
        
        # Notification autorités et citoyens
        self._envoyer_notifications_alerte()
        
        # Recommandations santé automatiques
        self._generer_recommandations_sante()
        
        # Log alerte
        self.message_post(
            body=f"Alerte pollution générée - Niveau: {self.niveau_alerte}, "
                 f"Valeur: {self.valeur_mesuree} {self.unite_mesure}",
            message_type='notification'
        )
    
    def _creer_intervention_urgence(self):
        """Création intervention urgence pollution"""
        intervention = self.env['st.intervention'].create({
            'name': f'Intervention pollution {self.type_pollution} - {self.name}',
            'commune_id': self.commune_id.id,
            'domaine_technique': 'environnement',
            'type_intervention': 'urgente',
            'description': f'Intervention urgente pollution {self.type_pollution}\n'
                          f'Niveau: {self.niveau_alerte}\n'
                          f'Valeur: {self.valeur_mesuree} {self.unite_mesure}\n'
                          f'Indice qualité: {self.indice_numerique:.1f}',
            'coordonnees_gps': self.coordonnees_gps,
            'priority': '3' if self.niveau_alerte == 'critique' else '2',
            'pollution_id': self.id
        })
        
        return intervention
    
    def _envoyer_notifications_alerte(self):
        """Envoi notifications alerte pollution"""
        # Notification équipes environnement
        responsables = self.env['res.users'].search([
            ('groups_id', 'in', [self.env.ref('mairie_environnement.group_env_agent').id])
        ])
        
        if responsables:
            self.env['mail.mail'].create({
                'subject': f'ALERTE POLLUTION {self.type_pollution.upper()} - {self.niveau_alerte.upper()}',
                'body_html': self._generer_email_alerte(),
                'recipient_ids': [(6, 0, responsables.mapped('partner_id.id'))]
            }).send()
        
        # Notification citoyens si pollution publique et sévère
        if self.public and self.niveau_alerte in ['urgence', 'critique']:
            self._notifier_citoyens_alerte()
    
    def _generer_email_alerte(self):
        """Génération email alerte pollution"""
        return f"""
            <h2>🚨 ALERTE POLLUTION {self.type_pollution.upper()}</h2>
            
            <p><strong>Niveau d'alerte:</strong> {dict(self._fields['niveau_alerte'].selection)[self.niveau_alerte]}</p>
            <p><strong>Localisation:</strong> {self.adresse or self.coordonnees_gps or 'Non définie'}</p>
            <p><strong>Valeur mesurée:</strong> {self.valeur_mesuree} {self.unite_mesure}</p>
            <p><strong>Indice qualité:</strong> {self.indice_numerique:.1f} ({dict(self._fields['indice_qualite'].selection)[self.indice_qualite]})</p>
            <p><strong>Date mesure:</strong> {self.date_mesure}</p>
            
            {self._generer_details_pollution()}
            
            <h3>Actions requises:</h3>
            <ul>
                <li>Vérification immédiate sur site</li>
                <li>Identification source pollution</li>
                <li>Mise en place mesures correctives</li>
                <li>Suivi évolution situation</li>
            </ul>
            
            <p><em>Alerte générée automatiquement par le système SAMA MAIRIE Environnement</em></p>
        """
    
    def _generer_details_pollution(self):
        """Génération détails spécifiques pollution"""
        if self.type_pollution == 'air':
            details = "<h3>Détails pollution atmosphérique:</h3><ul>"
            if self.pm25 > 0:
                details += f"<li>PM2.5: {self.pm25} µg/m³</li>"
            if self.pm10 > 0:
                details += f"<li>PM10: {self.pm10} µg/m³</li>"
            if self.no2 > 0:
                details += f"<li>NO2: {self.no2} µg/m³</li>"
            if self.o3 > 0:
                details += f"<li>O3: {self.o3} µg/m³</li>"
            details += "</ul>"
            return details
        elif self.type_pollution == 'bruit':
            return f"<p><strong>Niveau sonore:</strong> {self.niveau_bruit_db} dB</p>"
        return ""
    
    def _notifier_citoyens_alerte(self):
        """Notification citoyens alerte pollution sévère"""
        # Recherche citoyens abonnés notifications
        citoyens = self.env['res.partner'].search([
            ('is_company', '=', False),
            ('mobile', '!=', False),
            ('notification_pollution', '=', True)  # Champ à ajouter
        ])
        
        message_sms = f"🚨 ALERTE POLLUTION {self.type_pollution.upper()} - " \
                     f"Niveau {self.niveau_alerte} détecté. " \
                     f"Évitez zone {self.quartier or 'concernée'}. " \
                     f"Info: mairie-environnement.sn"
        
        # Envoi SMS (à implémenter avec provider SMS)
        for citoyen in citoyens:
            # self.env['sms.sms'].create({...})
            pass
    
    def _generer_recommandations_sante(self):
        """Génération recommandations santé automatiques"""
        recommandations = []
        
        if self.type_pollution == 'air':
            if self.niveau_alerte in ['alerte', 'urgence', 'critique']:
                recommandations.extend([
                    "Éviter les activités physiques intenses en extérieur",
                    "Fermer les fenêtres et utiliser la climatisation en mode recyclage",
                    "Porter un masque de protection (N95) si sortie nécessaire",
                    "Populations sensibles: rester à l'intérieur"
                ])
                
                if self.pm25 > 50:
                    recommandations.append("Risque élevé pour personnes asthmatiques et cardiaques")
                
        elif self.type_pollution == 'bruit':
            if self.niveau_bruit_db > 70:
                recommandations.extend([
                    "Éviter exposition prolongée",
                    "Utiliser protections auditives si nécessaire",
                    "Fermer les fenêtres côté source de bruit"
                ])
        
        elif self.type_pollution == 'eau':
            if self.niveau_alerte in ['alerte', 'urgence']:
                recommandations.extend([
                    "Ne pas consommer l'eau du robinet",
                    "Utiliser eau en bouteille pour boisson et cuisine",
                    "Éviter contact direct avec l'eau"
                ])
        
        if recommandations:
            self.recommandations_sante = "\n".join(f"• {rec}" for rec in recommandations)
    
    def valider_donnee(self):
        """Validation donnée pollution"""
        self.ensure_one()
        
        if self.donnee_validee:
            raise UserError(_("Cette donnée est déjà validée."))
        
        self.write({
            'donnee_validee': True,
            'validee_par': self.env.user.id,
            'date_validation': fields.Datetime.now(),
            'qualite_donnee': 'excellente'
        })
        
        self.message_post(
            body=f"Donnée validée par {self.env.user.name}",
            message_type='notification'
        )
    
    def action_generer_rapport_pollution(self):
        """Génération rapport pollution détaillé"""
        self.ensure_one()
        
        # Création rapport (à implémenter)
        rapport_data = {
            'pollution_id': self.id,
            'type_pollution': self.type_pollution,
            'valeur_mesuree': self.valeur_mesuree,
            'indice_qualite': self.indice_numerique,
            'niveau_alerte': self.niveau_alerte,
            'recommandations': self.recommandations_sante,
            'date_generation': fields.Datetime.now()
        }
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Rapport Généré'),
                'message': _('Rapport pollution généré avec succès.'),
                'type': 'success',
                'sticky': False,
            }
        }
    
    @api.model
    def cron_verifier_alertes_pollution(self):
        """Cron vérification alertes pollution"""
        # Recherche mesures récentes non traitées
        mesures_recentes = self.search([
            ('date_mesure', '>=', fields.Datetime.now() - timedelta(hours=1)),
            ('alerte_active', '=', True),
            ('alerte_envoyee', '=', False)
        ])
        
        for mesure in mesures_recentes:
            mesure.generer_alerte_pollution()
        
        _logger.info(f"Vérification alertes pollution: {len(mesures_recentes)} alertes traitées")
    
    @api.model
    def cron_nettoyage_donnees_anciennes(self):
        """Nettoyage données pollution anciennes"""
        # Suppression données > 2 ans (sauf alertes)
        date_limite = fields.Datetime.now() - timedelta(days=730)
        
        donnees_anciennes = self.search([
            ('date_mesure', '<', date_limite),
            ('niveau_alerte', '=', 'info'),
            ('donnee_validee', '=', False)
        ])
        
        nb_supprimees = len(donnees_anciennes)
        donnees_anciennes.unlink()
        
        _logger.info(f"Nettoyage données pollution: {nb_supprimees} enregistrements supprimés")


class EnvStationMesure(models.Model):
    """Stations mesure pollution"""
    _name = 'env.station.mesure'
    _description = 'Station Mesure Pollution'
    _order = 'commune_id, name'
    
    # === IDENTIFICATION ===
    name = fields.Char('Nom Station', required=True)
    code = fields.Char('Code Station', size=20, required=True)
    commune_id = fields.Many2one('res.company', 'Commune', required=True)
    
    # === LOCALISATION ===
    coordonnees_gps = fields.Char('Coordonnées GPS', required=True)
    latitude = fields.Float('Latitude', digits=(10,7))
    longitude = fields.Float('Longitude', digits=(10,7))
    altitude = fields.Float('Altitude (m)', digits=(8,2))
    adresse = fields.Char('Adresse')
    
    # === CONFIGURATION ===
    types_pollution = fields.Selection([
        ('air', 'Air'),
        ('eau', 'Eau'),
        ('sol', 'Sol'),
        ('bruit', 'Bruit'),
        ('multi', 'Multi-paramètres')
    ], 'Types Pollution', default='air', required=True)
    
    # === CAPTEURS ===
    capteurs_ids = fields.One2many('env.capteur.iot', 'station_id', 'Capteurs')
    nb_capteurs = fields.Integer('Nombre Capteurs', compute='_compute_nb_capteurs')
    
    # === MESURES ===
    mesures_ids = fields.One2many('env.pollution', 'station_mesure_id', 'Mesures')
    nb_mesures = fields.Integer('Nombre Mesures', compute='_compute_nb_mesures')
    derniere_mesure = fields.Datetime('Dernière Mesure', compute='_compute_derniere_mesure')
    
    # === ÉTAT ===
    state = fields.Selection([
        ('operationnelle', 'Opérationnelle'),
        ('maintenance', 'Maintenance'),
        ('hors_service', 'Hors Service')
    ], 'État', default='operationnelle')
    
    date_installation = fields.Date('Date Installation')
    date_derniere_maintenance = fields.Date('Dernière Maintenance')
    
    # === CONTRAINTES ===
    _sql_constraints = [
        ('code_unique', 'UNIQUE(code)', 'Le code station doit être unique.'),
    ]
    
    @api.depends('capteurs_ids')
    def _compute_nb_capteurs(self):
        for record in self:
            record.nb_capteurs = len(record.capteurs_ids)
    
    @api.depends('mesures_ids')
    def _compute_nb_mesures(self):
        for record in self:
            record.nb_mesures = len(record.mesures_ids)
    
    @api.depends('mesures_ids.date_mesure')
    def _compute_derniere_mesure(self):
        for record in self:
            if record.mesures_ids:
                record.derniere_mesure = max(record.mesures_ids.mapped('date_mesure'))
            else:
                record.derniere_mesure = False
    
    def action_test_capteurs(self):
        """Test fonctionnement capteurs station"""
        self.ensure_one()
        
        capteurs_actifs = self.capteurs_ids.filtered(lambda c: c.state == 'actif')
        capteurs_defaillants = self.capteurs_ids.filtered(lambda c: c.state == 'defaillant')
        
        message = f"Station {self.name}:\n"
        message += f"• Capteurs actifs: {len(capteurs_actifs)}\n"
        message += f"• Capteurs défaillants: {len(capteurs_defaillants)}\n"
        message += f"• Dernière mesure: {self.derniere_mesure or 'Aucune'}"
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Test Station'),
                'message': message,
                'type': 'info',
                'sticky': True,
            }
        }