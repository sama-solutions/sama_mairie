# -*- coding: utf-8 -*-

from . import models
from . import controllers
from . import wizard

# Import hooks de migration
from .migrations.migration_utils import post_init_hook, uninstall_hook