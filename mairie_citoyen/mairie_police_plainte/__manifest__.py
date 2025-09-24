# -*- coding: utf-8 -*-
{
    'name': 'Mairie Police plainte',
    'version': '18.0.1.0.0',
    'summary': 'Mairie Police plainte',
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
