# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError
from datetime import datetime, timedelta
import logging

_logger = logging.getLogger(__name__)


class WizardRechercheAvancee(models.TransientModel):
    """Wizard de recherche avancée dans les registres"""
    _name = 'wizard.recherche.avancee'
    _description = 'Assistant de recherche avancée'

    # Critères de recherche
    nom = fields.Char(string='Nom')
    prenoms = fields.Char(string='Prénoms')
    nom_pere = fields.Char(string='Nom du père')
    nom_mere = fields.Char(string='Nom de la mère')
    
    type_acte = fields.Selection([
        ('naissance', 'Naissance'),
        ('mariage', 'Mariage'),
        ('deces', 'Décès')
    ], string='Type d\'acte')
    
    lieu = fields.Char(string='Lieu')
    date_debut = fields.Date(string='Date de début')
    date_fin = fields.Date(string='Date de fin')
    
    # Options de recherche
    recherche_phonetique = fields.Boolean(string='Recherche phonétique', default=True)
    recherche_approximative = fields.Boolean(string='Recherche approximative', default=True)
    inclure_mentions = fields.Boolean(string='Inclure les mentions marginales')
    
    # Période étendue
    periode_etendue = fields.Boolean(string='Recherche sur période étendue')
    annee_debut_etendue = fields.Integer(string='Année de début', default=1900)
    annee_fin_etendue = fields.Integer(string='Année de fin', default=lambda self: datetime.now().year)
    
    # Résultats
    resultats_ids = fields.Many2many('etat_civil.acte', string='Résultats trouvés')
    nb_resultats = fields.Integer(string='Nombre de résultats', readonly=True)
    
    # Coût et durée
    duree_estimee = fields.Float(string='Durée estimée (heures)', readonly=True)
    cout_recherche = fields.Monetary(string='Coût de la recherche', readonly=True)
    currency_id = fields.Many2one('res.currency', default=lambda self: self.env.company.currency_id)
    
    # Demandeur
    demandeur_id = fields.Many2one('res.partner', string='Demandeur')
    qualite_demandeur = fields.Selection([
        ('interesse', 'Intéressé'),
        ('genealogiste', 'Généalogiste'),
        ('notaire', 'Notaire'),
        ('avocat', 'Avocat'),
        ('administration', 'Administration'),
        ('autre', 'Autre')
    ], string='Qualité du demandeur')
    
    usage_prevu = fields.Selection([
        ('genealogie', 'Généalogie'),
        ('succession', 'Succession'),
        ('nationalite', 'Nationalité'),
        ('recherche_historique', 'Recherche historique'),
        ('autre', 'Autre')
    ], string='Usage prévu')
    
    motif_recherche = fields.Text(string='Motif de la recherche')

    @api.onchange('periode_etendue', 'recherche_phonetique', 'recherche_approximative')
    def _onchange_calcul_duree_cout(self):
        """Calculer la durée estimée et le coût"""
        duree_base = 1.0  # 1 heure de base
        cout_base = 5000  # 5000 FCFA de base
        
        # Facteurs de complexité
        if self.periode_etendue:
            duree_base *= 2
            cout_base *= 1.5
            
        if self.recherche_phonetique:
            duree_base *= 1.3
            cout_base *= 1.2
            
        if self.recherche_approximative:
            duree_base *= 1.5
            cout_base *= 1.3
            
        if self.inclure_mentions:
            duree_base *= 1.2
            cout_base *= 1.1
        
        self.duree_estimee = duree_base
        self.cout_recherche = cout_base

    def action_estimer_recherche(self):
        """Estimer la complexité de la recherche"""
        if not any([self.nom, self.prenoms, self.nom_pere, self.nom_mere, self.lieu]):
            raise UserError(_("Veuillez saisir au moins un critère de recherche."))
        
        # Calculer une estimation du nombre de résultats
        domain = self._construire_domaine_recherche()
        
        # Estimation rapide
        nb_estimation = self.env['etat_civil.acte'].search_count(domain)
        
        # Ajuster selon les options
        if self.recherche_approximative:
            nb_estimation *= 2
        if self.recherche_phonetique:
            nb_estimation *= 1.5
            
        self.nb_resultats = int(nb_estimation)
        
        # Recalculer durée et coût selon le nombre de résultats
        if nb_estimation > 100:
            self.duree_estimee *= 2
            self.cout_recherche *= 1.5
        elif nb_estimation > 50:
            self.duree_estimee *= 1.5
            self.cout_recherche *= 1.2
        
        return self._recharger_wizard()

    def action_lancer_recherche(self):
        """Lancer la recherche effective"""
        if not any([self.nom, self.prenoms, self.nom_pere, self.nom_mere, self.lieu]):
            raise UserError(_("Veuillez saisir au moins un critère de recherche."))
        
        # Créer l'enregistrement de recherche
        recherche_vals = {
            'demandeur_id': self.demandeur_id.id if self.demandeur_id else False,
            'qualite_demandeur': self.qualite_demandeur,
            'usage_prevu': self.usage_prevu,
            'motif_recherche': self.motif_recherche,
            'nom': self.nom,
            'prenoms': self.prenoms,
            'nom_pere': self.nom_pere,
            'nom_mere': self.nom_mere,
            'lieu': self.lieu,
            'date_debut': self.date_debut,
            'date_fin': self.date_fin,
            'type_acte': self.type_acte,
            'recherche_phonetique': self.recherche_phonetique,
            'recherche_approximative': self.recherche_approximative,
            'inclure_mentions': self.inclure_mentions,
            'periode_etendue': self.periode_etendue,
            'annee_debut_etendue': self.annee_debut_etendue if self.periode_etendue else False,
            'annee_fin_etendue': self.annee_fin_etendue if self.periode_etendue else False,
            'duree_estimee': self.duree_estimee,
            'cout_recherche': self.cout_recherche,
            'date_demande': fields.Date.today(),
            'state': 'demande'
        }
        
        recherche = self.env['etat_civil.recherche'].create(recherche_vals)
        
        # Effectuer la recherche
        domain = self._construire_domaine_recherche()
        resultats = self.env['etat_civil.acte'].search(domain, limit=100)
        
        # Mettre à jour la recherche avec les résultats
        recherche.write({
            'resultat_ids': [(6, 0, resultats.ids)],
            'nb_resultats': len(resultats),
            'state': 'terminee' if resultats else 'sans_resultat'
        })
        
        self.resultats_ids = resultats
        self.nb_resultats = len(resultats)
        
        # Ouvrir la recherche créée
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'etat_civil.recherche',
            'res_id': recherche.id,
            'view_mode': 'form',
            'target': 'current'
        }

    def _construire_domaine_recherche(self):
        """Construire le domaine de recherche"""
        domain = [('state', 'in', ['valide', 'transcrit'])]
        
        # Critères de base
        if self.type_acte:
            domain.append(('type_acte', '=', self.type_acte))
            
        if self.lieu:
            domain.append(('lieu_acte', 'ilike', self.lieu))
            
        if self.date_debut:
            domain.append(('date_acte', '>=', self.date_debut))
            
        if self.date_fin:
            domain.append(('date_acte', '<=', self.date_fin))
        
        # Période étendue
        if self.periode_etendue:
            if self.annee_debut_etendue:
                domain.append(('date_acte', '>=', f"{self.annee_debut_etendue}-01-01"))
            if self.annee_fin_etendue:
                domain.append(('date_acte', '<=', f"{self.annee_fin_etendue}-12-31"))
        
        # Recherche par nom (approximative si activée)
        if self.nom:
            if self.recherche_approximative:
                domain.append(('personne_principale_id.name', 'ilike', f"%{self.nom}%"))
            else:
                domain.append(('personne_principale_id.name', '=ilike', f"{self.nom}%"))
        
        if self.prenoms:
            if self.recherche_approximative:
                domain.append(('personne_principale_id.name', 'ilike', f"%{self.prenoms}%"))
            else:
                domain.append(('personne_principale_id.name', '=ilike', f"%{self.prenoms}%"))
        
        # Recherche dans les détails spécifiques
        if self.nom_pere or self.nom_mere:
            # Recherche dans les naissances
            if self.type_acte in [False, 'naissance']:
                naissance_domain = []
                if self.nom_pere:
                    naissance_domain.append(('naissance_ids.pere_nom', 'ilike', self.nom_pere))
                if self.nom_mere:
                    naissance_domain.append(('naissance_ids.mere_nom', 'ilike', self.nom_mere))
                
                if naissance_domain:
                    domain.extend(naissance_domain)
        
        return domain

    def action_voir_resultats(self):
        """Voir les résultats de la recherche"""
        if not self.resultats_ids:
            raise UserError(_("Aucun résultat à afficher."))
        
        return {
            'type': 'ir.actions.act_window',
            'name': 'Résultats de la recherche',
            'res_model': 'etat_civil.acte',
            'view_mode': 'tree,form',
            'domain': [('id', 'in', self.resultats_ids.ids)],
            'target': 'current'
        }

    def _recharger_wizard(self):
        """Recharger le wizard"""
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'wizard.recherche.avancee',
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'new',
            'context': self.env.context
        }