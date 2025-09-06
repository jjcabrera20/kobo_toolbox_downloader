from qgis.PyQt.QtWidgets import QWidget, QVBoxLayout, QGroupBox, QFormLayout, QLineEdit, QPushButton, QMessageBox
from .kobo_api import KoBoDownloader

def setup_connection_tab():
    """Setup connection configuration tab"""
    tab = QWidget()
    layout = QVBoxLayout()
    
    # Connection settings group
    conn_group = QGroupBox("Connection Settings")
    form_layout = QFormLayout()
    
    url_edit = QLineEdit("https://kobo.unhcr.org/")
    username_edit = QLineEdit("")
    password_edit = QLineEdit("")
    password_edit.setEchoMode(QLineEdit.Password)
    
    form_layout.addRow("KoBo URL:", url_edit)
    form_layout.addRow("Username:", username_edit)
    form_layout.addRow("Password:", password_edit)
    
    conn_group.setLayout(form_layout)
    layout.addWidget(conn_group)
    
    # Test connection button
    test_btn = QPushButton("Test Connection")
    layout.addWidget(test_btn)
    
    layout.addStretch()
    tab.setLayout(layout)
    
    tab.url_edit = url_edit
    tab.username_edit = username_edit
    tab.password_edit = password_edit
    tab.test_btn = test_btn
    
    return tab