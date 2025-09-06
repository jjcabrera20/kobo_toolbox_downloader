from qgis.PyQt.QtWidgets import QDialog, QVBoxLayout, QTabWidget, QProgressBar, QTextEdit, QMessageBox, QFileDialog, QAction
from qgis.PyQt.QtWidgets import QTableWidgetItem
from qgis.core import QgsProject, QgsVectorLayer, QgsFeature, QgsGeometry, QgsPointXY, QgsField
from qgis.utils import iface
from .connection_tab import setup_connection_tab
from .forms_tab import setup_forms_tab
from .data_tab import setup_data_tab
from .kobo_api import KoBoDownloader
from .kobo_worker import KoBoWorker
import webbrowser
from qgis.gui import QgsMapToolEmitPoint
import json

class KoBoToolboxDialog(QDialog):
    def __init__(self, iface, downloader):
        super().__init__()
        self.iface = iface
        self.downloader = downloader
        self.worker = None
        self.current_data = None
        self.current_form_uid = None
        self.setupUi()

    def setupUi(self):
        """Setup the user interface"""
        self.setWindowTitle("KoBoToolbox Data Downloader")
        self.setMinimumSize(800, 600)

        # Create main layout
        main_layout = QVBoxLayout()

        # Create tab widget
        self.tab_widget = QTabWidget()

        # Connection Tab
        self.connection_tab = setup_connection_tab()
        self.tab_widget.addTab(self.connection_tab, "Connection")

        # Forms Tab
        self.forms_tab = setup_forms_tab()
        self.tab_widget.addTab(self.forms_tab, "Forms")

        # Data Tab
        self.data_tab = setup_data_tab()
        self.tab_widget.addTab(self.data_tab, "Data")

        main_layout.addWidget(self.tab_widget)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        main_layout.addWidget(self.progress_bar)

        # Status text
        self.status_text = QTextEdit()
        self.status_text.setMaximumHeight(100)
        self.status_text.setPlainText("Ready to connect to KoBoToolbox...")
        main_layout.addWidget(self.status_text)

        self.setLayout(main_layout)

        # Connect buttons
        self.connection_tab.test_btn.clicked.connect(self.test_connection)
        self.forms_tab.refresh_forms_btn.clicked.connect(self.refresh_forms)
        self.data_tab.download_btn.clicked.connect(self.download_data)
        self.data_tab.save_json_btn.clicked.connect(lambda: self.save_json())
        self.data_tab.add_to_map_btn.clicked.connect(lambda: self.add_to_map())

        

    def test_connection(self):
        """Test connection to KoBo server"""
        if not all([self.connection_tab.url_edit.text(), self.connection_tab.username_edit.text(), self.connection_tab.password_edit.text()]):
            QMessageBox.warning(self, "Warning", "Please fill all connection fields")
            return

        self.downloader = KoBoDownloader(
            self.connection_tab.url_edit.text(),
            self.connection_tab.username_edit.text(),
            self.connection_tab.password_edit.text()
        )

        self.start_worker('test_connection')

    def refresh_forms(self):
        """Refresh forms list"""
        if not self.downloader:
            QMessageBox.warning(self, "Warning", "Please test connection first")
            return

        self.start_worker('get_forms')

    def download_data(self, callback=None, form_uid=None):
        """Download data from selected form"""
        if form_uid is None:
            current_row = self.forms_tab.forms_table.currentRow()
            if current_row < 0:
                QMessageBox.warning(self, "Warning", "Please select a form")
                return
            form_uid = self.forms_tab.forms_table.item(current_row, 1).text()
            self.current_form_uid = form_uid
        else:
            self.current_form_uid = form_uid
        kwargs = {'form_uid': form_uid}
        if self.data_tab.use_date_filter.isChecked():
            kwargs['start_date'] = self.data_tab.start_date.date().toString('yyyy-MM-dd')
            kwargs['end_date'] = self.data_tab.end_date.date().toString('yyyy-MM-dd')

        self.start_worker('get_data', **kwargs)


    def start_worker(self, operation, **kwargs):
        """Start worker thread for API operations"""
        if self.worker is not None and self.worker.isRunning():
            return

        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)

        self.worker = KoBoWorker(operation, self.downloader, **kwargs)
        self.worker.connection_tested.connect(self.on_connection_tested)
        self.worker.forms_ready.connect(self.on_forms_ready)
        self.worker.data_ready.connect(self.on_data_ready)
        self.worker.error.connect(self.on_error)
        self.worker.finished.connect(self.on_worker_finished)
        self.worker.start()

    def on_connection_tested(self, success, message):
        """Handle connection test results"""
        if success:
            self.status_text.append(f"✓ {message}")
            self.forms_tab.refresh_forms_btn.setEnabled(True)
        else:
            self.status_text.append(f"✗ {message}")

    def on_forms_ready(self, forms):
        """Handle forms list data"""
        self.forms_tab.forms_table.setRowCount(len(forms))

        for i, form in enumerate(forms):
            self.forms_tab.forms_table.setItem(i, 0, QTableWidgetItem(form['name']))
            self.forms_tab.forms_table.setItem(i, 1, QTableWidgetItem(form['uid']))
            self.forms_tab.forms_table.setItem(i, 2, QTableWidgetItem(str(form['submission_count'])))
            status = "Active" if form['deployment_active'] else "Inactive"
            self.forms_tab.forms_table.setItem(i, 3, QTableWidgetItem(status))

        self.data_tab.download_btn.setEnabled(True)
        self.status_text.append(f"✓ Loaded {len(forms)} forms")

    def on_data_ready(self, data):
        """Handle downloaded data"""
        self.current_data = data

        # Show preview
        results_count = len(data.get('results', []))
        preview_text = f"Downloaded {{results_count}} submissions\n\n"

        if results_count > 0:
            # Show first record as preview
            first_record = data['results'][0]
            preview_text += "First record preview:\n"
            preview_text += json.dumps(first_record, indent=2)[:1000] + "..."

        self.data_tab.data_preview.setPlainText(preview_text)

        # Enable action buttons
        self.data_tab.save_json_btn.setEnabled(True)
        self.data_tab.add_to_map_btn.setEnabled(True)

        self.status_text.append(f"✓ Downloaded {{results_count}} submissions")


    
    def on_error(self, error_message):
        """Handle worker errors"""
        self.status_text.append(f"✗ Error: {error_message}")
        QMessageBox.critical(self, "Error", error_message)

    def on_worker_finished(self):
        """Handle worker completion"""
        self.progress_bar.setVisible(False)

    def save_json(self):
        """Save current data as JSON file"""
        if not self.current_data:
            return

        filename, _ = QFileDialog.getSaveFileName(
            self, "Save JSON File", "kobo_data.json", "JSON Files (*.json)")

        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(self.current_data, f, indent=2, ensure_ascii=False)
                self.status_text.append(f"✓ Data saved to {filename}")
                QMessageBox.information(self, "Success", f"Data saved to {filename}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to save file: {e}")

    def add_to_map(self):
        """Add data to QGIS map as vector layer"""
        if not self.current_data:
            return

        try:
            # Create memory layer with a unique name
            import time
            layer_name = f"KoBo Data {time.time()}"
            layer = QgsVectorLayer("Point?crs=EPSG:4326", layer_name, "memory")
            provider = layer.dataProvider()

            # Get field names from first record
            if self.current_data.get('results'):
                first_record = self.current_data['results'][0]
                fields = []
                field_mapping = {}  # Map truncated names to original names

                # Add fields based on data structure
                for key, value in first_record.items():
                    if isinstance(value, (str, int, float)) or value is None:
                        from qgis.PyQt.QtCore import QVariant

                        # Create unique field name (max 10 chars for shapefile compatibility)
                        field_name = key[:10]
                        counter = 1
                        original_field_name = field_name

                        # Handle duplicate field names
                        while field_name in field_mapping.values():
                            field_name = f"{{original_field_name[:8]}}{{counter:02d}}"
                            counter += 1

                        field_mapping[field_name] = key  # Map short name to original

                        # Determine field type
                        if isinstance(value, int):
                            field_type = QVariant.Int
                        elif isinstance(value, float):
                            field_type = QVariant.Double
                        else:
                            field_type = QVariant.String

                        fields.append(QgsField(field_name, field_type, len=255))  # Set max length for strings

                provider.addAttributes(fields)
                layer.updateFields()

                # Add features
                features = []
                for record in self.current_data['results']:
                    feature = QgsFeature()

                    # Try to find geometry fields (common KoBo geo fields)
                    geom = None
                    for geo_field in ['_geolocation', 'location', 'gps', '_gps']:
                        if geo_field in record and record[geo_field]:
                            geo_data = record[geo_field]
                            if isinstance(geo_data, list) and len(geo_data) >= 2:
                                try:
                                    lat, lon = float(geo_data[0]), float(geo_data[1])
                                    geom = QgsGeometry.fromPointXY(QgsPointXY(lon, lat))
                                    break
                                except (ValueError, TypeError) as e:
                                    print(f"Error parsing list geo data: {e}")
                                    continue
                            elif isinstance(geo_data, str) and geo_data.strip():
                                try:
                                    coords = geo_data.strip().split()
                                    if len(coords) >= 2:
                                        lat, lon = float(coords[0]), float(coords[1])
                                        geom = QgsGeometry.fromPointXY(QgsPointXY(lon, lat))
                                        break
                                except (ValueError, IndexError) as e:
                                    print(f"Error parsing string geo data: {e}")
                                    continue

                    if geom and geom.isGeosValid():  # Check if geometry is valid
                        feature.setGeometry(geom)

                        # Set attributes
                        attrs = []
                        for field in layer.fields():
                            short_field_name = field.name()
                            original_field_name = field_mapping.get(short_field_name, short_field_name)
                            value = record.get(original_field_name)

                            if value is None:
                                attrs.append(None)
                            elif isinstance(value, (dict, list)):
                                # Convert complex types to JSON string
                                attrs.append(json.dumps(value, ensure_ascii=False)[:254])  # Limit length
                            else:
                                # Handle string values properly
                                str_value = str(value)
                                # Limit string length to prevent issues
                                attrs.append(str_value[:254] if len(str_value) > 254 else str_value)

                        feature.setAttributes(attrs)
                        features.append(feature)
                    else:
                        print(f"Skipping record with invalid or missing geometry: {record}")

                if features:
                    provider.addFeatures(features)
                    layer.updateExtents()
                    # Add layer to project
                    QgsProject.instance().addMapLayer(layer)
                    iface.zoomToActiveLayer()
                    self.status_text.append(f"✓ Added {len(features)} features to map")
                    QMessageBox.information(self, "Success", f"Added {len(features)} features to map")
                else:
                    QMessageBox.warning(self, "Warning", "No valid features with geometry found")

            else:
                QMessageBox.warning(self, "Warning", "No data to add to map")

        except Exception as e:
            import traceback
            error_msg = f"Failed to add data to map: {e}"
            print(f"Full error: {traceback.format_exc()}")
            QMessageBox.critical(self, "Error", error_msg)
            self.status_text.append(f"✗ Error adding to map: {e}")