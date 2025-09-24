# -*- coding: utf-8 -*-

from odoo import models, api
from datetime import datetime


class ReportRoleImposition(models.AbstractModel):
    _name = 'report.mairie_fiscalite.report_role_imposition'
    _description = 'Rapport Role d\'Imposition'

    @api.model
    def _get_report_values(self, docids, data=None):
        """Prepare les donnees pour le rapport de role d'imposition"""
        
        # Les donnees peuvent venir d'un wizard ou directement des avis
        if data and 'avis_ids' in data:
            avis = self.env['fiscalite.avis.imposition'].browse(data['avis_ids'])
            role_config = data.get('config', {})
        else:
            avis = self.env['fiscalite.avis.imposition'].browse(docids)
            role_config = {}
        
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
        
        # Configuration du role
        config = {
            'titre': role_config.get('titre', 'Role General d\'Imposition'),
            'exercice': role_config.get('exercice', str(datetime.now().year)),
            'type_role': role_config.get('type_role', 'general'),
            'date_debut': role_config.get('date_debut'),
            'date_fin': role_config.get('date_fin'),
            'grouper_par_contribuable': role_config.get('grouper_par_contribuable', True),
            'inclure_totaux': role_config.get('inclure_totaux', True),
        }
        
        # Preparer les donnees selon le type de role
        if config['type_role'] == 'par_taxe':
            role_data = self._preparer_role_par_taxe(avis)
        elif config['type_role'] == 'par_zone':
            role_data = self._preparer_role_par_zone(avis)
        elif config['type_role'] == 'recouvrement':
            role_data = self._preparer_role_recouvrement(avis)
        else:
            role_data = self._preparer_role_general(avis, config)
        
        # Statistiques globales
        statistiques = self._calculer_statistiques(avis)
        
        return {
            'doc_ids': docids,
            'doc_model': 'fiscalite.avis.imposition',
            'docs': avis,
            'municipalite': municipalite_info,
            'config': config,
            'role_data': role_data,
            'statistiques': statistiques,
            'date_impression': datetime.now().strftime('%d/%m/%Y à %H:%M'),
        }

    def _preparer_role_general(self, avis, config):
        """Prepare un role general"""
        role_data = {
            'type': 'general',
            'colonnes': [
                'N° Fiscal', 'Contribuable', 'Type Taxe', 'N° Avis',
                'Date Emission', 'Montant Emis', 'Montant Paye', 'Solde Du', 'Etat'
            ],
            'lignes': [],
            'totaux': {}
        }
        
        if config.get('grouper_par_contribuable', True):
            # Grouper par contribuable
            contribuables = avis.mapped('contribuable_id').sorted('numero_fiscal')
            
            for contribuable in contribuables:
                avis_contrib = avis.filtered(lambda a: a.contribuable_id == contribuable)
                
                # Ligne de contribuable (en-tete)
                role_data['lignes'].append({
                    'type': 'contribuable',
                    'niveau': 0,
                    'donnees': [
                        contribuable.numero_fiscal,
                        contribuable.name,
                        f"{len(avis_contrib)} avis",
                        '',
                        '',
                        sum(avis_contrib.mapped('montant_total')),
                        sum(avis_contrib.mapped('montant_paye')),
                        sum(avis_contrib.mapped('solde_du')),
                        ''
                    ]
                })
                
                # Lignes des avis
                for av in avis_contrib.sorted('date_emission'):
                    role_data['lignes'].append({
                        'type': 'avis',
                        'niveau': 1,
                        'donnees': [
                            '',
                            '',
                            av.type_taxe_id.name,
                            av.name,
                            av.date_emission.strftime('%d/%m/%Y') if av.date_emission else '',
                            av.montant_total,
                            av.montant_paye,
                            av.solde_du,
                            dict(av._fields['state'].selection)[av.state]
                        ]
                    })
        else:
            # Liste simple
            for av in avis.sorted('contribuable_id.numero_fiscal'):
                role_data['lignes'].append({
                    'type': 'avis',
                    'niveau': 0,
                    'donnees': [
                        av.contribuable_id.numero_fiscal,
                        av.contribuable_id.name,
                        av.type_taxe_id.name,
                        av.name,
                        av.date_emission.strftime('%d/%m/%Y') if av.date_emission else '',
                        av.montant_total,
                        av.montant_paye,
                        av.solde_du,
                        dict(av._fields['state'].selection)[av.state]
                    ]
                })
        
        return role_data

    def _preparer_role_par_taxe(self, avis):
        """Prepare un role groupe par type de taxe"""
        role_data = {
            'type': 'par_taxe',
            'colonnes': [
                'Type de Taxe', 'Nb Avis', 'Nb Contribuables',
                'Montant Emis', 'Montant Paye', 'Solde Du', 'Taux Recouvrement'
            ],
            'lignes': [],
            'totaux': {}
        }
        
        # Grouper par type de taxe
        types_taxes = avis.mapped('type_taxe_id').sorted('name')
        
        for type_taxe in types_taxes:
            avis_type = avis.filtered(lambda a: a.type_taxe_id == type_taxe)
            
            montant_emis = sum(avis_type.mapped('montant_total'))
            montant_paye = sum(avis_type.mapped('montant_paye'))
            solde_du = montant_emis - montant_paye
            taux_recouvrement = (montant_paye / montant_emis * 100) if montant_emis else 0
            
            role_data['lignes'].append({
                'type': 'taxe',
                'niveau': 0,
                'donnees': [
                    type_taxe.name,
                    len(avis_type),
                    len(avis_type.mapped('contribuable_id')),
                    montant_emis,
                    montant_paye,
                    solde_du,
                    f"{taux_recouvrement:.1f}%"
                ]
            })
        
        return role_data

    def _preparer_role_par_zone(self, avis):
        """Prepare un role groupe par zone fiscale"""
        role_data = {
            'type': 'par_zone',
            'colonnes': [
                'Zone Fiscale', 'Nb Avis', 'Nb Contribuables',
                'Montant Emis', 'Montant Paye', 'Solde Du', 'Taux Recouvrement'
            ],
            'lignes': [],
            'totaux': {}
        }
        
        # Recuperer les zones via les proprietes des contribuables
        zones_data = {}
        
        for av in avis:
            proprietes = av.contribuable_id.propriete_ids.filtered('active')
            zones = proprietes.mapped('zone_id')
            
            for zone in zones:
                if zone.id not in zones_data:
                    zones_data[zone.id] = {
                        'zone': zone,
                        'avis': self.env['fiscalite.avis.imposition'],
                    }
                zones_data[zone.id]['avis'] |= av
        
        # Avis sans zone specifique
        avis_sans_zone = avis
        for zone_id, data in zones_data.items():
            avis_sans_zone -= data['avis']
        
        if avis_sans_zone:
            zones_data[0] = {
                'zone': type('obj', (object,), {'name': 'Sans zone specifique'}),
                'avis': avis_sans_zone,
            }
        
        # Generer les lignes
        for zone_id, data in zones_data.items():
            zone = data['zone']
            avis_zone = data['avis']
            
            montant_emis = sum(avis_zone.mapped('montant_total'))
            montant_paye = sum(avis_zone.mapped('montant_paye'))
            solde_du = montant_emis - montant_paye
            taux_recouvrement = (montant_paye / montant_emis * 100) if montant_emis else 0
            
            role_data['lignes'].append({
                'type': 'zone',
                'niveau': 0,
                'donnees': [
                    zone.name,
                    len(avis_zone),
                    len(avis_zone.mapped('contribuable_id')),
                    montant_emis,
                    montant_paye,
                    solde_du,
                    f"{taux_recouvrement:.1f}%"
                ]
            })
        
        return role_data

    def _preparer_role_recouvrement(self, avis):
        """Prepare un role de suivi du recouvrement"""
        role_data = {
            'type': 'recouvrement',
            'colonnes': [
                'N° Fiscal', 'Contribuable', 'Type Taxe', 'Montant Emis',
                'Montant Paye', 'Solde Du', 'Jours Retard', 'Derniere Relance', 'Statut'
            ],
            'lignes': [],
            'totaux': {}
        }
        
        # Filtrer les avis avec solde du
        avis_impaye = avis.filtered(lambda a: a.solde_du > 0)
        
        for av in avis_impaye.sorted('jours_retard', reverse=True):
            # Derniere relance
            derniere_relance = av.relance_ids.sorted('date_relance', reverse=True)[:1]
            derniere_relance_info = ''
            if derniere_relance:
                derniere_relance_info = f"{derniere_relance.type_relance} ({derniere_relance.date_relance.strftime('%d/%m/%Y')})"
            
            # Statut selon les jours de retard
            if av.jours_retard <= 30:
                statut = 'Normal'
            elif av.jours_retard <= 90:
                statut = 'Relance amiable'
            elif av.jours_retard <= 180:
                statut = 'Mise en demeure'
            else:
                statut = 'Contentieux'
            
            role_data['lignes'].append({
                'type': 'avis_impaye',
                'niveau': 0,
                'donnees': [
                    av.contribuable_id.numero_fiscal,
                    av.contribuable_id.name,
                    av.type_taxe_id.name,
                    av.montant_total,
                    av.montant_paye,
                    av.solde_du,
                    av.jours_retard,
                    derniere_relance_info,
                    statut
                ]
            })
        
        return role_data

    def _calculer_statistiques(self, avis):
        """Calcule les statistiques globales"""
        return {
            'nb_avis': len(avis),
            'nb_contribuables': len(avis.mapped('contribuable_id')),
            'montant_total_emis': sum(avis.mapped('montant_total')),
            'montant_total_paye': sum(avis.mapped('montant_paye')),
            'montant_total_du': sum(avis.mapped('solde_du')),
            'taux_recouvrement': (sum(avis.mapped('montant_paye')) / sum(avis.mapped('montant_total')) * 100) if sum(avis.mapped('montant_total')) else 0,
            'nb_avis_payes': len(avis.filtered(lambda a: a.state == 'paye')),
            'nb_avis_impayes': len(avis.filtered(lambda a: a.solde_du > 0)),
        }