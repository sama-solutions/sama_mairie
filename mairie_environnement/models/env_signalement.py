# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
import logging

_logger = logging.getLogger(__name__)

class EnvSignalementCitoyen(models.Model):
    """Signalements citoyens environnementaux"""
    _name = 'env.signalement.citoyen'
    _description = 'Signalement Citoyen Environnemental'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date_signalement desc, priority desc'
    
    # === IDENTIFICATION ===
    name = fields.Char('Référence', required=True, default=lambda self: _('Nouveau'), 
                      copy=False, readonly=True, tracking=True)
    commune_id = fields.Many2one('res.company', 'Commune', required=True, 
                                default=lambda self: self.env.company)
    
    # === CITOYEN ===
    nom_citoyen = fields.Char('Nom Citoyen', required=True)
    email_citoyen = fields.Char('Email Citoyen', required=True)
    telephone_citoyen = fields.Char('Téléphone Citoyen')
    citoyen_id = fields.Many2one('res.partner', 'Citoyen Enregistré')
    
    # === SIGNALEMENT ===
    type_signalement = fields.Selection([
        ('pollution_air', 'Pollution Atmosphérique'),
        ('pollution_eau', 'Pollution de l\'Eau'),
        ('pollution_bruit', 'Nuisance Sonore'),
        ('pollution_sol', 'Pollution du Sol'),
        ('dechets_sauvages', 'Dépôt Sauvage de Déchets'),
        ('degradation_espaces', 'Dégradation Espaces Verts'),
        ('nuisance_olfactive', 'Nuisance Olfactive'),
        ('eclairage_defaillant', 'Éclairage Public Défaillant'),
        ('autre', 'Autre Problème Environnemental')
    ], 'Type Signalement', required=True, tracking=True)
    
    sous_type = fields.Char('Sous-type', help="Précision type signalement")
    
    # === DESCRIPTION ===
    description = fields.Text('Description Problème', required=True)
    urgence_percue = fields.Selection([
        ('faible', 'Faible'),
        ('moyenne', 'Moyenne'),
        ('elevee', 'Élevée'),
        ('critique', 'Critique')
    ], 'Urgence Perçue', default='moyenne')
    
    # === LOCALISATION ===
    localisation = fields.Char('Localisation', required=True, 
                              help="Adresse ou description lieu")
    coordonnees_gps = fields.Char('Coordonnées GPS', help="Format: latitude,longitude")
    latitude = fields.Float('Latitude', digits=(10,7))
    longitude = fields.Float('Longitude', digits=(10,7))
    quartier = fields.Char('Quartier')
    
    # === TEMPORALITÉ ===
    date_signalement = fields.Datetime('Date Signalement', default=fields.Datetime.now, 
                                      required=True, tracking=True)
    date_constat = fields.Datetime('Date Constat', help="Quand le problème a été constaté")
    frequence_probleme = fields.Selection([
        ('ponctuel', 'Ponctuel'),
        ('occasionnel', 'Occasionnel'),
        ('frequent', 'Fréquent'),
        ('permanent', 'Permanent')
    ], 'Fréquence Problème', default='ponctuel')
    
    # === PREUVES ===
    photos = fields.Many2many('ir.attachment', 'env_signalement_photos_rel',
                             'signalement_id', 'attachment_id', 'Photos')
    nb_photos = fields.Integer('Nombre Photos', compute='_compute_nb_photos')
    
    # === WORKFLOW ===
    state = fields.Selection([
        ('nouveau', 'Nouveau'),
        ('en_cours', 'En Cours de Traitement'),
        ('analyse', 'En Analyse'),
        ('intervention', 'Intervention Programmée'),
        ('resolu', 'Résolu'),
        ('rejete', 'Rejeté'),
        ('clos', 'Clos')
    ], 'État', default='nouveau', required=True, tracking=True)
    
    priority = fields.Selection([
        ('0', 'Normale'),
        ('1', 'Élevée'),
        ('2', 'Urgente'),
        ('3', 'Critique')
    ], 'Priorité', default='0', tracking=True)
    
    # === TRAITEMENT ===
    responsable_id = fields.Many2one('res.users', 'Responsable Traitement')
    date_prise_en_charge = fields.Datetime('Date Prise en Charge')
    date_resolution = fields.Datetime('Date Résolution')
    
    # === INTERVENTION ===
    intervention_id = fields.Many2one('st.intervention', 'Intervention Créée')
    pollution_id = fields.Many2one('env.pollution', 'Mesure Pollution Liée')
    
    # === RÉPONSE ===
    reponse_municipale = fields.Text('Réponse Municipale')
    actions_entreprises = fields.Text('Actions Entreprises')
    
    # === SATISFACTION ===
    satisfaction_citoyen = fields.Selection([
        ('1', 'Très Insatisfait'),
        ('2', 'Insatisfait'),
        ('3', 'Neutre'),
        ('4', 'Satisfait'),
        ('5', 'Très Satisfait')
    ], 'Satisfaction Citoyen')
    
    commentaire_satisfaction = fields.Text('Commentaire Satisfaction')
    
    # === MÉTADONNÉES ===
    source = fields.Selection([
        ('portail_web', 'Portail Web'),
        ('mobile_app', 'Application Mobile'),
        ('telephone', 'Téléphone'),
        ('email', 'Email'),
        ('courrier', 'Courrier'),
        ('guichet', 'Guichet Physique')
    ], 'Source Signalement', default='portail_web')
    
    ip_address = fields.Char('Adresse IP')
    user_agent = fields.Char('User Agent')
    
    # === SUIVI ===
    notifications_envoyees = fields.Boolean('Notifications Envoyées', default=False)
    derniere_notification = fields.Datetime('Dernière Notification')
    
    # === CONTRAINTES ===
    _sql_constraints = [
        ('email_format', "CHECK(email_citoyen ~* '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$')", 
         'Format email invalide.'),
    ]
    
    # === MÉTHODES CALCULÉES ===
    @api.depends('photos')
    def _compute_nb_photos(self):
        for record in self:
            record.nb_photos = len(record.photos)
    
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
    
    @api.onchange('urgence_percue')
    def _onchange_urgence_percue(self):
        """Mise à jour priorité selon urgence perçue"""
        if self.urgence_percue == 'critique':
            self.priority = '3'
        elif self.urgence_percue == 'elevee':
            self.priority = '2'
        elif self.urgence_percue == 'moyenne':
            self.priority = '1'
        else:
            self.priority = '0'
    
    # === MÉTHODES MÉTIER ===
    @api.model
    def create(self, vals):
        """Création avec numérotation automatique"""
        if vals.get('name', _('Nouveau')) == _('Nouveau'):
            vals['name'] = self.env['ir.sequence'].next_by_code('env.signalement.citoyen') or _('Nouveau')
        
        # Recherche citoyen existant
        if vals.get('email_citoyen'):
            citoyen = self.env['res.partner'].search([
                ('email', '=', vals['email_citoyen']),
                ('is_company', '=', False)
            ], limit=1)
            if citoyen:
                vals['citoyen_id'] = citoyen.id
        
        result = super().create(vals)
        
        # Traitement automatique
        result._traitement_automatique_creation()
        
        return result
    
    def write(self, vals):
        """Modification avec suivi changements état"""
        # Suivi changement état
        if 'state' in vals:
            for record in self:
                if record.state != vals['state']:
                    record._gerer_changement_etat(vals['state'])
        
        return super().write(vals)
    
    def _traitement_automatique_creation(self):
        """Traitement automatique à la création"""
        # Validation coordonnées GPS
        if self.coordonnees_gps:
            self._valider_coordonnees_gps()
        
        # Détection automatique priorité
        self._detecter_priorite_automatique()
        
        # Notification équipes
        self._notifier_nouveau_signalement()
        
        # Création intervention si urgente
        if self.priority in ['2', '3']:
            self._creer_intervention_urgente()
    
    def _valider_coordonnees_gps(self):
        """Validation coordonnées GPS Sénégal"""
        if self.coordonnees_gps:
            try:
                coords = self.coordonnees_gps.split(',')
                if len(coords) != 2:
                    raise ValueError()
                lat, lon = float(coords[0].strip()), float(coords[1].strip())
                # Validation coordonnées Sénégal approximatives
                if not (12.0 <= lat <= 16.5 and -17.5 <= lon <= -11.0):
                    _logger.warning(f"Coordonnées hors Sénégal: {lat}, {lon}")
            except (ValueError, IndexError):
                _logger.warning(f"Format coordonnées invalide: {self.coordonnees_gps}")
    
    def _detecter_priorite_automatique(self):
        """Détection automatique priorité selon mots-clés"""
        description_lower = self.description.lower()
        
        # Mots-clés critiques
        mots_critiques = ['urgent', 'danger', 'toxique', 'empoisonnement', 'fuite', 'explosion']
        mots_eleves = ['important', 'grave', 'pollution', 'contamination', 'nuisance']
        
        if any(mot in description_lower for mot in mots_critiques):
            self.priority = '3'
            self.urgence_percue = 'critique'
        elif any(mot in description_lower for mot in mots_eleves):
            self.priority = '2'
            self.urgence_percue = 'elevee'
    
    def _notifier_nouveau_signalement(self):
        """Notification nouveau signalement"""
        try:
            # Recherche responsables selon type
            if self.type_signalement in ['pollution_air', 'pollution_eau', 'pollution_sol']:
                group_ref = 'mairie_environnement.group_env_agent'
            elif self.type_signalement == 'dechets_sauvages':
                group_ref = 'mairie_environnement.group_env_agent'
            elif self.type_signalement == 'eclairage_defaillant':
                group_ref = 'mairie_services_techniques.group_st_agent'
            else:
                group_ref = 'mairie_environnement.group_env_agent'
            
            responsables = self.env['res.users'].search([
                ('groups_id', 'in', [self.env.ref(group_ref).id])
            ])
            
            if responsables:
                # Envoi notification
                self.message_post(
                    body=f"Nouveau signalement citoyen: {self.type_signalement}",
                    partner_ids=responsables.mapped('partner_id.id'),
                    message_type='notification'
                )
                
                # Création activité pour premier responsable
                self.env['mail.activity'].create({
                    'activity_type_id': self.env.ref('mail.mail_activity_data_todo').id,
                    'summary': f'Traiter signalement: {self.type_signalement}',
                    'note': f'Signalement #{self.name} de {self.nom_citoyen}\n{self.description[:200]}...',
                    'res_model_id': self.env.ref('mairie_environnement.model_env_signalement_citoyen').id,
                    'res_id': self.id,
                    'user_id': responsables[0].id,
                    'date_deadline': fields.Date.today() + timedelta(days=2)
                })
        
        except Exception as e:
            _logger.error(f"Erreur notification signalement: {e}")
    
    def _creer_intervention_urgente(self):
        """Création intervention urgente"""
        try:
            # Détermination domaine technique
            domaine_map = {
                'pollution_air': 'environnement',
                'pollution_eau': 'environnement',
                'pollution_sol': 'environnement',
                'dechets_sauvages': 'dechets',
                'degradation_espaces': 'espaces_verts',
                'eclairage_defaillant': 'eclairage',
                'pollution_bruit': 'environnement'
            }
            
            domaine = domaine_map.get(self.type_signalement, 'environnement')
            
            # Création intervention
            intervention = self.env['st.intervention'].create({
                'name': f'Signalement citoyen: {self.type_signalement}',
                'commune_id': self.commune_id.id,
                'domaine_technique': domaine,
                'type_intervention': 'urgente' if self.priority == '3' else 'curative',
                'description': f'Signalement #{self.name} - {self.nom_citoyen}\n\n{self.description}',
                'coordonnees_gps': self.coordonnees_gps,
                'priority': self.priority,
                'source_signalement': 'citoyen'
            })
            
            self.intervention_id = intervention.id
            
        except Exception as e:
            _logger.error(f"Erreur création intervention: {e}")
    
    def _gerer_changement_etat(self, nouvel_etat):
        """Gestion changement état"""
        # Mise à jour dates
        if nouvel_etat == 'en_cours' and not self.date_prise_en_charge:
            self.date_prise_en_charge = fields.Datetime.now()
        elif nouvel_etat in ['resolu', 'clos'] and not self.date_resolution:
            self.date_resolution = fields.Datetime.now()
        
        # Notification citoyen
        self._notifier_citoyen_changement_etat(nouvel_etat)
    
    def _notifier_citoyen_changement_etat(self, nouvel_etat):
        """Notification citoyen changement état"""
        try:
            # Messages selon état
            messages = {
                'en_cours': 'Votre signalement est maintenant en cours de traitement.',
                'analyse': 'Votre signalement est en cours d\'analyse par nos équipes.',
                'intervention': 'Une intervention a été programmée pour traiter votre signalement.',
                'resolu': 'Votre signalement a été résolu. Merci pour votre contribution.',
                'rejete': 'Votre signalement a été étudié mais ne nécessite pas d\'intervention.',
                'clos': 'Votre signalement est maintenant clos.'
            }
            
            message = messages.get(nouvel_etat, 'Statut de votre signalement mis à jour.')
            
            # Envoi email (template à créer)
            if self.email_citoyen:
                self.env['mail.mail'].create({
                    'subject': f'Mise à jour signalement #{self.name}',
                    'body_html': f"""
                        <p>Bonjour {self.nom_citoyen},</p>
                        <p>{message}</p>
                        <p>Vous pouvez suivre l'évolution de votre signalement à l'adresse:</p>
                        <p><a href="/environnement/signalement/{self.id}/suivi">Suivre mon signalement</a></p>
                        <p>Cordialement,<br/>Services Environnementaux</p>
                    """,
                    'email_to': self.email_citoyen
                }).send()
            
            # Mise à jour suivi notifications
            self.write({
                'notifications_envoyees': True,
                'derniere_notification': fields.Datetime.now()
            })
            
        except Exception as e:
            _logger.error(f"Erreur notification citoyen: {e}")
    
    def action_prendre_en_charge(self):
        """Prise en charge signalement"""
        self.ensure_one()
        
        if self.state != 'nouveau':
            raise UserError(_("Seuls les nouveaux signalements peuvent être pris en charge."))
        
        self.write({
            'state': 'en_cours',
            'responsable_id': self.env.user.id,
            'date_prise_en_charge': fields.Datetime.now()
        })
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Signalement Pris en Charge'),
                'message': _('Le signalement a été pris en charge avec succès.'),
                'type': 'success',
                'sticky': False,
            }
        }
    
    def action_resoudre(self):
        """Résolution signalement"""
        self.ensure_one()
        
        if self.state not in ['en_cours', 'analyse', 'intervention']:
            raise UserError(_("Le signalement doit être en cours de traitement pour être résolu."))
        
        # Wizard résolution (à implémenter)
        return {
            'type': 'ir.actions.act_window',
            'name': _('Résoudre Signalement'),
            'res_model': 'env.signalement.resolution.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_signalement_id': self.id}
        }
    
    def action_rejeter(self):
        """Rejet signalement"""
        self.ensure_one()
        
        # Wizard rejet (à implémenter)
        return {
            'type': 'ir.actions.act_window',
            'name': _('Rejeter Signalement'),
            'res_model': 'env.signalement.rejet.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_signalement_id': self.id}
        }
    
    def action_envoyer_reponse(self):
        """Envoi réponse municipale"""
        self.ensure_one()
        
        if not self.reponse_municipale:
            raise UserError(_("Veuillez saisir une réponse municipale."))
        
        # Envoi email réponse
        self._envoyer_reponse_municipale()
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Réponse Envoyée'),
                'message': _('La réponse municipale a été envoyée au citoyen.'),
                'type': 'success',
                'sticky': False,
            }
        }
    
    def _envoyer_reponse_municipale(self):
        """Envoi email réponse municipale"""
        try:
            self.env['mail.mail'].create({
                'subject': f'Réponse à votre signalement #{self.name}',
                'body_html': f"""
                    <p>Bonjour {self.nom_citoyen},</p>
                    <p>Suite à votre signalement concernant: <strong>{dict(self._fields['type_signalement'].selection)[self.type_signalement]}</strong></p>
                    <p><strong>Notre réponse:</strong></p>
                    <p>{self.reponse_municipale}</p>
                    {f'<p><strong>Actions entreprises:</strong></p><p>{self.actions_entreprises}</p>' if self.actions_entreprises else ''}
                    <p>Nous vous remercions pour votre contribution à l'amélioration de notre environnement.</p>
                    <p>Cordialement,<br/>Services Environnementaux Municipaux</p>
                """,
                'email_to': self.email_citoyen
            }).send()
            
        except Exception as e:
            _logger.error(f"Erreur envoi réponse municipale: {e}")
    
    @api.model
    def cron_relance_signalements(self):
        """Cron relance signalements non traités"""
        # Signalements anciens non traités
        limite_date = fields.Datetime.now() - timedelta(days=3)
        
        signalements_anciens = self.search([
            ('state', '=', 'nouveau'),
            ('date_signalement', '<', limite_date)
        ])
        
        for signalement in signalements_anciens:
            # Escalade priorité
            if signalement.priority == '0':
                signalement.priority = '1'
            elif signalement.priority == '1':
                signalement.priority = '2'
            
            # Notification responsables
            signalement.message_post(
                body=f"⚠️ Signalement non traité depuis {(fields.Datetime.now() - signalement.date_signalement).days} jours",
                message_type='notification'
            )
        
        _logger.info(f"Relance signalements: {len(signalements_anciens)} signalements traités")
    
    @api.model
    def get_stats_signalements(self, periode_jours=30):
        """Statistiques signalements"""
        date_debut = fields.Date.today() - timedelta(days=periode_jours)
        
        signalements = self.search([
            ('date_signalement', '>=', date_debut)
        ])
        
        # Stats par type
        stats_types = {}
        for signalement in signalements:
            type_sig = signalement.type_signalement
            if type_sig not in stats_types:
                stats_types[type_sig] = 0
            stats_types[type_sig] += 1
        
        # Stats par état
        stats_etats = {}
        for signalement in signalements:
            etat = signalement.state
            if etat not in stats_etats:
                stats_etats[etat] = 0
            stats_etats[etat] += 1
        
        # Temps moyen résolution
        signalements_resolus = signalements.filtered(lambda s: s.date_resolution)
        temps_moyen_resolution = 0
        if signalements_resolus:
            delais = [(s.date_resolution - s.date_signalement).days for s in signalements_resolus]
            temps_moyen_resolution = sum(delais) / len(delais)
        
        return {
            'total': len(signalements),
            'par_type': stats_types,
            'par_etat': stats_etats,
            'temps_moyen_resolution': round(temps_moyen_resolution, 1),
            'taux_resolution': len(signalements_resolus) / len(signalements) * 100 if signalements else 0
        }