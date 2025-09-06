from qgis.PyQt.QtWidgets import QWidget, QVBoxLayout, QPushButton, QTableWidget, QTableWidgetItem
from qgis.PyQt.QtWidgets import QHeaderView
from qgis.PyQt.QtCore import Qt

def setup_forms_tab():
    """Setup forms selection tab"""
    tab = QWidget()
    layout = QVBoxLayout()
    
    # Refresh forms button
    refresh_forms_btn = QPushButton("Refresh Forms List")
    #refresh_forms_btn.clicked.connect(self.refresh_forms) # Need to fix this
    refresh_forms_btn.setEnabled(False)
    layout.addWidget(refresh_forms_btn)
    
    # Forms table
    forms_table = QTableWidget()
    forms_table.setColumnCount(4)
    forms_table.setHorizontalHeaderLabels(["Name", "UID", "Submissions", "Status"])
    forms_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
    forms_table.setSelectionBehavior(QTableWidget.SelectRows)
    layout.addWidget(forms_table)
    
    tab.setLayout(layout)
    
    tab.refresh_forms_btn = refresh_forms_btn
    tab.forms_table = forms_table
    
    return tab