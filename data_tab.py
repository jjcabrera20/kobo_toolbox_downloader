from qgis.PyQt.QtWidgets import QWidget, QVBoxLayout, QGroupBox, QFormLayout, QDateEdit, QCheckBox, QHBoxLayout, QPushButton, QTextEdit
from qgis.PyQt.QtCore import QDate

def setup_data_tab():
    """Setup data download and visualization tab"""
    tab = QWidget()
    layout = QVBoxLayout()
    
    # Download options
    options_group = QGroupBox("Download Options")
    options_layout = QFormLayout()
    
    start_date = QDateEdit()
    end_date = QDateEdit()
    use_date_filter = QCheckBox("Use date filter")
    
    options_layout.addRow("Use Date Filter:", use_date_filter)
    options_layout.addRow("Start Date:", start_date)
    options_layout.addRow("End Date:", end_date)
    
    options_group.setLayout(options_layout)
    layout.addWidget(options_group)
    
    # Buttons
    buttons_layout = QHBoxLayout()
    
    download_btn = QPushButton("Download Data")
    #download_btn.clicked.connect(self.download_data) # Need to fix this
    download_btn.setEnabled(False)
    
    save_json_btn = QPushButton("Save as JSON")
    #save_json_btn.clicked.connect(self.save_json) # Need to fix this
    save_json_btn.setEnabled(False)
    
    add_to_map_btn = QPushButton("Add to Map")
    #add_to_map_btn.clicked.connect(self.add_to_map) # Need to fix this
    add_to_map_btn.setEnabled(False)
    
    buttons_layout.addWidget(download_btn)
    buttons_layout.addWidget(save_json_btn)
    buttons_layout.addWidget(add_to_map_btn)
    
    layout.addLayout(buttons_layout)
    
    # Data preview
    data_preview = QTextEdit()
    data_preview.setReadOnly(True)
    layout.addWidget(data_preview)
    
    tab.setLayout(layout)
    
    tab.start_date = start_date
    tab.end_date = end_date
    tab.use_date_filter = use_date_filter
    tab.download_btn = download_btn
    tab.save_json_btn = save_json_btn
    tab.add_to_map_btn = add_to_map_btn
    tab.data_preview = data_preview
    
    return tab