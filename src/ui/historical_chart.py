from PyQt6.QtWidgets import QWidget, QHBoxLayout, QPushButton, QVBoxLayout, QButtonGroup
from PyQt6.QtCore import Qt, QRect, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QLinearGradient, QPainterPath, QFont, QMouseEvent
import time
from src.services.weather_service import format_temp

def _color_with_alpha(hex_str: str, alpha: int) -> QColor:
    """Create a QColor from hex string with a specific alpha value."""
    c = QColor(hex_str)
    c.setAlpha(alpha)
    return c

class HistoricalChart(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.weather_data = None
        self.is_fahrenheit = False
        
        self.metric = 'temp'       # 'temp', 'precip', 'wind'
        self.range_days = 7        # 7, 14, 30
        self.hovered_idx = None
        self.mouse_pos = QPointF()
        
        self.setMouseTracking(True)
        self.setMinimumHeight(280)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover)
        
        # UI controls will be managed outside or embedded. Let's build layout inside for self-containment
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(15, 60, 15, 20)  # leave room for control headers
        self.main_layout.setSpacing(0)
        
        # Set styling
        self.setStyleSheet("""
            QWidget {
                background: transparent;
            }
        """)

    def set_data(self, data: dict, is_fahrenheit: bool):
        self.weather_data = data
        self.is_fahrenheit = is_fahrenheit
        self.hovered_idx = None
        self.update()

    def set_metric(self, metric: str):
        self.metric = metric
        self.hovered_idx = None
        self.update()

    def set_range(self, days: int):
        self.range_days = days
        self.hovered_idx = None
        self.update()

    def mouseMoveEvent(self, event: QMouseEvent):
        self.mouse_pos = event.position()
        if not self.weather_data:
            return
        
        # Retrieve sliced history points coordinates to match closest x
        points = self._get_chart_points()
        if not points:
            return
            
        closest_idx = None
        min_dist = float('inf')
        
        for i, pt in enumerate(points):
            dist = abs(pt['x'] - self.mouse_pos.x())
            if dist < min_dist:
                min_dist = dist
                closest_idx = i
                
        # Limit trigger radius to prevent long-distance hover trigger
        if min_dist < 40:
            if self.hovered_idx != closest_idx:
                self.hovered_idx = closest_idx
                self.update()
        else:
            if self.hovered_idx is not None:
                self.hovered_idx = None
                self.update()

    def leaveEvent(self, event):
        self.hovered_idx = None
        self.update()

    def _get_history_slice(self) -> dict:
        if not self.weather_data:
            return {}
            
        total_history = 30
        start_idx = total_history - self.range_days
        
        daily = self.weather_data['daily']
        return {
            'time': daily['time'][start_idx:total_history],
            'temp_max': daily['temp_max'][start_idx:total_history],
            'temp_min': daily['temp_min'][start_idx:total_history],
            'precipitation_sum': daily['precipitation_sum'][start_idx:total_history],
            'wind_speed_max': daily['wind_speed_max'][start_idx:total_history]
        }

    def _get_chart_points(self) -> list:
        history = self._get_history_slice()
        if not history:
            return []
            
        n = len(history['time'])
        if n == 0:
            return []
            
        # Graph parameters
        w, h = self.width(), self.height()
        padding_x = 50.0
        padding_y = 40.0
        
        chart_w = w - 2 * padding_x
        chart_h = h - 2 * padding_y
        
        # Calculate min & max bounds of active metric
        if self.metric == 'temp':
            all_vals = history['temp_min'] + history['temp_max']
            min_val = min(all_vals) - 2
            max_val = max(all_vals) + 2
        elif self.metric == 'precip':
            min_val = 0.0
            max_val = max(history['precipitation_sum'])
            if max_val < 1.0: max_val = 1.0
            max_val += 1.0
        else:
            min_val = 0.0
            max_val = max(history['wind_speed_max'])
            if max_val < 10.0: max_val = 10.0
            max_val += 5.0
            
        val_range = max_val - min_val
        if val_range == 0: val_range = 1
        
        points = []
        for i in range(n):
            # Equal spacing along X axis
            x = padding_x + (i * chart_w) / (n - 1 if n > 1 else 1)
            
            # Map Y coordinate
            t_struct = time.strptime(history['time'][i], "%Y-%m-%d")
            label = time.strftime("%b %d", t_struct)
            
            if self.metric == 'temp':
                y_max = h - padding_y - ((history['temp_max'][i] - min_val) / val_range) * chart_h
                y_min = h - padding_y - ((history['temp_min'][i] - min_val) / val_range) * chart_h
                points.append({
                    'x': x,
                    'y_max': y_max,
                    'y_min': y_min,
                    'val_max': history['temp_max'][i],
                    'val_min': history['temp_min'][i],
                    'label': label
                })
            else:
                val = history['precipitation_sum'][i] if self.metric == 'precip' else history['wind_speed_max'][i]
                y = h - padding_y - ((val - min_val) / val_range) * chart_h
                points.append({
                    'x': x,
                    'y': y,
                    'val': val,
                    'label': label
                })
                
        return points

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Draw base card container
        painter.setPen(QPen(QColor(255, 255, 255, 20), 1))
        painter.setBrush(QBrush(QColor(15, 23, 42, 90)))
        rect = QRect(0, 0, self.width() - 1, self.height() - 1)
        painter.drawRoundedRect(rect, 16.0, 16.0)
        
        if not self.weather_data:
            painter.setPen(QColor(148, 163, 184))
            painter.setFont(QFont("Outfit", 12))
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "No weather data loaded")
            return
            
        points = self._get_chart_points()
        if not points:
            return
            
        w, h = self.width(), self.height()
        padding_x = 50.0
        padding_y = 40.0
        
        # 1. Draw Grid Lines & Labels
        painter.setPen(QPen(QColor(255, 255, 255, 10), 1, Qt.PenStyle.DashLine))
        painter.drawLine(int(padding_x), int(padding_y), int(w - padding_x), int(padding_y))
        painter.drawLine(int(padding_x), int(h / 2), int(w - padding_x), int(h / 2))
        painter.drawLine(int(padding_x), int(h - padding_y), int(w - padding_x), int(h - padding_y))
        
        # 2. Draw curve tracks & Area fills
        if self.metric == 'temp':
            # Create paths
            max_path = QPainterPath()
            min_path = QPainterPath()
            
            max_path.moveTo(points[0]['x'], points[0]['y_max'])
            min_path.moveTo(points[0]['x'], points[0]['y_min'])
            
            for pt in points[1:]:
                max_path.lineTo(pt['x'], pt['y_max'])
                min_path.lineTo(pt['x'], pt['y_min'])
                
            # Create Closed Area paths for gradients
            max_area = QPainterPath(max_path)
            max_area.lineTo(points[-1]['x'], h - padding_y)
            max_area.lineTo(points[0]['x'], h - padding_y)
            max_area.closeSubpath()
            
            min_area = QPainterPath(min_path)
            min_area.lineTo(points[-1]['x'], h - padding_y)
            min_area.lineTo(points[0]['x'], h - padding_y)
            min_area.closeSubpath()
            
            # Draw Areas
            max_grad = QLinearGradient(0, 0, 0, h)
            max_grad.setColorAt(0.1, _color_with_alpha('#ff7675', 80))
            max_grad.setColorAt(0.9, _color_with_alpha('#ff7675', 0))
            painter.fillPath(max_area, QBrush(max_grad))
            
            min_grad = QLinearGradient(0, 0, 0, h)
            min_grad.setColorAt(0.1, _color_with_alpha('#74b9ff', 60))
            min_grad.setColorAt(0.9, _color_with_alpha('#74b9ff', 0))
            painter.fillPath(min_area, QBrush(min_grad))
            
            # Draw lines
            painter.setPen(QPen(QColor('#ff7675'), 2.5))
            painter.drawPath(max_path)
            
            painter.setPen(QPen(QColor('#74b9ff'), 2.5))
            painter.drawPath(min_path)
            
        else:
            path = QPainterPath()
            path.moveTo(points[0]['x'], points[0]['y'])
            for pt in points[1:]:
                path.lineTo(pt['x'], pt['y'])
                
            area = QPainterPath(path)
            area.lineTo(points[-1]['x'], h - padding_y)
            area.lineTo(points[0]['x'], h - padding_y)
            area.closeSubpath()
            
            color_hex = '#0984e3' if self.metric == 'precip' else '#00cec9'
            grad = QLinearGradient(0, 0, 0, h)
            grad.setColorAt(0.1, _color_with_alpha(color_hex, 80))
            grad.setColorAt(0.9, _color_with_alpha(color_hex, 0))
            painter.fillPath(area, QBrush(grad))
            
            painter.setPen(QPen(QColor(color_hex), 2.5))
            painter.drawPath(path)
            
        # 3. Draw standard axis dates labels at the bottom
        painter.setPen(QColor(148, 163, 184, 150))
        painter.setFont(QFont("Outfit", 9))
        
        for idx, pt in enumerate(points):
            show_lbl = (
                self.range_days == 7 or
                (self.range_days == 14 and idx % 2 == 0) or
                (self.range_days == 30 and idx % 5 == 0) or
                idx == len(points) - 1
            )
            if show_lbl:
                painter.drawText(
                    QRect(int(pt['x'] - 30), int(h - 25), 60, 20),
                    Qt.AlignmentFlag.AlignCenter,
                    pt['label']
                )

        # 4. Draw interactive hover tracking items
        if self.hovered_idx is not None and self.hovered_idx < len(points):
            hover_pt = points[self.hovered_idx]
            hx = hover_pt['x']
            
            # Vertical dotted tracking line
            painter.setPen(QPen(QColor(255, 255, 255, 60), 1, Qt.PenStyle.DashLine))
            painter.drawLine(int(hx), int(padding_y), int(hx), int(h - padding_y))
            
            # Glowing dot markers
            painter.setPen(QPen(QColor(15, 23, 42, 200), 1.5))
            if self.metric == 'temp':
                painter.setBrush(QBrush(QColor('#ff7675')))
                painter.drawEllipse(QPointF(hx, hover_pt['y_max']), 5.0, 5.0)
                
                painter.setBrush(QBrush(QColor('#74b9ff')))
                painter.drawEllipse(QPointF(hx, hover_pt['y_min']), 5.0, 5.0)
            else:
                color_hex = '#0984e3' if self.metric == 'precip' else '#00cec9'
                painter.setBrush(QBrush(QColor(color_hex)))
                painter.drawEllipse(QPointF(hx, hover_pt['y']), 5.0, 5.0)
                
            # Render a translucent custom glassmorphic HTML-like tooltip box in self
            self._draw_tooltip(painter, hover_pt)

    def _draw_tooltip(self, painter: QPainter, pt: dict):
        w, h = self.width(), self.height()
        
        # Dimensions
        tip_w = 120
        tip_h = 75 if self.metric == 'temp' else 55
        
        # Position tracking: show on left or right of hover index to keep inside boundary
        tip_x = pt['x'] + 15
        if tip_x + tip_w > w:
            tip_x = pt['x'] - tip_w - 15
            
        tip_y = pt['y_max'] - 30 if self.metric == 'temp' else pt['y'] - 30
        tip_y = max(10, min(tip_y, h - tip_h - 10))
        
        # Draw glassmorphic tooltip card
        painter.setPen(QPen(QColor(255, 255, 255, 30), 1))
        painter.setBrush(QBrush(QColor(15, 23, 42, 230)))
        painter.drawRoundedRect(QRect(int(tip_x), int(tip_y), tip_w, tip_h), 8.0, 8.0)
        
        # Draw text inside
        painter.setFont(QFont("Outfit", 9, QFont.Weight.Bold))
        painter.setPen(QColor(148, 163, 184))
        painter.drawText(
            QRect(int(tip_x + 10), int(tip_y + 6), tip_w - 20, 16),
            Qt.AlignmentFlag.AlignLeft,
            pt['label']
        )
        
        painter.setFont(QFont("Outfit", 9))
        if self.metric == 'temp':
            # High
            painter.setPen(QColor('#ff7675'))
            high_str = format_temp(pt['val_max'], self.is_fahrenheit)
            painter.drawText(
                QRect(int(tip_x + 10), int(tip_y + 26), tip_w - 20, 16),
                Qt.AlignmentFlag.AlignLeft,
                f"High: {high_str}"
            )
            # Low
            painter.setPen(QColor('#74b9ff'))
            low_str = format_temp(pt['val_min'], self.is_fahrenheit)
            painter.drawText(
                QRect(int(tip_x + 10), int(tip_y + 46), tip_w - 20, 16),
                Qt.AlignmentFlag.AlignLeft,
                f"Low:  {low_str}"
            )
        elif self.metric == 'precip':
            painter.setPen(QColor(56, 189, 248))
            painter.drawText(
                QRect(int(tip_x + 10), int(tip_y + 26), tip_w - 20, 20),
                Qt.AlignmentFlag.AlignLeft,
                f"Rain: {pt['val']:.1f} mm"
            )
        else:
            painter.setPen(QColor(0, 206, 201))
            painter.drawText(
                QRect(int(tip_x + 10), int(tip_y + 26), tip_w - 20, 20),
                Qt.AlignmentFlag.AlignLeft,
                f"Wind: {round(pt['val'])} km/h"
            )
