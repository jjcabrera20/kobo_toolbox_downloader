# -*- coding: utf-8 -*-

def classFactory(iface):
    """Load KoBoToolboxPlugin class from file kobotoolbox_plugin."""
    from .kobotoolbox_plugin import KoBoToolboxPlugin
    return KoBoToolboxPlugin(iface)