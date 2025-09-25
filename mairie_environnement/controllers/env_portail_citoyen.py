# -*- coding: utf-8 -*-

from odoo import http, fields, _
from odoo.http import request
from odoo.exceptions import ValidationError, UserError
import json
import logging
from datetime import datetime, timedelta

_logger = logging.getLogger(__name__)

class EnvPortailCitoyen(http.Controller):
    """Portail Citoyen Environnemental"""
    
    @http.route('/environnement', type='http', auth='public', website=True)
    def portail_environnement(self, **kwargs):
        """Page principale portail environnemental"""
        try:
            # Données publiques pollution
            pollutions_publiques = request.env['env.pollution'].sudo().search([
                ('public', '=', True),
                ('date_mesure', '>=', fields.Datetime.now() - timedelta(hours=24))
            ], limit=10, order='date_mesure desc')
            
            # Qualité air actuelle
            pollution_air = request.env['env.pollution'].sudo().search([
                ('public', '=', True),
                ('type_pollution', '=', 'air'),
                ('date_mesure', '>=', fields.Datetime.now() - timedelta(hours=2))
            ], limit=1, order='date_mesure desc')
            
            # Statistiques déchets publiques
            stats_dechets = self._get_stats_dechets_publiques()
            
            # Projets environnementaux
            projets = request.env['env.projet.biodiversite'].sudo().search([
                ('state', 'in', ['en_cours', 'termine'])
            ], limit=5, order='date_debut desc')
            
            return request.render('mairie_environnement.portail_environnement', {
                'pollutions': pollutions_publiques,
                'pollution_air_actuelle': pollution_air,
                'stats_dechets': stats_dechets,
                'projets': projets,
                'page_title': 'Environnement Municipal'
            })
            
        except Exception as e:
            _logger.error(f"Erreur portail environnement: {e}")
            return request.render('website.404')
    
    @http.route('/environnement/qualite-air', type='http', auth='public', website=True)
    def qualite_air_publique(self, **kwargs):
        """Page qualité air publique"""
        try:
            # Données pollution air publiques
            pollutions_air = request.env['env.pollution'].sudo().search([
                ('public', '=', True),
                ('type_pollution', '=', 'air'),
                ('date_mesure', '>=', fields.Datetime.now() - timedelta(days=7))
            ], order='date_mesure desc')
            
            # Stations de mesure
            stations = request.env['env.station.mesure'].sudo().search([
                ('types_pollution', 'in', ['air', 'multi'])
            ])
            
            # Recommandations santé
            recommandations = self._get_recommandations_sante_air(pollutions_air)
            
            return request.render('mairie_environnement.qualite_air_publique', {
                'pollutions_air': pollutions_air,
                'stations': stations,
                'recommandations': recommandations,
                'page_title': 'Qualité de l\'Air'
            })
            
        except Exception as e:
            _logger.error(f"Erreur page qualité air: {e}")
            return request.render('website.404')
    
    @http.route('/environnement/signalement', type='http', auth='public', website=True, csrf=False)
    def formulaire_signalement(self, **kwargs):
        """Formulaire signalement citoyen"""
        if request.httprequest.method == 'POST':
            return self._traiter_signalement(kwargs)
        
        # Types de signalement
        types_signalement = [
            ('pollution_air', 'Pollution Atmosphérique'),
            ('pollution_eau', 'Pollution de l\'Eau'),
            ('pollution_bruit', 'Nuisance Sonore'),
            ('dechets_sauvages', 'Dépôt Sauvage de Déchets'),
            ('degradation_espaces', 'Dégradation Espaces Verts'),
            ('autre', 'Autre Problème Environnemental')
        ]
        
        return request.render('mairie_environnement.formulaire_signalement', {
            'types_signalement': types_signalement,
            'page_title': 'Signaler un Problème Environnemental'
        })
    
    def _traiter_signalement(self, data):
        """Traitement signalement citoyen"""
        try:
            # Validation données
            required_fields = ['nom', 'email', 'type_signalement', 'description', 'localisation']
            for field in required_fields:
                if not data.get(field):
                    raise ValidationError(f"Le champ {field} est requis")
            
            # Création signalement
            signalement = request.env['env.signalement.citoyen'].sudo().create({
                'nom_citoyen': data['nom'],
                'email_citoyen': data['email'],
                'telephone_citoyen': data.get('telephone', ''),
                'type_signalement': data['type_signalement'],
                'description': data['description'],
                'localisation': data['localisation'],
                'coordonnees_gps': data.get('coordonnees_gps', ''),
                'date_signalement': fields.Datetime.now(),
                'state': 'nouveau',
                'source': 'portail_web'
            })
            
            # Envoi confirmation email
            self._envoyer_confirmation_signalement(signalement)
            
            # Notification équipes
            self._notifier_equipes_signalement(signalement)
            
            return request.render('mairie_environnement.signalement_confirme', {
                'signalement': signalement,
                'page_title': 'Signalement Enregistré'
            })
            
        except Exception as e:
            _logger.error(f"Erreur traitement signalement: {e}")
            return request.render('mairie_environnement.signalement_erreur', {
                'erreur': str(e),
                'page_title': 'Erreur Signalement'
            })
    
    @http.route('/environnement/signalement/<int:signalement_id>/suivi', type='http', auth='public', website=True)
    def suivi_signalement(self, signalement_id, **kwargs):
        """Suivi signalement citoyen"""
        try:
            signalement = request.env['env.signalement.citoyen'].sudo().browse(signalement_id)
            
            if not signalement.exists():
                return request.render('website.404')
            
            # Historique traitement
            historique = self._get_historique_signalement(signalement)
            
            return request.render('mairie_environnement.suivi_signalement', {
                'signalement': signalement,
                'historique': historique,
                'page_title': f'Suivi Signalement #{signalement.id}'
            })
            
        except Exception as e:
            _logger.error(f"Erreur suivi signalement: {e}")
            return request.render('website.404')
    
    @http.route('/environnement/carte-pollution', type='http', auth='public', website=True)
    def carte_pollution_publique(self, **kwargs):
        """Carte pollution publique interactive"""
        try:
            # Données pollution publiques récentes
            pollutions = request.env['env.pollution'].sudo().search([
                ('public', '=', True),
                ('date_mesure', '>=', fields.Datetime.now() - timedelta(hours=6)),
                ('latitude', '!=', False),
                ('longitude', '!=', False)
            ])
            
            # Conversion données pour carte
            points_pollution = []
            for pollution in pollutions:
                points_pollution.append({
                    'lat': pollution.latitude,
                    'lng': pollution.longitude,
                    'type': pollution.type_pollution,
                    'valeur': pollution.valeur_mesuree,
                    'unite': pollution.unite_mesure,
                    'indice': pollution.indice_numerique,
                    'qualite': pollution.indice_qualite,
                    'date': pollution.date_mesure.strftime('%d/%m/%Y %H:%M'),
                    'quartier': pollution.quartier or 'Non défini'
                })
            
            return request.render('mairie_environnement.carte_pollution_publique', {
                'points_pollution': json.dumps(points_pollution),
                'page_title': 'Carte Pollution Temps Réel'
            })
            
        except Exception as e:
            _logger.error(f"Erreur carte pollution: {e}")
            return request.render('website.404')
    
    @http.route('/environnement/conseils-eco', type='http', auth='public', website=True)
    def conseils_eco_citoyens(self, **kwargs):
        """Conseils éco-citoyens"""
        try:
            # Conseils par catégorie
            conseils = {
                'dechets': [
                    'Triez vos déchets selon les consignes municipales',
                    'Compostez vos déchets organiques',
                    'Réduisez l\'utilisation de plastiques à usage unique',
                    'Réutilisez et réparez avant de jeter'
                ],
                'energie': [
                    'Éteignez les appareils en veille',
                    'Utilisez des ampoules LED',
                    'Privilégiez les transports en commun',
                    'Isolez votre logement'
                ],
                'eau': [
                    'Réparez les fuites rapidement',
                    'Installez des économiseurs d\'eau',
                    'Récupérez l\'eau de pluie',
                    'Évitez les produits chimiques dans les canalisations'
                ],
                'air': [
                    'Utilisez moins votre véhicule',
                    'Plantez des arbres et végétaux',
                    'Évitez les feux de déchets',
                    'Entretenez votre véhicule'
                ]
            }
            
            # Défis éco-citoyens du mois
            defis = [
                'Réduire de 20% ses déchets ménagers',
                'Utiliser les transports en commun 3 jours par semaine',
                'Planter un arbre ou des plantes',
                'Organiser un nettoyage de quartier'
            ]
            
            return request.render('mairie_environnement.conseils_eco_citoyens', {
                'conseils': conseils,
                'defis': defis,
                'page_title': 'Conseils Éco-Citoyens'
            })
            
        except Exception as e:
            _logger.error(f"Erreur conseils éco: {e}")
            return request.render('website.404')
    
    @http.route('/api/environnement/pollution/publique', type='json', auth='public', methods=['GET'])
    def api_pollution_publique(self, **kwargs):
        """API pollution publique pour applications tierces"""
        try:
            # Paramètres
            limit = min(int(kwargs.get('limit', 50)), 100)
            type_pollution = kwargs.get('type')
            heures = int(kwargs.get('heures', 24))
            
            # Domaine recherche
            domain = [
                ('public', '=', True),
                ('date_mesure', '>=', fields.Datetime.now() - timedelta(hours=heures))
            ]
            
            if type_pollution:
                domain.append(('type_pollution', '=', type_pollution))
            
            # Recherche données
            pollutions = request.env['env.pollution'].sudo().search(
                domain, limit=limit, order='date_mesure desc'
            )
            
            # Formatage réponse
            data = []
            for pollution in pollutions:
                data.append({
                    'id': pollution.id,
                    'type': pollution.type_pollution,
                    'date_mesure': pollution.date_mesure.isoformat(),
                    'valeur': pollution.valeur_mesuree,
                    'unite': pollution.unite_mesure,
                    'indice_qualite': pollution.indice_qualite,
                    'indice_numerique': pollution.indice_numerique,
                    'localisation': {
                        'latitude': pollution.latitude,
                        'longitude': pollution.longitude,
                        'quartier': pollution.quartier,
                        'adresse': pollution.adresse
                    },
                    'recommandations_sante': pollution.recommandations_sante
                })
            
            return {
                'status': 'success',
                'count': len(data),
                'data': data,
                'timestamp': fields.Datetime.now().isoformat()
            }
            
        except Exception as e:
            _logger.error(f"Erreur API pollution publique: {e}")
            return {
                'status': 'error',
                'message': str(e)
            }
    
    def _get_stats_dechets_publiques(self):
        """Statistiques déchets publiques"""
        try:
            # Stats du mois en cours
            debut_mois = fields.Date.today().replace(day=1)
            
            dechets_mois = request.env['env.gestion.dechets'].sudo().search([
                ('date_collecte', '>=', debut_mois),
                ('state', '=', 'terminee')
            ])
            
            if not dechets_mois:
                return {
                    'tonnage_total': 0,
                    'taux_recyclage': 0,
                    'nb_collectes': 0
                }
            
            tonnage_total = sum(dechets_mois.mapped('tonnage_collecte'))
            tonnage_recycle = sum(dechets_mois.mapped('tonnage_recycle'))
            taux_recyclage = (tonnage_recycle / tonnage_total * 100) if tonnage_total > 0 else 0
            
            return {
                'tonnage_total': round(tonnage_total, 1),
                'taux_recyclage': round(taux_recyclage, 1),
                'nb_collectes': len(dechets_mois)
            }
            
        except Exception as e:
            _logger.error(f"Erreur stats déchets: {e}")
            return {'tonnage_total': 0, 'taux_recyclage': 0, 'nb_collectes': 0}
    
    def _get_recommandations_sante_air(self, pollutions):
        """Recommandations santé selon qualité air"""
        if not pollutions:
            return ["Aucune donnée de pollution disponible"]
        
        # Dernière mesure
        derniere_pollution = pollutions[0]
        indice = derniere_pollution.indice_numerique
        
        if indice <= 25:
            return [
                "Qualité de l'air excellente",
                "Conditions idéales pour les activités extérieures",
                "Aucune restriction particulière"
            ]
        elif indice <= 50:
            return [
                "Qualité de l'air bonne",
                "Activités extérieures recommandées",
                "Personnes sensibles: aucune précaution particulière"
            ]
        elif indice <= 75:
            return [
                "Qualité de l'air moyenne",
                "Personnes sensibles: limitez les activités intenses",
                "Population générale: aucune restriction"
            ]
        elif indice <= 100:
            return [
                "Qualité de l'air mauvaise",
                "Personnes sensibles: évitez les activités extérieures",
                "Population générale: limitez les efforts prolongés"
            ]
        else:
            return [
                "Qualité de l'air très mauvaise",
                "Évitez toute activité extérieure",
                "Restez à l'intérieur, fermez les fenêtres",
                "Portez un masque si sortie nécessaire"
            ]
    
    def _envoyer_confirmation_signalement(self, signalement):
        """Envoi email confirmation signalement"""
        try:
            template = request.env.ref('mairie_environnement.email_template_signalement_confirmation')
            template.sudo().send_mail(signalement.id, force_send=True)
        except Exception as e:
            _logger.error(f"Erreur envoi confirmation: {e}")
    
    def _notifier_equipes_signalement(self, signalement):
        """Notification équipes signalement"""
        try:
            # Recherche responsables environnement
            responsables = request.env['res.users'].sudo().search([
                ('groups_id', 'in', [request.env.ref('mairie_environnement.group_env_agent').id])
            ])
            
            if responsables:
                # Création activité
                request.env['mail.activity'].sudo().create({
                    'activity_type_id': request.env.ref('mail.mail_activity_data_todo').id,
                    'summary': f'Nouveau signalement citoyen: {signalement.type_signalement}',
                    'note': f'Signalement #{signalement.id} reçu de {signalement.nom_citoyen}',
                    'res_model_id': request.env.ref('mairie_environnement.model_env_signalement_citoyen').id,
                    'res_id': signalement.id,
                    'user_id': responsables[0].id,
                    'date_deadline': fields.Date.today() + timedelta(days=2)
                })
        except Exception as e:
            _logger.error(f"Erreur notification équipes: {e}")
    
    def _get_historique_signalement(self, signalement):
        """Historique traitement signalement"""
        historique = []
        
        # Création
        historique.append({
            'date': signalement.date_signalement,
            'action': 'Signalement créé',
            'description': 'Signalement reçu et enregistré',
            'statut': 'nouveau'
        })
        
        # Évolutions statut (à implémenter selon workflow)
        if signalement.state != 'nouveau':
            historique.append({
                'date': signalement.write_date,
                'action': 'Signalement traité',
                'description': f'Statut mis à jour: {signalement.state}',
                'statut': signalement.state
            })
        
        return historique


class EnvSignalementCitoyen(http.Controller):
    """Modèle signalement citoyen (à ajouter dans models/)"""
    pass  # Le modèle sera créé dans models/env_signalement.py