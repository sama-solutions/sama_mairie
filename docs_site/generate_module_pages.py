#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
SAMA MAIRIE - Générateur automatique de pages modules
Génère les pages HTML individuelles pour chaque module à partir des README.md
"""

import os
import re
import markdown
from pathlib import Path

# Configuration modules
MODULES_CONFIG = {
    'mairie_citoyen': {
        'title': 'Module Citoyen',
        'icon': '👥',
        'color': '#f39c12',
        'subtitle': 'Socle Fondamental'
    },
    'mairie_services_citoyens': {
        'title': 'Services Citoyens', 
        'icon': '🏛️',
        'color': '#3498db',
        'subtitle': 'Guichet Unique Numérique'
    },
    'mairie_etat_civil': {
        'title': 'État Civil',
        'icon': '📋', 
        'color': '#e74c3c',
        'subtitle': 'Gestion Complète État Civil'
    },
    'mairie_fiscalite': {
        'title': 'Fiscalité',
        'icon': '💰',
        'color': '#f39c12', 
        'subtitle': 'Gestion Fiscale Municipale'
    },
    'mairie_urbanisme': {
        'title': 'Urbanisme',
        'icon': '🏗️',
        'color': '#9b59b6',
        'subtitle': 'Gestion Urbanisme Municipal'
    },
    'mairie_services_techniques': {
        'title': 'Services Techniques',
        'icon': '🔧',
        'color': '#34495e',
        'subtitle': 'Gestion Infrastructures'
    },
    'mairie_environnement': {
        'title': 'Environnement',
        'icon': '🌱',
        'color': '#2ecc71',
        'subtitle': 'Gestion Environnementale IA'
    },
    'mairie_ressources_humaines_plus': {
        'title': 'RH Plus',
        'icon': '👨‍💼',
        'color': '#16a085',
        'subtitle': 'RH Municipales Avancées'
    },
    'mairie_ressources_humaines_plus_deploy': {
        'title': 'RH Deploy',
        'icon': '🚀',
        'color': '#16a085',
        'subtitle': 'Déploiement RH'
    }
}

def read_readme(module_path):
    """Lit le README.md d'un module"""
    readme_path = os.path.join('..', module_path, 'README.md')
    if os.path.exists(readme_path):
        with open(readme_path, 'r', encoding='utf-8') as f:
            return f.read()
    return None

def extract_sections(content):
    """Extrait les sections principales du README"""
    sections = {}
    current_section = None
    current_content = []
    
    for line in content.split('\n'):
        if line.startswith('## '):
            if current_section:
                sections[current_section] = '\n'.join(current_content)
            current_section = line[3:].strip()
            current_content = []
        else:
            current_content.append(line)
    
    if current_section:
        sections[current_section] = '\n'.join(current_content)
    
    return sections

def generate_html_template(module_key, config, content):
    """Génère le template HTML pour un module"""
    
    template = f"""<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{config['title']} - SAMA MAIRIE</title>
    <meta name="description" content="Documentation complète du module {config['title']} SAMA MAIRIE">
    <link rel="stylesheet" href="../css/main.css">
    <style>
        .module-hero {{
            background: linear-gradient(135deg, {config['color']} 0%, {config['color']}dd 100%);
            color: white;
            padding: 4rem 0;
            text-align: center;
        }}
        .breadcrumb {{
            background: var(--light-bg);
            padding: 1rem 0;
        }}
        .breadcrumb .container {{
            max-width: 1200px;
            margin: 0 auto;
            padding: 0 2rem;
        }}
        .breadcrumb a {{
            color: var(--secondary-color);
            text-decoration: none;
        }}
        .content-section {{
            max-width: 1200px;
            margin: 0 auto;
            padding: 2rem;
        }}
        .feature-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 2rem;
            margin: 2rem 0;
        }}
        .feature-card {{
            background: white;
            padding: 2rem;
            border-radius: var(--border-radius);
            box-shadow: var(--shadow);
            border-left: 4px solid {config['color']};
        }}
        .code-block {{
            background: #2c3e50;
            color: #ecf0f1;
            padding: 1.5rem;
            border-radius: var(--border-radius);
            overflow-x: auto;
            margin: 1rem 0;
        }}
    </style>
</head>
<body>
    <!-- Breadcrumb -->
    <nav class="breadcrumb">
        <div class="container">
            <a href="../index.html">Accueil</a> > <a href="../index.html#modules">Modules</a> > {config['title']}
        </div>
    </nav>

    <!-- Module Hero -->
    <section class="module-hero">
        <div class="container">
            <h1>{config['icon']} {config['title'].upper()}</h1>
            <p>{config['subtitle']}</p>
        </div>
    </section>

    <!-- Main Content -->
    <main class="content-section">
        {content}
        
        <!-- Actions -->
        <div style="text-align: center; margin: 3rem 0;">
            <a href="../index.html" class="btn btn-outline">← Retour Accueil</a>
            <a href="mailto:contact@sama-solutions.com" class="btn btn-primary">Demander une Démo</a>
            <a href="tel:+221XXXXXXXXX" class="btn btn-outline">Nous Contacter</a>
        </div>
    </main>

    <!-- Footer -->
    <footer class="footer">
        <div class="container">
            <div class="footer-bottom">
                <p>&copy; 2024 SAMA Solutions. Module {config['title']} - Documentation Complète</p>
            </div>
        </div>
    </footer>

    <script src="../js/main.js"></script>
</body>
</html>"""
    
    return template

