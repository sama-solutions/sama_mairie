# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError
from datetime import datetime, timedelta
import logging

_logger = logging.getLogger(__name__)


class EtatCivilDelivrance(models.Model):
    _name = 'etat_civil.delivrance'
    _description = 'Délivrance d\'Acte d\'État Civil'
    _order = 'date_demande desc, priority desc'
    _rec_name = 'name'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    # Identification
    name = fields.Char(
        string='Numéro de Délivrance',
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _('Nouveau')
    )
    
    # Relation avec l'acte
    acte_id = fields.Many2one(
        'etat_civil.acte',
        string='Acte Concerné',
        required=True,
        tracking=True
    )
    
    # Type de délivrance
    type_delivrance = fields.Selection([
        ('extrait', 'Extrait d\'Acte'),
        ('copie_integrale', 'Copie Intégrale'),
        ('certificat', 'Certificat'),
        ('attestation', 'Attestation'),
        ('fiche_familiale', 'Fiche Familiale d\'État Civil'),
    ], string='Type de Délivrance', required=True, tracking=True)
    
    # Demandeur
    demandeur_id = fields.Many2one(
        'res.partner',
        string='Demandeur',
        required=True,
        tracking=True
    )
    
    qualite_demandeur = fields.Selection([
        ('interesse', 'Intéressé'),
        ('conjoint', 'Conjoint'),
        ('ascendant', 'Ascendant'),
        ('descendant', 'Descendant'),
        ('frere_soeur', 'Frère/Sœur'),
        ('mandataire', 'Mandataire'),
        ('autorite', 'Autorité'),
        ('avocat', 'Avocat'),
        ('notaire', 'Notaire'),
        ('autre', 'Autre'),
    ], string='Qualité du Demandeur', required=True, tracking=True)
    
    # Procuration (pour mandataires)
    procuration = fields.Binary(
        string='Procuration',
        help="Procuration pour les demandes par mandataire"
    )
    
    procuration_filename = fields.Char(
        string='Nom Fichier Procuration'
    )
    
    # Dates
    date_demande = fields.Date(
        string='Date de Demande',
        default=fields.Date.today,
        required=True,
        tracking=True
    )
    
    date_delivrance = fields.Date(
        string='Date de Délivrance',
        tracking=True
    )
    
    date_retrait = fields.Date(
        string='Date de Retrait',
        help="Date de retrait par le demandeur"
    )
    
    # Motif et usage
    motif_demande = fields.Text(
        string='Motif de la Demande',
        required=True,
        help="Raison de la demande de délivrance"
    )
    
    usage_prevu = fields.Selection([
        ('mariage', 'Mariage'),
        ('divorce', 'Divorce'),
        ('succession', 'Succession'),
        ('pension', 'Pension'),
        ('nationalite', 'Nationalité'),
        ('passeport', 'Passeport'),
        ('visa', 'Visa'),
        ('scolarite', 'Scolarité'),
        ('emploi', 'Emploi'),
        ('justice', 'Justice'),
        ('autre', 'Autre'),
    ], string='Usage Prévu', help="Usage prévu du document")
    
    # Statut
    state = fields.Selection([
        ('demande', 'Demandé'),
        ('en_cours', 'En Cours de Traitement'),
        ('pret', 'Prêt'),
        ('delivre', 'Délivré'),
        ('retire', 'Retiré'),
        ('refuse', 'Refusé'),
        ('expire', 'Expiré'),
    ], string='État', default='demande', required=True, tracking=True)
    
    # Priorité
    priority = fields.Selection([
        ('0', 'Normal'),
        ('1', 'Urgent'),
        ('2', 'Très Urgent'),
    ], string='Priorité', default='0')
    
    # Taxes et paiement
    montant_taxe = fields.Monetary(
        string='Montant de la Taxe',
        currency_field='currency_id',
        compute='_compute_montant_taxe',
        store=True
    )
    
    paiement_id = fields.Many2one(
        'fiscalite.paiement',
        string='Paiement',
        help="Paiement des taxes de délivrance"
    )
    
    paiement_effectue = fields.Boolean(
        string='Paiement Effectué',
        related='paiement_id.state',
        store=True
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        default=lambda self: self.env.company.currency_id
    )
    
    # Agent de traitement
    agent_traitement_id = fields.Many2one(
        'res.users',
        string='Agent de Traitement',
        tracking=True
    )
    
    agent_delivrance_id = fields.Many2one(
        'res.users',
        string='Agent de Délivrance',
        tracking=True
    )
    
    # Informations de délivrance
    numero_exemplaire = fields.Integer(
        string='Numéro d\'Exemplaire',
        help="Numéro de l'exemplaire délivré"
    )
    
    nb_pages = fields.Integer(
        string='Nombre de Pages',
        default=1
    )
    
    # Validité
    date_validite = fields.Date(
        string='Valable jusqu\'au',
        compute='_compute_date_validite',
        store=True,
        help="Date de validité du document"
    )
    
    duree_validite = fields.Integer(
        string='Durée de Validité (mois)',
        default=3,
        help="Durée de validité en mois"
    )
    
    # Refus
    motif_refus = fields.Text(
        string='Motif du Refus'
    )
    
    # Observations
    observations = fields.Text(
        string='Observations'
    )
    
    # Champs calculés
    delai_traitement = fields.Integer(
        string='Délai de Traitement (jours)',
        compute='_compute_delai_traitement'
    )
    
    delai_retrait = fields.Integer(
        string='Délai de Retrait (jours)',
        compute='_compute_delai_retrait'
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
        ('check_nb_pages', 'CHECK(nb_pages > 0)', 
         'Le nombre de pages doit être positif !'),
        ('check_duree_validite', 'CHECK(duree_validite > 0)', 
         'La durée de validité doit être positive !'),
    ]

    @api.model
    def create(self, vals):
        """Surcharge de la création pour générer le numéro"""
        if vals.get('name', _('Nouveau')) == _('Nouveau'):
            vals['name'] = self.env['ir.sequence'].next_by_code('etat_civil.delivrance') or _('Nouveau')
        return super().create(vals)

    @api.depends('type_delivrance', 'priority', 'usage_prevu')
    def _compute_montant_taxe(self):
        """Calcule le montant de la taxe selon le type de délivrance"""
        for delivrance in self:
            # Barème des taxes (à adapter selon la réglementation)
            tarifs = {
                'extrait': 500,
                'copie_integrale': 1000,
                'certificat': 300,
                'attestation': 200,
                'fiche_familiale': 800,
            }
            
            montant_base = tarifs.get(delivrance.type_delivrance, 500)
            
            # Majoration pour urgence
            if delivrance.priority == '1':  # Urgent
                montant_base *= 1.5
            elif delivrance.priority == '2':  # Très urgent
                montant_base *= 2
            
            delivrance.montant_taxe = montant_base

    @api.depends('date_delivrance', 'duree_validite')
    def _compute_date_validite(self):
        """Calcule la date de validité"""
        for delivrance in self:
            if delivrance.date_delivrance and delivrance.duree_validite:
                delivrance.date_validite = delivrance.date_delivrance + timedelta(
                    days=delivrance.duree_validite * 30
                )
            else:
                delivrance.date_validite = False

    @api.depends('date_demande', 'date_delivrance')
    def _compute_delai_traitement(self):
        """Calcule le délai de traitement"""
        for delivrance in self:
            if delivrance.date_demande and delivrance.date_delivrance:
                delta = delivrance.date_delivrance - delivrance.date_demande
                delivrance.delai_traitement = delta.days
            else:
                delivrance.delai_traitement = 0

    @api.depends('date_delivrance', 'date_retrait')
    def _compute_delai_retrait(self):
        """Calcule le délai de retrait"""
        for delivrance in self:
            if delivrance.date_delivrance and delivrance.date_retrait:
                delta = delivrance.date_retrait - delivrance.date_delivrance
                delivrance.delai_retrait = delta.days
            else:
                delivrance.delai_retrait = 0

    @api.constrains('qualite_demandeur', 'demandeur_id', 'acte_id')
    def _check_qualite_demandeur(self):
        """Vérifie la qualité du demandeur"""
        for delivrance in self:
            if delivrance.qualite_demandeur == 'interesse':
                # Vérifier que le demandeur est bien l'intéressé
                if delivrance.acte_id.personne_principale_id != delivrance.demandeur_id:
                    raise ValidationError(_(
                        "Le demandeur doit être la personne concernée par l'acte."
                    ))
            
            elif delivrance.qualite_demandeur == 'mandataire':
                if not delivrance.procuration:
                    raise ValidationError(_(
                        "Une procuration est requise pour les demandes par mandataire."
                    ))

    @api.constrains('acte_id')
    def _check_acte_valide(self):
        """Vérifie que l'acte est validé"""
        for delivrance in self:
            if delivrance.acte_id.state not in ['valide', 'transcrit']:
                raise ValidationError(_(
                    "Seuls les actes validés peuvent faire l'objet d'une délivrance."
                ))

    def action_traiter(self):
        """Commence le traitement de la demande"""
        for delivrance in self:
            if delivrance.state != 'demande':
                raise UserError(_("Seules les demandes en attente peuvent être traitées."))
            
            delivrance.write({
                'state': 'en_cours',
                'agent_traitement_id': self.env.user.id
            })

    def action_marquer_pret(self):
        """Marque la délivrance comme prête"""
        for delivrance in self:
            if delivrance.state != 'en_cours':
                raise UserError(_("La demande doit être en cours de traitement."))
            
            # Vérifier le paiement si requis
            if delivrance.montant_taxe > 0 and not delivrance.paiement_effectue:
                raise UserError(_("Le paiement des taxes doit être effectué avant la délivrance."))
            
            delivrance.write({
                'state': 'pret',
                'date_delivrance': fields.Date.today(),
                'agent_delivrance_id': self.env.user.id
            })

    def action_delivrer(self):
        """Délivre le document"""
        for delivrance in self:
            if delivrance.state != 'pret':
                raise UserError(_("Le document doit être prêt pour être délivré."))
            
            delivrance.state = 'delivre'
            
            # Notification
            delivrance.message_post(
                body=_("Document délivré à %s") % delivrance.demandeur_id.name,
                message_type='notification'
            )

    def action_marquer_retire(self):
        """Marque le document comme retiré"""
        for delivrance in self:
            if delivrance.state != 'delivre':
                raise UserError(_("Le document doit être délivré pour être retiré."))
            
            delivrance.write({
                'state': 'retire',
                'date_retrait': fields.Date.today()
            })

    def action_refuser(self):
        """Refuse la demande"""
        for delivrance in self:
            if delivrance.state in ['delivre', 'retire']:
                raise UserError(_("Impossible de refuser une demande déjà traitée."))
            
            return {
                'name': _('Motif du Refus'),
                'type': 'ir.actions.act_window',
                'res_model': 'etat_civil.delivrance',
                'res_id': delivrance.id,
                'view_mode': 'form',
                'target': 'new',
                'context': {'default_state': 'refuse'}
            }

    def action_creer_paiement(self):
        """Crée le paiement des taxes"""
        self.ensure_one()
        
        if self.paiement_id:
            raise UserError(_("Un paiement existe déjà pour cette délivrance."))
        
        if self.montant_taxe <= 0:
            raise UserError(_("Aucune taxe à payer pour cette délivrance."))
        
        # Créer l'avis d'imposition pour les taxes
        type_taxe = self.env['fiscalite.type.taxe'].search([
            ('code', '=', 'TAXE_ETAT_CIVIL')
        ], limit=1)
        
        if not type_taxe:
            raise UserError(_("Le type de taxe pour l'état civil n'est pas configuré."))
        
        # Créer le paiement
        paiement = self.env['fiscalite.paiement'].create({
            'contribuable_id': self.demandeur_id.id,
            'montant': self.montant_taxe,
            'mode_paiement': 'especes',  # Par défaut
            'date_paiement': fields.Date.today(),
            'motif': f"Délivrance {self.type_delivrance} - {self.name}",
        })
        
        self.paiement_id = paiement.id
        
        return {
            'name': _('Paiement des Taxes'),
            'type': 'ir.actions.act_window',
            'res_model': 'fiscalite.paiement',
            'res_id': paiement.id,
            'view_mode': 'form',
            'target': 'current',
        }

    def action_imprimer_document(self):
        """Imprime le document demandé"""
        self.ensure_one()
        
        if self.state not in ['pret', 'delivre', 'retire']:
            raise UserError(_("Le document doit être prêt pour être imprimé."))
        
        # Sélectionner le rapport selon le type
        if self.type_delivrance == 'extrait':
            report_name = f'mairie_etat_civil.report_extrait_{self.acte_id.type_acte}'
        elif self.type_delivrance == 'copie_integrale':
            report_name = f'mairie_etat_civil.report_copie_integrale_{self.acte_id.type_acte}'
        elif self.type_delivrance == 'certificat':
            report_name = f'mairie_etat_civil.report_certificat_{self.acte_id.type_acte}'
        else:
            report_name = 'mairie_etat_civil.report_delivrance_generique'
        
        return self.env.ref(report_name).report_action(self)

    def action_imprimer_recu(self):
        """Imprime le reçu de demande"""
        self.ensure_one()
        return self.env.ref('mairie_etat_civil.report_recu_demande').report_action(self)

    @api.model
    def verifier_documents_expires(self):
        """Vérifie les documents expirés (à exécuter périodiquement)"""
        documents_expires = self.search([
            ('state', 'in', ['pret', 'delivre']),
            ('date_validite', '<', fields.Date.today())
        ])
        
        for document in documents_expires:
            document.write({'state': 'expire'})
            document.message_post(
                body=_("Document expiré le %s") % document.date_validite,
                message_type='notification'
            )

    @api.model
    def get_statistiques_delivrances(self, date_debut, date_fin):
        """Retourne les statistiques des délivrances"""
        domain = [
            ('date_demande', '>=', date_debut),
            ('date_demande', '<=', date_fin)
        ]
        
        delivrances = self.search(domain)
        
        # Statistiques par type
        stats_par_type = {}
        for type_del in ['extrait', 'copie_integrale', 'certificat', 'attestation']:
            delivrances_type = delivrances.filtered(lambda d: d.type_delivrance == type_del)
            stats_par_type[type_del] = {
                'nombre': len(delivrances_type),
                'montant': sum(delivrances_type.mapped('montant_taxe')),
                'delai_moyen': sum(delivrances_type.mapped('delai_traitement')) / len(delivrances_type) if delivrances_type else 0
            }
        
        stats = {
            'total_demandes': len(delivrances),
            'delivrees': len(delivrances.filtered(lambda d: d.state in ['delivre', 'retire'])),
            'en_attente': len(delivrances.filtered(lambda d: d.state in ['demande', 'en_cours'])),
            'refusees': len(delivrances.filtered(lambda d: d.state == 'refuse')),
            'recettes_totales': sum(delivrances.mapped('montant_taxe')),
            'delai_moyen_traitement': sum(delivrances.mapped('delai_traitement')) / len(delivrances) if delivrances else 0,
            'par_type': stats_par_type,
        }
        
        return stats

    def get_delai_standard(self):
        """Retourne le délai standard selon le type et la priorité"""
        delais = {
            'extrait': 2,
            'copie_integrale': 3,
            'certificat': 1,
            'attestation': 1,
            'fiche_familiale': 5,
        }
        
        delai_base = delais.get(self.type_delivrance, 2)
        
        # Réduction pour urgence
        if self.priority == '1':  # Urgent
            delai_base = max(1, delai_base // 2)
        elif self.priority == '2':  # Très urgent
            delai_base = 1
        
        return delai_base