# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError
from datetime import datetime
import logging

_logger = logging.getLogger(__name__)


class WizardDelivranceRapide(models.TransientModel):
    """Wizard de création rapide de délivrance"""
    _name = 'wizard.delivrance.rapide'
    _description = 'Assistant de délivrance rapide'

    # Recherche d'acte
    recherche_type = fields.Selection([
        ('nom', 'Par nom et prénoms'),
        ('numero', 'Par numéro d\'acte'),
        ('date_lieu', 'Par date et lieu')
    ], string='Type de recherche', default='nom', required=True)

    # Recherche par nom
    nom_recherche = fields.Char(string='Nom')
    prenoms_recherche = fields.Char(string='Prénoms')
    type_acte_recherche = fields.Selection([
        ('naissance', 'Naissance'),
        ('mariage', 'Mariage'),
        ('deces', 'Décès')
    ], string='Type d\'acte')

    # Recherche par numéro
    numero_acte = fields.Char(string='Numéro d\'acte')

    # Recherche par date et lieu
    date_acte_recherche = fields.Date(string='Date de l\'acte')
    lieu_acte_recherche = fields.Char(string='Lieu de l\'acte')

    # Résultats de recherche
    actes_trouves = fields.Many2many('etat_civil.acte', string='Actes trouvés')
    acte_selectionne_id = fields.Many2one('etat_civil.acte', string='Acte sélectionné')

    # Délivrance
    type_delivrance = fields.Selection([
        ('extrait', 'Extrait'),
        ('copie_integrale', 'Copie intégrale'),
        ('certificat', 'Certificat'),
        ('attestation', 'Attestation')
    ], string='Type de délivrance', required=True, default='extrait')

    demandeur_id = fields.Many2one('res.partner', string='Demandeur', required=True)
    qualite_demandeur = fields.Selection([
        ('interesse', 'Intéressé'),
        ('ascendant', 'Ascendant'),
        ('descendant', 'Descendant'),
        ('conjoint', 'Conjoint'),
        ('mandataire', 'Mandataire'),
        ('autorite', 'Autorité compétente')
    ], string='Qualité du demandeur', required=True, default='interesse')

    motif_demande = fields.Text(string='Motif de la demande', required=True)
    usage_prevu = fields.Selection([
        ('passeport', 'Passeport'),
        ('carte_identite', 'Carte d\'identité'),
        ('scolarite', 'Scolarité'),
        ('mariage', 'Mariage'),
        ('succession', 'Succession'),
        ('pension', 'Pension'),
        ('autre', 'Autre')
    ], string='Usage prévu')

    priority = fields.Selection([
        ('0', 'Normal'),
        ('1', 'Urgent'),
        ('2', 'Très urgent')
    ], string='Priorité', default='0')

    # Résultat
    delivrance_creee_id = fields.Many2one('etat_civil.delivrance', string='Délivrance créée', readonly=True)
    montant_calcule = fields.Monetary(string='Montant calculé', readonly=True)
    currency_id = fields.Many2one('res.currency', default=lambda self: self.env.company.currency_id)

    def action_rechercher_actes(self):
        """Rechercher les actes selon les critères"""
        domain = [('state', 'in', ['valide', 'transcrit'])]

        if self.recherche_type == 'nom':
            if not self.nom_recherche:
                raise UserError(_("Veuillez saisir un nom pour la recherche."))
            
            # Recherche par nom (avec tolérance)
            domain.append(('personne_principale_id.name', 'ilike', self.nom_recherche))
            
            if self.prenoms_recherche:
                domain.append(('personne_principale_id.name', 'ilike', self.prenoms_recherche))
            
            if self.type_acte_recherche:
                domain.append(('type_acte', '=', self.type_acte_recherche))

        elif self.recherche_type == 'numero':
            if not self.numero_acte:
                raise UserError(_("Veuillez saisir un numéro d'acte."))
            domain.append(('name', 'ilike', self.numero_acte))

        elif self.recherche_type == 'date_lieu':
            if not self.date_acte_recherche:
                raise UserError(_("Veuillez saisir une date d'acte."))
            domain.append(('date_acte', '=', self.date_acte_recherche))
            
            if self.lieu_acte_recherche:
                domain.append(('lieu_acte', 'ilike', self.lieu_acte_recherche))

        actes = self.env['etat_civil.acte'].search(domain, limit=20)
        self.actes_trouves = actes

        if not actes:
            raise UserError(_("Aucun acte trouvé avec ces critères."))

        return self._recharger_wizard()

    @api.onchange('acte_selectionne_id', 'type_delivrance', 'priority')
    def _onchange_calcul_montant(self):
        """Calculer le montant de la délivrance"""
        if self.acte_selectionne_id and self.type_delivrance:
            # Montants de base
            montants = {
                'extrait': 500,
                'copie_integrale': 1000,
                'certificat': 300,
                'attestation': 200
            }
            
            montant_base = montants.get(self.type_delivrance, 500)
            
            # Majorations pour urgence
            if self.priority == '1':  # Urgent
                montant_base *= 1.5
            elif self.priority == '2':  # Très urgent
                montant_base *= 2
            
            self.montant_calcule = montant_base

    def action_creer_delivrance(self):
        """Créer la délivrance"""
        if not self.acte_selectionne_id:
            raise UserError(_("Veuillez sélectionner un acte."))

        if not self.demandeur_id:
            raise UserError(_("Veuillez sélectionner un demandeur."))

        try:
            delivrance_vals = {
                'acte_id': self.acte_selectionne_id.id,
                'type_delivrance': self.type_delivrance,
                'demandeur_id': self.demandeur_id.id,
                'qualite_demandeur': self.qualite_demandeur,
                'motif_demande': self.motif_demande,
                'usage_prevu': self.usage_prevu,
                'priority': self.priority,
                'date_demande': fields.Date.today()
            }

            delivrance = self.env['etat_civil.delivrance'].create(delivrance_vals)
            self.delivrance_creee_id = delivrance

            return {
                'type': 'ir.actions.act_window',
                'res_model': 'etat_civil.delivrance',
                'res_id': delivrance.id,
                'view_mode': 'form',
                'target': 'current',
                'context': {'form_view_initial_mode': 'edit'}
            }

        except Exception as e:
            _logger.error(f"Erreur lors de la création de la délivrance: {e}")
            raise UserError(f"Erreur lors de la création de la délivrance: {e}")

    def _recharger_wizard(self):
        """Recharger le wizard"""
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'wizard.delivrance.rapide',
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'new',
            'context': self.env.context
        }