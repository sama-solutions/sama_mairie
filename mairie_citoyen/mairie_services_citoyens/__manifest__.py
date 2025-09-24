# -*- coding: utf-8 -*-
{
    'name': 'Mairie Services citoyens',
    'version': '18.0.1.0.0',
    'summary': 'Mairie Services citoyens',
    'category': 'Municipal Management',
    'author': 'Équipe Développement Mairie',
    'license': 'LGPL-3',
    'depends': ['base','mail','contacts','portal','mairie_citoyen'],
    'data': [
        'security/ir.model.access.csv',
        'data/sequence.xml',
        'data/request_items.xml',
        'views/views.xml',
        'views/request_views.xml',
        'views/portal_templates.xml',
        'views/portal_request_create.xml',
        'views/portal_request_detail.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
    'test': True,
}
