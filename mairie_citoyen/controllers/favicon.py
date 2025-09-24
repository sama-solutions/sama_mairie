# -*- coding: utf-8 -*-

import os
from odoo import http
from odoo.http import request
from odoo.tools import file_open


class FaviconController(http.Controller):
    """Contrôleur pour servir le favicon"""

    @http.route('/favicon.ico', type='http', auth='public', website=True, sitemap=False)
    def favicon(self):
        """Servir le favicon depuis le module"""
        try:
            # Chemin vers le favicon dans le module
            favicon_path = 'mairie_citoyen/static/favicon.ico'
            
            # Ouvrir le fichier favicon
            with file_open(favicon_path, 'rb') as f:
                favicon_data = f.read()
            
            # Retourner la réponse avec le bon content-type
            return request.make_response(
                favicon_data,
                headers=[
                    ('Content-Type', 'image/x-icon'),
                    ('Cache-Control', 'public, max-age=86400'),  # Cache 24h
                ]
            )
        except Exception:
            # Si le fichier n'existe pas, retourner 404
            return request.not_found()