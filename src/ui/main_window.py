from PyQt6.QtWidgets import (QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
                             QScrollArea, QLabel, QMessageBox, QFrame, QStackedLayout)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QIcon, QFont, QColor

from src.utils.config import load_config, save_config
from src.services.weather_service import fetch_weather_data
from src.services.location_service import get_ip_location

from src.ui.background import WeatherBackground
from src.ui.search_bar import SearchBar
from src.ui.current_weather import CurrentWeather
from src.ui.hourly_forecast import HourlyForecast
from src.ui.metrics_grid import MetricsGrid
from src.ui.daily_forecast import DailyForecast
from src.ui.historical_chart import HistoricalWidget
from src.ui.favorites_list import FavoritesList
from src.ui.map_search import MapSearchWidget

class WeatherFetchWorker(QThread):
    """
    Background worker to load weather data for the selected city.
    """
    success = pyqtSignal(dict, dict)  # (weather_data, city_dict)
    failure = pyqtSignal(str)

    def __init__(self, city_dict: dict):
        super().__init__()
        self.city_dict = city_dict

    def run(self):
        try:
            data = fetch_weather_data(self.city_dict['lat'], self.city_dict['lon'])
            self.success.emit(data, self.city_dict)
        except Exception as e:
            self.failure.emit(str(e))


