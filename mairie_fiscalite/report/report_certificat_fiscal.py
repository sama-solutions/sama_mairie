# -*- coding: utf-8 -*-

from odoo import models, api
from datetime import datetime


class ReportCertificatFiscal(models.AbstractModel):
    _name = 'report.mairie_fiscalite.report_certificat_fiscal'
    _description = 'Rapport Certificat Fiscal'

    @api.model
    def _get_report_values(self, docids, data=None):
        """Prepare les donnees pour le certificat fiscal"""
        contribuables = self.env['fiscalite.contribuable'].browse(docids)
        
        # Informations municipalite
        company = self.env.company
        municipalite_info = {
            'nom': company.name or 'MUNICIPALITE',
            'adresse': company.street or '',
            'ville': company.city or '',
            'telephone': company.phone or '',
            'email': company.email or '',
            'logo': company.logo,
        }
        
        # Donnees pour chaque contribuable
        certificats_data = []
        
        for contribuable in contribuables:
            # Situation fiscale actuelle
            situation_fiscale = {
                'total_du': contribuable.total_du,
                'total_paye': contribuable.total_paye,
                'solde': contribuable.solde,
                'est_a_jour': contribuable.solde <= 0,
                'nb_avis_en_retard': contribuable.nb_avis_en_retard,
            }
            
            # Avis des 3 dernieres annees
            annee_courante = datetime.now().year
            avis_recents = self.env['fiscalite.avis.imposition'].search([
                ('contribuable_id', '=', contribuable.id),
                ('exercice_fiscal', 'in', [str(annee_courante-2), str(annee_courante-1), str(annee_courante)]),
                ('state', '!=', 'annule')
            ])
            
            # Grouper par exercice
            avis_par_exercice = {}
            for avis in avis_recents:
                exercice = avis.exercice_fiscal
                if exercice not in avis_par_exercice:
                    avis_par_exercice[exercice] = []
                avis_par_exercice[exercice].append(avis)
            
            # Exonerations en cours
            exonerations_actives = contribuable.exoneration_ids.filtered('est_valide')
            
            certificat_data = {
                'contribuable': contribuable,
                'situation_fiscale': situation_fiscale,
                'avis_par_exercice': avis_par_exercice,
                'exonerations_actives': exonerations_actives,
                'numero_certificat': f"CF{datetime.now().strftime('%Y%m%d')}{contribuable.id:04d}",
                'date_delivrance': datetime.now().strftime('%d/%m/%Y'),
            }
            
            certificats_data.append(certificat_data)
        
        return {
            'doc_ids': docids,
            'doc_model': 'fiscalite.contribuable',
            'docs': contribuables,
            'municipalite': municipalite_info,
            'certificats': certificats_data,
            'date_impression': datetime.now().strftime('%d/%m/%Y'),
        }