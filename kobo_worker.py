from qgis.PyQt.QtCore import QThread, pyqtSignal

# Worker Thread for API calls
class KoBoWorker(QThread):
    finished = pyqtSignal()
    error = pyqtSignal(str)
    progress = pyqtSignal(int)
    data_ready = pyqtSignal(object)
    forms_ready = pyqtSignal(list)
    connection_tested = pyqtSignal(bool, str)
    
    def __init__(self, operation, downloader, **kwargs):
        super().__init__()
        self.operation = operation
        self.downloader = downloader
        self.kwargs = kwargs
        self.kwargs = kwargs
        self.callback = kwargs.pop('callback', None)

    def run(self):
        try:
            if self.operation == 'test_connection':
                success, message = self.downloader.test_connection()
                self.connection_tested.emit(success, message)

            elif self.operation == 'get_forms':
                forms = self.downloader.get_forms_list()
                self.forms_ready.emit(list(forms))

            elif self.operation == 'get_data':
                data = self.downloader.get_form_data(**self.kwargs)
                self.data_ready.emit(data)

        except Exception as e:
            self.error.emit(str(e))
        finally:
            self.finished.emit()