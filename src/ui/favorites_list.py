from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QScrollArea)
from PyQt6.QtCore import Qt, pyqtSignal, QThread
from src.services.weather_service import fetch_weather_data, get_weather_condition, format_temp


class FavoriteItemFetchWorker(QThread):
    data_fetched = pyqtSignal(dict, dict)

    def __init__(self, city_dict: dict):
        super().__init__()
        self.city_dict = city_dict

    def run(self):
        try:
            data = fetch_weather_data(self.city_dict['lat'], self.city_dict['lon'])
            self.data_fetched.emit(data, self.city_dict)
        except Exception as e:
            print(f"Error fetching favorite weather: {e}")


class FavoriteItemWidget(QWidget):
    clicked = pyqtSignal(dict)
    removed = pyqtSignal(dict)

    def __init__(self, city_dict: dict, is_fahrenheit: bool, parent=None):
        super().__init__(parent)
        self.city_dict = city_dict
        self.is_fahrenheit = is_fahrenheit
        self._worker = None

        self.setFixedHeight(56)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 6, 10, 6)
        layout.setSpacing(6)

        # Left: city + country
        left = QVBoxLayout()
        left.setSpacing(1)

        self.city_lbl = QLabel(city_dict['name'], self)
        self.city_lbl.setStyleSheet(
            "font-family:'Outfit';font-size:13px;font-weight:600;"
            "color:white;background:transparent;border:none;"
        )

        self.country_lbl = QLabel(city_dict.get('country', ''), self)
        self.country_lbl.setStyleSheet(
            "font-family:'Outfit';font-size:9px;color:#64748b;"
            "background:transparent;border:none;"
        )

        left.addWidget(self.city_lbl)
        left.addWidget(self.country_lbl)
        layout.addLayout(left)
        layout.addStretch()

        # Right: icon + temp + remove
        self.icon_lbl = QLabel("⏳", self)
        self.icon_lbl.setStyleSheet("font-size:18px;background:transparent;border:none;")
        self.icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.temp_lbl = QLabel("--°", self)
        self.temp_lbl.setStyleSheet(
            "font-family:'Outfit';font-size:15px;font-weight:bold;"
            "color:white;background:transparent;border:none;"
        )
        self.temp_lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        self.remove_btn = QPushButton("×", self)
        self.remove_btn.setFixedSize(20, 20)
        self.remove_btn.setStyleSheet(
            "QPushButton{background:transparent;border:none;color:#475569;"
            "font-size:14px;font-weight:bold;}"
            "QPushButton:hover{color:#ef4444;}"
        )
        self.remove_btn.clicked.connect(lambda: self.removed.emit(self.city_dict))

        layout.addWidget(self.icon_lbl)
        layout.addWidget(self.temp_lbl)
        layout.addWidget(self.remove_btn)

        self.setStyleSheet("""
            FavoriteItemWidget {
                background: rgba(255, 255, 255, 0.02);
                border: 1px solid rgba(255, 255, 255, 0.04);
                border-radius: 10px;
            }
            FavoriteItemWidget:hover {
                background: rgba(255, 255, 255, 0.06);
                border-color: rgba(56, 189, 248, 0.15);
            }
        """)

        # Fetch weather data
        self._worker = FavoriteItemFetchWorker(city_dict)
        self._worker.data_fetched.connect(self._on_data)
        self._worker.start()

    def _on_data(self, data, city_dict):
        current = data['current']
        cond = get_weather_condition(current['weather_code'], current['is_day'])
        self.icon_lbl.setText(cond['icon'])
        temp_val = format_temp(current['temperature'], self.is_fahrenheit)
        self.temp_lbl.setText(temp_val.replace('C', '').replace('F', ''))

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            child = self.childAt(event.position().toPoint())
            if child != self.remove_btn:
                self.clicked.emit(self.city_dict)


class FavoritesList(QWidget):
    """
    Sidebar section holding saved favorite cities in a scrollable container.
    """
    city_selected = pyqtSignal(dict)
    favorite_removed = pyqtSignal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.favorites = []
        self.is_fahrenheit = False

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        # Header
        header = QHBoxLayout()
        header.setContentsMargins(4, 6, 4, 2)
        title = QLabel("♥  SAVED LOCATIONS", self)
        title.setStyleSheet(
            "font-family:'Outfit';font-size:11px;font-weight:600;"
            "color:#64748b;letter-spacing:0.5px;"
        )
        header.addWidget(title)
        header.addStretch()
        layout.addLayout(header)

        # Scrollable favorites area
        self._scroll = QScrollArea(self)
        self._scroll.setWidgetResizable(True)
        self._scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self._scroll.setStyleSheet("""
            QScrollArea {
                background: transparent;
                border: none;
            }
            QWidget#favInner {
                background: transparent;
            }
            QScrollBar:vertical {
                border: none;
                background: rgba(255,255,255,0.01);
                width: 4px;
                border-radius: 2px;
            }
            QScrollBar::handle:vertical {
                background: rgba(255,255,255,0.08);
                border-radius: 2px;
                min-height: 30px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                border: none;
                background: none;
            }
        """)

        self._inner = QWidget()
        self._inner.setObjectName("favInner")
        self._inner_layout = QVBoxLayout(self._inner)
        self._inner_layout.setContentsMargins(0, 0, 0, 0)
        self._inner_layout.setSpacing(4)
        self._inner_layout.addStretch()

        self._scroll.setWidget(self._inner)
        layout.addWidget(self._scroll)

    def set_favorites(self, favorites: list, is_fahrenheit: bool):
        self.favorites = favorites
        self.is_fahrenheit = is_fahrenheit
        self._refresh()

    def _refresh(self):
        # Clear
        while self._inner_layout.count():
            item = self._inner_layout.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()

        for fav in self.favorites:
            card = FavoriteItemWidget(fav, self.is_fahrenheit, self._inner)
            card.clicked.connect(self.city_selected.emit)
            card.removed.connect(self.favorite_removed.emit)
            self._inner_layout.addWidget(card)

        self._inner_layout.addStretch()
