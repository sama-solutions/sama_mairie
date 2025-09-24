# -*- coding: utf-8 -*-

import json
import logging
from datetime import datetime, timedelta
from odoo import http, fields, _
from odoo.http import request
from odoo.exceptions import ValidationError, AccessError, UserError
from odoo.addons.web.controllers.main import Home
from odoo.addons.auth_signup.controllers.main import AuthSignupHome

_logger = logging.getLogger(__name__)


class PortalAuth(AuthSignupHome):
    """Authentification par identifiant unique pour SAMA MAIRIE
    
    Task 57: Authentification par identifiant unique
    - Connexion avec identifiant unique + mot de passe
    - Création de compte avec identifiant unique
    - Validation et sécurisation des accès
    - Intégration avec le système de citoyens
    """

    @http.route('/web/signup', type='http', auth='public', website=True, sitemap=False)
    def web_auth_signup(self, *args, **kw):
        """Page d'inscription avec support de l'identifiant unique"""
        qcontext = self.get_auth_signup_qcontext()
        
        if not qcontext.get('token') and not qcontext.get('signup_enabled'):
            raise werkzeug.exceptions.NotFound()

        if 'error' not in qcontext and request.httprequest.method == 'POST':
            try:
                self.do_signup(qcontext)
                # Rediriger vers la page de connexion avec message de succès
                return request.redirect('/web/login?message=account_created')
            except UserError as e:
                qcontext['error'] = e.args[0]
            except (SignupError, AssertionError) as e:
                if request.env["res.users"].sudo().search([("login", "=", qcontext.get("login"))]):
                    qcontext["error"] = _("Another user is already registered using this email address.")
                else:
                    _logger.error("%s", e)
                    qcontext['error'] = _("Could not create a new account.")

        # Ajouter les champs spécifiques pour l'identifiant unique
        qcontext.update({
            'municipalities': self._get_available_municipalities(),
            'show_identifiant_unique': True
        })

        response = request.render('auth_signup.signup', qcontext)
        response.headers['X-Frame-Options'] = 'DENY'
        return response

    @http.route('/web/login', type='http', auth="none", website=True)
    def web_login(self, redirect=None, **kw):
        """Page de connexion avec support de l'identifiant unique"""
        ensure_db()
        request.params['login_success'] = False
        
        if request.httprequest.method == 'GET' and redirect and request.session.uid:
            return request.redirect(redirect)

        if not request.uid:
            request.uid = odoo.SUPERUSER_ID

        values = {
            'manage_db': url_encode('/web/database/manager'),
        }
        
        try:
            values['databases'] = http.db_list()
        except odoo.exceptions.AccessDenied:
            values['databases'] = None

        if request.httprequest.method == 'POST':
            old_uid = request.uid
            try:
                # Tenter la connexion avec identifiant unique si fourni
                login = request.params['login']
                password = request.params['password']
                
                # Vérifier si le login est un identifiant unique
                if self._is_identifiant_unique(login):
                    # Convertir l'identifiant unique en email/login
                    actual_login = self._get_login_from_identifiant(login)
                    if actual_login:
                        request.params['login'] = actual_login
                
                uid = request.session.authenticate(request.session.db, request.params['login'], request.params['password'])
                request.params['login_success'] = True
                
                # Enregistrer la tentative de connexion réussie
                self._log_login_attempt(request.params['login'], True, 'identifiant_unique' if self._is_identifiant_unique(login) else 'email')
                
                return request.redirect(self._login_redirect(uid, redirect=redirect))
                
            except odoo.exceptions.AccessDenied as e:
                request.uid = old_uid
                if e.args == odoo.exceptions.AccessDenied().args:
                    values['error'] = _("Wrong login/password")
                else:
                    values['error'] = e.args[0]
                    
                # Enregistrer la tentative de connexion échouée
                self._log_login_attempt(request.params.get('login', ''), False, 'failed')
                
        else:
            if 'error' in request.params and request.params.get('error') == 'access':
                values['error'] = _('Only employees can access this database. Please contact the administrator.')

        if 'login' not in values and request.session.get('auth_login'):
            values['login'] = request.session.get('auth_login')

        if not odoo.tools.config['list_db']:
            values['disable_database_manager'] = True

        # Ajouter les informations spécifiques à SAMA MAIRIE
        values.update({
            'show_identifiant_unique_login': True,
            'support_identifiant_unique': True,
            'message': request.params.get('message', '')
        })

        response = request.render('web.login', values)
        response.headers['X-Frame-Options'] = 'DENY'
        return response

    @http.route('/citizen/auth/check', type='json', auth='public', methods=['POST'], csrf=False)
    def check_citizen_auth(self, **kwargs):
        """Vérifie l'authentification d'un citoyen par identifiant unique"""
        try:
            identifiant_unique = kwargs.get('identifiant_unique')
            password = kwargs.get('password')
            
            if not identifiant_unique or not password:
                return {
                    'success': False,
                    'error': 'MISSING_CREDENTIALS',
                    'message': 'Identifiant unique et mot de passe requis'
                }
            
            # Valider le format de l'identifiant unique
            if not self._validate_identifiant_unique_format(identifiant_unique):
                return {
                    'success': False,
                    'error': 'INVALID_FORMAT',
                    'message': 'Format d\'identifiant unique invalide'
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
            
            # Vérifier si le citoyen a un compte utilisateur
            if not citizen.user_id:
                return {
                    'success': False,
                    'error': 'NO_USER_ACCOUNT',
                    'message': 'Aucun compte utilisateur associé'
                }
            
            # Tenter l'authentification
            try:
                uid = request.session.authenticate(
                    request.session.db, 
                    citizen.user_id.login, 
                    password
                )
                
                if uid:
                    return {
                        'success': True,
                        'data': {
                            'citizen_id': citizen.id,
                            'citizen_name': f"{citizen.prenom} {citizen.nom}",
                            'identifiant_unique': citizen.identifiant_unique,
                            'user_id': uid,
                            'presences_count': len(citizen.presence_communale_ids),
                            'active_presences': len(citizen.presence_communale_ids.filtered(lambda p: p.statut == 'active'))
                        }
                    }
                else:
                    return {
                        'success': False,
                        'error': 'INVALID_PASSWORD',
                        'message': 'Mot de passe incorrect'
                    }
                    
            except Exception as e:
                _logger.error(f"Erreur authentification: {str(e)}")
                return {
                    'success': False,
                    'error': 'AUTH_ERROR',
                    'message': 'Erreur d\'authentification'
                }
                
        except Exception as e:
            _logger.error(f"Erreur vérification authentification: {str(e)}")
            return {
                'success': False,
                'error': 'INTERNAL_ERROR',
                'message': 'Erreur interne'
            }

    @http.route('/citizen/auth/create', type='json', auth='public', methods=['POST'], csrf=False)
    def create_citizen_account(self, **kwargs):
        """Crée un compte citoyen avec identifiant unique"""
        try:
            # Validation des données
            required_fields = ['identifiant_unique', 'email', 'password', 'nom', 'prenom']
            for field in required_fields:
                if not kwargs.get(field):
                    return {
                        'success': False,
                        'error': 'MISSING_FIELD',
                        'message': f'Le champ {field} est requis'
                    }
            
            identifiant_unique = kwargs.get('identifiant_unique')
            email = kwargs.get('email')
            password = kwargs.get('password')
            
            # Valider le format de l'identifiant unique
            if not self._validate_identifiant_unique_format(identifiant_unique):
                return {
                    'success': False,
                    'error': 'INVALID_IDENTIFIANT_FORMAT',
                    'message': 'Format d\'identifiant unique invalide'
                }
            
            # Vérifier l'unicité de l'identifiant
            existing_citizen = request.env['mairie.citoyen'].sudo().search([
                ('identifiant_unique', '=', identifiant_unique)
            ], limit=1)
            
            if existing_citizen:
                return {
                    'success': False,
                    'error': 'IDENTIFIANT_EXISTS',
                    'message': 'Cet identifiant unique existe déjà'
                }
            
            # Vérifier l'unicité de l'email
            existing_user = request.env['res.users'].sudo().search([
                ('login', '=', email)
            ], limit=1)
            
            if existing_user:
                return {
                    'success': False,
                    'error': 'EMAIL_EXISTS',
                    'message': 'Cet email est déjà utilisé'
                }
            
            # Créer l'utilisateur
            user_vals = {
                'name': f"{kwargs.get('prenom')} {kwargs.get('nom')}",
                'login': email,
                'email': email,
                'password': password,
                'groups_id': [(6, 0, [request.env.ref('base.group_portal').id])],
                'active': True
            }
            
            user = request.env['res.users'].sudo().create(user_vals)
            
            # Créer le profil citoyen
            citizen_vals = {
                'nom': kwargs.get('nom'),
                'prenom': kwargs.get('prenom'),
                'identifiant_unique': identifiant_unique,
                'email': email,
                'telephone': kwargs.get('telephone'),
                'date_naissance': kwargs.get('date_naissance'),
                'lieu_naissance': kwargs.get('lieu_naissance'),
                'adresse': kwargs.get('adresse'),
                'profession': kwargs.get('profession'),
                'user_id': user.id
            }
            
            citizen = request.env['mairie.citoyen'].sudo().create(citizen_vals)
            
            # Créer une présence par défaut si spécifiée
            municipality_code = kwargs.get('municipality_code')
            if municipality_code:
                municipality_name = dict(self._get_available_municipalities()).get(municipality_code)
                if municipality_name:
                    request.env['mairie.presence.communale'].sudo().create({
                        'citoyen_id': citizen.id,
                        'municipality_code': municipality_code,
                        'municipality_name': municipality_name,
                        'type_presence': 'resident',
                        'statut': 'pending',
                        'date_debut': fields.Date.today(),
                        'droits_acces': ['read'],
                        'motif_presence': 'Création de compte citoyen'
                    })
            
            return {
                'success': True,
                'data': {
                    'citizen_id': citizen.id,
                    'user_id': user.id,
                    'identifiant_unique': citizen.identifiant_unique,
                    'message': 'Compte créé avec succès'
                }
            }
            
        except Exception as e:
            _logger.error(f"Erreur création compte citoyen: {str(e)}")
            return {
                'success': False,
                'error': 'CREATION_ERROR',
                'message': 'Erreur lors de la création du compte'
            }

    @http.route('/citizen/auth/reset-password', type='json', auth='public', methods=['POST'], csrf=False)
    def reset_citizen_password(self, **kwargs):
        """Réinitialise le mot de passe d'un citoyen"""
        try:
            identifiant_unique = kwargs.get('identifiant_unique')
            email = kwargs.get('email')
            
            if not identifiant_unique and not email:
                return {
                    'success': False,
                    'error': 'MISSING_IDENTIFIER',
                    'message': 'Identifiant unique ou email requis'
                }
            
            # Rechercher le citoyen
            domain = []
            if identifiant_unique:
                domain.append(('identifiant_unique', '=', identifiant_unique))
            if email:
                domain.append(('email', '=', email))
            
            citizen = request.env['mairie.citoyen'].sudo().search(domain, limit=1)
            
            if not citizen:
                return {
                    'success': False,
                    'error': 'CITIZEN_NOT_FOUND',
                    'message': 'Citoyen non trouvé'
                }
            
            if not citizen.user_id:
                return {
                    'success': False,
                    'error': 'NO_USER_ACCOUNT',
                    'message': 'Aucun compte utilisateur associé'
                }
            
            # Générer un token de réinitialisation
            reset_token = self._generate_reset_token(citizen)
            
            # Envoyer l'email de réinitialisation
            self._send_password_reset_email(citizen, reset_token)
            
            return {
                'success': True,
                'message': 'Email de réinitialisation envoyé'
            }
            
        except Exception as e:
            _logger.error(f"Erreur réinitialisation mot de passe: {str(e)}")
            return {
                'success': False,
                'error': 'RESET_ERROR',
                'message': 'Erreur lors de la réinitialisation'
            }

    @http.route('/citizen/auth/validate-identifiant', type='json', auth='public', methods=['POST'], csrf=False)
    def validate_identifiant_unique(self, **kwargs):
        """Valide un identifiant unique"""
        try:
            identifiant_unique = kwargs.get('identifiant_unique')
            
            if not identifiant_unique:
                return {
                    'success': False,
                    'error': 'MISSING_IDENTIFIANT',
                    'message': 'Identifiant unique requis'
                }
            
            # Valider le format
            if not self._validate_identifiant_unique_format(identifiant_unique):
                return {
                    'success': False,
                    'error': 'INVALID_FORMAT',
                    'message': 'Format d\'identifiant unique invalide',
                    'details': {
                        'expected_format': 'SN + 6 chiffres + année (ex: SN123456789)',
                        'provided': identifiant_unique
                    }
                }
            
            # Vérifier l'unicité
            existing_citizen = request.env['mairie.citoyen'].sudo().search([
                ('identifiant_unique', '=', identifiant_unique)
            ], limit=1)
            
            if existing_citizen:
                return {
                    'success': False,
                    'error': 'IDENTIFIANT_EXISTS',
                    'message': 'Cet identifiant unique existe déjà',
                    'details': {
                        'citizen_name': f"{existing_citizen.prenom} {existing_citizen.nom}",
                        'has_account': bool(existing_citizen.user_id)
                    }
                }
            
            return {
                'success': True,
                'message': 'Identifiant unique valide et disponible'
            }
            
        except Exception as e:
            _logger.error(f"Erreur validation identifiant: {str(e)}")
            return {
                'success': False,
                'error': 'VALIDATION_ERROR',
                'message': 'Erreur lors de la validation'
            }

    # ========== MÉTHODES UTILITAIRES ==========

    def _is_identifiant_unique(self, login):
        """Vérifie si le login est un identifiant unique"""
        try:
            return self._validate_identifiant_unique_format(login)
        except:
            return False

    def _validate_identifiant_unique_format(self, identifiant):
        """Valide le format d'un identifiant unique"""
        import re
        
        if not identifiant:
            return False
        
        # Format: SN + 6 chiffres + année (ex: SN1234562024)
        pattern = r'^SN\d{6}20\d{2}$'
        return bool(re.match(pattern, identifiant))

    def _get_login_from_identifiant(self, identifiant_unique):
        """Récupère le login (email) à partir de l'identifiant unique"""
        try:
            citizen = request.env['mairie.citoyen'].sudo().search([
                ('identifiant_unique', '=', identifiant_unique)
            ], limit=1)
            
            if citizen and citizen.user_id:
                return citizen.user_id.login
            
            return None
            
        except Exception as e:
            _logger.error(f"Erreur récupération login: {str(e)}")
            return None

    def _log_login_attempt(self, login, success, auth_type):
        """Enregistre une tentative de connexion"""
        try:
            log_data = {
                'login': login,
                'success': success,
                'auth_type': auth_type,
                'timestamp': datetime.now(),
                'ip_address': request.httprequest.remote_addr,
                'user_agent': request.httprequest.headers.get('User-Agent', '')
            }
            
            _logger.info(f"Tentative de connexion: {log_data}")
            
            # En production, enregistrer en base de données
            # request.env['mairie.login.log'].sudo().create(log_data)
            
        except Exception as e:
            _logger.error(f"Erreur enregistrement tentative connexion: {str(e)}")

    def _generate_reset_token(self, citizen):
        """Génère un token de réinitialisation de mot de passe"""
        import secrets
        import hashlib
        
        # Générer un token sécurisé
        token = secrets.token_urlsafe(32)
        
        # Hasher le token pour le stockage
        token_hash = hashlib.sha256(token.encode()).hexdigest()
        
        # Stocker le token avec expiration (24h)
        expiration = datetime.now() + timedelta(hours=24)
        
        # En production, stocker en base de données
        # request.env['mairie.password.reset'].sudo().create({
        #     'citizen_id': citizen.id,
        #     'token_hash': token_hash,
        #     'expiration': expiration,
        #     'used': False
        # })
        
        return token

    def _send_password_reset_email(self, citizen, reset_token):
        """Envoie l'email de réinitialisation de mot de passe"""
        try:
            # Préparer le contenu de l'email
            reset_url = f"{request.httprequest.host_url}citizen/reset-password?token={reset_token}"
            
            email_values = {
                'subject': 'Réinitialisation de votre mot de passe SAMA MAIRIE',
                'body_html': f"""
                <p>Bonjour {citizen.prenom} {citizen.nom},</p>
                
                <p>Vous avez demandé la réinitialisation de votre mot de passe pour votre compte SAMA MAIRIE.</p>
                
                <p><strong>Identifiant unique:</strong> {citizen.identifiant_unique}</p>
                
                <p>Cliquez sur le lien suivant pour réinitialiser votre mot de passe:</p>
                <p><a href="{reset_url}" style="background-color: #007bff; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">Réinitialiser mon mot de passe</a></p>
                
                <p>Ce lien est valide pendant 24 heures.</p>
                
                <p>Si vous n'avez pas demandé cette réinitialisation, ignorez cet email.</p>
                
                <p>Cordialement,<br/>L'équipe SAMA MAIRIE</p>
                """,
                'email_to': citizen.email,
                'email_from': request.env['ir.config_parameter'].sudo().get_param('mail.default.from', 'noreply@sama-mairie.sn')
            }
            
            # Envoyer l'email
            mail = request.env['mail.mail'].sudo().create(email_values)
            mail.send()
            
        except Exception as e:
            _logger.error(f"Erreur envoi email réinitialisation: {str(e)}")
            raise

    def _get_available_municipalities(self):
        """Récupère la liste des municipalités disponibles"""
        try:
            return [
                ('DAKAR001', 'Dakar Centre'),
                ('THIES002', 'Thiès Nord'),
                ('RUFISQUE003', 'Rufisque Est'),
                ('PIKINE004', 'Pikine Ouest'),
                ('KAOLACK005', 'Kaolack Sud'),
                ('SAINT_LOUIS006', 'Saint-Louis'),
                ('ZIGUINCHOR007', 'Ziguinchor'),
                ('LOUGA008', 'Louga'),
                ('FATICK009', 'Fatick'),
                ('KOLDA010', 'Kolda')
            ]
        except Exception as e:
            _logger.error(f"Erreur récupération municipalités: {str(e)}")
            return []

    def do_signup(self, qcontext):
        """Surcharge de la méthode de création de compte pour supporter l'identifiant unique"""
        values = {key: qcontext.get(key) for key in ('login', 'name', 'password')}
        
        # Ajouter les champs spécifiques au citoyen
        citizen_fields = ['identifiant_unique', 'nom', 'prenom', 'telephone', 'municipality_code']
        for field in citizen_fields:
            if qcontext.get(field):
                values[field] = qcontext.get(field)
        
        # Valider l'identifiant unique si fourni
        if values.get('identifiant_unique'):
            if not self._validate_identifiant_unique_format(values['identifiant_unique']):
                raise UserError(_('Format d\'identifiant unique invalide'))
            
            # Vérifier l'unicité
            existing_citizen = request.env['mairie.citoyen'].sudo().search([
                ('identifiant_unique', '=', values['identifiant_unique'])
            ], limit=1)
            
            if existing_citizen:
                raise UserError(_('Cet identifiant unique existe déjà'))
        
        # Créer l'utilisateur
        supported_lang_codes = [code for code, _ in request.env['res.lang'].get_installed()]
        lang = request.context.get('lang', '')
        if lang in supported_lang_codes:
            values['lang'] = lang
        
        self._signup_with_values(qcontext.get('token'), values)
        request.env.cr.commit()

    def _signup_with_values(self, token, values):
        """Crée un utilisateur avec les valeurs fournies"""
        db, login, password = request.env['res.users'].sudo().signup(values, token)
        request.env.cr.commit()
        
        # Créer le profil citoyen si les informations sont fournies
        if values.get('identifiant_unique'):
            user = request.env['res.users'].sudo().search([('login', '=', login)], limit=1)
            if user:
                citizen_vals = {
                    'nom': values.get('nom', ''),
                    'prenom': values.get('prenom', ''),
                    'identifiant_unique': values.get('identifiant_unique'),
                    'email': login,
                    'telephone': values.get('telephone', ''),
                    'user_id': user.id
                }
                
                citizen = request.env['mairie.citoyen'].sudo().create(citizen_vals)
                
                # Créer une présence par défaut
                municipality_code = values.get('municipality_code')
                if municipality_code:
                    municipality_name = dict(self._get_available_municipalities()).get(municipality_code)
                    if municipality_name:
                        request.env['mairie.presence.communale'].sudo().create({
                            'citoyen_id': citizen.id,
                            'municipality_code': municipality_code,
                            'municipality_name': municipality_name,
                            'type_presence': 'resident',
                            'statut': 'pending',
                            'date_debut': fields.Date.today(),
                            'droits_acces': ['read'],
                            'motif_presence': 'Création de compte'
                        })
        
        return db, login, password