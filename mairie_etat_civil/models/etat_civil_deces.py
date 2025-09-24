# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError
from datetime import datetime, timedelta
import logging

_logger = logging.getLogger(__name__)


class EtatCivilDeces(models.Model):
    _name = 'etat_civil.deces'
    _description = 'Acte de Décès'
    _rec_name = 'nom_complet_defunt'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    # Relation avec l'acte principal
    acte_id = fields.Many2one(
        'etat_civil.acte',
        string='Acte',
        required=True,
        ondelete='cascade'
    )
    
    # Informations du défunt
    defunt_id = fields.Many2one(
        'res.partner',
        string='Défunt',
        required=True,
        tracking=True
    )
    
    nom_complet_defunt = fields.Char(
        string='Nom Complet du Défunt',
        related='defunt_id.name',
        store=True
    )
    
    date_deces = fields.Datetime(
        string='Date et Heure du Décès',
        required=True,
        tracking=True
    )
    
    lieu_deces = fields.Char(
        string='Lieu du Décès',
        required=True,
        help="Lieu précis du décès (hôpital, domicile, etc.)"
    )
    
    # Cause du décès
    cause_deces = fields.Text(
        string='Cause du Décès',
        help="Cause médicale du décès"
    )
    
    cause_naturelle = fields.Boolean(
        string='Cause Naturelle',
        default=True,
        help="Le décès est-il de cause naturelle ?"
    )
    
    mort_violente = fields.Boolean(
        string='Mort Violente',
        help="Accident, suicide, homicide, etc."
    )
    
    # Informations personnelles du défunt
    age_deces = fields.Integer(
        string='Âge au Décès',
        compute='_compute_age_deces',
        store=True
    )
    
    sexe_defunt = fields.Selection(
        related='defunt_id.gender',
        string='Sexe du Défunt',
        store=True
    )
    
    nationalite_defunt = fields.Many2one(
        'res.country',
        string='Nationalité du Défunt',
        related='defunt_id.country_id'
    )
    
    profession_defunt = fields.Char(
        string='Profession du Défunt',
        related='defunt_id.function'
    )
    
    situation_familiale = fields.Selection([
        ('celibataire', 'Célibataire'),
        ('marie', 'Marié(e)'),
        ('veuf', 'Veuf/Veuve'),
        ('divorce', 'Divorcé(e)'),
    ], string='Situation Familiale')
    
    # Conjoint survivant
    conjoint_survivant_id = fields.Many2one(
        'res.partner',
        string='Conjoint Survivant',
        help="Époux/épouse survivant(e)"
    )
    
    # Déclarant
    declarant_id = fields.Many2one(
        'res.partner',
        string='Déclarant',
        required=True,
        tracking=True
    )
    
    qualite_declarant = fields.Selection([
        ('conjoint', 'Conjoint'),
        ('enfant', 'Enfant'),
        ('parent', 'Parent'),
        ('frere_soeur', 'Frère/Sœur'),
        ('medecin', 'Médecin'),
        ('autorite', 'Autorité'),
        ('autre', 'Autre'),
    ], string='Qualité du Déclarant', required=True, tracking=True)
    
    # Informations médicales
    certificat_medical = fields.Binary(
        string='Certificat Médical',
        help="Certificat médical de décès"
    )
    
    certificat_medical_filename = fields.Char(
        string='Nom du Fichier Certificat'
    )
    
    medecin_certificateur = fields.Char(
        string='Médecin Certificateur',
        help="Médecin ayant établi le certificat"
    )
    
    date_certificat = fields.Date(
        string='Date du Certificat',
        help="Date d'établissement du certificat médical"
    )
    
    # Établissement de santé
    etablissement_deces = fields.Char(
        string='Établissement de Décès',
        help="Hôpital, clinique, EHPAD, etc."
    )
    
    service_hospitalier = fields.Char(
        string='Service Hospitalier'
    )
    
    # Sépulture
    lieu_sepulture = fields.Char(
        string='Lieu de Sépulture',
        help="Cimetière, lieu d'inhumation"
    )
    
    date_sepulture = fields.Date(
        string='Date de Sépulture'
    )
    
    heure_sepulture = fields.Float(
        string='Heure de Sépulture',
        help="Heure de l'inhumation"
    )
    
    mode_sepulture = fields.Selection([
        ('inhumation', 'Inhumation'),
        ('cremation', 'Crémation'),
        ('autre', 'Autre'),
    ], string='Mode de Sépulture', default='inhumation')
    
    # Autorisation de sépulture
    autorisation_sepulture = fields.Boolean(
        string='Autorisation de Sépulture Délivrée',
        help="L'autorisation de sépulture a-t-elle été délivrée ?"
    )
    
    date_autorisation = fields.Date(
        string='Date d\'Autorisation'
    )
    
    agent_autorisation_id = fields.Many2one(
        'res.users',
        string='Agent Ayant Autorisé'
    )
    
    # Enquête (pour morts violentes)
    enquete_judiciaire = fields.Boolean(
        string='Enquête Judiciaire',
        help="Y a-t-il une enquête judiciaire en cours ?"
    )
    
    procureur_informe = fields.Boolean(
        string='Procureur Informé',
        help="Le procureur a-t-il été informé ?"
    )
    
    date_information_procureur = fields.Date(
        string='Date Information Procureur'
    )
    
    # Transport du corps
    transport_corps = fields.Boolean(
        string='Transport du Corps',
        help="Y a-t-il transport du corps ?"
    )
    
    destination_transport = fields.Char(
        string='Destination du Transport'
    )
    
    autorisation_transport = fields.Boolean(
        string='Autorisation de Transport'
    )
    
    # Observations
    observations = fields.Text(
        string='Observations',
        help="Observations particulières sur le décès"
    )
    
    # Champs calculés
    delai_declaration = fields.Integer(
        string='Délai de Déclaration (heures)',
        compute='_compute_delai_declaration',
        store=True
    )
    
    delai_sepulture = fields.Integer(
        string='Délai avant Sépulture (jours)',
        compute='_compute_delai_sepulture'
    )
    
    # Statistiques
    nb_enfants = fields.Integer(
        string='Nombre d\'Enfants',
        help="Nombre d'enfants du défunt"
    )
    
    # Contraintes SQL
    _sql_constraints = [
        ('check_age_deces', 'CHECK(age_deces >= 0)', 
         'L\'âge au décès doit être positif !'),
        ('check_delai_declaration', 'CHECK(delai_declaration >= 0)', 
         'Le délai de déclaration doit être positif !'),
    ]

    @api.depends('defunt_id', 'date_deces')
    def _compute_age_deces(self):
        """Calcule l'âge au décès"""
        for deces in self:
            if deces.defunt_id and deces.defunt_id.birthdate and deces.date_deces:
                delta = deces.date_deces.date() - deces.defunt_id.birthdate
                deces.age_deces = delta.days // 365
            else:
                deces.age_deces = 0

    @api.depends('date_deces', 'acte_id.date_declaration')
    def _compute_delai_declaration(self):
        """Calcule le délai de déclaration en heures"""
        for deces in self:
            if deces.date_deces and deces.acte_id.date_declaration:
                # Convertir la date de déclaration en datetime pour le calcul
                date_declaration_dt = datetime.combine(
                    deces.acte_id.date_declaration, 
                    datetime.min.time()
                )
                delta = date_declaration_dt - deces.date_deces
                deces.delai_declaration = int(delta.total_seconds() // 3600)
            else:
                deces.delai_declaration = 0

    @api.depends('date_deces', 'date_sepulture')
    def _compute_delai_sepulture(self):
        """Calcule le délai avant sépulture"""
        for deces in self:
            if deces.date_deces and deces.date_sepulture:
                delta = deces.date_sepulture - deces.date_deces.date()
                deces.delai_sepulture = delta.days
            else:
                deces.delai_sepulture = 0

    @api.constrains('date_deces')
    def _check_date_deces(self):
        """Vérifie la cohérence de la date de décès"""
        for deces in self:
            if deces.date_deces:
                # Ne peut pas être dans le futur
                if deces.date_deces > datetime.now():
                    raise ValidationError(_("La date de décès ne peut pas être dans le futur."))
                
                # Vérifier l'âge au décès
                if deces.age_deces > 150:
                    raise ValidationError(_("L'âge au décès semble incorrect (%d ans).") % deces.age_deces)

    @api.constrains('delai_declaration')
    def _check_delai_declaration(self):
        """Vérifie le délai de déclaration"""
        for deces in self:
            if deces.delai_declaration > 72:  # 3 jours = 72 heures
                raise ValidationError(_(
                    "La déclaration de décès doit être faite dans les 3 jours (72h). "
                    "Délai actuel: %d heures"
                ) % deces.delai_declaration)

    @api.constrains('mort_violente', 'enquete_judiciaire')
    def _check_mort_violente(self):
        """Vérifie la cohérence pour les morts violentes"""
        for deces in self:
            if deces.mort_violente and not deces.procureur_informe:
                raise ValidationError(_(
                    "Pour une mort violente, le procureur doit être informé."
                ))

    @api.onchange('mort_violente')
    def _onchange_mort_violente(self):
        """Met à jour les champs selon le type de mort"""
        if self.mort_violente:
            self.cause_naturelle = False
            self.enquete_judiciaire = True
        else:
            self.cause_naturelle = True
            self.enquete_judiciaire = False
            self.procureur_informe = False

    @api.onchange('qualite_declarant')
    def _onchange_qualite_declarant(self):
        """Met à jour le déclarant selon sa qualité"""
        if self.qualite_declarant == 'conjoint' and self.conjoint_survivant_id:
            self.declarant_id = self.conjoint_survivant_id

    @api.onchange('defunt_id')
    def _onchange_defunt_id(self):
        """Met à jour les informations du défunt"""
        if self.defunt_id:
            # Récupérer le conjoint si marié
            if self.defunt_id.spouse_id:
                self.conjoint_survivant_id = self.defunt_id.spouse_id
                self.situation_familiale = 'marie'
            
            # Compter les enfants
            self.nb_enfants = len(self.defunt_id.child_ids)

    def action_delivrer_autorisation_sepulture(self):
        """Délivre l'autorisation de sépulture"""
        self.ensure_one()
        
        if self.autorisation_sepulture:
            raise UserError(_("L'autorisation de sépulture a déjà été délivrée."))
        
        # Vérifications préalables
        if not self.certificat_medical and not self.mort_violente:
            raise UserError(_("Le certificat médical est requis pour délivrer l'autorisation."))
        
        if self.mort_violente and not self.procureur_informe:
            raise UserError(_("Le procureur doit être informé avant l'autorisation pour une mort violente."))
        
        # Vérifier le délai minimum (24h après le décès)
        if self.date_deces:
            delai_minimum = datetime.now() - timedelta(hours=24)
            if self.date_deces > delai_minimum:
                raise UserError(_("L'autorisation ne peut être délivrée qu'au moins 24h après le décès."))
        
        self.write({
            'autorisation_sepulture': True,
            'date_autorisation': fields.Date.today(),
            'agent_autorisation_id': self.env.user.id
        })
        
        # Notification
        self.message_post(
            body=_("Autorisation de sépulture délivrée par %s") % self.env.user.name,
            message_type='notification'
        )

    def action_informer_procureur(self):
        """Informe le procureur (pour morts violentes)"""
        self.ensure_one()
        
        if not self.mort_violente:
            raise UserError(_("Cette action n'est nécessaire que pour les morts violentes."))
        
        self.write({
            'procureur_informe': True,
            'date_information_procureur': fields.Date.today()
        })

    def action_autoriser_transport(self):
        """Autorise le transport du corps"""
        self.ensure_one()
        
        if not self.transport_corps:
            raise UserError(_("Aucun transport de corps n'est prévu."))
        
        if not self.destination_transport:
            raise UserError(_("La destination du transport doit être précisée."))
        
        self.autorisation_transport = True

    def action_mettre_a_jour_statut_defunt(self):
        """Met à jour le statut du défunt dans les contacts"""
        self.ensure_one()
        
        if self.acte_id.state != 'valide':
            raise UserError(_("L'acte doit être validé pour mettre à jour le statut."))
        
        # Marquer comme décédé
        self.defunt_id.write({
            'active': False,
            'category_id': [(4, self.env.ref('mairie_citoyen.category_decede').id)],
        })
        
        # Mettre à jour le conjoint survivant
        if self.conjoint_survivant_id:
            self.conjoint_survivant_id.write({
                'marital': 'widowed',
                'spouse_id': False
            })

    def action_generer_certificat_deces(self):
        """Génère un certificat de décès"""
        self.ensure_one()
        
        if self.acte_id.state not in ['valide', 'transcrit']:
            raise UserError(_("L'acte doit être validé pour générer un certificat."))
        
        return self.env.ref('mairie_etat_civil.report_certificat_deces').report_action(self)

    def action_generer_autorisation_sepulture(self):
        """Génère l'autorisation de sépulture"""
        self.ensure_one()
        
        if not self.autorisation_sepulture:
            raise UserError(_("L'autorisation de sépulture doit d'abord être délivrée."))
        
        return self.env.ref('mairie_etat_civil.report_autorisation_sepulture').report_action(self)

    @api.model
    def get_statistiques_deces(self, date_debut, date_fin):
        """Retourne les statistiques des décès pour une période"""
        domain = [
            ('date_deces', '>=', date_debut),
            ('date_deces', '<=', date_fin),
            ('acte_id.state', 'in', ['valide', 'transcrit'])
        ]
        
        deces = self.search(domain)
        
        # Statistiques par tranche d'âge
        tranches_age = {
            '0-1': len(deces.filtered(lambda d: d.age_deces <= 1)),
            '1-14': len(deces.filtered(lambda d: 1 < d.age_deces <= 14)),
            '15-64': len(deces.filtered(lambda d: 14 < d.age_deces <= 64)),
            '65+': len(deces.filtered(lambda d: d.age_deces > 64)),
        }
        
        stats = {
            'total': len(deces),
            'masculin': len(deces.filtered(lambda d: d.sexe_defunt == 'male')),
            'feminin': len(deces.filtered(lambda d: d.sexe_defunt == 'female')),
            'morts_violentes': len(deces.filtered('mort_violente')),
            'age_moyen': sum(deces.mapped('age_deces')) / len(deces) if deces else 0,
            'delai_moyen_declaration': sum(deces.mapped('delai_declaration')) / len(deces) if deces else 0,
            'tranches_age': tranches_age,
        }
        
        return stats

    @api.model
    def verifier_autorisations_expirees(self):
        """Vérifie les autorisations de sépulture expirées"""
        # Les autorisations expirent après 6 jours
        date_limite = fields.Date.today() - timedelta(days=6)
        
        autorisations_expirees = self.search([
            ('autorisation_sepulture', '=', True),
            ('date_autorisation', '<=', date_limite),
            ('date_sepulture', '=', False)
        ])
        
        for autorisation in autorisations_expirees:
            autorisation.message_post(
                body=_("ATTENTION: Autorisation de sépulture expirée depuis le %s") % 
                     autorisation.date_autorisation,
                message_type='notification'
            )
            _logger.warning(f"Autorisation sépulture expirée: {autorisation.nom_complet_defunt}")

    def get_taux_mortalite_infantile(self, annee):
        """Calcule le taux de mortalité infantile pour une année"""
        # Décès d'enfants de moins d'1 an
        deces_infantiles = self.search([
            ('date_deces', '>=', f'{annee}-01-01'),
            ('date_deces', '<=', f'{annee}-12-31'),
            ('age_deces', '<=', 1),
            ('acte_id.state', 'in', ['valide', 'transcrit'])
        ])
        
        # Naissances de la même année
        naissances = self.env['etat_civil.naissance'].search([
            ('date_naissance', '>=', f'{annee}-01-01'),
            ('date_naissance', '<=', f'{annee}-12-31'),
            ('acte_id.state', 'in', ['valide', 'transcrit'])
        ])
        
        if len(naissances) > 0:
            return (len(deces_infantiles) / len(naissances)) * 1000
        else:
            return 0