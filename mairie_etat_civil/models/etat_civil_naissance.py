# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError
from datetime import datetime, timedelta
import logging

_logger = logging.getLogger(__name__)


class EtatCivilNaissance(models.Model):
    _name = 'etat_civil.naissance'
    _description = 'Acte de Naissance'
    _rec_name = 'nom_complet_enfant'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    # Relation avec l'acte principal
    acte_id = fields.Many2one(
        'etat_civil.acte',
        string='Acte',
        required=True,
        ondelete='cascade'
    )
    
    # Informations de l'enfant
    nom_enfant = fields.Char(
        string='Nom de l\'Enfant',
        required=True,
        tracking=True
    )
    
    prenoms_enfant = fields.Char(
        string='Prénoms de l\'Enfant',
        required=True,
        tracking=True
    )
    
    nom_complet_enfant = fields.Char(
        string='Nom Complet',
        compute='_compute_nom_complet_enfant',
        store=True
    )
    
    sexe = fields.Selection([
        ('M', 'Masculin'),
        ('F', 'Féminin')
    ], string='Sexe', required=True, tracking=True)
    
    date_naissance = fields.Datetime(
        string='Date et Heure de Naissance',
        required=True,
        tracking=True
    )
    
    lieu_naissance = fields.Char(
        string='Lieu de Naissance',
        required=True,
        help="Lieu précis de la naissance (hôpital, domicile, etc.)"
    )
    
    # Informations médicales
    poids_naissance = fields.Float(
        string='Poids à la Naissance (kg)',
        digits=(3, 2)
    )
    
    taille_naissance = fields.Float(
        string='Taille à la Naissance (cm)',
        digits=(3, 1)
    )
    
    # Parents
    pere_id = fields.Many2one(
        'res.partner',
        string='Père',
        tracking=True
    )
    
    mere_id = fields.Many2one(
        'res.partner',
        string='Mère',
        required=True,
        tracking=True
    )
    
    # Informations des parents
    pere_nom = fields.Char(
        string='Nom du Père',
        related='pere_id.name',
        store=True
    )
    
    pere_profession = fields.Char(
        string='Profession du Père',
        related='pere_id.function'
    )
    
    pere_age = fields.Integer(
        string='Âge du Père',
        compute='_compute_age_parents'
    )
    
    mere_nom = fields.Char(
        string='Nom de la Mère',
        related='mere_id.name',
        store=True
    )
    
    mere_profession = fields.Char(
        string='Profession de la Mère',
        related='mere_id.function'
    )
    
    mere_age = fields.Integer(
        string='Âge de la Mère',
        compute='_compute_age_parents'
    )
    
    # Déclarant
    declarant_id = fields.Many2one(
        'res.partner',
        string='Déclarant',
        required=True,
        tracking=True
    )
    
    qualite_declarant = fields.Selection([
        ('pere', 'Père'),
        ('mere', 'Mère'),
        ('medecin', 'Médecin'),
        ('sage_femme', 'Sage-femme'),
        ('parent', 'Autre parent'),
        ('autorite', 'Autorité'),
        ('autre', 'Autre'),
    ], string='Qualité du Déclarant', required=True, tracking=True)
    
    # Témoins
    temoin1_id = fields.Many2one(
        'res.partner',
        string='Premier Témoin'
    )
    
    temoin2_id = fields.Many2one(
        'res.partner',
        string='Deuxième Témoin'
    )
    
    # Informations médicales complémentaires
    medecin_accoucheur = fields.Char(
        string='Médecin Accoucheur'
    )
    
    sage_femme = fields.Char(
        string='Sage-femme'
    )
    
    etablissement_naissance = fields.Char(
        string='Établissement de Naissance',
        help="Hôpital, clinique, maternité, etc."
    )
    
    # Circonstances particulières
    naissance_multiple = fields.Boolean(
        string='Naissance Multiple',
        help="Jumeaux, triplés, etc."
    )
    
    rang_naissance = fields.Integer(
        string='Rang de Naissance',
        help="Pour les naissances multiples"
    )
    
    nb_enfants_total = fields.Integer(
        string='Nombre Total d\'Enfants',
        help="Pour les naissances multiples"
    )
    
    # Reconnaissance
    reconnaissance_paternelle = fields.Boolean(
        string='Reconnaissance Paternelle',
        help="Le père a-t-il reconnu l'enfant ?"
    )
    
    date_reconnaissance = fields.Date(
        string='Date de Reconnaissance'
    )
    
    # Nationalité
    nationalite_enfant = fields.Many2one(
        'res.country',
        string='Nationalité de l\'Enfant',
        default=lambda self: self.env.ref('base.sn')  # Sénégal par défaut
    )
    
    # Champs calculés
    age_enfant = fields.Integer(
        string='Âge (jours)',
        compute='_compute_age_enfant'
    )
    
    delai_declaration = fields.Integer(
        string='Délai de Déclaration (jours)',
        compute='_compute_delai_declaration'
    )
    
    # Observations
    observations = fields.Text(
        string='Observations',
        help="Observations particulières sur la naissance"
    )
    
    # Contraintes SQL
    _sql_constraints = [
        ('check_poids', 'CHECK(poids_naissance IS NULL OR poids_naissance > 0)', 
         'Le poids doit être positif !'),
        ('check_taille', 'CHECK(taille_naissance IS NULL OR taille_naissance > 0)', 
         'La taille doit être positive !'),
        ('check_rang_naissance', 'CHECK(rang_naissance IS NULL OR rang_naissance > 0)', 
         'Le rang de naissance doit être positif !'),
    ]

    @api.depends('nom_enfant', 'prenoms_enfant')
    def _compute_nom_complet_enfant(self):
        """Calcule le nom complet de l'enfant"""
        for naissance in self:
            if naissance.prenoms_enfant and naissance.nom_enfant:
                naissance.nom_complet_enfant = f"{naissance.prenoms_enfant} {naissance.nom_enfant}"
            else:
                naissance.nom_complet_enfant = naissance.prenoms_enfant or naissance.nom_enfant or ''

    @api.depends('pere_id', 'mere_id', 'date_naissance')
    def _compute_age_parents(self):
        """Calcule l'âge des parents à la naissance"""
        for naissance in self:
            if naissance.date_naissance:
                date_naissance = naissance.date_naissance.date()
                
                if naissance.pere_id and naissance.pere_id.birthdate:
                    delta = date_naissance - naissance.pere_id.birthdate
                    naissance.pere_age = delta.days // 365
                else:
                    naissance.pere_age = 0
                
                if naissance.mere_id and naissance.mere_id.birthdate:
                    delta = date_naissance - naissance.mere_id.birthdate
                    naissance.mere_age = delta.days // 365
                else:
                    naissance.mere_age = 0
            else:
                naissance.pere_age = 0
                naissance.mere_age = 0

    @api.depends('date_naissance')
    def _compute_age_enfant(self):
        """Calcule l'âge de l'enfant en jours"""
        for naissance in self:
            if naissance.date_naissance:
                delta = datetime.now() - naissance.date_naissance
                naissance.age_enfant = delta.days
            else:
                naissance.age_enfant = 0

    @api.depends('date_naissance', 'acte_id.date_declaration')
    def _compute_delai_declaration(self):
        """Calcule le délai de déclaration"""
        for naissance in self:
            if naissance.date_naissance and naissance.acte_id.date_declaration:
                delta = naissance.acte_id.date_declaration - naissance.date_naissance.date()
                naissance.delai_declaration = delta.days
            else:
                naissance.delai_declaration = 0

    @api.constrains('date_naissance')
    def _check_date_naissance(self):
        """Vérifie la cohérence de la date de naissance"""
        for naissance in self:
            if naissance.date_naissance:
                # Ne peut pas être dans le futur
                if naissance.date_naissance > datetime.now():
                    raise ValidationError(_("La date de naissance ne peut pas être dans le futur."))
                
                # Ne peut pas être trop ancienne (plus de 1 an sans déclaration)
                if naissance.acte_id.date_declaration:
                    delta = naissance.acte_id.date_declaration - naissance.date_naissance.date()
                    if delta.days > 365:
                        raise ValidationError(_(
                            "La déclaration de naissance ne peut pas être faite plus d'un an après la naissance."
                        ))

    @api.constrains('mere_age', 'pere_age')
    def _check_age_parents(self):
        """Vérifie l'âge des parents"""
        for naissance in self:
            if naissance.mere_age and (naissance.mere_age < 12 or naissance.mere_age > 60):
                raise ValidationError(_("L'âge de la mère semble incorrect (%d ans).") % naissance.mere_age)
            
            if naissance.pere_age and (naissance.pere_age < 14 or naissance.pere_age > 80):
                raise ValidationError(_("L'âge du père semble incorrect (%d ans).") % naissance.pere_age)

    @api.constrains('naissance_multiple', 'rang_naissance', 'nb_enfants_total')
    def _check_naissance_multiple(self):
        """Vérifie la cohérence des naissances multiples"""
        for naissance in self:
            if naissance.naissance_multiple:
                if not naissance.rang_naissance or naissance.rang_naissance < 1:
                    raise ValidationError(_("Le rang de naissance doit être spécifié pour une naissance multiple."))
                
                if not naissance.nb_enfants_total or naissance.nb_enfants_total < 2:
                    raise ValidationError(_("Le nombre total d'enfants doit être au moins 2 pour une naissance multiple."))
                
                if naissance.rang_naissance > naissance.nb_enfants_total:
                    raise ValidationError(_("Le rang ne peut pas être supérieur au nombre total d'enfants."))

    @api.onchange('qualite_declarant')
    def _onchange_qualite_declarant(self):
        """Met à jour le déclarant selon sa qualité"""
        if self.qualite_declarant == 'pere' and self.pere_id:
            self.declarant_id = self.pere_id
        elif self.qualite_declarant == 'mere' and self.mere_id:
            self.declarant_id = self.mere_id

    @api.onchange('reconnaissance_paternelle')
    def _onchange_reconnaissance_paternelle(self):
        """Met à jour la date de reconnaissance"""
        if self.reconnaissance_paternelle and not self.date_reconnaissance:
            self.date_reconnaissance = fields.Date.today()
        elif not self.reconnaissance_paternelle:
            self.date_reconnaissance = False

    def action_creer_contact_enfant(self):
        """Crée un contact pour l'enfant"""
        self.ensure_one()
        
        if not self.nom_enfant or not self.prenoms_enfant:
            raise UserError(_("Le nom et les prénoms de l'enfant doivent être renseignés."))
        
        # Vérifier si le contact n'existe pas déjà
        contact_existant = self.env['res.partner'].search([
            ('name', '=', self.nom_complet_enfant),
            ('birthdate', '=', self.date_naissance.date())
        ])
        
        if contact_existant:
            raise UserError(_("Un contact existe déjà pour cet enfant."))
        
        # Créer le contact
        vals = {
            'name': self.nom_complet_enfant,
            'is_company': False,
            'birthdate': self.date_naissance.date(),
            'gender': 'male' if self.sexe == 'M' else 'female',
            'country_id': self.nationalite_enfant.id if self.nationalite_enfant else False,
            'parent_id': self.pere_id.id if self.pere_id else self.mere_id.id,
            'category_id': [(4, self.env.ref('mairie_citoyen.category_enfant').id)],
        }
        
        contact = self.env['res.partner'].create(vals)
        
        # Mettre à jour l'acte principal
        self.acte_id.personne_principale_id = contact.id
        
        return {
            'name': _('Contact Enfant'),
            'type': 'ir.actions.act_window',
            'res_model': 'res.partner',
            'res_id': contact.id,
            'view_mode': 'form',
            'target': 'current',
        }

    def action_etablir_filiation(self):
        """Établit la filiation dans les contacts"""
        self.ensure_one()
        
        if not self.acte_id.personne_principale_id:
            raise UserError(_("Le contact de l'enfant doit être créé d'abord."))
        
        enfant = self.acte_id.personne_principale_id
        
        # Établir la filiation avec la mère
        if self.mere_id:
            enfant.parent_id = self.mere_id.id
            
            # Ajouter l'enfant aux enfants de la mère
            if enfant.id not in self.mere_id.child_ids.ids:
                self.mere_id.child_ids = [(4, enfant.id)]
        
        # Établir la filiation avec le père si reconnu
        if self.pere_id and self.reconnaissance_paternelle:
            # Ajouter l'enfant aux enfants du père
            if enfant.id not in self.pere_id.child_ids.ids:
                self.pere_id.child_ids = [(4, enfant.id)]

    def action_generer_extrait_naissance(self):
        """Génère un extrait de naissance"""
        self.ensure_one()
        
        if self.acte_id.state not in ['valide', 'transcrit']:
            raise UserError(_("L'acte doit être validé pour générer un extrait."))
        
        return self.env.ref('mairie_etat_civil.report_extrait_naissance').report_action(self)

    @api.model
    def get_statistiques_naissances(self, date_debut, date_fin):
        """Retourne les statistiques des naissances pour une période"""
        domain = [
            ('date_naissance', '>=', date_debut),
            ('date_naissance', '<=', date_fin),
            ('acte_id.state', 'in', ['valide', 'transcrit'])
        ]
        
        naissances = self.search(domain)
        
        stats = {
            'total': len(naissances),
            'masculin': len(naissances.filtered(lambda n: n.sexe == 'M')),
            'feminin': len(naissances.filtered(lambda n: n.sexe == 'F')),
            'naissances_multiples': len(naissances.filtered('naissance_multiple')),
            'reconnaissances': len(naissances.filtered('reconnaissance_paternelle')),
            'delai_moyen': sum(naissances.mapped('delai_declaration')) / len(naissances) if naissances else 0,
        }
        
        return stats