class HistoricalWidget(QWidget):
    """
    Combines the Custom Painted Chart with toggle controls.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.chart = HistoricalChart(self)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)
        
        # Header Controls Layout
        controls_layout = QHBoxLayout()
        controls_layout.setContentsMargins(15, 10, 15, 0)
        
        # Label Title
        from PyQt6.QtWidgets import QLabel
        self.title_lbl = QLabel("Historical Trends", self)
        self.title_lbl.setStyleSheet("font-family: 'Outfit'; font-size: 16px; font-weight: bold; color: white;")
        controls_layout.addWidget(self.title_lbl)
        controls_layout.addStretch()
        
        # Metrics Buttons
        self.metric_group = QButtonGroup(self)
        self.metric_group.setExclusive(True)
        
        self.temp_btn = QPushButton("Temp", self)
        self.temp_btn.setCheckable(True)
        self.temp_btn.setChecked(True)
        self.temp_btn.setObjectName("controlBtn")
        
        self.precip_btn = QPushButton("Rain", self)
        self.precip_btn.setCheckable(True)
        self.precip_btn.setObjectName("controlBtn")
        
        self.wind_btn = QPushButton("Wind", self)
        self.wind_btn.setCheckable(True)
        self.wind_btn.setObjectName("controlBtn")
        
        self.metric_group.addButton(self.temp_btn)
        self.metric_group.addButton(self.precip_btn)
        self.metric_group.addButton(self.wind_btn)
        
        controls_layout.addWidget(self.temp_btn)
        controls_layout.addWidget(self.precip_btn)
        controls_layout.addWidget(self.wind_btn)
        
        # Time Range Buttons
        self.range_group = QButtonGroup(self)
        self.range_group.setExclusive(True)
        
        self.d7_btn = QPushButton("7D", self)
        self.d7_btn.setCheckable(True)
        self.d7_btn.setChecked(True)
        self.d7_btn.setObjectName("controlBtn")
        
        self.d14_btn = QPushButton("14D", self)
        self.d14_btn.setCheckable(True)
        self.d14_btn.setObjectName("controlBtn")
        
        self.d30_btn = QPushButton("30D", self)
        self.d30_btn.setCheckable(True)
        self.d30_btn.setObjectName("controlBtn")
        
        self.range_group.addButton(self.d7_btn)
        self.range_group.addButton(self.d14_btn)
        self.range_group.addButton(self.d30_btn)
        
        controls_layout.addWidget(self.d7_btn)
        controls_layout.addWidget(self.d14_btn)
        controls_layout.addWidget(self.d30_btn)
        
        layout.addLayout(controls_layout)
        layout.addWidget(self.chart)
        
        # Signals
        self.temp_btn.clicked.connect(lambda: self.chart.set_metric('temp'))
        self.precip_btn.clicked.connect(lambda: self.chart.set_metric('precip'))
        self.wind_btn.clicked.connect(lambda: self.chart.set_metric('wind'))
        
        self.d7_btn.clicked.connect(lambda: self.chart.set_range(7))
        self.d14_btn.clicked.connect(lambda: self.chart.set_range(14))
        self.d30_btn.clicked.connect(lambda: self.chart.set_range(30))
        
        self.setStyleSheet("""
            QPushButton#controlBtn {
                background: rgba(255, 255, 255, 0.05);
                border: 1px solid rgba(255, 255, 255, 0.08);
                color: #94a3b8;
                border-radius: 8px;
                padding: 4px 10px;
                font-family: 'Outfit';
                font-size: 11px;
                font-weight: 500;
            }
            QPushButton#controlBtn:hover {
                background: rgba(255, 255, 255, 0.1);
                color: white;
            }
            QPushButton#controlBtn:checked {
                background: rgba(56, 189, 248, 0.15);
                border-color: rgba(56, 189, 248, 0.4);
                color: #38bdf8;
            }
        """)
        
    def set_data(self, data: dict, is_fahrenheit: bool):
        self.chart.set_data(data, is_fahrenheit)
