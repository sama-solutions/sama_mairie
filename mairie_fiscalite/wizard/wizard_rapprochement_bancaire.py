# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError
import base64
import io
import csv
from datetime import datetime
import logging

_logger = logging.getLogger(__name__)


class WizardRapprochementBancaire(models.TransientModel):
    _name = 'fiscalite.wizard.rapprochement.bancaire'
    _description = 'Assistant de Rapprochement Bancaire'

    # Configuration
    banque_id = fields.Many2one(
        'res.bank',
        string='Banque',
        required=True,
        help="Banque pour le rapprochement"
    )
    
    compte_bancaire = fields.Char(
        string='Numero de Compte',
        help="Numero du compte bancaire"
    )
    
    date_debut = fields.Date(
        string='Date de Debut',
        required=True,
        default=lambda self: fields.Date.today().replace(day=1)
    )
    
    date_fin = fields.Date(
        string='Date de Fin',
        required=True,
        default=fields.Date.today
    )
    
    # Import du releve bancaire
    fichier_releve = fields.Binary(
        string='Fichier Releve Bancaire',
        help="Fichier CSV du releve bancaire"
    )
    
    nom_fichier_releve = fields.Char(
        string='Nom du Fichier'
    )
    
    format_releve = fields.Selection([
        ('csv_standard', 'CSV Standard'),
        ('csv_cbao', 'CSV CBAO'),
        ('csv_boa', 'CSV BOA'),
        ('csv_sgbs', 'CSV SGBS'),
        ('manuel', 'Saisie Manuelle'),
    ], string='Format du Releve', default='csv_standard')
    
    # Saisie manuelle
    lignes_releve_ids = fields.One2many(
        'fiscalite.wizard.rapprochement.ligne',
        'wizard_id',
        string='Lignes du Releve'
    )
    
    # Resultats du rapprochement
    nb_paiements_rapproches = fields.Integer(
        string='Paiements Rapproches',
        readonly=True
    )
    
    montant_rapproche = fields.Monetary(
        string='Montant Rapproche',
        currency_field='currency_id',
        readonly=True
    )
    
    nb_ecarts = fields.Integer(
        string='Ecarts Detectes',
        readonly=True
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        default=lambda self: self.env.company.currency_id
    )
    
    # Messages
    message_resultat = fields.Text(
        string='Resultat du Rapprochement',
        readonly=True
    )
    
    log_rapprochement = fields.Text(
        string='Log du Rapprochement',
        readonly=True
    )

    def action_importer_releve(self):
        """Importe le releve bancaire"""
        self.ensure_one()
        
        if not self.fichier_releve:
            raise UserError(_("Veuillez selectionner un fichier de releve bancaire."))
        
        try:
            # Decoder le fichier
            fichier_data = base64.b64decode(self.fichier_releve)
            fichier_str = fichier_data.decode('utf-8')
            
            # Parser selon le format
            if self.format_releve == 'csv_standard':
                lignes = self._parser_csv_standard(fichier_str)
            elif self.format_releve == 'csv_cbao':
                lignes = self._parser_csv_cbao(fichier_str)
            elif self.format_releve == 'csv_boa':
                lignes = self._parser_csv_boa(fichier_str)
            elif self.format_releve == 'csv_sgbs':
                lignes = self._parser_csv_sgbs(fichier_str)
            else:
                raise UserError(_("Format de releve non pris en charge."))
            
            # Supprimer les anciennes lignes
            self.lignes_releve_ids.unlink()
            
            # Creer les nouvelles lignes
            for ligne_data in lignes:
                self.env['fiscalite.wizard.rapprochement.ligne'].create({
                    'wizard_id': self.id,
                    'date_operation': ligne_data['date'],
                    'reference': ligne_data['reference'],
                    'libelle': ligne_data['libelle'],
                    'montant': ligne_data['montant'],
                    'sens': ligne_data['sens'],
                })
            
            self.message_resultat = _(
                "Import termine: %d lignes importees du releve bancaire."
            ) % len(lignes)
            
        except Exception as e:
            _logger.error(f"Erreur import releve: {str(e)}")
            raise UserError(_("Erreur lors de l'import: %s") % str(e))

    def _parser_csv_standard(self, fichier_str):
        """Parse un fichier CSV standard"""
        lignes = []
        reader = csv.DictReader(io.StringIO(fichier_str), delimiter=';')
        
        for row in reader:
            try:
                date_op = datetime.strptime(row['Date'], '%d/%m/%Y').date()
                montant = float(row['Montant'].replace(',', '.'))
                sens = 'credit' if montant > 0 else 'debit'
                
                lignes.append({
                    'date': date_op,
                    'reference': row.get('Reference', ''),
                    'libelle': row.get('Libelle', ''),
                    'montant': abs(montant),
                    'sens': sens,
                })
            except (ValueError, KeyError) as e:
                _logger.warning(f"Ligne ignoree: {row} - Erreur: {e}")
                continue
        
        return lignes

    def _parser_csv_cbao(self, fichier_str):
        """Parse un fichier CSV CBAO"""
        lignes = []
        reader = csv.reader(io.StringIO(fichier_str), delimiter=';')
        
        # Ignorer l'en-tete
        next(reader, None)
        
        for row in reader:
            if len(row) < 5:
                continue
                
            try:
                date_op = datetime.strptime(row[0], '%d/%m/%Y').date()
                montant = float(row[3].replace(',', '.'))
                sens = 'credit' if row[4] == 'C' else 'debit'
                
                lignes.append({
                    'date': date_op,
                    'reference': row[1],
                    'libelle': row[2],
                    'montant': montant,
                    'sens': sens,
                })
            except (ValueError, IndexError) as e:
                _logger.warning(f"Ligne CBAO ignoree: {row} - Erreur: {e}")
                continue
        
        return lignes

    def _parser_csv_boa(self, fichier_str):
        """Parse un fichier CSV BOA"""
        # Implementation similaire pour BOA
        return self._parser_csv_standard(fichier_str)

    def _parser_csv_sgbs(self, fichier_str):
        """Parse un fichier CSV SGBS"""
        # Implementation similaire pour SGBS
        return self._parser_csv_standard(fichier_str)

    def action_rapprocher(self):
        """Lance le rapprochement automatique"""
        self.ensure_one()
        
        if not self.lignes_releve_ids:
            raise UserError(_("Aucune ligne de releve a rapprocher."))
        
        # Recuperer les paiements non rapproches
        domain = [
            ('state', '=', 'valide'),
            ('date_paiement', '>=', self.date_debut),
            ('date_paiement', '<=', self.date_fin),
            ('mode_paiement', 'in', ['virement', 'cheque']),
        ]
        
        if self.banque_id:
            domain.append(('banque_id', '=', self.banque_id.id))
        
        paiements = self.env['fiscalite.paiement'].search(domain)
        paiements_non_rapproches = paiements.filtered(lambda p: p.state != 'rapproche')
        
        # Rapprochement automatique
        rapproches = 0
        montant_total = 0
        log_messages = []
        ecarts = []
        
        for ligne in self.lignes_releve_ids:
            if ligne.sens != 'credit':  # Ignorer les debits
                continue
            
            # Chercher un paiement correspondant
            paiement_trouve = None
            
            # 1. Recherche par reference exacte
            if ligne.reference:
                paiement_trouve = paiements_non_rapproches.filtered(
                    lambda p: p.reference_paiement == ligne.reference
                )
                if len(paiement_trouve) == 1:
                    paiement_trouve = paiement_trouve[0]
                else:
                    paiement_trouve = None
            
            # 2. Recherche par montant et date
            if not paiement_trouve:
                paiements_candidats = paiements_non_rapproches.filtered(
                    lambda p: abs(p.montant - ligne.montant) < 0.01 and
                    abs((p.date_paiement - ligne.date_operation).days) <= 2
                )
                if len(paiements_candidats) == 1:
                    paiement_trouve = paiements_candidats[0]
            
            # 3. Rapprocher si trouve
            if paiement_trouve:
                try:
                    paiement_trouve.action_rapprocher()
                    ligne.paiement_id = paiement_trouve.id
                    ligne.rapproche = True
                    
                    rapproches += 1
                    montant_total += paiement_trouve.montant
                    
                    log_messages.append(
                        f"Rapproche: {paiement_trouve.name} - {paiement_trouve.montant:,.0f} FCFA"
                    )
                    
                    # Retirer de la liste
                    paiements_non_rapproches -= paiement_trouve
                    
                except Exception as e:
                    log_messages.append(
                        f"Erreur rapprochement {paiement_trouve.name}: {str(e)}"
                    )
            else:
                # Ecart detecte
                ecarts.append(ligne)
                log_messages.append(
                    f"Ecart: Ligne releve {ligne.reference} - {ligne.montant:,.0f} FCFA non rapprochee"
                )
        
        # Mettre a jour les resultats
        self.nb_paiements_rapproches = rapproches
        self.montant_rapproche = montant_total
        self.nb_ecarts = len(ecarts)
        self.log_rapprochement = '\n'.join(log_messages)
        
        self.message_resultat = _(
            "Rapprochement termine:\n"
            "- %d paiements rapproches\n"
            "- Montant rapproche: %s FCFA\n"
            "- %d ecarts detectes"
        ) % (
            rapproches,
            f"{montant_total:,.0f}",
            len(ecarts)
        )
        
        # Retourner la vue des paiements rapproches
        if rapproches > 0:
            paiements_rapproches = self.lignes_releve_ids.filtered('rapproche').mapped('paiement_id')
            return {
                'name': _('Paiements Rapproches'),
                'type': 'ir.actions.act_window',
                'res_model': 'fiscalite.paiement',
                'view_mode': 'tree,form',
                'domain': [('id', 'in', paiements_rapproches.ids)],
                'context': {'create': False},
            }

    def action_ajouter_ligne_manuelle(self):
        """Ajoute une ligne manuelle au releve"""
        self.ensure_one()
        
        return {
            'name': _('Ajouter Ligne Releve'),
            'type': 'ir.actions.act_window',
            'res_model': 'fiscalite.wizard.rapprochement.ligne',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_wizard_id': self.id},
        }

    def action_fermer(self):
        """Ferme l'assistant"""
        return {'type': 'ir.actions.act_window_close'}


class WizardRapprochementLigne(models.TransientModel):
    _name = 'fiscalite.wizard.rapprochement.ligne'
    _description = 'Ligne de Releve Bancaire'

    wizard_id = fields.Many2one(
        'fiscalite.wizard.rapprochement.bancaire',
        string='Assistant',
        required=True,
        ondelete='cascade'
    )
    
    date_operation = fields.Date(
        string='Date Operation',
        required=True
    )
    
    reference = fields.Char(
        string='Reference',
        help="Reference de l'operation bancaire"
    )
    
    libelle = fields.Char(
        string='Libelle',
        required=True,
        help="Description de l'operation"
    )
    
    montant = fields.Monetary(
        string='Montant',
        currency_field='currency_id',
        required=True
    )
    
    sens = fields.Selection([
        ('debit', 'Debit'),
        ('credit', 'Credit'),
    ], string='Sens', required=True, default='credit')
    
    # Rapprochement
    rapproche = fields.Boolean(
        string='Rapproche',
        default=False
    )
    
    paiement_id = fields.Many2one(
        'fiscalite.paiement',
        string='Paiement Rapproche'
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        related='wizard_id.currency_id'
    )