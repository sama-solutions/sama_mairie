# -*- coding: utf-8 -*-

from odoo import models, api
from datetime import datetime


class ReportEtatRecouvrement(models.AbstractModel):
    _name = 'report.mairie_fiscalite.report_etat_recouvrement'
    _description = 'Rapport Etat de Recouvrement'

    @api.model
    def _get_report_values(self, docids, data=None):
        """Prepare les donnees pour l'etat de recouvrement"""
        
        # Configuration par defaut
        if data:
            date_debut = data.get('date_debut')
            date_fin = data.get('date_fin')
            type_taxe_ids = data.get('type_taxe_ids', [])
        else:
            date_debut = datetime.now().replace(month=1, day=1).date()
            date_fin = datetime.now().date()
            type_taxe_ids = []
        
        # Domaine de base
        domain = [
            ('date_emission', '>=', date_debut),
            ('date_emission', '<=', date_fin),
            ('state', '!=', 'annule')
        ]
        
        if type_taxe_ids:
            domain.append(('type_taxe_id', 'in', type_taxe_ids))
        
        avis = self.env['fiscalite.avis.imposition'].search(domain)
        
        # Informations municipalite
        company = self.env.company
        municipalite_info = {
            'nom': company.name or 'MUNICIPALITE',
            'adresse': company.street or '',
            'ville': company.city or '',
        }
        
        # Statistiques par type de taxe
        stats_par_taxe = []
        types_taxes = avis.mapped('type_taxe_id').sorted('name')
        
        for type_taxe in types_taxes:
            avis_type = avis.filtered(lambda a: a.type_taxe_id == type_taxe)
            
            montant_emis = sum(avis_type.mapped('montant_total'))
            montant_paye = sum(avis_type.mapped('montant_paye'))
            
            stats_par_taxe.append({
                'type_taxe': type_taxe.name,
                'nb_avis': len(avis_type),
                'montant_emis': montant_emis,
                'montant_paye': montant_paye,
                'solde_du': montant_emis - montant_paye,
                'taux_recouvrement': (montant_paye / montant_emis * 100) if montant_emis else 0,
            })
        
        # Statistiques globales
        montant_total_emis = sum(avis.mapped('montant_total'))
        montant_total_paye = sum(avis.mapped('montant_paye'))
        
        statistiques_globales = {
            'periode': f"Du {date_debut.strftime('%d/%m/%Y')} au {date_fin.strftime('%d/%m/%Y')}",
            'nb_avis_total': len(avis),
            'nb_contribuables': len(avis.mapped('contribuable_id')),
            'montant_total_emis': montant_total_emis,
            'montant_total_paye': montant_total_paye,
            'montant_total_du': montant_total_emis - montant_total_paye,
            'taux_recouvrement_global': (montant_total_paye / montant_total_emis * 100) if montant_total_emis else 0,
        }
        
        return {
            'doc_ids': docids,
            'doc_model': 'fiscalite.avis.imposition',
            'docs': avis,
            'municipalite': municipalite_info,
            'stats_par_taxe': stats_par_taxe,
            'statistiques': statistiques_globales,
            'date_impression': datetime.now().strftime('%d/%m/%Y'),
        }