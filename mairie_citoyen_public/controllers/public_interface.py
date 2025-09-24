# -*- coding: utf-8 -*-

from odoo import http
from odoo.http import request

class MairieCitoyenPublic(http.Controller):
    """Interface publique (navigation moderne 3 niveaux).
    Attention: la landing page publique/interne est gérée par le module principal
    (controllers/landing.py). Ici, nous ne servons PAS /mairie/landing.
    """

    # Point d'entrée de l'INTERFACE PUBLIQUE (backend/web)
    @http.route('/mairie/public', type='http', auth='user', sitemap=False)
    def mairie_public_interface(self, **kw):
        # Récupération des micromodules disponibles
        context = self._get_available_modules()
        return request.render('mairie_citoyen_public.main_public_interface_template', context)

    # Compatibilité ancienne URL
    @http.route('/mairie/dashboard', type='http', auth='user')
    def main_interface_old(self, **kw):
        return request.redirect('/mairie/public')

    # ================================
    # GESTION ÉVOLUTIVE DES MODULES
    # ================================

    def _get_available_modules(self):
        """Retourne la liste des micromodules disponibles et leur statut"""
        modules = {
            'fonctionnels': [
                {
                    'name': 'Services aux Citoyens',
                    'url': '/my/requests',
                    'icon': 'fa-users',
                    'description': 'Demandes et suivi de services',
                    'status': 'operational'
                }
            ],
            'en_developpement': {
                'name': 'État Civil',
                'icon': 'fa-id-card',
                'description': 'Actes d\'état civil et population',
                'priorite': 1
            },
            'a_venir': [
                {
                    'name': 'Police & Sécurité',
                    'icon': 'fa-shield-alt',
                    'description': 'Sécurité et ordre public',
                    'priorite': 2
                },
                {
                    'name': 'Fiscalité',
                    'icon': 'fa-calculator',
                    'description': 'Taxes et impôts locaux',
                    'priorite': 3
                },
                {
                    'name': 'Urbanisme',
                    'icon': 'fa-city',
                    'description': 'Permis et aménagement',
                    'priorite': 4
                }
            ]
        }
        return modules

    @http.route('/mairie/public/module-en-developpement', type='http', auth='user')
    def module_en_developpement(self, **kw):
        """Page pour les modules en cours de développement"""
        return request.render('mairie_citoyen_public.module_en_developpement_template', {})

    # ================================
    # NIVEAU 2 - COMPÉTENCES
    # ================================

    @http.route('/mairie/public/competences-municipales', type='http', auth='user')
    def competences_municipales(self, **kw):
        return request.render('mairie_citoyen_public.competences_municipales_template', {})

    @http.route('/mairie/public/competences-transferees', type='http', auth='user')
    def competences_transferees(self, **kw):
        return request.render('mairie_citoyen_public.competences_transferees_template', {})

    # Aliases de compatibilité depuis /mairie/landing/* vers /mairie/public/*
    @http.route('/mairie/landing/competences-municipales', type='http', auth='user')
    def competences_municipales_alias(self, **kw):
        return request.redirect('/mairie/public/competences-municipales')

    @http.route('/mairie/landing/competences-transferees', type='http', auth='user')
    def competences_transferees_alias(self, **kw):
        return request.redirect('/mairie/public/competences-transferees')

    # ================================
    # NIVEAU 3 - MUNICIPALES
    # ================================

    @http.route('/mairie/public/etat-civil', type='http', auth='user')
    def etat_civil_submenu(self, **kw):
        return request.render('mairie_citoyen_public.etat_civil_public_template', {})

    @http.route('/mairie/public/police-securite', type='http', auth='user')
    def police_securite_submenu(self, **kw):
        return request.render('mairie_citoyen_public.police_securite_public_template', {})

    @http.route('/mairie/public/services-citoyens', type='http', auth='user')
    def services_citoyens_submenu(self, **kw):
        return request.render('mairie_citoyen_public.services_citoyens_public_template', {})

    @http.route('/mairie/public/gestion-interne', type='http', auth='user')
    def gestion_interne_submenu(self, **kw):
        return request.render('mairie_citoyen_public.gestion_interne_public_template', {})

    # Aliases depuis /mairie/landing/*
    @http.route('/mairie/landing/etat-civil', type='http', auth='user')
    def etat_civil_submenu_alias(self, **kw):
        return request.redirect('/mairie/public/etat-civil')

    @http.route('/mairie/landing/police-securite', type='http', auth='user')
    def police_securite_submenu_alias(self, **kw):
        return request.redirect('/mairie/public/police-securite')

    @http.route('/mairie/landing/services-citoyens', type='http', auth='user')
    def services_citoyens_submenu_alias(self, **kw):
        return request.redirect('/mairie/public/services-citoyens')

    @http.route('/mairie/landing/gestion-interne', type='http', auth='user')
    def gestion_interne_submenu_alias(self, **kw):
        return request.redirect('/mairie/public/gestion-interne')

    # ================================
    # NIVEAU 3 - TRANSFÉRÉES (9)
    # ================================

    @http.route('/mairie/public/urbanisme', type='http', auth='user')
    def urbanisme_submenu(self, **kw):
        return request.render('mairie_citoyen_public.urbanisme_public_template', {})

    @http.route('/mairie/public/environnement', type='http', auth='user')
    def environnement_submenu(self, **kw):
        return request.render('mairie_citoyen_public.environnement_public_template', {})

    @http.route('/mairie/public/sante-social', type='http', auth='user')
    def sante_social_submenu(self, **kw):
        return request.render('mairie_citoyen_public.sante_social_public_template', {})

    @http.route('/mairie/public/education-culture', type='http', auth='user')
    def education_culture_submenu(self, **kw):
        return request.render('mairie_citoyen_public.education_culture_public_template', {})

    @http.route('/mairie/public/dev-economique', type='http', auth='user')
    def dev_economique_submenu(self, **kw):
        return request.render('mairie_citoyen_public.dev_economique_public_template', {})

    @http.route('/mairie/public/domaines-forets', type='http', auth='user')
    def domaines_forets_submenu(self, **kw):
        return request.render('mairie_citoyen_public.domaines_forets_public_template', {})

    @http.route('/mairie/public/protection-civile', type='http', auth='user')
    def protection_civile_submenu(self, **kw):
        return request.render('mairie_citoyen_public.protection_civile_public_template', {})

    @http.route('/mairie/public/assainissement', type='http', auth='user')
    def assainissement_submenu(self, **kw):
        return request.render('mairie_citoyen_public.assainissement_public_template', {})

    @http.route('/mairie/public/equipements', type='http', auth='user')
    def equipements_submenu(self, **kw):
        return request.render('mairie_citoyen_public.equipements_public_template', {})

    # Aliases depuis /mairie/landing/*
    @http.route('/mairie/landing/urbanisme', type='http', auth='user')
    def urbanisme_submenu_alias(self, **kw):
        return request.redirect('/mairie/public/urbanisme')

    @http.route('/mairie/landing/environnement', type='http', auth='user')
    def environnement_submenu_alias(self, **kw):
        return request.redirect('/mairie/public/environnement')

    @http.route('/mairie/landing/sante-social', type='http', auth='user')
    def sante_social_submenu_alias(self, **kw):
        return request.redirect('/mairie/public/sante-social')

    @http.route('/mairie/landing/education-culture', type='http', auth='user')
    def education_culture_submenu_alias(self, **kw):
        return request.redirect('/mairie/public/education-culture')

    @http.route('/mairie/landing/dev-economique', type='http', auth='user')
    def dev_economique_submenu_alias(self, **kw):
        return request.redirect('/mairie/public/dev-economique')

    @http.route('/mairie/landing/domaines-forets', type='http', auth='user')
    def domaines_forets_submenu_alias(self, **kw):
        return request.redirect('/mairie/public/domaines-forets')

    @http.route('/mairie/landing/protection-civile', type='http', auth='user')
    def protection_civile_submenu_alias(self, **kw):
        return request.redirect('/mairie/public/protection-civile')

    @http.route('/mairie/landing/assainissement', type='http', auth='user')
    def assainissement_submenu_alias(self, **kw):
        return request.redirect('/mairie/public/assainissement')

    @http.route('/mairie/landing/equipements', type='http', auth='user')
    def equipements_submenu_alias(self, **kw):
        return request.redirect('/mairie/public/equipements')