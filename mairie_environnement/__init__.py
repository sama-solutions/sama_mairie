# -*- coding: utf-8 -*-

from . import models
from . import controllers
from . import wizard

def post_init_hook(cr, registry):
    """Hook exécuté après installation du module"""
    # Configuration initiale système environnemental
    pass

def uninstall_hook(cr, registry):
    """Hook exécuté avant désinstallation du module"""
    # Nettoyage données environnementales
    pass