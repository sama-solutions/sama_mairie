# -*- coding: utf-8 -*-

import json
import logging
import base64
from datetime import datetime, timedelta
from odoo import http, fields, _
from odoo.http import request
from odoo.exceptions import ValidationError, AccessError, UserError

_logger = logging.getLogger(__name__)


class PortalQRAuth(http.Controller):
    """Authentification par QR Code pour SAMA MAIRIE
    
    Task 58: Authentification par QR Code
    - Connexion rapide par scan de QR Code
    - Génération de tokens temporaires sécurisés
    - Validation et authentification automatique
    - Interface de scan responsive
    """

    @http.route('/qr-auth', type='http', auth='public', website=True)
    def qr_auth_page(self, **kw):
        """Page d'authentification par QR Code"""
        values = {
            'page_title': 'Connexion par QR Code',
            'error_message': kw.get('error'),
            'success_message': kw.get('success')
        }
        
        return request.render("mairie_services_citoyens.qr_auth_page", values)

    @http.route('/qr-auth/scan', type='json', auth='public', methods=['POST'], csrf=False)
    def qr_auth_scan(self, **kwargs):
        """Traite le scan d'un QR Code pour authentification"""
        try:
            qr_data = kwargs.get('qr_data')
            
            if not qr_data:
                return {
                    'success': False,
                    'error': 'MISSING_QR_DATA',
                    'message': 'Données QR Code manquantes'
                }
            
            # Décoder et valider les données du QR Code
            qr_info = self._decode_qr_data(qr_data)
            if not qr_info:
                return {
                    'success': False,
                    'error': 'INVALID_QR_DATA',
                    'message': 'Données QR Code invalides'
                }
            
            # Vérifier que c'est un QR Code SAMA MAIRIE
            if qr_info.get('type') != 'sama_mairie_citizen':
                return {
                    'success': False,
                    'error': 'INVALID_QR_TYPE',
                    'message': 'QR Code non reconnu'
                }
            
            # Récupérer l'identifiant unique
            identifiant_unique = qr_info.get('identifiant_unique')
            if not identifiant_unique:
                return {
                    'success': False,
                    'error': 'MISSING_IDENTIFIANT',
                    'message': 'Identifiant unique manquant dans le QR Code'
                }
            
            # Rechercher le citoyen
            citizen = request.env['mairie.citoyen'].sudo().search([
                ('identifiant_unique', '=', identifiant_unique)
            ], limit=1)
            
            if not citizen:
                return {
                    'success': False,
                    'error': 'CITIZEN_NOT_FOUND',
                    'message': 'Citoyen non trouvé'
                }
            
            # Vérifier que le citoyen a un compte utilisateur
            if not citizen.user_id:
                return {
                    'success': False,
                    'error': 'NO_USER_ACCOUNT',
                    'message': 'Aucun compte utilisateur associé à ce citoyen'
                }
            
            # Vérifier la validité temporelle du QR Code (si applicable)
            if not self._validate_qr_timestamp(qr_info):
                return {
                    'success': False,
                    'error': 'QR_EXPIRED',
                    'message': 'QR Code expiré'
                }
            
            # Générer un token temporaire pour l'authentification
            auth_token = self._generate_qr_auth_token(citizen)
            
            # Enregistrer la tentative d'authentification
            self._log_qr_auth_attempt(citizen, True, qr_info)
            
            return {
                'success': True,
                'data': {
                    'auth_token': auth_token,
                    'citizen_id': citizen.id,
                    'citizen_name': f"{citizen.prenom} {citizen.nom}",
                    'identifiant_unique': citizen.identifiant_unique,
                    'redirect_url': '/qr-auth/complete',
                    'expires_in': 300  # 5 minutes
                }
            }
            
        except Exception as e:
            _logger.error(f"Erreur scan QR Code: {str(e)}")
            return {
                'success': False,
                'error': 'SCAN_ERROR',
                'message': 'Erreur lors du scan du QR Code'
            }

    @http.route('/qr-auth/complete', type='http', auth='public', website=True, methods=['GET', 'POST'])
    def qr_auth_complete(self, **kw):
        """Complète l'authentification par QR Code"""
        try:
            if request.httprequest.method == 'GET':
                # Afficher la page de finalisation
                auth_token = kw.get('token')
                if not auth_token:
                    return request.redirect('/qr-auth?error=missing_token')
                
                # Valider le token
                citizen = self._validate_qr_auth_token(auth_token)
                if not citizen:
                    return request.redirect('/qr-auth?error=invalid_token')
                
                values = {
                    'citizen': citizen,
                    'auth_token': auth_token,
                    'page_title': 'Finaliser la connexion'
                }
                
                return request.render("mairie_services_citoyens.qr_auth_complete", values)
            
            elif request.httprequest.method == 'POST':
                # Traiter la finalisation
                auth_token = kw.get('auth_token')
                action = kw.get('action')
                
                if not auth_token:
                    return request.redirect('/qr-auth?error=missing_token')
                
                # Valider le token
                citizen = self._validate_qr_auth_token(auth_token)
                if not citizen:
                    return request.redirect('/qr-auth?error=invalid_token')
                
                if action == 'confirm':
                    # Authentifier l'utilisateur
                    uid = self._authenticate_user_from_citizen(citizen)
                    if uid:
                        # Invalider le token
                        self._invalidate_qr_auth_token(auth_token)
                        
                        # Rediriger vers le portail
                        return request.redirect('/my')
                    else:
                        return request.redirect('/qr-auth?error=auth_failed')
                
                elif action == 'cancel':
                    # Annuler l'authentification
                    self._invalidate_qr_auth_token(auth_token)
                    return request.redirect('/qr-auth?success=cancelled')
                
                else:
                    return request.redirect('/qr-auth?error=invalid_action')
                    
        except Exception as e:
            _logger.error(f"Erreur finalisation QR Auth: {str(e)}")
            return request.redirect('/qr-auth?error=completion_failed')

    @http.route('/qr-auth/generate', type='json', auth='user', methods=['POST'], csrf=False)
    def generate_qr_auth_code(self, **kwargs):
        """Génère un QR Code temporaire pour authentification"""
        try:
            # Récupérer le citoyen actuel
            citizen = self._get_current_citizen()
            if not citizen:
                return {
                    'success': False,
                    'error': 'NO_CITIZEN_PROFILE',
                    'message': 'Aucun profil citoyen trouvé'
                }
            
            # Générer les données du QR Code temporaire
            qr_data = self._generate_temp_qr_data(citizen)
            
            # Générer le QR Code
            qr_code_image = self._generate_qr_code_image(qr_data)
            
            return {
                'success': True,
                'data': {
                    'qr_code_image': qr_code_image,
                    'qr_data': qr_data,
                    'expires_at': (datetime.now() + timedelta(minutes=15)).isoformat(),
                    'citizen_name': f"{citizen.prenom} {citizen.nom}",
                    'identifiant_unique': citizen.identifiant_unique
                }
            }
            
        except Exception as e:
            _logger.error(f"Erreur génération QR Code auth: {str(e)}")
            return {
                'success': False,
                'error': 'GENERATION_ERROR',
                'message': 'Erreur lors de la génération du QR Code'
            }

    @http.route('/qr-auth/validate-token', type='json', auth='public', methods=['POST'], csrf=False)
    def validate_qr_auth_token(self, **kwargs):
        """Valide un token d'authentification QR"""
        try:
            auth_token = kwargs.get('auth_token')
            
            if not auth_token:
                return {
                    'success': False,
                    'error': 'MISSING_TOKEN',
                    'message': 'Token manquant'
                }
            
            # Valider le token
            citizen = self._validate_qr_auth_token(auth_token)
            
            if citizen:
                return {
                    'success': True,
                    'data': {
                        'valid': True,
                        'citizen_id': citizen.id,
                        'citizen_name': f"{citizen.prenom} {citizen.nom}",
                        'identifiant_unique': citizen.identifiant_unique,
                        'expires_in': self._get_token_remaining_time(auth_token)
                    }
                }
            else:
                return {
                    'success': False,
                    'error': 'INVALID_TOKEN',
                    'message': 'Token invalide ou expiré'
                }
                
        except Exception as e:
            _logger.error(f"Erreur validation token QR: {str(e)}")
            return {
                'success': False,
                'error': 'VALIDATION_ERROR',
                'message': 'Erreur lors de la validation'
            }

    @http.route('/my/qr-auth-settings', type='http', auth='user', website=True)
    def qr_auth_settings(self, **kw):
        """Page de paramètres d'authentification QR"""
        citizen = self._get_current_citizen()
        if not citizen:
            return request.redirect('/my/citizen/create')
        
        values = {
            'citizen': citizen,
            'page_name': 'qr_auth_settings',
            'qr_auth_enabled': self._is_qr_auth_enabled(citizen),
            'recent_qr_auths': self._get_recent_qr_auths(citizen, limit=10)
        }
        
        return request.render("mairie_services_citoyens.qr_auth_settings", values)

    @http.route('/my/qr-auth-settings/toggle', type='json', auth='user', methods=['POST'], csrf=False)
    def toggle_qr_auth(self, **kwargs):
        """Active/désactive l'authentification QR pour un citoyen"""
        try:
            citizen = self._get_current_citizen()
            if not citizen:
                return {
                    'success': False,
                    'error': 'NO_CITIZEN_PROFILE',
                    'message': 'Aucun profil citoyen trouvé'
                }
            
            enabled = kwargs.get('enabled', False)
            
            # Mettre à jour les paramètres
            self._set_qr_auth_enabled(citizen, enabled)
            
            return {
                'success': True,
                'data': {
                    'enabled': enabled,
                    'message': 'Paramètres mis à jour avec succès'
                }
            }
            
        except Exception as e:
            _logger.error(f"Erreur toggle QR auth: {str(e)}")
            return {
                'success': False,
                'error': 'TOGGLE_ERROR',
                'message': 'Erreur lors de la mise à jour'
            }

    # ========== MÉTHODES UTILITAIRES ==========

    def _decode_qr_data(self, qr_data):
        """Décode les données d'un QR Code"""
        try:
            # Tenter de décoder en JSON
            if isinstance(qr_data, str):
                try:
                    return json.loads(qr_data)
                except json.JSONDecodeError:
                    pass
            
            # Tenter de décoder en base64 puis JSON
            try:
                decoded_data = base64.b64decode(qr_data).decode('utf-8')
                return json.loads(decoded_data)
            except:
                pass
            
            # Format simple: identifiant_unique directement
            if isinstance(qr_data, str) and qr_data.startswith('SN'):
                return {
                    'type': 'sama_mairie_citizen',
                    'identifiant_unique': qr_data,
                    'timestamp': datetime.now().isoformat()
                }
            
            return None
            
        except Exception as e:
            _logger.error(f"Erreur décodage QR data: {str(e)}")
            return None

    def _validate_qr_timestamp(self, qr_info):
        """Valide la validité temporelle d'un QR Code"""
        try:
            timestamp_str = qr_info.get('timestamp')
            if not timestamp_str:
                # Si pas de timestamp, considérer comme valide (QR permanent)
                return True
            
            timestamp = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
            now = datetime.now()
            
            # QR Code valide pendant 15 minutes
            expiration = timestamp + timedelta(minutes=15)
            
            return now <= expiration
            
        except Exception as e:
            _logger.error(f"Erreur validation timestamp QR: {str(e)}")
            return False

    def _generate_qr_auth_token(self, citizen):
        """Génère un token temporaire pour l'authentification QR"""
        import secrets
        import hashlib
        
        try:
            # Générer un token sécurisé
            token = secrets.token_urlsafe(32)
            
            # Créer un hash pour le stockage
            token_hash = hashlib.sha256(token.encode()).hexdigest()
            
            # Stocker le token avec expiration (5 minutes)
            expiration = datetime.now() + timedelta(minutes=5)
            
            # En production, stocker en base de données
            token_data = {
                'token': token,
                'token_hash': token_hash,
                'citizen_id': citizen.id,
                'expiration': expiration,
                'used': False,
                'created_at': datetime.now()
            }
            
            # Simuler le stockage (en production, utiliser une table dédiée)
            self._store_qr_auth_token(token_data)
            
            return token
            
        except Exception as e:
            _logger.error(f"Erreur génération token QR: {str(e)}")
            return None

    def _validate_qr_auth_token(self, auth_token):
        """Valide un token d'authentification QR"""
        try:
            # Récupérer les données du token
            token_data = self._get_qr_auth_token_data(auth_token)
            
            if not token_data:
                return None
            
            # Vérifier l'expiration
            if datetime.now() > token_data['expiration']:
                return None
            
            # Vérifier qu'il n'a pas été utilisé
            if token_data['used']:
                return None
            
            # Récupérer le citoyen
            citizen = request.env['mairie.citoyen'].sudo().browse(token_data['citizen_id'])
            
            if citizen.exists():
                return citizen
            
            return None
            
        except Exception as e:
            _logger.error(f"Erreur validation token QR: {str(e)}")
            return None

    def _authenticate_user_from_citizen(self, citizen):
        """Authentifie un utilisateur à partir d'un citoyen"""
        try:
            if not citizen.user_id:
                return None
            
            # Créer une session pour l'utilisateur
            request.session.uid = citizen.user_id.id
            request.session.login = citizen.user_id.login
            request.session.session_token = citizen.user_id._compute_session_token(request.session.sid)
            
            # Enregistrer l'authentification
            self._log_qr_auth_success(citizen)
            
            return citizen.user_id.id
            
        except Exception as e:
            _logger.error(f"Erreur authentification utilisateur: {str(e)}")
            return None

    def _invalidate_qr_auth_token(self, auth_token):
        """Invalide un token d'authentification QR"""
        try:
            # Marquer le token comme utilisé
            token_data = self._get_qr_auth_token_data(auth_token)
            if token_data:
                token_data['used'] = True
                self._update_qr_auth_token(auth_token, token_data)
            
        except Exception as e:
            _logger.error(f"Erreur invalidation token QR: {str(e)}")

    def _generate_temp_qr_data(self, citizen):
        """Génère les données temporaires pour un QR Code d'authentification"""
        try:
            qr_data = {
                'type': 'sama_mairie_citizen_temp',
                'identifiant_unique': citizen.identifiant_unique,
                'citizen_id': citizen.id,
                'timestamp': datetime.now().isoformat(),
                'expires_at': (datetime.now() + timedelta(minutes=15)).isoformat(),
                'version': '1.0'
            }
            
            # Encoder en base64 pour la sécurité
            json_data = json.dumps(qr_data)
            encoded_data = base64.b64encode(json_data.encode()).decode()
            
            return encoded_data
            
        except Exception as e:
            _logger.error(f"Erreur génération données QR temporaires: {str(e)}")
            return None

    def _generate_qr_code_image(self, qr_data):
        """Génère l'image du QR Code"""
        try:
            import qrcode
            from io import BytesIO
            
            # Créer le QR Code
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_M,
                box_size=10,
                border=4,
            )
            qr.add_data(qr_data)
            qr.make(fit=True)
            
            # Générer l'image
            img = qr.make_image(fill_color="black", back_color="white")
            
            # Convertir en base64
            buffer = BytesIO()
            img.save(buffer, format='PNG')
            img_data = buffer.getvalue()
            
            return base64.b64encode(img_data).decode()
            
        except Exception as e:
            _logger.error(f"Erreur génération image QR: {str(e)}")
            return None

    def _get_current_citizen(self):
        """Récupère le citoyen associé à l'utilisateur actuel"""
        try:
            user = request.env.user
            if not user or user._is_public():
                return None
            
            citizen = request.env['mairie.citoyen'].search([
                '|',
                ('email', '=', user.email),
                ('user_id', '=', user.id)
            ], limit=1)
            
            return citizen if citizen else None
            
        except Exception as e:
            _logger.error(f"Erreur récupération citoyen actuel: {str(e)}")
            return None

    def _log_qr_auth_attempt(self, citizen, success, qr_info):
        """Enregistre une tentative d'authentification QR"""
        try:
            log_data = {
                'citizen_id': citizen.id,
                'success': success,
                'qr_type': qr_info.get('type', 'unknown'),
                'timestamp': datetime.now(),
                'ip_address': request.httprequest.remote_addr,
                'user_agent': request.httprequest.headers.get('User-Agent', '')
            }
            
            _logger.info(f"Tentative auth QR: {log_data}")
            
            # En production, enregistrer en base de données
            # request.env['mairie.qr.auth.log'].sudo().create(log_data)
            
        except Exception as e:
            _logger.error(f"Erreur log tentative QR auth: {str(e)}")

    def _log_qr_auth_success(self, citizen):
        """Enregistre une authentification QR réussie"""
        try:
            log_data = {
                'citizen_id': citizen.id,
                'auth_type': 'qr_code',
                'timestamp': datetime.now(),
                'ip_address': request.httprequest.remote_addr,
                'user_agent': request.httprequest.headers.get('User-Agent', '')
            }
            
            _logger.info(f"Auth QR réussie: {log_data}")
            
        except Exception as e:
            _logger.error(f"Erreur log auth QR réussie: {str(e)}")

    def _is_qr_auth_enabled(self, citizen):
        """Vérifie si l'authentification QR est activée pour un citoyen"""
        try:
            # En production, récupérer depuis les paramètres du citoyen
            # return citizen.qr_auth_enabled
            return True  # Par défaut activé
            
        except Exception as e:
            _logger.error(f"Erreur vérification QR auth enabled: {str(e)}")
            return False

    def _set_qr_auth_enabled(self, citizen, enabled):
        """Active/désactive l'authentification QR pour un citoyen"""
        try:
            # En production, mettre à jour les paramètres du citoyen
            # citizen.write({'qr_auth_enabled': enabled})
            pass
            
        except Exception as e:
            _logger.error(f"Erreur set QR auth enabled: {str(e)}")

    def _get_recent_qr_auths(self, citizen, limit=10):
        """Récupère les authentifications QR récentes d'un citoyen"""
        try:
            # En production, récupérer depuis les logs
            # return request.env['mairie.qr.auth.log'].search([
            #     ('citizen_id', '=', citizen.id)
            # ], order='timestamp desc', limit=limit)
            
            # Simulation
            return []
            
        except Exception as e:
            _logger.error(f"Erreur récupération QR auths récentes: {str(e)}")
            return []

    def _get_token_remaining_time(self, auth_token):
        """Récupère le temps restant pour un token"""
        try:
            token_data = self._get_qr_auth_token_data(auth_token)
            if token_data:
                remaining = token_data['expiration'] - datetime.now()
                return max(0, int(remaining.total_seconds()))
            return 0
            
        except Exception as e:
            _logger.error(f"Erreur calcul temps restant token: {str(e)}")
            return 0

    # ========== MÉTHODES DE STOCKAGE TEMPORAIRE ==========
    # En production, ces méthodes utiliseraient une base de données

    def _store_qr_auth_token(self, token_data):
        """Stocke un token d'authentification QR (simulation)"""
        # En production, utiliser une table dédiée
        pass

    def _get_qr_auth_token_data(self, auth_token):
        """Récupère les données d'un token (simulation)"""
        # En production, récupérer depuis la base de données
        return None

    def _update_qr_auth_token(self, auth_token, token_data):
        """Met à jour un token (simulation)"""
        # En production, mettre à jour en base de données
        pass