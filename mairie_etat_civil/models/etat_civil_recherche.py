# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError
from datetime import datetime, timedelta
import logging

_logger = logging.getLogger(__name__)


class EtatCivilRecherche(models.Model):
    _name = 'etat_civil.recherche'
    _description = 'Recherche dans les Registres d\'État Civil'
    _order = 'date_demande desc'
    _rec_name = 'name'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    # Identification
    name = fields.Char(
        string='Référence de Recherche',
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _('Nouveau')
    )
    
    # Demandeur
    demandeur_id = fields.Many2one(
        'res.partner',
        string='Demandeur',
        required=True,
        tracking=True
    )
    
    qualite_demandeur = fields.Selection([
        ('interesse', 'Intéressé'),
        ('famille', 'Membre de la Famille'),
        ('avocat', 'Avocat'),
        ('notaire', 'Notaire'),
        ('genealogiste', 'Généalogiste'),
        ('chercheur', 'Chercheur'),
        ('administration', 'Administration'),
        ('autre', 'Autre'),
    ], string='Qualité du Demandeur', required=True)
    
    # Motif de la recherche
    motif_recherche = fields.Text(
        string='Motif de la Recherche',
        required=True,
        help="Raison de la recherche dans les registres"
    )
    
    usage_prevu = fields.Selection([
        ('genealogie', 'Recherche Généalogique'),
        ('succession', 'Succession'),
        ('nationalite', 'Nationalité'),
        ('recherche_famille', 'Recherche de Famille'),
        ('historique', 'Recherche Historique'),
        ('juridique', 'Procédure Juridique'),
        ('scientifique', 'Recherche Scientifique'),
        ('autre', 'Autre'),
    ], string='Usage Prévu', required=True)
    
    # Critères de recherche
    nom = fields.Char(
        string='Nom',
        help="Nom de famille recherché"
    )
    
    prenoms = fields.Char(
        string='Prénoms',
        help="Prénoms recherchés"
    )
    
    nom_pere = fields.Char(
        string='Nom du Père'
    )
    
    nom_mere = fields.Char(
        string='Nom de la Mère'
    )
    
    date_debut = fields.Date(
        string='Date de Début',
        help="Début de la période de recherche"
    )
    
    date_fin = fields.Date(
        string='Date de Fin',
        help="Fin de la période de recherche"
    )
    
    type_acte = fields.Selection([
        ('naissance', 'Naissance'),
        ('mariage', 'Mariage'),
        ('deces', 'Décès'),
        ('tous', 'Tous Types'),
    ], string='Type d\'Acte', default='tous')
    
    lieu = fields.Char(
        string='Lieu',
        help="Lieu de l'événement recherché"
    )
    
    # Recherche avancée
    recherche_phonetique = fields.Boolean(
        string='Recherche Phonétique',
        help="Recherche basée sur la prononciation (pour les variantes orthographiques)"
    )
    
    recherche_approximative = fields.Boolean(
        string='Recherche Approximative',
        help="Recherche avec tolérance aux erreurs de frappe"
    )
    
    inclure_mentions = fields.Boolean(
        string='Inclure les Mentions Marginales',
        default=True,
        help="Inclure les mentions marginales dans la recherche"
    )
    
    # Période étendue
    periode_etendue = fields.Boolean(
        string='Période Étendue',
        help="Recherche sur une période plus large (archives anciennes)"
    )
    
    annee_debut_etendue = fields.Integer(
        string='Année de Début (Étendue)',
        help="Pour les recherches historiques"
    )
    
    annee_fin_etendue = fields.Integer(
        string='Année de Fin (Étendue)'
    )
    
    # Statut
    state = fields.Selection([
        ('demande', 'Demandée'),
        ('en_cours', 'En Cours'),
        ('terminee', 'Terminée'),
        ('sans_resultat', 'Sans Résultat'),
        ('suspendue', 'Suspendue'),
    ], string='État', default='demande', required=True, tracking=True)
    
    # Dates
    date_demande = fields.Date(
        string='Date de Demande',
        default=fields.Date.today,
        required=True,
        tracking=True
    )
    
    date_debut_recherche = fields.Date(
        string='Date de Début de Recherche',
        tracking=True
    )
    
    date_fin_recherche = fields.Date(
        string='Date de Fin de Recherche',
        tracking=True
    )
    
    # Agent traitant
    agent_id = fields.Many2one(
        'res.users',
        string='Agent Traitant',
        tracking=True
    )
    
    # Résultats
    resultat_ids = fields.Many2many(
        'etat_civil.acte',
        string='Actes Trouvés',
        help="Actes correspondant aux critères de recherche"
    )
    
    nb_resultats = fields.Integer(
        string='Nombre de Résultats',
        compute='_compute_nb_resultats',
        store=True
    )
    
    # Détails des résultats
    resultats_detailles = fields.Text(
        string='Résultats Détaillés',
        help="Description détaillée des résultats trouvés"
    )
    
    # Coût de la recherche
    cout_recherche = fields.Monetary(
        string='Coût de la Recherche',
        currency_field='currency_id',
        compute='_compute_cout_recherche',
        store=True
    )
    
    paiement_id = fields.Many2one(
        'fiscalite.paiement',
        string='Paiement'
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        default=lambda self: self.env.company.currency_id
    )
    
    # Temps de recherche
    duree_estimee = fields.Float(
        string='Durée Estimée (heures)',
        compute='_compute_duree_estimee'
    )
    
    duree_reelle = fields.Float(
        string='Durée Réelle (heures)',
        help="Temps réellement passé sur la recherche"
    )
    
    # Observations
    observations = fields.Text(
        string='Observations',
        help="Observations sur la recherche"
    )
    
    difficultes_rencontrees = fields.Text(
        string='Difficultés Rencontrées'
    )
    
    # Champs calculés
    delai_traitement = fields.Integer(
        string='Délai de Traitement (jours)',
        compute='_compute_delai_traitement'
    )
    
    # Champs de contrôle
    active = fields.Boolean(string='Actif', default=True)
    company_id = fields.Many2one(
        'res.company',
        string='Municipalité',
        default=lambda self: self.env.company
    )

    @api.model
    def create(self, vals):
        """Surcharge de la création pour générer le numéro"""
        if vals.get('name', _('Nouveau')) == _('Nouveau'):
            vals['name'] = self.env['ir.sequence'].next_by_code('etat_civil.recherche') or _('Nouveau')
        return super().create(vals)

    @api.depends('resultat_ids')
    def _compute_nb_resultats(self):
        """Calcule le nombre de résultats"""
        for recherche in self:
            recherche.nb_resultats = len(recherche.resultat_ids)

    @api.depends('duree_estimee', 'periode_etendue', 'recherche_phonetique')
    def _compute_cout_recherche(self):
        """Calcule le coût de la recherche"""
        for recherche in self:
            # Tarif de base par heure
            tarif_horaire = 5000  # FCFA
            
            cout_base = recherche.duree_estimee * tarif_horaire
            
            # Majorations
            if recherche.periode_etendue:
                cout_base *= 1.5
            
            if recherche.recherche_phonetique:
                cout_base *= 1.2
            
            recherche.cout_recherche = cout_base

    @api.depends('nom', 'prenoms', 'date_debut', 'date_fin', 'periode_etendue')
    def _compute_duree_estimee(self):
        """Estime la durée de la recherche"""
        for recherche in self:
            duree_base = 2  # heures
            
            # Facteurs d'augmentation
            if recherche.periode_etendue:
                duree_base *= 2
            
            if recherche.date_debut and recherche.date_fin:
                delta = recherche.date_fin - recherche.date_debut
                if delta.days > 3650:  # Plus de 10 ans
                    duree_base *= 1.5
            
            if not recherche.nom or not recherche.prenoms:
                duree_base *= 1.3  # Recherche moins précise
            
            recherche.duree_estimee = duree_base

    @api.depends('date_demande', 'date_fin_recherche')
    def _compute_delai_traitement(self):
        """Calcule le délai de traitement"""
        for recherche in self:
            if recherche.date_demande and recherche.date_fin_recherche:
                delta = recherche.date_fin_recherche - recherche.date_demande
                recherche.delai_traitement = delta.days
            else:
                recherche.delai_traitement = 0

    @api.constrains('date_debut', 'date_fin')
    def _check_dates_coherence(self):
        """Vérifie la cohérence des dates"""
        for recherche in self:
            if recherche.date_debut and recherche.date_fin:
                if recherche.date_debut > recherche.date_fin:
                    raise ValidationError(_("La date de début doit être antérieure à la date de fin."))

    @api.constrains('annee_debut_etendue', 'annee_fin_etendue')
    def _check_annees_etendues(self):
        """Vérifie les années de la période étendue"""
        for recherche in self:
            if recherche.periode_etendue:
                if recherche.annee_debut_etendue and recherche.annee_fin_etendue:
                    if recherche.annee_debut_etendue > recherche.annee_fin_etendue:
                        raise ValidationError(_("L'année de début doit être antérieure à l'année de fin."))
                
                if recherche.annee_debut_etendue and recherche.annee_debut_etendue < 1800:
                    raise ValidationError(_("L'année de début semble trop ancienne."))

    def action_commencer_recherche(self):
        """Commence la recherche"""
        for recherche in self:
            if recherche.state != 'demande':
                raise UserError(_("Seules les recherches demandées peuvent être commencées."))
            
            # Vérifier les critères minimum
            if not recherche.nom and not recherche.prenoms and not recherche.lieu:
                raise UserError(_("Au moins un critère de recherche doit être renseigné."))
            
            recherche.write({
                'state': 'en_cours',
                'date_debut_recherche': fields.Date.today(),
                'agent_id': self.env.user.id
            })

    def action_effectuer_recherche_automatique(self):
        """Effectue une recherche automatique dans la base"""
        self.ensure_one()
        
        if self.state != 'en_cours':
            raise UserError(_("La recherche doit être en cours."))
        
        # Construire le domaine de recherche
        domain = []
        
        if self.type_acte != 'tous':
            domain.append(('type_acte', '=', self.type_acte))
        
        # Recherche par nom
        if self.nom:
            if self.recherche_approximative:
                domain.append(('personne_principale_id.name', 'ilike', f'%{self.nom}%'))
            else:
                domain.append(('personne_principale_id.name', 'ilike', self.nom))
        
        # Recherche par dates
        if self.date_debut:
            domain.append(('date_acte', '>=', self.date_debut))
        if self.date_fin:
            domain.append(('date_acte', '<=', self.date_fin))
        
        # Recherche par lieu
        if self.lieu:
            domain.append(('lieu_acte', 'ilike', f'%{self.lieu}%'))
        
        # Recherche dans les actes validés uniquement
        domain.append(('state', 'in', ['valide', 'transcrit']))
        
        # Effectuer la recherche
        actes_trouves = self.env['etat_civil.acte'].search(domain)
        
        # Recherche dans les spécialisations si nécessaire
        if self.nom_pere or self.nom_mere:
            actes_trouves = self._recherche_avec_parents(actes_trouves)
        
        # Recherche phonétique si demandée
        if self.recherche_phonetique and not actes_trouves:
            actes_trouves = self._recherche_phonetique()
        
        # Mettre à jour les résultats
        self.resultat_ids = [(6, 0, actes_trouves.ids)]
        
        # Générer le résumé détaillé
        self._generer_resultats_detailles()

    def _recherche_avec_parents(self, actes_base):
        """Recherche en incluant les noms des parents"""
        actes_filtres = actes_base
        
        if self.nom_pere:
            # Recherche dans les actes de naissance
            naissances = self.env['etat_civil.naissance'].search([
                ('acte_id', 'in', actes_base.ids),
                ('pere_nom', 'ilike', f'%{self.nom_pere}%')
            ])
            actes_filtres = actes_filtres.filtered(lambda a: a.id in naissances.mapped('acte_id').ids)
        
        if self.nom_mere:
            naissances = self.env['etat_civil.naissance'].search([
                ('acte_id', 'in', actes_filtres.ids),
                ('mere_nom', 'ilike', f'%{self.nom_mere}%')
            ])
            actes_filtres = actes_filtres.filtered(lambda a: a.id in naissances.mapped('acte_id').ids)
        
        return actes_filtres

    def _recherche_phonetique(self):
        """Effectue une recherche phonétique (simplifiée)"""
        # Implémentation simplifiée de la recherche phonétique
        # Dans une version complète, on utiliserait des algorithmes comme Soundex ou Metaphone
        
        if not self.nom:
            return self.env['etat_civil.acte']
        
        # Variantes orthographiques courantes
        variantes = self._generer_variantes_nom(self.nom)
        
        domain = []
        for variante in variantes:
            domain.append(('personne_principale_id.name', 'ilike', f'%{variante}%'))
        
        if len(domain) > 1:
            domain = ['|'] * (len(domain) - 1) + domain
        
        domain.append(('state', 'in', ['valide', 'transcrit']))
        
        return self.env['etat_civil.acte'].search(domain)

    def _generer_variantes_nom(self, nom):
        """Génère des variantes orthographiques d'un nom"""
        variantes = [nom]
        
        # Variantes courantes en français/wolof
        substitutions = {
            'ph': 'f', 'f': 'ph',
            'k': 'c', 'c': 'k',
            'y': 'i', 'i': 'y',
            'ou': 'u', 'u': 'ou',
            'ai': 'é', 'é': 'ai',
        }
        
        for ancien, nouveau in substitutions.items():
            if ancien in nom.lower():
                variante = nom.lower().replace(ancien, nouveau)
                variantes.append(variante.title())
        
        return list(set(variantes))

    def _generer_resultats_detailles(self):
        """Génère un résumé détaillé des résultats"""
        if not self.resultat_ids:
            self.resultats_detailles = "Aucun résultat trouvé pour les critères spécifiés."
            return
        
        details = f"Recherche terminée - {len(self.resultat_ids)} résultat(s) trouvé(s):\n\n"
        
        for acte in self.resultat_ids:
            details += f"• {acte.name} - {acte.type_acte.title()}\n"
            details += f"  Personne: {acte.personne_principale_id.name}\n"
            details += f"  Date: {acte.date_acte.strftime('%d/%m/%Y')}\n"
            details += f"  Lieu: {acte.lieu_acte}\n"
            
            # Informations spécifiques selon le type
            if acte.type_acte == 'naissance' and acte.naissance_id:
                naissance = acte.naissance_id[0]
                details += f"  Parents: {naissance.pere_nom or 'N/A'} et {naissance.mere_nom or 'N/A'}\n"
            
            elif acte.type_acte == 'mariage' and acte.mariage_id:
                mariage = acte.mariage_id[0]
                details += f"  Époux: {mariage.nom_complet_epoux}\n"
                details += f"  Épouse: {mariage.nom_complet_epouse}\n"
            
            details += "\n"
        
        self.resultats_detailles = details

    def action_terminer_recherche(self):
        """Termine la recherche"""
        for recherche in self:
            if recherche.state != 'en_cours':
                raise UserError(_("Seules les recherches en cours peuvent être terminées."))
            
            state_final = 'terminee' if recherche.nb_resultats > 0 else 'sans_resultat'
            
            recherche.write({
                'state': state_final,
                'date_fin_recherche': fields.Date.today()
            })

    def action_suspendre_recherche(self):
        """Suspend la recherche"""
        for recherche in self:
            if recherche.state != 'en_cours':
                raise UserError(_("Seules les recherches en cours peuvent être suspendues."))
            
            recherche.state = 'suspendue'

    def action_reprendre_recherche(self):
        """Reprend une recherche suspendue"""
        for recherche in self:
            if recherche.state != 'suspendue':
                raise UserError(_("Seules les recherches suspendues peuvent être reprises."))
            
            recherche.state = 'en_cours'

    def action_voir_resultats(self):
        """Affiche les résultats de la recherche"""
        self.ensure_one()
        
        if not self.resultat_ids:
            raise UserError(_("Aucun résultat à afficher."))
        
        return {
            'name': _('Résultats de la Recherche'),
            'type': 'ir.actions.act_window',
            'res_model': 'etat_civil.acte',
            'view_mode': 'tree,form',
            'domain': [('id', 'in', self.resultat_ids.ids)],
            'context': {'create': False, 'edit': False}
        }

    def action_generer_rapport_recherche(self):
        """Génère un rapport de recherche"""
        self.ensure_one()
        
        if self.state not in ['terminee', 'sans_resultat']:
            raise UserError(_("La recherche doit être terminée pour générer un rapport."))
        
        return self.env.ref('mairie_etat_civil.report_recherche_registres').report_action(self)

    @api.model
    def get_statistiques_recherches(self, date_debut, date_fin):
        """Retourne les statistiques des recherches"""
        domain = [
            ('date_demande', '>=', date_debut),
            ('date_demande', '<=', date_fin)
        ]
        
        recherches = self.search(domain)
        
        stats = {
            'total_demandes': len(recherches),
            'terminees': len(recherches.filtered(lambda r: r.state == 'terminee')),
            'sans_resultat': len(recherches.filtered(lambda r: r.state == 'sans_resultat')),
            'en_cours': len(recherches.filtered(lambda r: r.state == 'en_cours')),
            'taux_succes': 0,
            'duree_moyenne': 0,
            'cout_total': sum(recherches.mapped('cout_recherche')),
        }
        
        if stats['total_demandes'] > 0:
            stats['taux_succes'] = (stats['terminees'] / stats['total_demandes']) * 100
        
        recherches_terminees = recherches.filtered(lambda r: r.state in ['terminee', 'sans_resultat'])
        if recherches_terminees:
            stats['duree_moyenne'] = sum(recherches_terminees.mapped('delai_traitement')) / len(recherches_terminees)
        
        return stats