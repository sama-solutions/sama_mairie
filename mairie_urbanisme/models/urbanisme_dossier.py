# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import datetime, timedelta
import logging

_logger = logging.getLogger(__name__)


class UrbanismeDossier(models.Model):
    """Modèle principal pour la gestion des dossiers d'urbanisme"""
    
    _name = 'urbanisme.dossier'
    _description = 'Dossier d\'Urbanisme'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'create_date desc'
    _rec_name = 'name'

    # ========== CHAMPS PRINCIPAUX ==========
    
    name = fields.Char(
        string='Numéro de dossier',
        required=True,
        copy=False,
        readonly=True,
        default='/',
        tracking=True,
        help="Numéro unique du dossier d'urbanisme"
    )
    
    type_dossier = fields.Selection([
        ('certificat_urbanisme', 'Certificat d\'Urbanisme'),
        ('permis_construire', 'Permis de Construire'),
        ('autorisation_lotir', 'Autorisation de Lotir'),
        ('declaration_prealable', 'Déclaration Préalable'),
        ('certificat_conformite', 'Certificat de Conformité'),
    ], string='Type de dossier', required=True, tracking=True,
       help="Type de procédure d'urbanisme demandée")
    
    # ========== DEMANDEUR ==========
    
    demandeur_id = fields.Many2one(
        'res.partner',
        string='Demandeur',
        required=True,
        tracking=True,
        domain=[('is_company', '=', False)],
        help="Citoyen demandeur (lien avec mairie_citoyen)"
    )
    
    demandeur_phone = fields.Char(
        related='demandeur_id.phone',
        string='Téléphone demandeur',
        readonly=True
    )
    
    demandeur_email = fields.Char(
        related='demandeur_id.email',
        string='Email demandeur',
        readonly=True
    )
    
    # ========== LOCALISATION DU PROJET ==========
    
    adresse_projet = fields.Text(
        string='Adresse du projet',
        required=True,
        tracking=True,
        help="Adresse complète du terrain ou de la construction"
    )
    
    parcelle_cadastrale = fields.Char(
        string='Référence cadastrale',
        tracking=True,
        help="Référence cadastrale de la parcelle concernée"
    )
    
    superficie = fields.Float(
        string='Superficie (m²)',
        digits=(10, 2),
        help="Superficie totale de la parcelle en mètres carrés"
    )
    
    zone_urbanisme = fields.Selection([
        ('urbaine', 'Zone Urbaine'),
        ('urbanisable', 'Zone à Urbaniser'),
        ('agricole', 'Zone Agricole'),
        ('naturelle', 'Zone Naturelle'),
        ('industrielle', 'Zone Industrielle'),
    ], string='Zone d\'urbanisme',
       help="Classification de la zone selon le plan d'urbanisme")
    
    # ========== STATUT ET WORKFLOW ==========
    
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('soumis', 'Soumis'),
        ('en_cours', 'En cours d\'instruction'),
        ('consultation', 'En consultation'),
        ('valide', 'Validé'),
        ('refuse', 'Refusé'),
        ('archive', 'Archivé'),
    ], string='Statut', default='draft', tracking=True,
       help="Statut actuel du dossier dans le workflow")
    
    priorite = fields.Selection([
        ('normale', 'Normale'),
        ('urgente', 'Urgente'),
        ('tres_urgente', 'Très Urgente'),
    ], string='Priorité', default='normale', tracking=True)
    
    # ========== DATES IMPORTANTES ==========
    
    date_depot = fields.Date(
        string='Date de dépôt',
        tracking=True,
        help="Date de dépôt officiel du dossier"
    )
    
    date_limite = fields.Date(
        string='Date limite de traitement',
        compute='_compute_date_limite',
        store=True,
        help="Date limite réglementaire pour le traitement"
    )
    
    date_decision = fields.Date(
        string='Date de décision',
        tracking=True,
        help="Date de la décision finale (accord ou refus)"
    )
    
    date_notification = fields.Date(
        string='Date de notification',
        tracking=True,
        help="Date de notification de la décision au demandeur"
    )
    
    # ========== DÉTAILS TECHNIQUES ==========
    
    nature_travaux = fields.Text(
        string='Nature des travaux',
        help="Description détaillée des travaux envisagés"
    )
    
    surface_plancher = fields.Float(
        string='Surface de plancher (m²)',
        digits=(10, 2),
        help="Surface de plancher totale du projet"
    )
    
    hauteur_construction = fields.Float(
        string='Hauteur de construction (m)',
        digits=(5, 2),
        help="Hauteur maximale de la construction"
    )
    
    nombre_logements = fields.Integer(
        string='Nombre de logements',
        help="Nombre de logements créés (si applicable)"
    )
    
    # ========== RELATIONS ==========
    
    autorisation_ids = fields.One2many(
        'urbanisme.autorisation',
        'dossier_id',
        string='Autorisations',
        help="Autorisations délivrées pour ce dossier"
    )
    
    inspection_ids = fields.One2many(
        'urbanisme.inspection',
        'dossier_id',
        string='Inspections',
        help="Inspections réalisées pour ce dossier"
    )
    
    # ========== PIÈCES JOINTES ==========
    
    piece_jointe_ids = fields.Many2many(
        'ir.attachment',
        'urbanisme_dossier_attachment_rel',
        'dossier_id',
        'attachment_id',
        string='Pièces jointes',
        help="Documents joints au dossier"
    )
    
    # ========== CHAMPS CALCULÉS ==========
    
    delai_traitement = fields.Integer(
        string='Délai de traitement (jours)',
        compute='_compute_delai_traitement',
        help="Nombre de jours depuis le dépôt"
    )
    
    en_retard = fields.Boolean(
        string='En retard',
        compute='_compute_en_retard',
        search='_search_en_retard',
        help="Indique si le dossier dépasse le délai réglementaire"
    )
    
    jours_restants = fields.Integer(
        string='Jours restants',
        compute='_compute_jours_restants',
        help="Nombre de jours restants avant la date limite"
    )
    
    nb_autorisations = fields.Integer(
        string='Nombre d\'autorisations',
        compute='_compute_nb_autorisations'
    )
    
    nb_inspections = fields.Integer(
        string='Nombre d\'inspections',
        compute='_compute_nb_inspections'
    )
    
    # ========== CHAMPS DE SUIVI ==========
    
    instructeur_id = fields.Many2one(
        'res.users',
        string='Instructeur',
        tracking=True,
        help="Agent en charge de l'instruction du dossier"
    )
    
    observations = fields.Text(
        string='Observations',
        help="Observations et remarques sur le dossier"
    )
    
    motif_refus = fields.Text(
        string='Motif de refus',
        help="Motif détaillé en cas de refus du dossier"
    )
    
    # ========== MÉTHODES DE CALCUL ==========
    
    @api.depends('date_depot', 'type_dossier')
    def _compute_date_limite(self):
        """Calcule la date limite selon les délais réglementaires sénégalais"""
        delais_reglementaires = {
            'certificat_urbanisme': 15,  # 15 jours
            'permis_construire': 60,     # 2 mois
            'autorisation_lotir': 90,    # 3 mois
            'declaration_prealable': 30, # 1 mois
            'certificat_conformite': 15, # 15 jours
        }
        
        for record in self:
            if record.date_depot and record.type_dossier:
                delai = delais_reglementaires.get(record.type_dossier, 30)
                record.date_limite = record.date_depot + timedelta(days=delai)
            else:
                record.date_limite = False
    
    @api.depends('date_depot')
    def _compute_delai_traitement(self):
        """Calcule le délai de traitement en jours"""
        for record in self:
            if record.date_depot:
                if record.date_decision:
                    delta = record.date_decision - record.date_depot
                else:
                    delta = fields.Date.today() - record.date_depot
                record.delai_traitement = delta.days
            else:
                record.delai_traitement = 0
    
    @api.depends('date_limite', 'state')
    def _compute_en_retard(self):
        """Détermine si le dossier est en retard"""
        for record in self:
            if record.date_limite and record.state not in ['valide', 'refuse', 'archive']:
                record.en_retard = fields.Date.today() > record.date_limite
            else:
                record.en_retard = False
    
    @api.depends('date_limite')
    def _compute_jours_restants(self):
        """Calcule le nombre de jours restants"""
        for record in self:
            if record.date_limite and record.state not in ['valide', 'refuse', 'archive']:
                delta = record.date_limite - fields.Date.today()
                record.jours_restants = delta.days
            else:
                record.jours_restants = 0
    
    @api.depends('autorisation_ids')
    def _compute_nb_autorisations(self):
        """Compte le nombre d'autorisations"""
        for record in self:
            record.nb_autorisations = len(record.autorisation_ids)
    
    @api.depends('inspection_ids')
    def _compute_nb_inspections(self):
        """Compte le nombre d'inspections"""
        for record in self:
            record.nb_inspections = len(record.inspection_ids)
    
    def _search_en_retard(self, operator, value):
        """Recherche des dossiers en retard"""
        if operator == '=' and value:
            return [
                ('date_limite', '<', fields.Date.today()),
                ('state', 'not in', ['valide', 'refuse', 'archive'])
            ]
        return []
    
    # ========== MÉTHODES CRUD ==========
    
    @api.model
    def create(self, vals):
        """Génère automatiquement le numéro de dossier"""
        if vals.get('name', '/') == '/':
            vals['name'] = self.env['ir.sequence'].next_by_code('urbanisme.dossier') or '/'
        
        # Définir la date de dépôt si non fournie
        if not vals.get('date_depot'):
            vals['date_depot'] = fields.Date.today()
        
        return super().create(vals)
    
    # ========== CONTRAINTES ==========
    
    @api.constrains('superficie')
    def _check_superficie(self):
        """Vérifie que la superficie est positive"""
        for record in self:
            if record.superficie and record.superficie <= 0:
                raise ValidationError(_("La superficie doit être positive."))
    
    @api.constrains('surface_plancher')
    def _check_surface_plancher(self):
        """Vérifie que la surface de plancher est cohérente"""
        for record in self:
            if record.surface_plancher and record.superficie:
                if record.surface_plancher > record.superficie * 3:  # Coefficient max 3
                    raise ValidationError(_(
                        "La surface de plancher ne peut pas dépasser 3 fois la superficie du terrain."
                    ))
    
    @api.constrains('date_depot', 'date_decision')
    def _check_dates(self):
        """Vérifie la cohérence des dates"""
        for record in self:
            if record.date_depot and record.date_decision:
                if record.date_decision < record.date_depot:
                    raise ValidationError(_(
                        "La date de décision ne peut pas être antérieure à la date de dépôt."
                    ))
    
    # ========== ACTIONS MÉTIER ==========
    
    def action_soumettre(self):
        """Soumet le dossier pour instruction"""
        for record in self:
            if record.state != 'draft':
                raise UserError(_("Seuls les dossiers en brouillon peuvent être soumis."))
            
            # Vérifications avant soumission
            if not record.piece_jointe_ids:
                raise UserError(_("Veuillez joindre au moins un document au dossier."))
            
            record.write({
                'state': 'soumis',
                'date_depot': fields.Date.today()
            })
            
            # Envoyer notification
            record._send_notification_depot()
    
    def action_commencer_instruction(self):
        """Commence l'instruction du dossier"""
        for record in self:
            if record.state != 'soumis':
                raise UserError(_("Le dossier doit être soumis pour commencer l'instruction."))
            
            record.write({
                'state': 'en_cours',
                'instructeur_id': self.env.user.id
            })
    
    def action_valider(self):
        """Valide le dossier"""
        for record in self:
            if record.state not in ['en_cours', 'consultation']:
                raise UserError(_("Le dossier doit être en cours d'instruction pour être validé."))
            
            record.write({
                'state': 'valide',
                'date_decision': fields.Date.today()
            })
            
            # Créer automatiquement l'autorisation
            record._create_autorisation()
            
            # Envoyer notification
            record._send_notification_decision()
    
    def action_refuser(self):
        """Refuse le dossier"""
        for record in self:
            if record.state not in ['en_cours', 'consultation']:
                raise UserError(_("Le dossier doit être en cours d'instruction pour être refusé."))
            
            if not record.motif_refus:
                raise UserError(_("Veuillez indiquer le motif de refus."))
            
            record.write({
                'state': 'refuse',
                'date_decision': fields.Date.today()
            })
            
            # Envoyer notification
            record._send_notification_decision()
    
    def action_archiver(self):
        """Archive le dossier"""
        for record in self:
            if record.state not in ['valide', 'refuse']:
                raise UserError(_("Seuls les dossiers validés ou refusés peuvent être archivés."))
            
            record.state = 'archive'
    
    # ========== MÉTHODES PRIVÉES ==========
    
    def _create_autorisation(self):
        """Crée automatiquement l'autorisation lors de la validation"""
        for record in self:
            if record.state == 'valide' and not record.autorisation_ids:
                autorisation_vals = {
                    'dossier_id': record.id,
                    'type_autorisation': record._get_type_autorisation(),
                    'date_delivrance': fields.Date.today(),
                    'state': 'accorde',
                }
                self.env['urbanisme.autorisation'].create(autorisation_vals)
    
    def _get_type_autorisation(self):
        """Détermine le type d'autorisation selon le type de dossier"""
        mapping = {
            'certificat_urbanisme': 'cui',
            'permis_construire': 'pc_individuel',
            'autorisation_lotir': 'autorisation_lotir',
            'declaration_prealable': 'declaration_prealable',
            'certificat_conformite': 'certificat_conformite',
        }
        return mapping.get(self.type_dossier, 'cui')
    
    def _send_notification_depot(self):
        """Envoie une notification de dépôt au demandeur"""
        template = self.env.ref('mairie_urbanisme.mail_template_dossier_soumis', False)
        if template:
            template.send_mail(self.id, force_send=True)
    
    def _send_notification_decision(self):
        """Envoie une notification de décision au demandeur"""
        if self.state == 'valide':
            template = self.env.ref('mairie_urbanisme.mail_template_dossier_valide', False)
        else:
            template = self.env.ref('mairie_urbanisme.mail_template_dossier_refuse', False)
        
        if template:
            template.send_mail(self.id, force_send=True)
    
    # ========== MÉTHODES D'AFFICHAGE ==========
    
    def name_get(self):
        """Personnalise l'affichage du nom"""
        result = []
        for record in self:
            name = f"{record.name} - {dict(record._fields['type_dossier'].selection)[record.type_dossier]}"
            result.append((record.id, name))
        return result
    
    @api.model
    def name_search(self, name='', args=None, operator='ilike', limit=100):
        """Améliore la recherche par nom"""
        args = args or []
        if name:
            # Recherche par numéro de dossier ou nom du demandeur
            domain = [
                '|',
                ('name', operator, name),
                ('demandeur_id.name', operator, name)
            ]
            records = self.search(domain + args, limit=limit)
            return records.name_get()
        return super().name_search(name, args, operator, limit)