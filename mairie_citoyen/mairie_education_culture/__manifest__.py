# -*- coding: utf-8 -*-
{
    'name': 'Mairie Education culture',
    'version': '18.0.1.0.0',
    'summary': 'Mairie Education culture',
    'category': 'Municipal Management',
    'author': 'Équipe Développement Mairie',
    'license': 'LGPL-3',
    'depends': ['base','mail','contacts','portal','mairie_citoyen'],
    'data': [
        'security/ir.model.access.csv',
        'views/views.xml',
    ],
    'installable': True,
    'application': False,
}
