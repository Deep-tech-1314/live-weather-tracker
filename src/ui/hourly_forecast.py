from PyQt6.QtWidgets import QWidget, QScrollArea, QHBoxLayout, QLabel, QVBoxLayout
from PyQt6.QtCore import Qt
from src.services.weather_service import get_weather_condition, format_temp
import time

class HourlyItem(QWidget):
    """
    An individual hourly forecast item block.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(10, 12, 10, 12)
        self.layout.setSpacing(6)
        self.layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.time_lbl = QLabel("12 PM", self)
        self.time_lbl.setObjectName("hourTime")
        self.time_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.icon_lbl = QLabel("☀️", self)
        self.icon_lbl.setObjectName("hourIcon")
        self.icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.temp_lbl = QLabel("22°", self)
        self.temp_lbl.setObjectName("hourTemp")
        self.temp_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.precip_lbl = QLabel("", self)
        self.precip_lbl.setObjectName("hourPrecip")
        self.precip_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.layout.addWidget(self.time_lbl)
        self.layout.addWidget(self.icon_lbl)
        self.layout.addWidget(self.temp_lbl)
        self.layout.addWidget(self.precip_lbl)
        
        self.setFixedWidth(70)
        
        self.setStyleSheet("""
            HourlyItem {
                background: rgba(255, 255, 255, 0.03);
                border: 1px solid rgba(255, 255, 255, 0.05);
                border-radius: 12px;
            }
            HourlyItem:hover {
                background: rgba(255, 255, 255, 0.08);
                border-color: rgba(56, 189, 248, 0.2);
            }
            QLabel {
                background: transparent;
                border: none;
                font-family: 'Outfit';
            }
            QLabel#hourTime {
                font-size: 11px;
                color: #94a3b8;
                font-weight: 500;
            }
            QLabel#hourIcon {
                font-size: 22px;
            }
            QLabel#hourTemp {
                font-size: 14px;
                font-weight: bold;
                color: white;
            }
            QLabel#hourPrecip {
                font-size: 9px;
                font-weight: bold;
                color: #38bdf8;
            }
        """)

    def set_data(self, time_str: str, temp: float, code: int, precip_prob: int, is_day: bool, is_now: bool, is_fahrenheit: bool):
        # Format Time
        try:
            t_struct = time.strptime(time_str, "%Y-%m-%dT%H:%M")
            if is_now:
                self.time_lbl.setText("Now")
            else:
                self.time_lbl.setText(time.strftime("%I %p", t_struct).lstrip('0'))
        except Exception:
            self.time_lbl.setText(time_str)
            
        # Format Icon
        cond = get_weather_condition(code, is_day)
        self.icon_lbl.setText(cond['icon'])
        
        # Format Temp
        self.temp_lbl.setText(format_temp(temp, is_fahrenheit).replace('C', '').replace('F', ''))
        
        # Format Precip probability
        if precip_prob > 0:
            self.precip_lbl.setText(f"💧{precip_prob}%")
        else:
            self.precip_lbl.setText("")
            
        # Highlight if it is the current active hour
        if is_now:
            self.setStyleSheet("""
                HourlyItem {
                    background: rgba(56, 189, 248, 0.15);
                    border: 1px solid rgba(56, 189, 248, 0.35);
                    border-radius: 12px;
                }
                QLabel {
                    background: transparent;
                    border: none;
                    font-family: 'Outfit';
                }
                QLabel#hourTime {
                    font-size: 11px;
                    color: #38bdf8;
                    font-weight: bold;
                }
                QLabel#hourIcon {
                    font-size: 22px;
                }
                QLabel#hourTemp {
                    font-size: 14px;
                    font-weight: bold;
                    color: white;
                }
                QLabel#hourPrecip {
                    font-size: 9px;
                    font-weight: bold;
                    color: #38bdf8;
                }
            """)


class HourlyForecast(QWidget):
    """
    Horizontal scroll area housing 24 hours of forecast items.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Layout holds the ScrollArea
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)
        
        # Scroll Area
        self.scroll_area = QScrollArea(self)
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll_area.setObjectName("hourlyScroll")
        
        # Inner Container
        self.inner_widget = QWidget()
        self.inner_widget.setObjectName("hourlyInner")
        self.inner_layout = QHBoxLayout(self.inner_widget)
        self.inner_layout.setContentsMargins(12, 10, 12, 10)
        self.inner_layout.setSpacing(8)
        
        self.scroll_area.setWidget(self.inner_widget)
        self.main_layout.addWidget(self.scroll_area)
        
        self.setStyleSheet("""
            QScrollArea#hourlyScroll {
                background: rgba(15, 23, 42, 90);
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 16px;
            }
            QWidget#hourlyInner {
                background: transparent;
            }
            QScrollBar:horizontal {
                border: none;
                background: rgba(255, 255, 255, 0.02);
                height: 6px;
                margin: 0px 12px;
                border-radius: 3px;
            }
            QScrollBar::handle:horizontal {
                background: rgba(255, 255, 255, 0.12);
                min-width: 30px;
                border-radius: 3px;
            }
            QScrollBar::handle:horizontal:hover {
                background: rgba(56, 189, 248, 0.4);
            }
            QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
                border: none;
                background: none;
            }
        """)

    def set_data(self, data: dict, is_fahrenheit: bool):
        # Clear previous items
        while self.inner_layout.count():
            item = self.inner_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
                
        # Find active hour index
        current_time = data['current']['time']
        hourly_times = data['hourly']['time']
        
        try:
            import time
            target_struct = time.strptime(current_time, "%Y-%m-%dT%H:%M")
            target_sec = time.mktime(target_struct)
            
            closest_idx = 0
            min_diff = float('inf')
            for i, t_str in enumerate(hourly_times):
                t_struct = time.strptime(t_str, "%Y-%m-%dT%H:%M")
                diff = abs(time.mktime(t_struct) - target_sec)
                if diff < min_diff:
                    min_diff = diff
                    closest_idx = i
        except Exception:
            closest_idx = 30 * 24  # default to start of current day index
            
        # Build 24 hours starting from closest_idx
        for offset in range(24):
            idx = closest_idx + offset
            if idx >= len(hourly_times):
                break
                
            item_widget = HourlyItem(self)
            
            t_str = data['hourly']['time'][idx]
            temp = data['hourly']['temperature'][idx]
            code = data['hourly']['weather_code'][idx]
            precip = data['hourly']['precipitation_probability'][idx]
            
            # Simple day/night check based on hour (e.g. 6 AM to 6 PM)
            try:
                hour = int(t_str.split('T')[1].split(':')[0])
                is_day = 6 <= hour < 18
            except Exception:
                is_day = True
                
            is_now = (offset == 0)
            item_widget.set_data(
                time_str=t_str,
                temp=temp,
                code=code,
                precip_prob=precip,
                is_day=is_day,
                is_now=is_now,
                is_fahrenheit=is_fahrenheit
            )
            
            self.inner_layout.addWidget(item_widget)
            
        self.inner_layout.addStretch()  # pushes elements to left
