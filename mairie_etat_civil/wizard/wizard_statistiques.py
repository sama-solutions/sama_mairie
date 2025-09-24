# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError
from datetime import datetime, timedelta
import logging

_logger = logging.getLogger(__name__)


class WizardStatistiques(models.TransientModel):
    """Wizard de génération de statistiques démographiques"""
    _name = 'wizard.statistiques'
    _description = 'Assistant de génération de statistiques'

    # Période
    type_periode = fields.Selection([
        ('mensuel', 'Mensuel'),
        ('trimestriel', 'Trimestriel'),
        ('semestriel', 'Semestriel'),
        ('annuel', 'Annuel'),
        ('personnalise', 'Période personnalisée')
    ], string='Type de période', required=True, default='mensuel')

    date_debut = fields.Date(string='Date de début', required=True, default=fields.Date.today)
    date_fin = fields.Date(string='Date de fin', required=True, default=fields.Date.today)

    # Prédéfinis
    mois = fields.Selection([
        ('1', 'Janvier'), ('2', 'Février'), ('3', 'Mars'), ('4', 'Avril'),
        ('5', 'Mai'), ('6', 'Juin'), ('7', 'Juillet'), ('8', 'Août'),
        ('9', 'Septembre'), ('10', 'Octobre'), ('11', 'Novembre'), ('12', 'Décembre')
    ], string='Mois')

    trimestre = fields.Selection([
        ('1', '1er trimestre (Jan-Mar)'),
        ('2', '2ème trimestre (Avr-Juin)'),
        ('3', '3ème trimestre (Juil-Sep)'),
        ('4', '4ème trimestre (Oct-Déc)')
    ], string='Trimestre')

    semestre = fields.Selection([
        ('1', '1er semestre (Jan-Juin)'),
        ('2', '2ème semestre (Juil-Déc)')
    ], string='Semestre')

    annee = fields.Integer(string='Année', default=lambda self: datetime.now().year)

    # Types de statistiques
    inclure_naissances = fields.Boolean(string='Naissances', default=True)
    inclure_mariages = fields.Boolean(string='Mariages', default=True)
    inclure_deces = fields.Boolean(string='Décès', default=True)
    inclure_delivrances = fields.Boolean(string='Délivrances', default=True)

    # Détails
    detail_par_sexe = fields.Boolean(string='Détail par sexe', default=True)
    detail_par_lieu = fields.Boolean(string='Détail par lieu')
    detail_par_age = fields.Boolean(string='Détail par tranche d\'âge')
    detail_par_mois = fields.Boolean(string='Évolution mensuelle')

    # Comparaison
    comparer_periode_precedente = fields.Boolean(string='Comparer avec période précédente')

    # Résultat
    statistique_creee_id = fields.Many2one('etat_civil.statistique', string='Statistique créée', readonly=True)

    @api.onchange('type_periode', 'mois', 'trimestre', 'semestre', 'annee')
    def _onchange_calcul_dates(self):
        """Calculer automatiquement les dates selon la période"""
        if self.type_periode == 'mensuel' and self.mois and self.annee:
            mois_int = int(self.mois)
            self.date_debut = datetime(self.annee, mois_int, 1).date()
            
            # Dernier jour du mois
            if mois_int == 12:
                self.date_fin = datetime(self.annee, 12, 31).date()
            else:
                self.date_fin = (datetime(self.annee, mois_int + 1, 1) - timedelta(days=1)).date()

        elif self.type_periode == 'trimestriel' and self.trimestre and self.annee:
            trim_int = int(self.trimestre)
            mois_debut = (trim_int - 1) * 3 + 1
            mois_fin = trim_int * 3
            
            self.date_debut = datetime(self.annee, mois_debut, 1).date()
            if mois_fin == 12:
                self.date_fin = datetime(self.annee, 12, 31).date()
            else:
                self.date_fin = (datetime(self.annee, mois_fin + 1, 1) - timedelta(days=1)).date()

        elif self.type_periode == 'semestriel' and self.semestre and self.annee:
            sem_int = int(self.semestre)
            if sem_int == 1:
                self.date_debut = datetime(self.annee, 1, 1).date()
                self.date_fin = datetime(self.annee, 6, 30).date()
            else:
                self.date_debut = datetime(self.annee, 7, 1).date()
                self.date_fin = datetime(self.annee, 12, 31).date()

        elif self.type_periode == 'annuel' and self.annee:
            self.date_debut = datetime(self.annee, 1, 1).date()
            self.date_fin = datetime(self.annee, 12, 31).date()

    def action_generer_statistiques(self):
        """Générer les statistiques"""
        if not self.date_debut or not self.date_fin:
            raise UserError(_("Veuillez définir une période."))

        if self.date_debut > self.date_fin:
            raise UserError(_("La date de début doit être antérieure à la date de fin."))

        if not any([self.inclure_naissances, self.inclure_mariages, self.inclure_deces, self.inclure_delivrances]):
            raise UserError(_("Veuillez sélectionner au moins un type de statistique."))

        try:
            # Créer l'enregistrement de statistique
            nom_periode = self._generer_nom_periode()
            
            statistique_vals = {
                'name': f"Statistiques {nom_periode}",
                'type_periode': self.type_periode,
                'date_debut': self.date_debut,
                'date_fin': self.date_fin,
                'inclure_naissances': self.inclure_naissances,
                'inclure_mariages': self.inclure_mariages,
                'inclure_deces': self.inclure_deces,
                'inclure_delivrances': self.inclure_delivrances,
                'detail_par_sexe': self.detail_par_sexe,
                'detail_par_lieu': self.detail_par_lieu,
                'detail_par_age': self.detail_par_age,
                'detail_par_mois': self.detail_par_mois,
                'comparer_periode_precedente': self.comparer_periode_precedente,
                'state': 'brouillon'
            }

            statistique = self.env['etat_civil.statistique'].create(statistique_vals)
            self.statistique_creee_id = statistique

            # Calculer les statistiques
            statistique.action_calculer_statistiques()

            # Ouvrir la statistique créée
            return {
                'type': 'ir.actions.act_window',
                'res_model': 'etat_civil.statistique',
                'res_id': statistique.id,
                'view_mode': 'form',
                'target': 'current'
            }

        except Exception as e:
            _logger.error(f"Erreur lors de la génération des statistiques: {e}")
            raise UserError(f"Erreur lors de la génération des statistiques: {e}")

    def _generer_nom_periode(self):
        """Générer le nom de la période"""
        if self.type_periode == 'mensuel':
            mois_noms = {
                '1': 'Janvier', '2': 'Février', '3': 'Mars', '4': 'Avril',
                '5': 'Mai', '6': 'Juin', '7': 'Juillet', '8': 'Août',
                '9': 'Septembre', '10': 'Octobre', '11': 'Novembre', '12': 'Décembre'
            }
            return f"{mois_noms.get(self.mois, '')} {self.annee}"
            
        elif self.type_periode == 'trimestriel':
            return f"{self.trimestre}e trimestre {self.annee}"
            
        elif self.type_periode == 'semestriel':
            return f"{self.semestre}er semestre {self.annee}"
            
        elif self.type_periode == 'annuel':
            return f"Année {self.annee}"
            
        else:
            return f"Du {self.date_debut} au {self.date_fin}"

    def action_generer_rapport_excel(self):
        """Générer un rapport Excel"""
        if not self.statistique_creee_id:
            raise UserError(_("Veuillez d'abord générer les statistiques."))

        # Cette méthode sera implémentée pour générer un fichier Excel
        return {
            'type': 'ir.actions.act_url',
            'url': f'/web/content/etat_civil.statistique/{self.statistique_creee_id.id}/rapport_excel',
            'target': 'new'
        }

    def action_generer_rapport_pdf(self):
        """Générer un rapport PDF"""
        if not self.statistique_creee_id:
            raise UserError(_("Veuillez d'abord générer les statistiques."))

        return self.env.ref('mairie_etat_civil.action_rapport_statistiques').report_action(self.statistique_creee_id)