def convert_markdown_to_html(markdown_content):
    """Convertit le contenu Markdown en HTML"""
    # Configuration Markdown avec extensions
    md = markdown.Markdown(extensions=[
        'markdown.extensions.tables',
        'markdown.extensions.fenced_code',
        'markdown.extensions.toc',
        'markdown.extensions.attr_list'
    ])
    
    html_content = md.convert(markdown_content)
    
    # Nettoyage et amélioration du HTML
    html_content = html_content.replace('<h1>', '<h2>').replace('</h1>', '</h2>')
    html_content = html_content.replace('<h2>', '<h2 class="section-title">').replace('</h2>', '</h2>')
    html_content = html_content.replace('<ul>', '<ul class="feature-list">').replace('</ul>', '</ul>')
    html_content = html_content.replace('<code>', '<code class="inline-code">').replace('</code>', '</code>')
    
    return html_content

def generate_module_page(module_key):
    """Génère une page HTML pour un module"""
    if module_key not in MODULES_CONFIG:
        print(f"❌ Configuration manquante pour {module_key}")
        return False
    
    config = MODULES_CONFIG[module_key]
    
    # Lecture du README
    readme_content = read_readme(module_key)
    if not readme_content:
        print(f"❌ README.md introuvable pour {module_key}")
        return False
    
    # Conversion Markdown vers HTML
    html_content = convert_markdown_to_html(readme_content)
    
    # Génération du template complet
    full_html = generate_html_template(module_key, config, html_content)
    
    # Écriture du fichier
    output_file = f"modules/{config['title'].lower().replace(' ', '-')}.html"
    os.makedirs('modules', exist_ok=True)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(full_html)
    
    print(f"✅ Page générée : {output_file}")
    return True

def generate_all_modules():
    """Génère toutes les pages modules"""
    print("🚀 Génération des pages modules SAMA MAIRIE...")
    
    success_count = 0
    total_count = len(MODULES_CONFIG)
    
    for module_key in MODULES_CONFIG.keys():
        if generate_module_page(module_key):
            success_count += 1
    
    print(f"\n📊 Résultat : {success_count}/{total_count} pages générées avec succès")
    
    if success_count == total_count:
        print("🎉 Toutes les pages ont été générées avec succès !")
    else:
        print(f"⚠️  {total_count - success_count} page(s) ont échoué")

def update_index_stats():
    """Met à jour les statistiques dans index.html"""
    try:
        with open('index.html', 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Mise à jour du nombre de modules
        content = re.sub(
            r'<span class="number" data-target="\d+">\d+</span>\s*<span class="label">Modules Développés</span>',
            f'<span class="number" data-target="{len(MODULES_CONFIG)}">{len(MODULES_CONFIG)}</span>\n                    <span class="label">Modules Développés</span>',
            content
        )
        
        with open('index.html', 'w', encoding='utf-8') as f:
            f.write(content)
        
        print("✅ Statistiques index.html mises à jour")
        
    except Exception as e:
        print(f"❌ Erreur mise à jour index.html : {e}")

if __name__ == "__main__":
    print("=" * 60)
    print("🏛️  SAMA MAIRIE - Générateur Documentation")
    print("=" * 60)
    
    # Génération de toutes les pages
    generate_all_modules()
    
    # Mise à jour des statistiques
    update_index_stats()
    
    print("\n🌐 Site de documentation prêt !")
    print("📁 Ouvrir : docs_site/index.html")
    print("🚀 Déployer sur : GitHub Pages, Netlify, Vercel")
    print("=" * 60)