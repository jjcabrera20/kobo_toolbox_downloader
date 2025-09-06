# -*- coding: utf-8 -*-
"""
QGIS KoBoToolbox Data Downloader Plugin
"""

from .kobo_api import KoBoDownloader
from .kobo_worker import KoBoWorker
from .kobo_dialog import KoBoToolboxDialog
import os
import json
import requests
from datetime import datetime
import webbrowser

from qgis.PyQt.QtCore import QSettings, QTranslator, QCoreApplication, QThread, pyqtSignal, QVariant
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import (QAction, QDialog, QVBoxLayout, QHBoxLayout, 
                                 QLineEdit, QLabel, QPushButton, QTextEdit, 
                                 QComboBox, QProgressBar, QMessageBox, QCheckBox,
                                 QDateEdit, QGroupBox, QFormLayout, QTableWidget,
                                 QTableWidgetItem, QHeaderView, QFileDialog,
                                 QTabWidget, QWidget)
from qgis.core import (QgsProject, QgsVectorLayer, QgsFeature, QgsGeometry, 
                       QgsPointXY, QgsField)
from qgis.utils import iface

# Main Plugin Class
class KoBoToolboxPlugin:
    """QGIS Plugin Implementation."""

    def __init__(self, iface):
        """Constructor."""
        self.iface = iface
        self.plugin_dir = os.path.dirname(__file__)
        
        # Initialize locale
        locale = QSettings().value('locale/userLocale')[0:2]
        locale_path = os.path.join(
            self.plugin_dir,
            'i18n',
            'KoBoToolbox_{}.qm'.format(locale))

        if os.path.exists(locale_path):
            self.translator = QTranslator()
            self.translator.load(locale_path)
            QCoreApplication.installTranslator(self.translator)

        # Declare instance attributes
        self.actions = []
        self.menu = self.tr(u'&KoBoToolbox Downloader')
        self.toolbar = self.iface.addToolBar(u'KoBoToolbox Downloader')
        self.toolbar.setObjectName(u'KoBoToolbox Downloader')

    def tr(self, message):
        """Get the translation for a string using Qt translation API."""
        return QCoreApplication.translate('KoBoToolboxPlugin', message)

    def add_action(self, icon_path, text, callback, enabled_flag=True,
                   add_to_menu=True, add_to_toolbar=True, status_tip=None,
                   whats_this=None, parent=None, iface=None):
        """Add a toolbar icon to the toolbar."""
        
        icon = QIcon(icon_path)
        action = QAction(icon, text, parent)
        if callback.__name__ in ('edit_feature', 'refresh_layer'):
            action.triggered.connect(lambda: callback(iface))
        else:
            action.triggered.connect(callback)
        action.setEnabled(enabled_flag)

        if status_tip is not None:
            action.setStatusTip(status_tip)

        if whats_this is not None:
            action.setWhatsThis(whats_this)

        if add_to_toolbar:
            self.toolbar.addAction(action)

        if add_to_menu:
            self.iface.addPluginToMenu(self.menu, action)

        self.actions.append(action)
        return action

    def initGui(self):
        """Create the menu entries and toolbar icons inside the QGIS GUI."""
        icon_path = os.path.join(self.plugin_dir, 'icon_connect.png')
        self.add_action(
            icon_path,
            text=self.tr(u'KoBoToolbox Downloader'),
            callback=self.run,
            parent=self.iface.mainWindow())

        # Add edit feature button
        icon_path = os.path.join(self.plugin_dir, 'icon_edit.png')
        self.edit_feature_action = self.add_action(
            icon_path,
            text=self.tr(u'Edit Feature'),
            callback=self.edit_feature,
            parent=self.iface.mainWindow(),
            iface=self.iface
        )

        # Add refresh layer button
        icon_path = os.path.join(self.plugin_dir, 'icon_refresh.png')
        self.refresh_layer_action = self.add_action(
            icon_path,  # You might want to use a different icon
            text=self.tr(u'Refresh Layer'),
            callback=self.refresh_layer,
            parent=self.iface.mainWindow(),
            iface=self.iface
        )

    def run(self):
        """Run method that performs all the real work"""
        # Create KoBoDownloader instance (replace with actual values)
        # You might want to store these values in settings
        url = "your_kobo_url"  # Replace with your KoBoToolbox URL
        username = "your_username"  # Replace with your KoBoToolbox username
        password = "your_password"  # Replace with your KoBoToolbox password

        self.downloader = KoBoDownloader(url, username, password)

        # Create and show the dialog
        dlg = KoBoToolboxDialog(self.iface, self.downloader)
        self.kobo_dialog = dlg  # Store the dialog instance
        dlg.show()
        result = dlg.exec_()

    def edit_feature(self, iface):
        """Edit selected feature"""
        layer = iface.activeLayer()
        if layer is None:
            QMessageBox.warning(iface.mainWindow(), "Warning", "Please select a layer")
            return

        selected_features = layer.selectedFeatures()
        if len(selected_features) != 1:
            QMessageBox.warning(iface.mainWindow(), "Warning", "Please select a single feature to edit")
            return

        feature = selected_features[0]
        instance_id = feature.attribute('_id')

        # Get the form_uid from the forms_table
        current_row = self.kobo_dialog.forms_tab.forms_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(iface.mainWindow(), "Warning", "Please select a form in the KoBoToolbox dialog")
            return

        form_uid = self.kobo_dialog.forms_tab.forms_table.item(current_row, 1).text()

        if not instance_id:
            QMessageBox.warning(iface.mainWindow(), "Warning", "Selected feature is missing _id attribute")
            return

        if not form_uid:
            QMessageBox.warning(iface.mainWindow(), "Warning", "Selected feature is missing _id or instance_id attributes")
            return

        try:
            # Access the KoBoDownloader instance through the dialog
            edit_url = self.kobo_dialog.downloader.get_edit_url(form_uid, instance_id)
            webbrowser.open_new_tab(edit_url)
        except Exception as e:
            QMessageBox.critical(iface.mainWindow(), "Error", f"Error getting edit URL: {e}")

    def refresh_layer(self, iface):
        """Refresh the active layer"""
        layer = iface.activeLayer()
        if layer is None:
            QMessageBox.warning(iface.mainWindow(), "Warning", "Please select a layer to refresh")
            return
        try:
            layer = iface.activeLayer()
            if layer:
                QgsProject.instance().removeMapLayer(layer.id())
            self.kobo_dialog.download_data()
            self.kobo_dialog.add_to_map()
            QMessageBox.information(iface.mainWindow(), "Info", "Layer refreshed")
        except Exception as e:
            QMessageBox.critical(iface.mainWindow(), "Error", f"Error refreshing layer: {e}")

    def unload(self):
        """Removes the plugin menu item and icon from QGIS GUI."""
        for action in self.actions:
            self.iface.removePluginMenu(self.tr(u'&KoBoToolbox Downloader'), action)
            self.iface.removeToolBarIcon(action)
        del self.toolbar

