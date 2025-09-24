# -*- coding: utf-8 -*-

from odoo import models, api
from datetime import datetime


class ReportQuittancePaiement(models.AbstractModel):
    _name = 'report.mairie_fiscalite.report_quittance_paiement'
    _description = 'Rapport Quittance de Paiement'

    @api.model
    def _get_report_values(self, docids, data=None):
        """Prepare les donnees pour le rapport de quittance"""
        paiements = self.env['fiscalite.paiement'].browse(docids)
        
        # Informations de la municipalite
        company = self.env.company
        municipalite_info = {
            'nom': company.name or 'MUNICIPALITE',
            'adresse': company.street or '',
            'ville': company.city or '',
            'telephone': company.phone or '',
            'email': company.email or '',
            'logo': company.logo,
        }
        
        # Preparer les donnees pour chaque paiement
        quittances_data = []
        for paiement in paiements:
            # Calculer le montant en lettres
            montant_lettres = self._montant_en_lettres(paiement.montant)
            
            # Informations du contribuable
            contribuable = paiement.contribuable_id
            
            # Details de l'avis
            avis = paiement.avis_imposition_id
            
            quittance_data = {
                'paiement': paiement,
                'contribuable': contribuable,
                'avis': avis,
                'montant_lettres': montant_lettres,
                'date_impression': datetime.now().strftime('%d/%m/%Y à %H:%M'),
                'numero_quittance': paiement.name,
                'reste_a_payer': avis.solde_du if avis else 0,
            }
            
            quittances_data.append(quittance_data)
        
        return {
            'doc_ids': docids,
            'doc_model': 'fiscalite.paiement',
            'docs': paiements,
            'municipalite': municipalite_info,
            'quittances': quittances_data,
            'date_impression': datetime.now().strftime('%d/%m/%Y'),
        }

    def _montant_en_lettres(self, montant):
        """Convertit un montant en lettres"""
        if montant == 0:
            return "Zero franc CFA"
        
        # Conversion simplifiee - a ameliorer pour une version complete
        unites = ["", "un", "deux", "trois", "quatre", "cinq", "six", "sept", "huit", "neuf"]
        dizaines = ["", "", "vingt", "trente", "quarante", "cinquante", "soixante", "soixante-dix", "quatre-vingt", "quatre-vingt-dix"]
        
        def convertir_centaines(n):
            if n == 0:
                return ""
            elif n < 10:
                return unites[n]
            elif n < 20:
                teens = ["dix", "onze", "douze", "treize", "quatorze", "quinze", "seize", "dix-sept", "dix-huit", "dix-neuf"]
                return teens[n - 10]
            elif n < 100:
                d, u = divmod(n, 10)
                if u == 0:
                    return dizaines[d]
                else:
                    return dizaines[d] + "-" + unites[u]
            else:
                c, reste = divmod(n, 100)
                result = unites[c] + " cent"
                if c > 1:
                    result += "s"
                if reste > 0:
                    result += " " + convertir_centaines(reste)
                return result
        
        # Conversion simplifiee pour les milliers et millions
        if montant < 1000:
            return convertir_centaines(int(montant)) + " francs CFA"
        elif montant < 1000000:
            milliers = int(montant // 1000)
            reste = int(montant % 1000)
            result = convertir_centaines(milliers) + " mille"
            if reste > 0:
                result += " " + convertir_centaines(reste)
            return result + " francs CFA"
        else:
            return f"{int(montant):,} francs CFA".replace(',', ' ')