# -*- coding: utf-8 -*-

from odoo import http
from odoo.http import request

class MairieLanding(http.Controller):

    @http.route('/mairie/landing', type='http', auth='public')
    def mairie_landing(self, **kw):
        """Page d'accueil principale de la Mairie Citoyen - Landing Page"""
        try:
            # Use the proper template with cards
            return request.render('mairie_citoyen.mairie_landing_template', {})
        except Exception as e:
            # Fallback to simple HTML if template fails
            return f"""
            <!DOCTYPE html>
            <html>
            <head>
                <title>Mairie Citoyen - Landing Page (Fallback)</title>
                <meta charset="utf-8">
                <style>
                    body {{ font-family: Arial, sans-serif; margin: 40px; background-color: #f5f5f5; }}
                    .container {{ max-width: 800px; margin: 0 auto; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
                    h1 {{ color: #dc3545; border-bottom: 3px solid #dc3545; padding-bottom: 10px; }}
                    .error {{ background: #f8d7da; color: #721c24; padding: 15px; border-radius: 5px; margin: 15px 0; }}
                    .btn {{ background: #007bff; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; display: inline-block; margin: 5px; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <h1>⚠️ Template Error - Mairie Citoyen</h1>
                    <div class="error">
                        <h3>Template Loading Failed</h3>
                        <p><strong>Error:</strong> {str(e)}</p>
                        <p>The main template 'mairie_citoyen.mairie_landing_template' could not be loaded.</p>
                    </div>
                    
                    <h3>🔧 Troubleshooting:</h3>
                    <ul>
                        <li>Check if the module is properly installed</li>
                        <li>Verify template file exists: views/landing_templates.xml</li>
                        <li>Restart Odoo server with module update</li>
                        <li>Check Odoo logs for template errors</li>
                    </ul>
                    
                    <h3>🚀 Alternative Pages:</h3>
                    <a href="/test" class="btn">Test Page</a>
                    <a href="/mairie/template" class="btn">Template Test</a>
                    <a href="/redirect-test" class="btn">Redirect Test</a>
                </div>
            </body>
            </html>
            """

    @http.route('/redirect-test', type='http', auth='public')
    def redirect_test(self, **kw):
        """Test redirect functionality"""
        html = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Redirect Test - Mairie Citoyen</title>
            <meta charset="utf-8">
            <style>
                body { font-family: Arial, sans-serif; margin: 40px; background-color: #f8f9fa; }
                .container { max-width: 700px; margin: 0 auto; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
                h1 { color: #dc3545; border-bottom: 3px solid #dc3545; padding-bottom: 10px; }
                .test-btn { background: #007bff; color: white; padding: 12px 24px; text-decoration: none; border-radius: 5px; display: inline-block; margin: 8px; }
                .test-btn:hover { background: #0056b3; }
                .info { background: #e9ecef; padding: 15px; border-radius: 5px; margin: 15px 0; }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>🔧 Redirect Test Page</h1>
                <p>Use this page to test the redirect functionality:</p>
                
                <div class="info">
                    <h3>🎯 Test These Redirects:</h3>
                    <a href="/mairie/menu" class="test-btn">Test /mairie/menu</a>
                    <a href="/mairie/menu" class="test-btn">Test /mairie/menu</a>
                    <br><br>
                    <a href="/mairie/landing" class="test-btn">Direct to Landing</a>
                    <a href="/test" class="test-btn">Test Page</a>
                </div>
                
                <div class="info">
                    <h3>📋 Expected Behavior:</h3>
                    <ul>
                        <li><strong>/mairie/menu</strong> → Should open the internal menu (navigation 3 niveaux)</li>
                        <li><strong>/mairie/dashboard</strong> → Should redirect to /mairie/menu (compatibility)</li>
                        <li>If redirects fail, you'll see a fallback page with manual redirect</li>
                    </ul>
                </div>
                
                <div class="info">
                    <h3>🔍 Troubleshooting:</h3>
                    <p>If redirects don't work:</p>
                    <ol>
                        <li>Check browser console for errors</li>
                        <li>Try clearing browser cache</li>
                        <li>Check if server is running properly</li>
                        <li>Look for fallback redirect pages</li>
                    </ol>
                </div>
            </div>
        </body>
        </html>
        """
        return html

    @http.route('/mairie/landing/competences-municipales', type='http', auth='public')
    def competences_municipales(self, **kw):
        """Page des compétences municipales"""
        html = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Compétences Municipales - Mairie Citoyen</title>
            <meta charset="utf-8">
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet"/>
            <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet"/>
        </head>
        <body class="bg-light">
            <div class="container mt-4">
                <div class="row">
                    <div class="col-12">
                        <div class="card">
                            <div class="card-header bg-primary text-white">
                                <h2><i class="fa fa-building"></i> Compétences Municipales</h2>
                            </div>
                            <div class="card-body">
                                <p class="lead">Gestion des compétences propres de la commune</p>
                                
                                <div class="row">
                                    <div class="col-md-6 mb-3">
                                        <div class="card h-100">
                                            <div class="card-body">
                                                <h5><i class="fa fa-users text-primary"></i> État Civil & Population</h5>
                                                <p>Gestion des registres d'état civil, recensement, cartes d'identité</p>
                                            </div>
                                        </div>
                                    </div>
                                    <div class="col-md-6 mb-3">
                                        <div class="card h-100">
                                            <div class="card-body">
                                                <h5><i class="fa fa-shield-alt text-primary"></i> Police & Sécurité</h5>
                                                <p>Police municipale, sécurité publique, circulation</p>
                                            </div>
                                        </div>
                                    </div>
                                    <div class="col-md-6 mb-3">
                                        <div class="card h-100">
                                            <div class="card-body">
                                                <h5><i class="fa fa-hands-helping text-primary"></i> Services aux Citoyens</h5>
                                                <p>Services sociaux, aide aux familles, assistance</p>
                                                <div class="mt-3">
                                                    <a href="/my/requests" class="btn btn-sm btn-outline-primary me-2">
                                                        <i class="fa fa-list"></i> Mes Demandes
                                                    </a>
                                                    <a href="/my/requests/new" class="btn btn-sm btn-primary">
                                                        <i class="fa fa-plus"></i> Nouvelle Demande
                                                    </a>
                                                </div>
                                            </div>
                                        </div>
                                    </div>
                                    <div class="col-md-6 mb-3">
                                        <div class="card h-100">
                                            <div class="card-body">
                                                <h5><i class="fa fa-cogs text-primary"></i> Gestion Interne</h5>
                                                <p>Administration, finances, ressources humaines</p>
                                            </div>
                                        </div>
                                    </div>
                                </div>
                                
                                <div class="mt-4">
                                    <a href="/mairie/landing" class="btn btn-secondary">
                                        <i class="fa fa-arrow-left"></i> Retour à l'accueil
                                    </a>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </body>
        </html>
        """
        return html

    @http.route('/mairie/landing/competences-transferees', type='http', auth='public')
    def competences_transferees(self, **kw):
        """Page des compétences transférées"""
        html = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Compétences Transférées - Mairie Citoyen</title>
            <meta charset="utf-8">
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet"/>
            <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet"/>
        </head>
        <body class="bg-light">
            <div class="container mt-4">
                <div class="row">
                    <div class="col-12">
                        <div class="card">
                            <div class="card-header bg-success text-white">
                                <h2><i class="fa fa-exchange-alt"></i> Compétences Transférées</h2>
                            </div>
                            <div class="card-body">
                                <p class="lead">9 domaines de compétences déléguées par l'État</p>
                                
                                <div class="row">
                                    <div class="col-md-4 mb-3">
                                        <div class="card h-100">
                                            <div class="card-body">
                                                <h6><i class="fa fa-tint text-success"></i> Assainissement</h6>
                                                <p class="small">Gestion des eaux usées</p>
                                            </div>
                                        </div>
                                    </div>
                                    <div class="col-md-4 mb-3">
                                        <div class="card h-100">
                                            <div class="card-body">
                                                <h6><i class="fa fa-file-contract text-success"></i> Contrats</h6>
                                                <p class="small">Gestion contractuelle</p>
                                            </div>
                                        </div>
                                    </div>
                                    <div class="col-md-4 mb-3">
                                        <div class="card h-100">
                                            <div class="card-body">
                                                <h6><i class="fa fa-chart-line text-success"></i> Développement Économique</h6>
                                                <p class="small">Promotion économique</p>
                                            </div>
                                        </div>
                                    </div>
                                    <div class="col-md-4 mb-3">
                                        <div class="card h-100">
                                            <div class="card-body">
                                                <h6><i class="fa fa-tree text-success"></i> Domaines & Forêts</h6>
                                                <p class="small">Gestion forestière</p>
                                            </div>
                                        </div>
                                    </div>
                                    <div class="col-md-4 mb-3">
                                        <div class="card h-100">
                                            <div class="card-body">
                                                <h6><i class="fa fa-graduation-cap text-success"></i> Éducation & Culture</h6>
                                                <p class="small">Enseignement et culture</p>
                                            </div>
                                        </div>
                                    </div>
                                    <div class="col-md-4 mb-3">
                                        <div class="card h-100">
                                            <div class="card-body">
                                                <h6><i class="fa fa-leaf text-success"></i> Environnement</h6>
                                                <p class="small">Protection environnementale</p>
                                            </div>
                                        </div>
                                    </div>
                                    <div class="col-md-4 mb-3">
                                        <div class="card h-100">
                                            <div class="card-body">
                                                <h6><i class="fa fa-tools text-success"></i> Équipements</h6>
                                                <p class="small">Infrastructure publique</p>
                                            </div>
                                        </div>
                                    </div>
                                    <div class="col-md-4 mb-3">
                                        <div class="card h-100">
                                            <div class="card-body">
                                                <h6><i class="fa fa-coins text-success"></i> Fiscalité</h6>
                                                <p class="small">Gestion fiscale</p>
                                            </div>
                                        </div>
                                    </div>
                                    <div class="col-md-4 mb-3">
                                        <div class="card h-100">
                                            <div class="card-body">
                                                <h6><i class="fa fa-city text-success"></i> Urbanisme</h6>
                                                <p class="small">Planification urbaine</p>
                                            </div>
                                        </div>
                                    </div>
                                </div>
                                
                                <div class="mt-4">
                                    <a href="/mairie/landing" class="btn btn-secondary">
                                        <i class="fa fa-arrow-left"></i> Retour à l'accueil
                                    </a>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </body>
        </html>
        """
        return html

    @http.route('/mairie/template', type='http', auth='public')
    def mairie_template_test(self, **kw):
        """Test template rendering"""
        try:
            return request.render('mairie_citoyen.mairie_landing_template', {})
        except Exception as e:
            return f"<h1>Template Error</h1><p>Error: {str(e)}</p><p>Template 'mairie_citoyen.mairie_landing_template' not found or has issues.</p>"

    # Aliases pour compatibilité
    # NOTE: ancien alias '/mairie/menu' supprimé pour éviter le conflit avec le menu interne.
    # Si besoin de compatibilité, utilisez '/mairie/menu_alias' ci-dessous.
    @http.route('/mairie/menu_alias', type='http', auth='public')
    def maire_main_menu_alias(self, **kw):
        """Compatibilité: redirige vers le menu interne"""
        return request.redirect('/mairie/menu')

    @http.route('/mairie/dashboard', type='http', auth='public')
    def main_dashboard(self, **kw):
        """Compatibilité: redirige vers le MENU interne désormais sous /mairie/menu"""
        try:
            return request.redirect('/mairie/menu')
        except Exception as e:
            # Fallback if redirect fails
            return f"""
            <!DOCTYPE html>
            <html>
            <head>
                <title>Redirect - Menu</title>
                <meta http-equiv=\"refresh\" content=\"0; url=/mairie/menu\">
            </head>
            <body>
                <h1>🔄 Redirecting to Internal Menu...</h1>
                <p>If you are not redirected automatically, <a href=\"/mairie/menu\">click here</a>.</p>
                <p>Debug info: {str(e)}</p>
                <script>window.location.href = '/mairie/menu';</script>
            </body>
            </html>
            """

    @http.route('/test', type='http', auth='public')
    def test_route(self, **kw):
        """Simple test route"""
        html = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Test Page - Mairie Citoyen</title>
            <meta charset="utf-8">
            <style>
                body { font-family: Arial, sans-serif; margin: 40px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; }
                .container { max-width: 600px; margin: 0 auto; text-align: center; }
                h1 { font-size: 3em; margin-bottom: 20px; text-shadow: 2px 2px 4px rgba(0,0,0,0.3); }
                p { font-size: 1.2em; margin: 20px 0; }
                .btn { background: rgba(255,255,255,0.2); color: white; padding: 15px 30px; text-decoration: none; border-radius: 25px; display: inline-block; margin: 10px; border: 2px solid white; }
                .btn:hover { background: rgba(255,255,255,0.3); }
                .status { background: rgba(255,255,255,0.1); padding: 20px; border-radius: 10px; margin: 20px 0; }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>🧪 Test Route</h1>
                <p><strong>SUCCESS!</strong> The test route is working perfectly.</p>
                
                <div class="status">
                    <h3>✅ All Systems Operational</h3>
                    <p>HTTP Routes: Active</p>
                    <p>Controller: Responding</p>
                    <p>Server: Online</p>
                </div>
                
                <a href="/mairie/landing" class="btn">← Back to Landing Page</a>
            </div>
        </body>
        </html>
        """
        return html