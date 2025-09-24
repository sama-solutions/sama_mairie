# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError
from datetime import datetime
import logging

_logger = logging.getLogger(__name__)


class WizardRoleImposition(models.TransientModel):
    _name = 'fiscalite.wizard.role.imposition'
    _description = 'Assistant de Generation de Role d\'Imposition'

    # Configuration du role
    name = fields.Char(
        string='Nom du Role',
        required=True,
        default=lambda self: f"Role {datetime.now().year}"
    )
    
    exercice_fiscal = fields.Char(
        string='Exercice Fiscal',
        required=True,
        default=lambda self: str(datetime.now().year)
    )
    
    type_role = fields.Selection([
        ('general', 'Role General'),
        ('par_taxe', 'Role par Type de Taxe'),
        ('par_zone', 'Role par Zone'),
        ('recouvrement', 'Role de Recouvrement'),
    ], string='Type de Role', required=True, default='general')
    
    # Filtres
    type_taxe_ids = fields.Many2many(
        'fiscalite.type.taxe',
        string='Types de Taxes'
    )
    
    zone_ids = fields.Many2many(
        'fiscalite.zone',
        string='Zones Fiscales'
    )
    
    categorie_contribuable = fields.Selection([
        ('particulier', 'Particulier'),
        ('professionnel', 'Professionnel'),
        ('collectivite', 'Collectivite'),
        ('exonere', 'Exonere'),
    ], string='Categorie de Contribuable')
    
    # Periode
    date_debut = fields.Date(
        string='Date de Debut',
        default=lambda self: fields.Date.today().replace(month=1, day=1)
    )
    
    date_fin = fields.Date(
        string='Date de Fin',
        default=fields.Date.today
    )
    
    # Options
    inclure_payes = fields.Boolean(
        string='Inclure Avis Payes',
        default=True,
        help="Inclure les avis deja payes"
    )
    
    inclure_impaye_seulement = fields.Boolean(
        string='Impayes Seulement',
        default=False,
        help="Inclure seulement les avis impayes"
    )
    
    grouper_par_contribuable = fields.Boolean(
        string='Grouper par Contribuable',
        default=True,
        help="Grouper les avis par contribuable"
    )
    
    inclure_totaux = fields.Boolean(
        string='Inclure Totaux',
        default=True,
        help="Inclure les lignes de totaux"
    )
    
    # Format de sortie
    format_sortie = fields.Selection([
        ('pdf', 'PDF'),
        ('excel', 'Excel'),
        ('csv', 'CSV'),
    ], string='Format de Sortie', default='pdf', required=True)
    
    # Resultats
    nb_contribuables = fields.Integer(
        string='Nombre de Contribuables',
        readonly=True
    )
    
    nb_avis = fields.Integer(
        string='Nombre d\'Avis',
        readonly=True
    )
    
    montant_total_emis = fields.Monetary(
        string='Montant Total Emis',
        currency_field='currency_id',
        readonly=True
    )
    
    montant_total_paye = fields.Monetary(
        string='Montant Total Paye',
        currency_field='currency_id',
        readonly=True
    )
    
    montant_reste_du = fields.Monetary(
        string='Montant Reste Du',
        currency_field='currency_id',
        readonly=True
    )
    
    taux_recouvrement = fields.Float(
        string='Taux de Recouvrement (%)',
        readonly=True
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        default=lambda self: self.env.company.currency_id
    )
    
    # Messages
    message_resultat = fields.Text(
        string='Resultat de la Generation',
        readonly=True
    )

    @api.onchange('type_role')
    def _onchange_type_role(self):
        """Met a jour les options selon le type de role"""
        if self.type_role == 'recouvrement':
            self.inclure_payes = True
            self.inclure_impaye_seulement = False
        elif self.type_role == 'par_taxe':
            self.grouper_par_contribuable = False
        elif self.type_role == 'par_zone':
            self.grouper_par_contribuable = False

    def action_previsualiser(self):
        """Previsualise les donnees du role"""
        self.ensure_one()
        
        # Construire le domaine
        domain = self._get_avis_domain()
        
        # Recuperer les avis
        avis = self.env['fiscalite.avis.imposition'].search(domain)
        
        # Calculer les statistiques
        self.nb_avis = len(avis)
        self.nb_contribuables = len(avis.mapped('contribuable_id'))
        self.montant_total_emis = sum(avis.mapped('montant_total'))
        self.montant_total_paye = sum(avis.mapped('montant_paye'))
        self.montant_reste_du = self.montant_total_emis - self.montant_total_paye
        
        if self.montant_total_emis > 0:
            self.taux_recouvrement = (self.montant_total_paye / self.montant_total_emis) * 100
        else:
            self.taux_recouvrement = 0
        
        self.message_resultat = _(
            "Previsualisation du role:\n"
            "- %d contribuables\n"
            "- %d avis d'imposition\n"
            "- Montant emis: %s FCFA\n"
            "- Montant paye: %s FCFA\n"
            "- Reste a recouvrer: %s FCFA\n"
            "- Taux de recouvrement: %.1f%%"
        ) % (
            self.nb_contribuables,
            self.nb_avis,
            f"{self.montant_total_emis:,.0f}",
            f"{self.montant_total_paye:,.0f}",
            f"{self.montant_reste_du:,.0f}",
            self.taux_recouvrement
        )
        
        # Retourner la vue des avis
        return {
            'name': _('Avis du Role'),
            'type': 'ir.actions.act_window',
            'res_model': 'fiscalite.avis.imposition',
            'view_mode': 'tree,form',
            'domain': [('id', 'in', avis.ids)],
            'context': {'create': False, 'edit': False},
            'target': 'new',
        }

    def _get_avis_domain(self):
        """Construit le domaine pour filtrer les avis"""
        domain = [
            ('date_emission', '>=', self.date_debut),
            ('date_emission', '<=', self.date_fin),
            ('state', '!=', 'annule')
        ]
        
        if self.exercice_fiscal:
            domain.append(('exercice_fiscal', '=', self.exercice_fiscal))
        
        if self.type_taxe_ids:
            domain.append(('type_taxe_id', 'in', self.type_taxe_ids.ids))
        
        if self.zone_ids:
            # Filtrer par zone via les proprietes
            proprietes = self.env['fiscalite.propriete'].search([
                ('zone_id', 'in', self.zone_ids.ids)
            ])
            contribuables = proprietes.mapped('contribuable_id')
            domain.append(('contribuable_id', 'in', contribuables.ids))
        
        if self.categorie_contribuable:
            domain.append(('contribuable_id.categorie_contribuable', '=', self.categorie_contribuable))
        
        if self.inclure_impaye_seulement:
            domain.append(('state', 'in', ['emis', 'impaye']))
        elif not self.inclure_payes:
            domain.append(('state', '!=', 'paye'))
        
        return domain

    def action_generer_role(self):
        """Genere le role d'imposition"""
        self.ensure_one()
        
        # Recuperer les donnees
        domain = self._get_avis_domain()
        avis = self.env['fiscalite.avis.imposition'].search(domain)
        
        if not avis:
            raise UserError(_("Aucun avis ne correspond aux criteres selectionnes."))
        
        # Preparer les donnees selon le type de role
        if self.type_role == 'general':
            data = self._preparer_role_general(avis)
        elif self.type_role == 'par_taxe':
            data = self._preparer_role_par_taxe(avis)
        elif self.type_role == 'par_zone':
            data = self._preparer_role_par_zone(avis)
        elif self.type_role == 'recouvrement':
            data = self._preparer_role_recouvrement(avis)
        
        # Generer le rapport selon le format
        if self.format_sortie == 'pdf':
            return self._generer_rapport_pdf(data)
        elif self.format_sortie == 'excel':
            return self._generer_rapport_excel(data)
        elif self.format_sortie == 'csv':
            return self._generer_rapport_csv(data)

    def _preparer_role_general(self, avis):
        """Prepare les donnees pour un role general"""
        data = {
            'title': f"Role General d'Imposition - {self.exercice_fiscal}",
            'headers': [
                'N° Fiscal', 'Contribuable', 'Type Taxe', 'N° Avis',
                'Date Emission', 'Montant Emis', 'Montant Paye', 'Solde Du', 'Etat'
            ],
            'rows': [],
            'totaux': {}
        }
        
        if self.grouper_par_contribuable:
            # Grouper par contribuable
            contribuables = avis.mapped('contribuable_id')
            for contrib in contribuables:
                avis_contrib = avis.filtered(lambda a: a.contribuable_id == contrib)
                
                # Ligne de contribuable
                data['rows'].append({
                    'type': 'contribuable',
                    'data': [
                        contrib.numero_fiscal,
                        contrib.name,
                        '',
                        f"{len(avis_contrib)} avis",
                        '',
                        sum(avis_contrib.mapped('montant_total')),
                        sum(avis_contrib.mapped('montant_paye')),
                        sum(avis_contrib.mapped('solde_du')),
                        ''
                    ]
                })
                
                # Lignes des avis
                for av in avis_contrib:
                    data['rows'].append({
                        'type': 'avis',
                        'data': [
                            '',
                            '',
                            av.type_taxe_id.name,
                            av.name,
                            av.date_emission.strftime('%d/%m/%Y') if av.date_emission else '',
                            av.montant_total,
                            av.montant_paye,
                            av.solde_du,
                            av.state
                        ]
                    })
        else:
            # Liste simple
            for av in avis:
                data['rows'].append({
                    'type': 'avis',
                    'data': [
                        av.contribuable_id.numero_fiscal,
                        av.contribuable_id.name,
                        av.type_taxe_id.name,
                        av.name,
                        av.date_emission.strftime('%d/%m/%Y') if av.date_emission else '',
                        av.montant_total,
                        av.montant_paye,
                        av.solde_du,
                        av.state
                    ]
                })
        
        # Totaux
        if self.inclure_totaux:
            data['totaux'] = {
                'nb_avis': len(avis),
                'nb_contribuables': len(avis.mapped('contribuable_id')),
                'montant_emis': sum(avis.mapped('montant_total')),
                'montant_paye': sum(avis.mapped('montant_paye')),
                'solde_du': sum(avis.mapped('solde_du')),
            }
        
        return data

    def _preparer_role_par_taxe(self, avis):
        """Prepare les donnees pour un role par type de taxe"""
        data = {
            'title': f"Role par Type de Taxe - {self.exercice_fiscal}",
            'headers': [
                'Type de Taxe', 'Nb Avis', 'Nb Contribuables',
                'Montant Emis', 'Montant Paye', 'Solde Du', 'Taux Recouvrement'
            ],
            'rows': [],
            'totaux': {}
        }
        
        # Grouper par type de taxe
        types_taxes = avis.mapped('type_taxe_id')
        for type_taxe in types_taxes:
            avis_type = avis.filtered(lambda a: a.type_taxe_id == type_taxe)
            
            montant_emis = sum(avis_type.mapped('montant_total'))
            montant_paye = sum(avis_type.mapped('montant_paye'))
            solde_du = montant_emis - montant_paye
            taux_recouvrement = (montant_paye / montant_emis * 100) if montant_emis else 0
            
            data['rows'].append({
                'type': 'taxe',
                'data': [
                    type_taxe.name,
                    len(avis_type),
                    len(avis_type.mapped('contribuable_id')),
                    montant_emis,
                    montant_paye,
                    solde_du,
                    f"{taux_recouvrement:.1f}%"
                ]
            })
        
        return data

    def _preparer_role_par_zone(self, avis):
        """Prepare les donnees pour un role par zone"""
        # Implementation similaire groupee par zone
        return self._preparer_role_par_taxe(avis)  # Temporaire

    def _preparer_role_recouvrement(self, avis):
        """Prepare les donnees pour un role de recouvrement"""
        # Implementation pour suivi du recouvrement
        return self._preparer_role_general(avis)  # Temporaire

    def _generer_rapport_pdf(self, data):
        """Genere un rapport PDF"""
        return {
            'type': 'ir.actions.report',
            'report_name': 'mairie_fiscalite.report_role_imposition',
            'report_type': 'qweb-pdf',
            'data': data,
            'context': self.env.context,
        }

    def _generer_rapport_excel(self, data):
        """Genere un rapport Excel"""
        # Implementation Excel
        raise UserError(_("Export Excel en cours de developpement."))

    def _generer_rapport_csv(self, data):
        """Genere un rapport CSV"""
        # Implementation CSV
        raise UserError(_("Export CSV en cours de developpement."))

    def action_fermer(self):
        """Ferme l'assistant"""
        return {'type': 'ir.actions.act_window_close'}