class MainWindow(QMainWindow):
    """
    Main Application Window coordinating all modular panels and visual layouts.
    
    ARCHITECTURE FIX: The background and content are now in separate layers
    using a QStackedLayout in fill mode. The background sits at index 0
    and the transparent content overlay sits at index 1.
    This prevents the animation timer from triggering repaint cascades
    on every child widget, which was causing crashes on scroll.
    """
    def __init__(self):
        super().__init__()

        # Load user configuration
        self.config = load_config()
        self.active_city = self.config.get('active_city')
        self.is_fahrenheit = self.config.get('is_fahrenheit', False)

        # Keep references to background workers to prevent GC
        self._active_workers = []

        # Window setup
        self.setWindowTitle("SkyGlow - Premium Live Weather Tracker")
        self.setMinimumSize(1100, 720)
        self.resize(1180, 780)

        # ── Layer Architecture ──
        # Root widget with stacked layout so background and content don't
        # interfere with each other's paint cycles.
        root = QWidget(self)
        self.setCentralWidget(root)

        stack = QStackedLayout(root)
        stack.setStackingMode(QStackedLayout.StackingMode.StackAll)

        # Layer 0: Animated weather background (bottom)
        self.background = WeatherBackground()
        stack.addWidget(self.background)

        # Layer 1: Transparent content overlay (top)
        self.content_layer = QWidget()
        self.content_layer.setStyleSheet("background: transparent;")
        self.content_layer.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        stack.addWidget(self.content_layer)

        # Content is on top
        stack.setCurrentWidget(self.content_layer)

        # Main Horizontal layout on the content layer
        self.main_layout = QHBoxLayout(self.content_layer)
        self.main_layout.setContentsMargins(18, 18, 18, 18)
        self.main_layout.setSpacing(16)

        # Initialize UI Layouts
        self._init_sidebar()
        self._init_dashboard()

        # Connect internal actions and cross-widget signals
        self._connect_signals()

        # Initial weather load
        self.load_active_city()

    def _init_sidebar(self):
        """
        Creates glass sidebar holding Logo, SearchBar, and FavoritesList.
        """
        self.sidebar = QFrame(self)
        self.sidebar.setObjectName("sidebarFrame")
        self.sidebar.setFixedWidth(310)

        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(16, 16, 16, 16)
        sidebar_layout.setSpacing(16)

        # App Premium Logo
        logo_layout = QHBoxLayout()
        logo_lbl = QLabel("✨  SkyGlow", self)
        logo_lbl.setObjectName("appLogo")
        logo_layout.addWidget(logo_lbl)
        logo_layout.addStretch()
        sidebar_layout.addLayout(logo_layout)

        # Search Autocomplete
        self.search_bar = SearchBar(self)
        sidebar_layout.addWidget(self.search_bar)

        # Saved Favorites
        self.favorites_list = FavoritesList(self)
        self.favorites_list.set_favorites(self.config.get('favorites', []), self.is_fahrenheit)
        sidebar_layout.addWidget(self.favorites_list)

        self.main_layout.addWidget(self.sidebar)

        # Apply premium Sidebar styling in QSS style
        self.sidebar.setStyleSheet("""
            QFrame#sidebarFrame {
                background: rgba(15, 23, 42, 100);
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 24px;
            }
            QLabel#appLogo {
                font-family: 'Outfit';
                font-size: 20px;
                font-weight: 800;
                color: white;
                background: transparent;
                border: none;
            }
        """)

    def _init_dashboard(self):
        """
        Creates vertical scrolling area housing central showcases, metrics, and charts.
        """
        # Outer Scroll Container
        self.scroll_area = QScrollArea(self)
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.scroll_area.setObjectName("dashboardScroll")

        # Dashboard Wrapper Widget
        self.dashboard_container = QWidget()
        self.dashboard_container.setObjectName("dashboardContainer")

        dashboard_layout = QVBoxLayout(self.dashboard_container)
        dashboard_layout.setContentsMargins(0, 0, 10, 0)
        dashboard_layout.setSpacing(14)

        # 1. Showcase Current Weather Panel
        self.current_weather = CurrentWeather(self)
        dashboard_layout.addWidget(self.current_weather)

        # 2. Hourly Forecast horizontal strip
        self.hourly_forecast = HourlyForecast(self)
        dashboard_layout.addWidget(self.hourly_forecast)

        # 3. Mini metrics grid
        self.metrics_grid = MetricsGrid(self)
        dashboard_layout.addWidget(self.metrics_grid)

        # 3.5. Interactive World Map Locator
        self.map_search = MapSearchWidget(self)
        dashboard_layout.addWidget(self.map_search)

        # 4. Extended 10-day Forecast rows card
        self.daily_forecast = DailyForecast(self)
        dashboard_layout.addWidget(self.daily_forecast)

        # 5. Custom painted Historical Area curves
        self.historical_chart = HistoricalWidget(self)
        dashboard_layout.addWidget(self.historical_chart)

        self.scroll_area.setWidget(self.dashboard_container)
        self.main_layout.addWidget(self.scroll_area)

        # Apply Scroll Area QSS transparent overlays
        self.scroll_area.setStyleSheet("""
            QScrollArea#dashboardScroll {
                background: transparent;
                border: none;
            }
            QWidget#dashboardContainer {
                background: transparent;
            }
            QScrollBar:vertical {
                border: none;
                background: rgba(255, 255, 255, 0.01);
                width: 6px;
                border-radius: 3px;
            }
            QScrollBar::handle:vertical {
                background: rgba(255, 255, 255, 0.1);
                border-radius: 3px;
                min-height: 40px;
            }
            QScrollBar::handle:vertical:hover {
                background: rgba(56, 189, 248, 0.4);
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                border: none;
                background: none;
            }
        """)

    def _connect_signals(self):
        """
        Cross-connect signals between components for instant reactive GUI interactions.
        """
        # Search selections
        self.search_bar.city_selected.connect(self.select_city)
        self.search_bar.locating_started.connect(self._show_locating_status)

        # Favorites list selections
        self.favorites_list.city_selected.connect(self.select_city)
        self.favorites_list.favorite_removed.connect(self.remove_favorite)

        # Map coordinate selections
        self.map_search.city_selected.connect(self.select_city)

        # Current Weather actions (Toggles)
        self.current_weather.unit_toggled.connect(self.toggle_temperature_unit)
        self.current_weather.favorite_toggled.connect(self.toggle_favorite_active)

    def load_active_city(self):
        """
        Loads the active city from config, or auto-detects if missing.
        """
        if not self.active_city:
            # Try auto detecting location via IP geocoding in a background thread
            self.statusBar().showMessage("Detecting your location asynchronously...")
            from src.ui.search_bar import IPLocationWorker
            self._startup_ip_worker = IPLocationWorker()
            self._startup_ip_worker.success.connect(self._on_startup_ip_success)
            self._startup_ip_worker.failure.connect(self._on_startup_ip_failure)
            self._startup_ip_worker.start()
        else:
            self.select_city(self.active_city)

    def _on_startup_ip_success(self, city_dict: dict):
        self.active_city = city_dict
        self.config['active_city'] = city_dict
        save_config(self.config)
        self.select_city(city_dict)

    def _on_startup_ip_failure(self, err_msg: str):
        # Default to fallback Tokyo
        self.statusBar().showMessage(f"Location detection failed ({err_msg}). Defaulting to Tokyo.", 5000)
        self.active_city = {
            'name': 'Tokyo',
            'lat': 35.6762,
            'lon': 139.6503,
            'country': 'Japan'
        }
        self.config['active_city'] = self.active_city
        save_config(self.config)
        self.select_city(self.active_city)

    def select_city(self, city_dict: dict):
        """
        Sets the active city and starts background data fetching worker thread.
        """
        self.active_city = city_dict
        self.config['active_city'] = city_dict
        save_config(self.config)

        # Show loading indicator
        self.statusBar().showMessage(f"Fetching weather for {city_dict['name']}...")

        # Spin up Background Fetch QThread
        worker = WeatherFetchWorker(city_dict)
        worker.success.connect(self._on_weather_fetch_success)
        worker.failure.connect(self._on_weather_fetch_failure)
        # prevent GC by keeping reference
        self._active_workers.append(worker)
        worker.finished.connect(lambda w=worker: self._cleanup_worker(w))
        worker.start()

    def _cleanup_worker(self, worker):
        """Remove finished worker from the active list."""
        try:
            self._active_workers.remove(worker)
        except ValueError:
            pass

    def _on_weather_fetch_success(self, weather_data: dict, city_dict: dict):
        self.statusBar().showMessage(f"Weather for {city_dict['name']} loaded successfully.", 3000)

        # 1. Update live animated background state
        current = weather_data['current']
        self.background.set_weather(current['weather_code'], current['is_day'])

        # 2. Check favorite state
        is_fav = any(
            abs(f['lat'] - city_dict['lat']) < 0.05 and abs(f['lon'] - city_dict['lon']) < 0.05
            for f in self.config.get('favorites', [])
        )

        # 3. Populate widgets
        self.current_weather.set_data(
            data=weather_data,
            city_name=city_dict['name'],
            country=city_dict.get('country', ''),
            is_fahrenheit=self.is_fahrenheit,
            is_favorite=is_fav
        )

        self.hourly_forecast.set_data(weather_data, self.is_fahrenheit)
        self.metrics_grid.set_data(weather_data, self.is_fahrenheit)
        self.daily_forecast.set_data(weather_data, self.is_fahrenheit)
        self.historical_chart.set_data(weather_data, self.is_fahrenheit)

        # 4. Synchronize world map crosshairs pin focus & weather HUD
        self.map_search.set_active_coordinates(city_dict['lat'], city_dict['lon'])
        self.map_search.update_weather_hud(
            city_name=city_dict['name'],
            country=city_dict.get('country', ''),
            temp=current['temperature'],
            weather_code=current['weather_code'],
            is_fahrenheit=self.is_fahrenheit
        )

    def _on_weather_fetch_failure(self, error_msg: str):
        self.statusBar().showMessage("Failed to fetch weather data.", 5000)
        QMessageBox.critical(self, "Data Error", f"Failed to retrieve weather records:\n{error_msg}")

    def toggle_temperature_unit(self):
        """
        Toggles C/F preferences, saves selection, and refreshes all panels.
        """
        self.is_fahrenheit = not self.is_fahrenheit
        self.config['is_fahrenheit'] = self.is_fahrenheit
        save_config(self.config)

        # Force refresh favorites list chips unit values
        self.favorites_list.set_favorites(self.config.get('favorites', []), self.is_fahrenheit)

        # Re-trigger weather paint loads
        if self.current_weather.weather_data:
            self._on_weather_fetch_success(self.current_weather.weather_data, self.active_city)

    def toggle_favorite_active(self):
        """
        Adds or removes the active city from favorites list and saves/refreshes list.
        """
        favs = self.config.get('favorites', [])

        # Search index
        existing_idx = None
        for i, f in enumerate(favs):
            if abs(f['lat'] - self.active_city['lat']) < 0.05 and abs(f['lon'] - self.active_city['lon']) < 0.05:
                existing_idx = i
                break

        if existing_idx is not None:
            # Remove from favorites
            favs.pop(existing_idx)
            is_fav = False
        else:
            # Add to favorites
            favs.append(self.active_city)
            is_fav = True

        self.config['favorites'] = favs
        save_config(self.config)

        # Refresh sidebar
        self.favorites_list.set_favorites(favs, self.is_fahrenheit)

        # Recheck toggle button
        if self.current_weather.weather_data:
            self.current_weather.set_data(
                data=self.current_weather.weather_data,
                city_name=self.active_city['name'],
                country=self.active_city.get('country', ''),
                is_fahrenheit=self.is_fahrenheit,
                is_favorite=is_fav
            )

    def remove_favorite(self, city_dict: dict):
        """
        Removes a city from favorites when clicking 'x' delete button on its card chip.
        """
        favs = self.config.get('favorites', [])

        # Filter matching coordinates
        favs = [
            f for f in favs
            if not (abs(f['lat'] - city_dict['lat']) < 0.05 and abs(f['lon'] - city_dict['lon']) < 0.05)
        ]

        self.config['favorites'] = favs
        save_config(self.config)

        # Refresh sidebar favorites list
        self.favorites_list.set_favorites(favs, self.is_fahrenheit)

        # Also sync current display if active city was removed
        if abs(self.active_city['lat'] - city_dict['lat']) < 0.05 and abs(self.active_city['lon'] - city_dict['lon']) < 0.05:
            if self.current_weather.weather_data:
                self.current_weather.set_data(
                    data=self.current_weather.weather_data,
                    city_name=self.active_city['name'],
                    country=self.active_city.get('country', ''),
                    is_fahrenheit=self.is_fahrenheit,
                    is_favorite=False
                )

    def _show_locating_status(self):
        self.statusBar().showMessage("Locating your city via IP address...", 4000)
