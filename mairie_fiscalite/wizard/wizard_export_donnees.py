# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError
import base64
import io
import xlsxwriter
import csv
from datetime import datetime, timedelta
import logging

_logger = logging.getLogger(__name__)


class WizardExportDonnees(models.TransientModel):
    _name = 'fiscalite.wizard.export.donnees'
    _description = 'Assistant d\'Export de Donnees Fiscales'

    # Type d'export
    type_export = fields.Selection([
        ('contribuables', 'Contribuables'),
        ('avis_imposition', 'Avis d\'Imposition'),
        ('paiements', 'Paiements'),
        ('relances', 'Relances'),
        ('statistiques', 'Statistiques'),
        ('comptabilite', 'Export Comptabilite'),
    ], string='Type d\'Export', required=True, default='contribuables')
    
    # Format d'export
    format_export = fields.Selection([
        ('excel', 'Excel (.xlsx)'),
        ('csv', 'CSV (.csv)'),
        ('pdf', 'PDF (.pdf)'),
    ], string='Format d\'Export', required=True, default='excel')
    
    # Periode
    utiliser_periode = fields.Boolean(
        string='Filtrer par Periode',
        default=True
    )
    
    date_debut = fields.Date(
        string='Date de Debut',
        default=lambda self: fields.Date.today().replace(month=1, day=1)
    )
    
    date_fin = fields.Date(
        string='Date de Fin',
        default=fields.Date.today
    )
    
    # Filtres specifiques
    categorie_contribuable = fields.Selection([
        ('particulier', 'Particulier'),
        ('professionnel', 'Professionnel'),
        ('collectivite', 'Collectivite'),
        ('exonere', 'Exonere'),
    ], string='Categorie de Contribuable')
    
    zone_ids = fields.Many2many(
        'fiscalite.zone',
        string='Zones Fiscales'
    )
    
    type_taxe_ids = fields.Many2many(
        'fiscalite.type.taxe',
        string='Types de Taxes'
    )
    
    state_avis = fields.Selection([
        ('brouillon', 'Brouillon'),
        ('emis', 'Emis'),
        ('paye', 'Paye'),
        ('impaye', 'Impaye'),
        ('contentieux', 'Contentieux'),
        ('annule', 'Annule'),
    ], string='Etat des Avis')
    
    # Options d'export
    inclure_details = fields.Boolean(
        string='Inclure Details',
        default=True,
        help="Inclure les informations detaillees"
    )
    
    inclure_totaux = fields.Boolean(
        string='Inclure Totaux',
        default=True,
        help="Inclure les lignes de totaux"
    )
    
    grouper_par_zone = fields.Boolean(
        string='Grouper par Zone',
        default=False,
        help="Grouper les donnees par zone fiscale"
    )
    
    # Resultats
    fichier_export = fields.Binary(
        string='Fichier d\'Export',
        readonly=True
    )
    
    nom_fichier = fields.Char(
        string='Nom du Fichier',
        readonly=True
    )
    
    nb_enregistrements = fields.Integer(
        string='Nombre d\'Enregistrements',
        readonly=True
    )
    
    message_resultat = fields.Text(
        string='Resultat de l\'Export',
        readonly=True
    )

    @api.onchange('type_export')
    def _onchange_type_export(self):
        """Met a jour les options selon le type d'export"""
        if self.type_export == 'contribuables':
            self.utiliser_periode = False
        elif self.type_export in ['avis_imposition', 'paiements', 'relances']:
            self.utiliser_periode = True
        elif self.type_export == 'statistiques':
            self.utiliser_periode = True
            self.inclure_totaux = True

    def action_exporter(self):
        """Lance l'export des donnees"""
        self.ensure_one()
        
        if self.utiliser_periode and self.date_debut > self.date_fin:
            raise UserError(_("La date de debut doit etre anterieure a la date de fin."))
        
        # Generer l'export selon le type
        if self.type_export == 'contribuables':
            data = self._export_contribuables()
        elif self.type_export == 'avis_imposition':
            data = self._export_avis_imposition()
        elif self.type_export == 'paiements':
            data = self._export_paiements()
        elif self.type_export == 'relances':
            data = self._export_relances()
        elif self.type_export == 'statistiques':
            data = self._export_statistiques()
        elif self.type_export == 'comptabilite':
            data = self._export_comptabilite()
        else:
            raise UserError(_("Type d'export non pris en charge."))
        
        # Generer le fichier selon le format
        if self.format_export == 'excel':
            fichier_data = self._generer_excel(data)
            extension = '.xlsx'
        elif self.format_export == 'csv':
            fichier_data = self._generer_csv(data)
            extension = '.csv'
        elif self.format_export == 'pdf':
            fichier_data = self._generer_pdf(data)
            extension = '.pdf'
        else:
            raise UserError(_("Format d'export non pris en charge."))
        
        # Sauvegarder le fichier
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        nom_fichier = f"export_{self.type_export}_{timestamp}{extension}"
        
        self.fichier_export = base64.b64encode(fichier_data)
        self.nom_fichier = nom_fichier
        self.nb_enregistrements = len(data.get('rows', []))
        
        self.message_resultat = _(
            "Export termine avec succes:\n"
            "- Type: %s\n"
            "- Format: %s\n"
            "- Enregistrements: %d\n"
            "- Fichier: %s"
        ) % (
            dict(self._fields['type_export'].selection)[self.type_export],
            dict(self._fields['format_export'].selection)[self.format_export],
            self.nb_enregistrements,
            nom_fichier
        )
        
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'fiscalite.wizard.export.donnees',
            'view_mode': 'form',
            'res_id': self.id,
            'target': 'new',
        }

    def _export_contribuables(self):
        """Exporte les donnees des contribuables"""
        domain = [('statut_fiscal', '!=', 'radie')]
        
        if self.categorie_contribuable:
            domain.append(('categorie_contribuable', '=', self.categorie_contribuable))
        
        if self.zone_ids:
            proprietes = self.env['fiscalite.propriete'].search([
                ('zone_id', 'in', self.zone_ids.ids)
            ])
            domain.append(('id', 'in', proprietes.mapped('contribuable_id').ids))
        
        contribuables = self.env['fiscalite.contribuable'].search(domain)
        
        headers = [
            'Numero Fiscal', 'Nom', 'Categorie', 'Statut', 'Email', 'Telephone',
            'Adresse', 'Date Inscription', 'Total Du', 'Total Paye', 'Solde',
            'Nb Proprietes', 'Nb Activites', 'Derniere Activite'
        ]
        
        rows = []
        for contrib in contribuables:
            rows.append([
                contrib.numero_fiscal,
                contrib.name,
                contrib.categorie_contribuable,
                contrib.statut_fiscal,
                contrib.email or '',
                contrib.phone or '',
                contrib.street or '',
                contrib.date_inscription.strftime('%d/%m/%Y') if contrib.date_inscription else '',
                contrib.total_du,
                contrib.total_paye,
                contrib.solde,
                contrib.nb_proprietes,
                contrib.nb_activites,
                contrib.derniere_activite.strftime('%d/%m/%Y') if contrib.derniere_activite else ''
            ])
        
        return {
            'title': 'Export Contribuables',
            'headers': headers,
            'rows': rows
        }

    def _export_avis_imposition(self):
        """Exporte les avis d'imposition"""
        domain = []
        
        if self.utiliser_periode:
            domain.extend([
                ('date_emission', '>=', self.date_debut),
                ('date_emission', '<=', self.date_fin)
            ])
        
        if self.state_avis:
            domain.append(('state', '=', self.state_avis))
        
        if self.type_taxe_ids:
            domain.append(('type_taxe_id', 'in', self.type_taxe_ids.ids))
        
        avis = self.env['fiscalite.avis.imposition'].search(domain)
        
        headers = [
            'Numero Avis', 'Contribuable', 'Numero Fiscal', 'Type Taxe',
            'Exercice Fiscal', 'Date Emission', 'Date Echeance', 'Etat',
            'Montant Principal', 'Majorations', 'Montant Total',
            'Montant Paye', 'Solde Du', 'Jours Retard'
        ]
        
        rows = []
        for av in avis:
            rows.append([
                av.name,
                av.contribuable_id.name,
                av.contribuable_id.numero_fiscal,
                av.type_taxe_id.name,
                av.exercice_fiscal,
                av.date_emission.strftime('%d/%m/%Y') if av.date_emission else '',
                av.date_echeance.strftime('%d/%m/%Y') if av.date_echeance else '',
                av.state,
                av.montant_principal,
                av.montant_majorations,
                av.montant_total,
                av.montant_paye,
                av.solde_du,
                av.jours_retard
            ])
        
        return {
            'title': 'Export Avis d\'Imposition',
            'headers': headers,
            'rows': rows
        }

    def _export_paiements(self):
        """Exporte les paiements"""
        domain = []
        
        if self.utiliser_periode:
            domain.extend([
                ('date_paiement', '>=', self.date_debut),
                ('date_paiement', '<=', self.date_fin)
            ])
        
        paiements = self.env['fiscalite.paiement'].search(domain)
        
        headers = [
            'Numero Paiement', 'Date Paiement', 'Contribuable', 'Numero Fiscal',
            'Avis Imposition', 'Montant', 'Mode Paiement', 'Reference',
            'Etat', 'Caissier', 'Date Validation'
        ]
        
        rows = []
        for paiement in paiements:
            rows.append([
                paiement.name,
                paiement.date_paiement.strftime('%d/%m/%Y') if paiement.date_paiement else '',
                paiement.contribuable_id.name,
                paiement.contribuable_id.numero_fiscal,
                paiement.avis_imposition_id.name if paiement.avis_imposition_id else '',
                paiement.montant,
                paiement.mode_paiement,
                paiement.reference_paiement or '',
                paiement.state,
                paiement.user_validation_id.name if paiement.user_validation_id else '',
                paiement.date_validation.strftime('%d/%m/%Y') if paiement.date_validation else ''
            ])
        
        return {
            'title': 'Export Paiements',
            'headers': headers,
            'rows': rows
        }

    def _export_statistiques(self):
        """Exporte les statistiques fiscales"""
        # Statistiques par type de taxe
        stats_data = []
        
        for type_taxe in self.env['fiscalite.type.taxe'].search([]):
            domain = [('type_taxe_id', '=', type_taxe.id)]
            
            if self.utiliser_periode:
                domain.extend([
                    ('date_emission', '>=', self.date_debut),
                    ('date_emission', '<=', self.date_fin)
                ])
            
            avis = self.env['fiscalite.avis.imposition'].search(domain)
            
            nb_avis = len(avis)
            montant_emis = sum(avis.mapped('montant_total'))
            montant_paye = sum(avis.mapped('montant_paye'))
            taux_recouvrement = (montant_paye / montant_emis * 100) if montant_emis else 0
            
            stats_data.append([
                type_taxe.name,
                nb_avis,
                montant_emis,
                montant_paye,
                montant_emis - montant_paye,
                f"{taux_recouvrement:.1f}%"
            ])
        
        headers = [
            'Type de Taxe', 'Nb Avis', 'Montant Emis', 'Montant Paye',
            'Solde Restant', 'Taux Recouvrement'
        ]
        
        return {
            'title': 'Statistiques Fiscales',
            'headers': headers,
            'rows': stats_data
        }

    def _export_comptabilite(self):
        """Exporte pour la comptabilite"""
        domain = []
        
        if self.utiliser_periode:
            domain.extend([
                ('date_validation', '>=', self.date_debut),
                ('date_validation', '<=', self.date_fin)
            ])
        
        domain.append(('state', '=', 'valide'))
        
        paiements = self.env['fiscalite.paiement'].search(domain)
        
        headers = [
            'Date Comptable', 'Piece', 'Compte', 'Libelle',
            'Debit', 'Credit', 'Contribuable', 'Reference'
        ]
        
        rows = []
        for paiement in paiements:
            # Ligne de debit (caisse/banque)
            compte_debit = '512000'  # Compte banque par defaut
            if paiement.mode_paiement == 'especes':
                compte_debit = '531000'  # Compte caisse
            
            rows.append([
                paiement.date_validation.strftime('%d/%m/%Y'),
                paiement.name,
                compte_debit,
                f"Encaissement {paiement.contribuable_id.name}",
                paiement.montant,
                0,
                paiement.contribuable_id.name,
                paiement.reference_paiement or ''
            ])
            
            # Ligne de credit (recettes fiscales)
            compte_credit = '701000'  # Compte recettes fiscales
            rows.append([
                paiement.date_validation.strftime('%d/%m/%Y'),
                paiement.name,
                compte_credit,
                f"Recette fiscale {paiement.avis_imposition_id.type_taxe_id.name}",
                0,
                paiement.montant,
                paiement.contribuable_id.name,
                paiement.reference_paiement or ''
            ])
        
        return {
            'title': 'Export Comptabilite',
            'headers': headers,
            'rows': rows
        }

    def _generer_excel(self, data):
        """Genere un fichier Excel"""
        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output, {'in_memory': True})
        worksheet = workbook.add_worksheet(data['title'])
        
        # Formats
        header_format = workbook.add_format({
            'bold': True,
            'bg_color': '#4CAF50',
            'font_color': 'white',
            'border': 1
        })
        
        cell_format = workbook.add_format({'border': 1})
        number_format = workbook.add_format({'border': 1, 'num_format': '#,##0'})
        
        # En-tetes
        for col, header in enumerate(data['headers']):
            worksheet.write(0, col, header, header_format)
        
        # Donnees
        for row_idx, row_data in enumerate(data['rows'], 1):
            for col_idx, cell_data in enumerate(row_data):
                if isinstance(cell_data, (int, float)) and col_idx > 7:  # Colonnes numeriques
                    worksheet.write(row_idx, col_idx, cell_data, number_format)
                else:
                    worksheet.write(row_idx, col_idx, cell_data, cell_format)
        
        # Ajuster la largeur des colonnes
        for col_idx, header in enumerate(data['headers']):
            worksheet.set_column(col_idx, col_idx, len(header) + 5)
        
        workbook.close()
        output.seek(0)
        return output.read()

    def _generer_csv(self, data):
        """Genere un fichier CSV"""
        output = io.StringIO()
        writer = csv.writer(output, delimiter=';')
        
        # En-tetes
        writer.writerow(data['headers'])
        
        # Donnees
        for row in data['rows']:
            writer.writerow(row)
        
        return output.getvalue().encode('utf-8')

    def _generer_pdf(self, data):
        """Genere un fichier PDF"""
        # Pour l'instant, retourner un message
        message = f"Export PDF de {data['title']} avec {len(data['rows'])} enregistrements"
        return message.encode('utf-8')

    def action_telecharger(self):
        """Telecharge le fichier genere"""
        self.ensure_one()
        
        if not self.fichier_export:
            raise UserError(_("Aucun fichier a telecharger. Veuillez d'abord lancer l'export."))
        
        return {
            'type': 'ir.actions.act_url',
            'url': f'/web/content?model=fiscalite.wizard.export.donnees&id={self.id}&field=fichier_export&download=true&filename={self.nom_fichier}',
            'target': 'self',
        }

    def action_fermer(self):
        """Ferme l'assistant"""
        return {'type': 'ir.actions.act_window_close'}