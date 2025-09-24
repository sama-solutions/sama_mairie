# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError
import base64
import csv
import io
import logging

_logger = logging.getLogger(__name__)


class WizardImportRegistre(models.TransientModel):
    """Wizard d'import de données de registre"""
    _name = 'wizard.import.registre'
    _description = 'Assistant d\'import de registre'

    # Type d'import
    type_import = fields.Selection([
        ('csv', 'Fichier CSV'),
        ('excel', 'Fichier Excel'),
        ('manuel', 'Saisie manuelle')
    ], string='Type d\'import', required=True, default='csv')

    # Fichier
    fichier_import = fields.Binary(string='Fichier à importer')
    nom_fichier = fields.Char(string='Nom du fichier')

    # Registre cible
    registre_id = fields.Many2one('etat_civil.registre', string='Registre cible', required=True)
    
    # Options d'import
    separateur = fields.Selection([
        (',', 'Virgule (,)'),
        (';', 'Point-virgule (;)'),
        ('\t', 'Tabulation'),
        ('|', 'Pipe (|)')
    ], string='Séparateur', default=',')

    encodage = fields.Selection([
        ('utf-8', 'UTF-8'),
        ('iso-8859-1', 'ISO-8859-1'),
        ('cp1252', 'Windows-1252')
    ], string='Encodage', default='utf-8')

    premiere_ligne_entetes = fields.Boolean(string='Première ligne = en-têtes', default=True)

    # Mapping des colonnes
    colonne_nom = fields.Integer(string='Colonne Nom', default=1)
    colonne_prenoms = fields.Integer(string='Colonne Prénoms', default=2)
    colonne_date_acte = fields.Integer(string='Colonne Date acte', default=3)
    colonne_lieu_acte = fields.Integer(string='Colonne Lieu acte', default=4)
    colonne_pere = fields.Integer(string='Colonne Père')
    colonne_mere = fields.Integer(string='Colonne Mère')
    colonne_sexe = fields.Integer(string='Colonne Sexe')

    # Validation
    valider_donnees = fields.Boolean(string='Valider les données importées', default=True)
    ignorer_erreurs = fields.Boolean(string='Ignorer les erreurs et continuer')

    # Résultats
    nb_lignes_traitees = fields.Integer(string='Lignes traitées', readonly=True)
    nb_actes_crees = fields.Integer(string='Actes créés', readonly=True)
    nb_erreurs = fields.Integer(string='Erreurs', readonly=True)
    log_import = fields.Text(string='Log d\'import', readonly=True)

    def action_analyser_fichier(self):
        """Analyser le fichier pour détecter la structure"""
        if not self.fichier_import:
            raise UserError(_("Veuillez sélectionner un fichier."))

        try:
            # Décoder le fichier
            contenu = base64.b64decode(self.fichier_import)
            
            if self.type_import == 'csv':
                # Analyser le CSV
                contenu_str = contenu.decode(self.encodage)
                lecteur = csv.reader(io.StringIO(contenu_str), delimiter=self.separateur)
                
                # Lire les premières lignes
                lignes = []
                for i, ligne in enumerate(lecteur):
                    lignes.append(ligne)
                    if i >= 5:  # Analyser les 5 premières lignes
                        break
                
                if not lignes:
                    raise UserError(_("Le fichier semble vide."))
                
                # Analyser la structure
                nb_colonnes = len(lignes[0]) if lignes else 0
                
                log = f"Analyse du fichier:\n"
                log += f"- Nombre de colonnes détectées: {nb_colonnes}\n"
                log += f"- Séparateur: '{self.separateur}'\n"
                log += f"- Encodage: {self.encodage}\n\n"
                
                if self.premiere_ligne_entetes and lignes:
                    log += f"En-têtes détectés: {', '.join(lignes[0])}\n\n"
                
                log += "Aperçu des données:\n"
                debut = 1 if self.premiere_ligne_entetes else 0
                for i, ligne in enumerate(lignes[debut:debut+3]):
                    log += f"Ligne {i+1}: {', '.join(ligne)}\n"
                
                self.log_import = log
                
        except Exception as e:
            _logger.error(f"Erreur lors de l'analyse du fichier: {e}")
            raise UserError(f"Erreur lors de l'analyse du fichier: {e}")

        return self._recharger_wizard()

    def action_importer_donnees(self):
        """Importer les données"""
        if not self.fichier_import:
            raise UserError(_("Veuillez sélectionner un fichier."))

        if not self.registre_id:
            raise UserError(_("Veuillez sélectionner un registre cible."))

        try:
            # Décoder le fichier
            contenu = base64.b64decode(self.fichier_import)
            contenu_str = contenu.decode(self.encodage)
            
            # Lire le CSV
            lecteur = csv.reader(io.StringIO(contenu_str), delimiter=self.separateur)
            lignes = list(lecteur)
            
            if not lignes:
                raise UserError(_("Le fichier semble vide."))
            
            # Ignorer la première ligne si ce sont des en-têtes
            debut = 1 if self.premiere_ligne_entetes else 0
            donnees = lignes[debut:]
            
            # Traiter les données
            actes_crees = 0
            erreurs = 0
            log_details = []
            
            for i, ligne in enumerate(donnees, start=1):
                try:
                    acte = self._creer_acte_depuis_ligne(ligne, i)
                    if acte:
                        actes_crees += 1
                        log_details.append(f"Ligne {i}: Acte {acte.name} créé avec succès")
                    
                except Exception as e:
                    erreurs += 1
                    message_erreur = f"Ligne {i}: Erreur - {str(e)}"
                    log_details.append(message_erreur)
                    
                    if not self.ignorer_erreurs:
                        raise UserError(message_erreur)
            
            # Mettre à jour les résultats
            self.nb_lignes_traitees = len(donnees)
            self.nb_actes_crees = actes_crees
            self.nb_erreurs = erreurs
            
            log_final = f"Import terminé:\n"
            log_final += f"- Lignes traitées: {self.nb_lignes_traitees}\n"
            log_final += f"- Actes créés: {self.nb_actes_crees}\n"
            log_final += f"- Erreurs: {self.nb_erreurs}\n\n"
            log_final += "Détails:\n" + "\n".join(log_details)
            
            self.log_import = log_final
            
            if actes_crees > 0:
                return {
                    'type': 'ir.actions.client',
                    'tag': 'display_notification',
                    'params': {
                        'title': _("Import réussi"),
                        'message': f"{actes_crees} actes ont été créés avec succès.",
                        'type': 'success',
                        'sticky': False,
                    }
                }
            
        except Exception as e:
            _logger.error(f"Erreur lors de l'import: {e}")
            raise UserError(f"Erreur lors de l'import: {e}")

        return self._recharger_wizard()

    def _creer_acte_depuis_ligne(self, ligne, numero_ligne):
        """Créer un acte à partir d'une ligne de données"""
        if len(ligne) < max(self.colonne_nom, self.colonne_prenoms, self.colonne_date_acte, self.colonne_lieu_acte):
            raise ValidationError(f"Ligne {numero_ligne}: Pas assez de colonnes")
        
        # Extraire les données
        nom = ligne[self.colonne_nom - 1].strip() if self.colonne_nom > 0 else ''
        prenoms = ligne[self.colonne_prenoms - 1].strip() if self.colonne_prenoms > 0 else ''
        date_acte_str = ligne[self.colonne_date_acte - 1].strip() if self.colonne_date_acte > 0 else ''
        lieu_acte = ligne[self.colonne_lieu_acte - 1].strip() if self.colonne_lieu_acte > 0 else ''
        
        if not all([nom, prenoms, date_acte_str, lieu_acte]):
            raise ValidationError(f"Ligne {numero_ligne}: Données obligatoires manquantes")
        
        # Convertir la date
        try:
            # Essayer différents formats de date
            for format_date in ['%d/%m/%Y', '%Y-%m-%d', '%d-%m-%Y']:
                try:
                    date_acte = datetime.strptime(date_acte_str, format_date).date()
                    break
                except ValueError:
                    continue
            else:
                raise ValidationError(f"Format de date non reconnu: {date_acte_str}")
        except Exception:
            raise ValidationError(f"Date invalide: {date_acte_str}")
        
        # Créer ou trouver la personne principale
        nom_complet = f"{prenoms} {nom}"
        personne = self.env['res.partner'].search([('name', '=', nom_complet)], limit=1)
        
        if not personne:
            personne = self.env['res.partner'].create({
                'name': nom_complet,
                'is_company': False
            })
        
        # Créer l'acte
        acte_vals = {
            'type_acte': self.registre_id.type_acte,
            'personne_principale_id': personne.id,
            'declarant_id': personne.id,  # Par défaut
            'date_acte': date_acte,
            'lieu_acte': lieu_acte,
            'date_declaration': fields.Date.today(),
            'registre_id': self.registre_id.id,
            'officier_id': self.env.user.id
        }
        
        acte = self.env['etat_civil.acte'].create(acte_vals)
        
        # Créer les détails spécifiques selon le type
        if self.registre_id.type_acte == 'naissance':
            self._creer_details_naissance_import(acte, ligne, nom, prenoms)
        
        # Valider l'acte si demandé
        if self.valider_donnees:
            acte.action_valider()
        
        return acte

    def _creer_details_naissance_import(self, acte, ligne, nom, prenoms):
        """Créer les détails de naissance lors de l'import"""
        sexe = ''
        if self.colonne_sexe > 0 and len(ligne) >= self.colonne_sexe:
            sexe_str = ligne[self.colonne_sexe - 1].strip().upper()
            if sexe_str in ['M', 'MASCULIN', 'GARCON', 'H', 'HOMME']:
                sexe = 'M'
            elif sexe_str in ['F', 'FEMININ', 'FILLE', 'FEMME']:
                sexe = 'F'
        
        # Extraire les noms des parents si disponibles
        pere_nom = ''
        mere_nom = ''
        
        if self.colonne_pere > 0 and len(ligne) >= self.colonne_pere:
            pere_nom = ligne[self.colonne_pere - 1].strip()
        
        if self.colonne_mere > 0 and len(ligne) >= self.colonne_mere:
            mere_nom = ligne[self.colonne_mere - 1].strip()
        
        # Créer les détails de naissance
        naissance_vals = {
            'acte_id': acte.id,
            'nom_enfant': nom,
            'prenoms_enfant': prenoms,
            'sexe': sexe or 'M',  # Par défaut masculin si non spécifié
            'date_naissance': acte.date_acte,
            'lieu_naissance': acte.lieu_acte,
            'declarant_id': acte.declarant_id.id,
            'qualite_declarant': 'pere'
        }
        
        # Ajouter les parents si trouvés
        if pere_nom:
            naissance_vals['pere_nom'] = pere_nom
        if mere_nom:
            naissance_vals['mere_nom'] = mere_nom
        
        self.env['etat_civil.naissance'].create(naissance_vals)

    def action_telecharger_modele(self):
        """Télécharger un modèle de fichier CSV"""
        # Créer un fichier CSV modèle
        output = io.StringIO()
        writer = csv.writer(output, delimiter=self.separateur)
        
        # En-têtes selon le type de registre
        if self.registre_id and self.registre_id.type_acte == 'naissance':
            writer.writerow(['Nom', 'Prénoms', 'Date_Naissance', 'Lieu_Naissance', 'Sexe', 'Père', 'Mère'])
            writer.writerow(['DIOP', 'Amadou', '15/03/2024', 'Dakar', 'M', 'Moussa DIOP', 'Awa FALL'])
            writer.writerow(['FALL', 'Fatou', '20/03/2024', 'Dakar', 'F', 'Omar FALL', 'Mariama SALL'])
        else:
            writer.writerow(['Nom', 'Prénoms', 'Date_Acte', 'Lieu_Acte'])
            writer.writerow(['DIOP', 'Amadou', '15/03/2024', 'Dakar'])
        
        # Encoder en base64
        contenu = output.getvalue().encode(self.encodage)
        fichier_b64 = base64.b64encode(contenu)
        
        # Créer l'attachment
        nom_fichier = f"modele_import_{self.registre_id.type_acte if self.registre_id else 'actes'}.csv"
        
        attachment = self.env['ir.attachment'].create({
            'name': nom_fichier,
            'type': 'binary',
            'datas': fichier_b64,
            'res_model': self._name,
            'res_id': self.id,
            'mimetype': 'text/csv'
        })
        
        return {
            'type': 'ir.actions.act_url',
            'url': f'/web/content/{attachment.id}?download=true',
            'target': 'new'
        }

    def _recharger_wizard(self):
        """Recharger le wizard"""
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'wizard.import.registre',
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'new',
            'context': self.env.context
        }