# -*- coding: utf-8 -*-

from odoo import models, api
from datetime import datetime, timedelta


class ReportAvisImposition(models.AbstractModel):
    _name = 'report.mairie_fiscalite.report_avis_imposition'
    _description = 'Rapport Avis d\'Imposition'

    @api.model
    def _get_report_values(self, docids, data=None):
        """Prepare les donnees pour le rapport d'avis d'imposition"""
        avis = self.env['fiscalite.avis.imposition'].browse(docids)
        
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
        
        # Preparer les donnees pour chaque avis
        avis_data = []
        for av in avis:
            # Calculer les dates importantes
            date_limite_sans_majoration = av.date_echeance
            date_majoration_10 = av.date_echeance + timedelta(days=30)
            date_majoration_25 = av.date_echeance + timedelta(days=90)
            
            # Details du calcul
            calcul_details = self._get_calcul_details(av)
            
            # Informations sur les exonerations
            exonerations_info = self._get_exonerations_info(av)
            
            # Historique des paiements
            paiements_info = self._get_paiements_info(av)
            
            avis_info = {
                'avis': av,
                'contribuable': av.contribuable_id,
                'type_taxe': av.type_taxe_id,
                'calcul_details': calcul_details,
                'exonerations': exonerations_info,
                'paiements': paiements_info,
                'dates_importantes': {
                    'emission': av.date_emission,
                    'echeance': av.date_echeance,
                    'majoration_10': date_majoration_10,
                    'majoration_25': date_majoration_25,
                },
                'montant_lettres': self._montant_en_lettres(av.montant_total),
            }
            
            avis_data.append(avis_info)
        
        return {
            'doc_ids': docids,
            'doc_model': 'fiscalite.avis.imposition',
            'docs': avis,
            'municipalite': municipalite_info,
            'avis_data': avis_data,
            'date_impression': datetime.now().strftime('%d/%m/%Y'),
        }

    def _get_calcul_details(self, avis):
        """Recupere les details du calcul de l'avis"""
        details = {
            'base_calcul': 0,
            'taux_applique': 0,
            'coefficient_zone': 1,
            'montant_brut': 0,
            'exonerations': 0,
            'montant_net': 0,
        }
        
        type_taxe = avis.type_taxe_id
        contribuable = avis.contribuable_id
        
        if type_taxe.mode_calcul == 'fixe':
            details['base_calcul'] = type_taxe.bareme_actuel_id.montant_fixe
            details['montant_brut'] = details['base_calcul']
            
        elif type_taxe.mode_calcul == 'surface':
            proprietes = contribuable.propriete_ids.filtered('active')
            surface_totale = sum(proprietes.mapped('surface_totale'))
            details['base_calcul'] = surface_totale
            details['taux_applique'] = type_taxe.bareme_actuel_id.montant_par_m2
            
            # Coefficient de zone moyen
            if proprietes:
                coefficients = []
                for prop in proprietes:
                    if type_taxe.categorie == 'fonciere':
                        coefficients.append(prop.zone_id.coefficient_foncier)
                    else:
                        coefficients.append(prop.zone_id.coefficient_commercial)
                details['coefficient_zone'] = sum(coefficients) / len(coefficients)
            
            details['montant_brut'] = surface_totale * details['taux_applique'] * details['coefficient_zone']
            
        elif type_taxe.mode_calcul == 'valeur_locative':
            proprietes = contribuable.propriete_ids.filtered('active')
            valeur_locative = sum(proprietes.mapped('valeur_locative'))
            details['base_calcul'] = valeur_locative
            details['taux_applique'] = type_taxe.bareme_actuel_id.taux_pourcentage
            details['montant_brut'] = valeur_locative * (details['taux_applique'] / 100)
        
        # Exonerations
        details['exonerations'] = avis.montant_exoneration
        details['montant_net'] = details['montant_brut'] - details['exonerations']
        
        return details

    def _get_exonerations_info(self, avis):
        """Recupere les informations sur les exonerations"""
        exonerations = avis.contribuable_id.exoneration_ids.filtered(
            lambda e: e.est_valide and (e.toutes_taxes or avis.type_taxe_id in e.taxes_concernees)
        )
        
        exonerations_info = []
        for exo in exonerations:
            exonerations_info.append({
                'numero': exo.numero_exoneration,
                'type': exo.type_exoneration,
                'motif': exo.motif_exoneration,
                'pourcentage': exo.pourcentage_exoneration,
                'date_debut': exo.date_debut,
                'date_fin': exo.date_fin,
            })
        
        return exonerations_info

    def _get_paiements_info(self, avis):
        """Recupere l'historique des paiements"""
        paiements = avis.paiement_ids.filtered(lambda p: p.state == 'valide')
        
        paiements_info = []
        for paiement in paiements:
            paiements_info.append({
                'numero': paiement.name,
                'date': paiement.date_paiement,
                'montant': paiement.montant,
                'mode': paiement.mode_paiement,
                'reference': paiement.reference_paiement,
            })
        
        return paiements_info

    def _montant_en_lettres(self, montant):
        """Convertit un montant en lettres (version simplifiee)"""
        if montant == 0:
            return "Zero franc CFA"
        
        # Version simplifiee - a ameliorer
        if montant < 1000:
            return f"{int(montant)} francs CFA"
        elif montant < 1000000:
            milliers = int(montant // 1000)
            reste = int(montant % 1000)
            if reste == 0:
                return f"{milliers} mille francs CFA"
            else:
                return f"{milliers} mille {reste} francs CFA"
        else:
            return f"{int(montant):,} francs CFA".replace(',', ' ')