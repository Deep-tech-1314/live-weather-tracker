from PyQt6.QtWidgets import QWidget, QLineEdit, QHBoxLayout, QPushButton, QListWidget, QListWidgetItem
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QPoint, QThread
from PyQt6.QtGui import QIcon, QAction
from src.services.location_service import search_cities, get_city_name_from_coords, get_ip_location

class SuggestionsList(QListWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.Popup | Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setObjectName("suggestionsPopup")
        
        self.setStyleSheet("""
            QListWidget#suggestionsPopup {
                background: rgba(15, 23, 42, 0.95);
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 12px;
                padding: 4px;
                color: #f8fafc;
                font-family: 'Outfit';
            }
            QListWidget#suggestionsPopup::item {
                padding: 10px 12px;
                border-radius: 8px;
            }
            QListWidget#suggestionsPopup::item:hover {
                background: rgba(255, 255, 255, 0.08);
            }
            QListWidget#suggestionsPopup::item:selected {
                background: rgba(56, 189, 248, 0.15);
                color: #38bdf8;
            }
        """)


class IPLocationWorker(QThread):
    """
    Background worker to auto-detect location via IP geocoding asynchronously.
    """
    success = pyqtSignal(dict)  # Emits resolved city dict: {name, lat, lon, country}
    failure = pyqtSignal(str)
    
    def run(self):
        try:
            loc = get_ip_location()
            self.success.emit(loc)
        except Exception as e:
            self.failure.emit(str(e))


class CitySearchWorker(QThread):
    """
    Asynchronous worker thread to perform API geocoding searches in background.
    """
    results_ready = pyqtSignal(list)
    
    def __init__(self, query: str):
        super().__init__()
        self.query = query
        
    def run(self):
        try:
            results = search_cities(self.query)
            self.results_ready.emit(results)
        except Exception as e:
            print(f"Error in CitySearchWorker background thread: {e}")
            self.results_ready.emit([])

class SearchBar(QWidget):
    city_selected = pyqtSignal(dict)  # Emits selected city dict: {name, lat, lon, country}
    locating_started = pyqtSignal()
    locating_finished = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Horizontal Layout
        self.layout = QHBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(8)
        
        # Search Box
        self.search_input = QLineEdit(self)
        self.search_input.setPlaceholderText("Search city or country...")
        self.search_input.setObjectName("searchInput")
        self.layout.addWidget(self.search_input)
        
        # Locate Button
        self.locate_btn = QPushButton("📍", self)
        self.locate_btn.setObjectName("locateBtn")
        self.locate_btn.setToolTip("Auto-detect current city")
        self.layout.addWidget(self.locate_btn)
        
        # Suggestions Dropdown list
        self.popup = SuggestionsList()
        self.suggestions_data = []
        self.search_worker = None
        self.ip_worker = None
        
        # Debounce Timer
        self.debounce_timer = QTimer(self)
        self.debounce_timer.setSingleShot(True)
        self.debounce_timer.timeout.connect(self._trigger_search)
        
        # Connect Signals
        self.search_input.textChanged.connect(self._on_text_changed)
        self.popup.itemClicked.connect(self._on_item_clicked)
        self.locate_btn.clicked.connect(self.detect_location)
        
        # Event filter to position the popup correctly when resizing/moving
        self.search_input.installEventFilter(self)
        
        # Styling
        self.setStyleSheet("""
            QLineEdit#searchInput {
                background: rgba(15, 23, 42, 0.6);
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 12px;
                padding: 10px 14px;
                color: white;
                font-family: 'Outfit';
                font-size: 14px;
            }
            QLineEdit#searchInput:focus {
                border-color: rgba(56, 189, 248, 0.5);
                background: rgba(15, 23, 42, 0.8);
            }
            QPushButton#locateBtn {
                background: rgba(56, 189, 248, 0.1);
                border: 1px solid rgba(56, 189, 248, 0.25);
                border-radius: 12px;
                color: #38bdf8;
                font-size: 16px;
                width: 40px;
                height: 40px;
            }
            QPushButton#locateBtn:hover {
                background: rgba(56, 189, 248, 0.2);
            }
        """)
 
    def _on_text_changed(self, text: str):
        self.debounce_timer.stop()
        if len(text.strip()) < 2:
            self.popup.hide()
            return
        self.debounce_timer.start(400)  # 400ms debounce
 
    def _trigger_search(self):
        query = self.search_input.text().strip()
        if len(query) < 2:
            return
            
        # Cleanly stop any existing search worker thread
        if self.search_worker and self.search_worker.isRunning():
            self.search_worker.disconnect()
            self.search_worker.terminate()
            self.search_worker.wait()
            
        # Spawn new asynchronous geocoding thread
        self.search_worker = CitySearchWorker(query)
        self.search_worker.results_ready.connect(self._on_search_results_ready)
        self.search_worker.start()
        
    def _on_search_results_ready(self, results: list):
        if not results:
            self.popup.hide()
            return
            
        self.suggestions_data = results
        self.popup.clear()
        
        for item in results:
            region_str = f"{item['admin1']}, " if item['admin1'] else ""
            label_text = f"📍 {item['name']}, {region_str}{item['country']} ({item['country_code'].upper()})"
            
            list_item = QListWidgetItem(label_text)
            self.popup.addItem(list_item)
            
        # Position and show the suggestions dropdown
        self._position_popup()
 
    def _position_popup(self):
        if not self.popup.count():
            return
            
        # Coordinates mapping to overlay right below the search edit box
        glob_pos = self.search_input.mapToGlobal(QPoint(0, self.search_input.height()))
        self.popup.setGeometry(glob_pos.x(), glob_pos.y() + 4, self.search_input.width(), 200)
        self.popup.show()
        self.popup.raise_()
 
    def _on_item_clicked(self, item: QListWidgetItem):
        idx = self.popup.row(item)
        if idx >= 0 and idx < len(self.suggestions_data):
            selected = self.suggestions_data[idx]
            self.city_selected.emit({
                'name': selected['name'],
                'lat': selected['latitude'],
                'lon': selected['longitude'],
                'country': selected['country']
            })
        self.search_input.clear()
        self.popup.hide()
 
    def detect_location(self):
        self.locating_started.emit()
        
        # Stop any existing ip worker
        if self.ip_worker and self.ip_worker.isRunning():
            self.ip_worker.disconnect()
            self.ip_worker.terminate()
            self.ip_worker.wait()
            
        self.ip_worker = IPLocationWorker()
        self.ip_worker.success.connect(self._on_ip_success)
        self.ip_worker.failure.connect(self._on_ip_failure)
        self.ip_worker.finished.connect(self.locating_finished.emit)
        self.ip_worker.start()

    def _on_ip_success(self, loc: dict):
        self.city_selected.emit(loc)

    def _on_ip_failure(self, err_msg: str):
        from PyQt6.QtWidgets import QMessageBox
        QMessageBox.warning(self, "Location Error", err_msg)

    def eventFilter(self, obj, event) -> bool:
        # Reposition popup if window moves/resizes while popup is visible
        if obj == self.search_input and event.type() in (event.Type.Move, event.Type.Resize):
            if self.popup.isVisible():
                self._position_popup()
        return super().eventFilter(obj, event)

    def closeEvent(self, event):
        self.popup.close()
        super().closeEvent(event)
