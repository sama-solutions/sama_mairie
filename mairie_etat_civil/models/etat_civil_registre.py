# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError
from datetime import datetime
import logging

_logger = logging.getLogger(__name__)


class EtatCivilRegistre(models.Model):
    _name = 'etat_civil.registre'
    _description = 'Registre d\'État Civil'
    _order = 'annee desc, type_acte, numero_registre'
    _rec_name = 'name'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    # Identification
    name = fields.Char(
        string='Nom du Registre',
        required=True,
        tracking=True
    )
    
    type_acte = fields.Selection([
        ('naissance', 'Naissance'),
        ('mariage', 'Mariage'),
        ('deces', 'Décès'),
        ('reconnaissance', 'Reconnaissance'),
        ('adoption', 'Adoption'),
        ('divorce', 'Divorce'),
    ], string='Type d\'Acte', required=True, tracking=True)
    
    annee = fields.Integer(
        string='Année',
        required=True,
        default=lambda self: datetime.now().year,
        tracking=True
    )
    
    numero_registre = fields.Integer(
        string='Numéro du Registre',
        required=True,
        default=1,
        help="Numéro séquentiel du registre pour l'année et le type"
    )
    
    # Numérotation des actes
    numero_debut = fields.Integer(
        string='Numéro de Début',
        default=1,
        required=True,
        help="Premier numéro d'acte dans ce registre"
    )
    
    numero_fin = fields.Integer(
        string='Numéro de Fin',
        help="Dernier numéro d'acte prévu dans ce registre"
    )
    
    numero_courant = fields.Integer(
        string='Numéro Courant',
        default=1,
        required=True,
        help="Prochain numéro d'acte à attribuer"
    )
    
    # Statut
    state = fields.Selection([
        ('ouvert', 'Ouvert'),
        ('clos', 'Clos'),
        ('archive', 'Archivé'),
    ], string='État', default='ouvert', required=True, tracking=True)
    
    # Dates
    date_ouverture = fields.Date(
        string='Date d\'Ouverture',
        default=fields.Date.today,
        required=True,
        tracking=True
    )
    
    date_cloture = fields.Date(
        string='Date de Clôture',
        tracking=True
    )
    
    date_archivage = fields.Date(
        string='Date d\'Archivage',
        tracking=True
    )
    
    # Relations
    acte_ids = fields.One2many(
        'etat_civil.acte',
        'registre_id',
        string='Actes'
    )
    
    # Responsables
    officier_ouverture_id = fields.Many2one(
        'res.users',
        string='Officier d\'Ouverture',
        default=lambda self: self.env.user,
        required=True
    )
    
    officier_cloture_id = fields.Many2one(
        'res.users',
        string='Officier de Clôture'
    )
    
    # Champs calculés
    nb_actes = fields.Integer(
        string='Nombre d\'Actes',
        compute='_compute_nb_actes',
        store=True
    )
    
    nb_actes_valides = fields.Integer(
        string='Actes Validés',
        compute='_compute_nb_actes',
        store=True
    )
    
    taux_remplissage = fields.Float(
        string='Taux de Remplissage (%)',
        compute='_compute_taux_remplissage',
        store=True
    )
    
    capacite_restante = fields.Integer(
        string='Capacité Restante',
        compute='_compute_capacite_restante',
        store=True
    )
    
    # Informations complémentaires
    description = fields.Text(
        string='Description',
        help="Description ou observations sur le registre"
    )
    
    lieu_conservation = fields.Char(
        string='Lieu de Conservation',
        help="Lieu physique de conservation du registre"
    )
    
    # Champs de contrôle
    active = fields.Boolean(string='Actif', default=True)
    company_id = fields.Many2one(
        'res.company',
        string='Municipalité',
        default=lambda self: self.env.company
    )
    
    # Contraintes SQL
    _sql_constraints = [
        ('unique_registre_annee_type', 
         'UNIQUE(annee, type_acte, numero_registre)', 
         'Un seul registre par année, type et numéro !'),
        ('check_numero_fin', 
         'CHECK(numero_fin IS NULL OR numero_fin >= numero_debut)', 
         'Le numéro de fin doit être supérieur au numéro de début !'),
        ('check_numero_courant', 
         'CHECK(numero_courant >= numero_debut)', 
         'Le numéro courant doit être supérieur ou égal au numéro de début !'),
    ]

    @api.depends('acte_ids', 'acte_ids.state')
    def _compute_nb_actes(self):
        """Calcule le nombre d'actes dans le registre"""
        for registre in self:
            registre.nb_actes = len(registre.acte_ids)
            registre.nb_actes_valides = len(registre.acte_ids.filtered(
                lambda a: a.state in ['valide', 'transcrit']
            ))

    @api.depends('numero_debut', 'numero_fin', 'numero_courant')
    def _compute_taux_remplissage(self):
        """Calcule le taux de remplissage du registre"""
        for registre in self:
            if registre.numero_fin and registre.numero_fin > registre.numero_debut:
                capacite_totale = registre.numero_fin - registre.numero_debut + 1
                utilise = registre.numero_courant - registre.numero_debut
                registre.taux_remplissage = (utilise / capacite_totale) * 100
            else:
                registre.taux_remplissage = 0

    @api.depends('numero_debut', 'numero_fin', 'numero_courant')
    def _compute_capacite_restante(self):
        """Calcule la capacité restante du registre"""
        for registre in self:
            if registre.numero_fin:
                registre.capacite_restante = registre.numero_fin - registre.numero_courant + 1
            else:
                registre.capacite_restante = 0

    @api.model
    def create(self, vals):
        """Surcharge de la création pour générer le nom automatiquement"""
        if not vals.get('name'):
            type_acte = vals.get('type_acte', '')
            annee = vals.get('annee', datetime.now().year)
            numero = vals.get('numero_registre', 1)
            vals['name'] = f"Registre {type_acte.title()} {annee} - N°{numero}"
        
        # Générer le numéro de registre si non fourni
        if not vals.get('numero_registre'):
            vals['numero_registre'] = self._get_next_numero_registre(
                vals.get('type_acte'), vals.get('annee')
            )
        
        return super().create(vals)

    def _get_next_numero_registre(self, type_acte, annee):
        """Génère le prochain numéro de registre pour un type et une année"""
        if not type_acte or not annee:
            return 1
        
        dernier_registre = self.search([
            ('type_acte', '=', type_acte),
            ('annee', '=', annee)
        ], order='numero_registre desc', limit=1)
        
        return (dernier_registre.numero_registre + 1) if dernier_registre else 1

    def _get_next_numero(self):
        """Retourne le prochain numéro d'acte disponible"""
        self.ensure_one()
        
        if self.state != 'ouvert':
            raise UserError(_("Le registre doit être ouvert pour attribuer un numéro."))
        
        # Vérifier la capacité
        if self.numero_fin and self.numero_courant > self.numero_fin:
            raise UserError(_("Le registre a atteint sa capacité maximale."))
        
        numero = self.numero_courant
        self.numero_courant += 1
        
        return numero

    @api.constrains('state', 'date_cloture', 'date_archivage')
    def _check_dates_coherence(self):
        """Vérifie la cohérence des dates selon l'état"""
        for registre in self:
            if registre.state == 'clos' and not registre.date_cloture:
                raise ValidationError(_("Un registre clos doit avoir une date de clôture."))
            
            if registre.state == 'archive' and not registre.date_archivage:
                raise ValidationError(_("Un registre archivé doit avoir une date d'archivage."))
            
            if registre.date_cloture and registre.date_cloture < registre.date_ouverture:
                raise ValidationError(_("La date de clôture ne peut pas être antérieure à la date d'ouverture."))

    @api.constrains('annee')
    def _check_annee(self):
        """Vérifie que l'année est cohérente"""
        for registre in self:
            annee_courante = datetime.now().year
            if registre.annee > annee_courante + 1:
                raise ValidationError(_("L'année du registre ne peut pas être trop dans le futur."))
            
            if registre.annee < 1900:
                raise ValidationError(_("L'année du registre semble incorrecte."))

    def action_cloturer(self):
        """Clôture le registre"""
        for registre in self:
            if registre.state != 'ouvert':
                raise UserError(_("Seuls les registres ouverts peuvent être clos."))
            
            # Vérifier qu'il n'y a pas d'actes en brouillon
            actes_brouillon = registre.acte_ids.filtered(lambda a: a.state == 'brouillon')
            if actes_brouillon:
                raise UserError(_(
                    "Impossible de clôturer le registre. "
                    "Il contient %d acte(s) en brouillon."
                ) % len(actes_brouillon))
            
            registre.write({
                'state': 'clos',
                'date_cloture': fields.Date.today(),
                'officier_cloture_id': self.env.user.id
            })
            
            # Notification
            registre.message_post(
                body=_("Registre clôturé par %s avec %d actes") % (
                    self.env.user.name, registre.nb_actes
                ),
                message_type='notification'
            )

    def action_archiver(self):
        """Archive le registre"""
        for registre in self:
            if registre.state != 'clos':
                raise UserError(_("Seuls les registres clos peuvent être archivés."))
            
            registre.write({
                'state': 'archive',
                'date_archivage': fields.Date.today()
            })

    def action_rouvrir(self):
        """Rouvre un registre clos"""
        for registre in self:
            if registre.state != 'clos':
                raise UserError(_("Seuls les registres clos peuvent être rouverts."))
            
            # Vérifier qu'il n'y a pas déjà un registre ouvert pour ce type et cette année
            registre_ouvert = self.search([
                ('type_acte', '=', registre.type_acte),
                ('annee', '=', registre.annee),
                ('state', '=', 'ouvert'),
                ('id', '!=', registre.id)
            ])
            
            if registre_ouvert:
                raise UserError(_(
                    "Il existe déjà un registre ouvert pour %s %d"
                ) % (registre.type_acte, registre.annee))
            
            registre.write({
                'state': 'ouvert',
                'date_cloture': False,
                'officier_cloture_id': False
            })

    def action_voir_actes(self):
        """Affiche les actes du registre"""
        self.ensure_one()
        return {
            'name': _('Actes du Registre %s') % self.name,
            'type': 'ir.actions.act_window',
            'res_model': 'etat_civil.acte',
            'view_mode': 'tree,form',
            'domain': [('registre_id', '=', self.id)],
            'context': {
                'default_registre_id': self.id,
                'default_type_acte': self.type_acte,
            }
        }

    def action_imprimer_registre(self):
        """Imprime le registre complet"""
        self.ensure_one()
        if self.state == 'ouvert':
            raise UserError(_("Le registre doit être clos pour être imprimé."))
        
        return self.env.ref('mairie_etat_civil.report_registre_complet').report_action(self)

    @api.model
    def get_registre_ouvert(self, type_acte, annee=None):
        """Retourne le registre ouvert pour un type d'acte et une année"""
        if not annee:
            annee = datetime.now().year
        
        registre = self.search([
            ('type_acte', '=', type_acte),
            ('annee', '=', annee),
            ('state', '=', 'ouvert')
        ], limit=1)
        
        if not registre:
            # Créer un nouveau registre
            registre = self.create({
                'type_acte': type_acte,
                'annee': annee,
            })
        
        return registre

    @api.model
    def cloture_automatique_annuelle(self):
        """Clôture automatiquement les registres de l'année précédente"""
        annee_precedente = datetime.now().year - 1
        
        registres_a_cloturer = self.search([
            ('annee', '=', annee_precedente),
            ('state', '=', 'ouvert')
        ])
        
        for registre in registres_a_cloturer:
            try:
                registre.action_cloturer()
                _logger.info(f"Registre {registre.name} clôturé automatiquement")
            except Exception as e:
                _logger.error(f"Erreur clôture automatique {registre.name}: {e}")

    def get_statistiques_registre(self):
        """Retourne les statistiques du registre"""
        self.ensure_one()
        
        actes_par_mois = {}
        for acte in self.acte_ids.filtered(lambda a: a.state in ['valide', 'transcrit']):
            mois = acte.date_acte.strftime('%Y-%m')
            actes_par_mois[mois] = actes_par_mois.get(mois, 0) + 1
        
        return {
            'actes_par_mois': actes_par_mois,
            'total_actes': self.nb_actes,
            'actes_valides': self.nb_actes_valides,
            'taux_remplissage': self.taux_remplissage,
            'capacite_restante': self.capacite_restante,
        }