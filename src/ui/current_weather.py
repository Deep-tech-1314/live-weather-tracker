from PyQt6.QtWidgets import QWidget, QLabel, QHBoxLayout, QVBoxLayout, QPushButton
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QFont
import time
from src.services.weather_service import get_weather_condition, format_temp

class CurrentWeather(QWidget):
    unit_toggled = pyqtSignal()
    favorite_toggled = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.weather_data = None
        self.city_name = ""
        self.country = ""
        self.is_fahrenheit = False
        self.is_favorite = False
        
        # Main Layout
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(24, 24, 24, 24)
        self.layout.setSpacing(20)
        
        # 1. Header: Location & Controls
        header_layout = QHBoxLayout()
        
        # Title Location Group
        loc_group = QVBoxLayout()
        loc_group.setSpacing(2)
        self.city_lbl = QLabel("Tokyo", self)
        self.city_lbl.setObjectName("cityLabel")
        
        self.country_lbl = QLabel("Japan", self)
        self.country_lbl.setObjectName("countryLabel")
        
        loc_group.addWidget(self.city_lbl)
        loc_group.addWidget(self.country_lbl)
        header_layout.addLayout(loc_group)
        header_layout.addStretch()
        
        # Controls Group (C/F, Heart)
        controls_group = QHBoxLayout()
        controls_group.setSpacing(8)
        
        self.unit_btn = QPushButton("°F", self)
        self.unit_btn.setObjectName("controlBtn")
        self.unit_btn.setToolTip("Toggle Temperature Unit")
        
        self.fav_btn = QPushButton("♡", self)
        self.fav_btn.setObjectName("favBtn")
        self.fav_btn.setToolTip("Add to Favorites")
        
        controls_group.addWidget(self.unit_btn)
        controls_group.addWidget(self.fav_btn)
        header_layout.addLayout(controls_group)
        self.layout.addLayout(header_layout)
        
        # 2. Main Display: Temp & Big Icon
        display_layout = QHBoxLayout()
        
        # Temp & Condition Labels
        temp_group = QVBoxLayout()
        temp_group.setSpacing(4)
        
        self.temp_lbl = QLabel("24°C", self)
        self.temp_lbl.setObjectName("tempLabel")
        
        self.cond_lbl = QLabel("Partly Cloudy", self)
        self.cond_lbl.setObjectName("condLabel")
        
        self.feels_lbl = QLabel("Feels like 26°C", self)
        self.feels_lbl.setObjectName("feelsLabel")
        
        temp_group.addWidget(self.temp_lbl)
        temp_group.addWidget(self.cond_lbl)
        temp_group.addWidget(self.feels_lbl)
        display_layout.addLayout(temp_group)
        display_layout.addStretch()
        
        # Giant Icon
        self.icon_lbl = QLabel("⛅", self)
        self.icon_lbl.setObjectName("bigIcon")
        display_layout.addWidget(self.icon_lbl)
        self.layout.addLayout(display_layout)
        
        # 3. Footer: Local Time & High/Low extremes
        footer_layout = QHBoxLayout()
        
        self.time_lbl = QLabel("Friday, May 22 • 12:00 AM", self)
        self.time_lbl.setObjectName("footerText")
        
        self.extremes_lbl = QLabel("↑ 28° / ↓ 18°", self)
        self.extremes_lbl.setObjectName("extremesText")
        
        footer_layout.addWidget(self.time_lbl)
        footer_layout.addStretch()
        footer_layout.addWidget(self.extremes_lbl)
        self.layout.addLayout(footer_layout)
        
        # Connect Actions
        self.unit_btn.clicked.connect(self.unit_toggled.emit)
        self.fav_btn.clicked.connect(self.favorite_toggled.emit)
        
        # Local time ticking timer
        self.time_timer = QTimer(self)
        self.time_timer.timeout.connect(self._update_local_time)
        self.time_timer.start(1000)
        
        # Styling Sheet
        self.setStyleSheet("""
            QWidget {
                background: rgba(15, 23, 42, 90);
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 20px;
            }
            QLabel {
                border: none;
                background: transparent;
                font-family: 'Outfit';
            }
            QLabel#cityLabel {
                font-size: 26px;
                font-weight: bold;
                color: white;
            }
            QLabel#countryLabel {
                font-size: 13px;
                color: #94a3b8;
            }
            QLabel#tempLabel {
                font-size: 64px;
                font-weight: bold;
                color: white;
                letter-spacing: -2px;
            }
            QLabel#condLabel {
                font-size: 18px;
                font-weight: 500;
                color: white;
            }
            QLabel#feelsLabel {
                font-size: 12px;
                color: #94a3b8;
            }
            QLabel#bigIcon {
                font-size: 96px;
            }
            QLabel#footerText {
                font-size: 12px;
                color: #94a3b8;
            }
            QLabel#extremesText {
                font-size: 13px;
                font-weight: 500;
                color: white;
            }
            QPushButton#controlBtn {
                background: rgba(255, 255, 255, 0.05);
                border: 1px solid rgba(255, 255, 255, 0.08);
                color: white;
                border-radius: 10px;
                width: 36px;
                height: 36px;
                font-family: 'Outfit';
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton#controlBtn:hover {
                background: rgba(255, 255, 255, 0.12);
            }
            QPushButton#favBtn {
                background: rgba(255, 255, 255, 0.05);
                border: 1px solid rgba(255, 255, 255, 0.08);
                color: white;
                border-radius: 10px;
                width: 36px;
                height: 36px;
                font-size: 18px;
            }
            QPushButton#favBtn:hover {
                background: rgba(255, 255, 255, 0.12);
            }
            QPushButton#favBtn[active="true"] {
                background: rgba(255, 71, 87, 0.15);
                border-color: rgba(255, 71, 87, 0.35);
                color: #ff4757;
            }
        """)

    def set_data(self, data: dict, city_name: str, country: str, is_fahrenheit: bool, is_favorite: bool):
        self.weather_data = data
        self.city_name = city_name
        self.country = country
        self.is_fahrenheit = is_fahrenheit
        self.is_favorite = is_favorite
        
        current = data['current']
        condition = get_weather_condition(current['weather_code'], current['is_day'])
        
        # Populate text
        self.city_lbl.setText(city_name)
        self.country_lbl.setText(country)
        self.cond_lbl.setText(condition['label'])
        self.icon_lbl.setText(condition['icon'])
        
        # Temperatures
        self.temp_lbl.setText(format_temp(current['temperature'], is_fahrenheit))
        feels_str = format_temp(current['apparent_temperature'], is_fahrenheit)
        self.feels_lbl.setText(f"Feels like {feels_str}")
        
        # Extremes
        today_idx = 30
        max_str = format_temp(data['daily']['temp_max'][today_idx], is_fahrenheit)
        min_str = format_temp(data['daily']['temp_min'][today_idx], is_fahrenheit)
        self.extremes_lbl.setText(f"↑ {max_str} • ↓ {min_str}")
        
        # Favorites button check status
        self.fav_btn.setProperty("active", "true" if is_favorite else "false")
        self.fav_btn.setText("♥" if is_favorite else "♡")
        self.fav_btn.style().unpolish(self.fav_btn)
        self.fav_btn.style().polish(self.fav_btn)
        
        # Unit Button label (shows target option)
        self.unit_btn.setText("°C" if is_fahrenheit else "°F")
        
        self._update_local_time()

    def _update_local_time(self):
        if not self.weather_data:
            return
            
        try:
            # We can use simple local system time or map timezone relative offsets
            # For simplicity, since the timezone string is provided (e.g. "Asia/Tokyo"),
            # standard format displays correctly.
            t_struct = time.strptime(self.weather_data['current']['time'], "%Y-%m-%dT%H:%M")
            date_str = time.strftime("%A, %b %d", t_struct)
            
            # Simple clock tick updates
            cur_time = time.strftime("%I:%M %p")
            self.time_lbl.setText(f"{date_str} • {cur_time}")
        except Exception:
            self.time_lbl.setText(time.strftime("%A, %b %d • %I:%M %p"))
