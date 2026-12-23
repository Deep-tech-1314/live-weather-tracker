import os
import math
from PyQt6.QtWidgets import QWidget, QLabel, QPushButton, QHBoxLayout
from PyQt6.QtCore import Qt, QPointF, pyqtSignal, QThread, QTimer, QRectF
from PyQt6.QtGui import (QPainter, QColor, QPen, QBrush, QFont,
                          QLinearGradient, QPainterPath, QWheelEvent)
from src.services.location_service import get_city_name_from_coords
from src.services.weather_service import get_weather_condition

MAJOR_CITIES = [
    {'name': 'London',        'lat': 51.51, 'lon':  -0.13, 'country': 'United Kingdom'},
    {'name': 'New York',      'lat': 40.71, 'lon': -74.01, 'country': 'United States'},
    {'name': 'Tokyo',         'lat': 35.68, 'lon': 139.65, 'country': 'Japan'},
    {'name': 'Sydney',        'lat':-33.87, 'lon': 151.21, 'country': 'Australia'},
    {'name': 'Paris',         'lat': 48.86, 'lon':   2.35, 'country': 'France'},
    {'name': 'Cairo',         'lat': 30.04, 'lon':  31.24, 'country': 'Egypt'},
    {'name': 'Rio de Janeiro','lat':-22.91, 'lon': -43.17, 'country': 'Brazil'},
    {'name': 'Cape Town',     'lat':-33.92, 'lon':  18.42, 'country': 'South Africa'},
    {'name': 'Mumbai',        'lat': 19.08, 'lon':  72.88, 'country': 'India'},
    {'name': 'Dubai',         'lat': 25.20, 'lon':  55.27, 'country': 'UAE'},
    {'name': 'Beijing',       'lat': 39.90, 'lon': 116.41, 'country': 'China'},
    {'name': 'Moscow',        'lat': 55.76, 'lon':  37.62, 'country': 'Russia'},
    {'name': 'Singapore',     'lat':  1.35, 'lon': 103.82, 'country': 'Singapore'},
    {'name': 'Los Angeles',   'lat': 34.05, 'lon':-118.24, 'country': 'United States'},
    {'name': 'São Paulo',     'lat':-23.55, 'lon': -46.63, 'country': 'Brazil'},
]


class MapReverseGeocodeWorker(QThread):
    success = pyqtSignal(dict)
    failure = pyqtSignal(str)

    def __init__(self, lat: float, lon: float):
        super().__init__()
        self.lat = lat
        self.lon = lon

    def run(self):
        try:
            res = get_city_name_from_coords(self.lat, self.lon)
            self.success.emit({
                'name': res['city'],
                'lat': self.lat,
                'lon': self.lon,
                'country': res['country']
            })
        except Exception as e:
            self.failure.emit(str(e))


class MapSearchWidget(QWidget):
    """
    Interactive world map with zoom / pan, capital markers, and reverse geocoding.
    """
    city_selected = pyqtSignal(dict)

    # Drawing margins
    _PAD_L = 16
    _PAD_R = 16
    _PAD_T = 50
    _PAD_B = 24

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(340)
        self.setMouseTracking(True)
        self.setCursor(Qt.CursorShape.CrossCursor)

        # ── Zoom / Pan state ──
        self._zoom = 1.0          # 1.0 … 6.0
        self._center_lat = 20.0   # Slightly north – shows more land
        self._center_lon = 0.0
        self._dragging = False
        self._drag_start = None
        self._drag_center_lat = 0.0
        self._drag_center_lon = 0.0

        # ── Target pin state ──
        self.target_lat = None
        self.target_lon = None
        self.is_resolving = False
        self._geocode_worker = None

        # ── Hover ──
        self._hover_city = None

        # ── HUD ──
        self.hud_city_name = ""
        self.hud_country = ""
        self.hud_temp = 0.0
        self.hud_weather_code = 0
        self.hud_is_fahrenheit = False

        # ── Pulse animation ──
        self._pulse_r = 5.0
        self._pulse_a = 255
        self._pulse_timer = QTimer(self)
        self._pulse_timer.timeout.connect(self._tick_pulse)

        # ── Status label ──
        self._status = QLabel("Click anywhere on the map · Scroll to zoom", self)
        self._status.setGeometry(16, 30, 500, 16)
        self._status.setStyleSheet(
            "font-family:'Outfit';font-size:10px;color:#64748b;"
            "font-weight:500;background:transparent;"
        )

        # ── Zoom buttons ──
        btn_style = (
            "QPushButton{background:rgba(15,23,42,200);border:1px solid rgba(255,255,255,0.12);"
            "border-radius:6px;color:white;font-size:16px;font-weight:bold;font-family:'Outfit';}"
            "QPushButton:hover{background:rgba(56,189,248,0.25);border-color:rgba(56,189,248,0.5);}"
        )
        self._btn_zin = QPushButton("+", self)
        self._btn_zin.setFixedSize(28, 28)
        self._btn_zin.setStyleSheet(btn_style)
        self._btn_zin.clicked.connect(lambda: self._set_zoom(self._zoom * 1.4))

        self._btn_zout = QPushButton("−", self)
        self._btn_zout.setFixedSize(28, 28)
        self._btn_zout.setStyleSheet(btn_style)
        self._btn_zout.clicked.connect(lambda: self._set_zoom(self._zoom / 1.4))

        self._btn_reset = QPushButton("⌂", self)
        self._btn_reset.setFixedSize(28, 28)
        self._btn_reset.setStyleSheet(btn_style)
        self._btn_reset.setToolTip("Reset view")
        self._btn_reset.clicked.connect(self._reset_view)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        # Position zoom buttons bottom-right of widget
        bx = self.width() - 44
        by = self.height() - 110
        self._btn_zin.move(bx, by)
        self._btn_zout.move(bx, by + 32)
        self._btn_reset.move(bx, by + 64)

    # ────────────────── Coordinate Helpers ──────────────────

    def _map_rect(self):
        w, h = self.width(), self.height()
        mx, my = self._PAD_L, self._PAD_T
        return mx, my, max(w - self._PAD_L - self._PAD_R, 1), max(h - self._PAD_T - self._PAD_B, 1)

    def _visible_bounds(self):
        """Return (lat_min, lat_max, lon_min, lon_max) for current zoom/pan."""
        lat_span = 180.0 / self._zoom
        lon_span = 360.0 / self._zoom
        return (
            self._center_lat - lat_span / 2,
            self._center_lat + lat_span / 2,
            self._center_lon - lon_span / 2,
            self._center_lon + lon_span / 2,
        )

    def _ll2px(self, lat, lon):
        mx, my, mw, mh = self._map_rect()
        lat_min, lat_max, lon_min, lon_max = self._visible_bounds()
        px = mx + ((lon - lon_min) / (lon_max - lon_min)) * mw
        py = my + ((lat_max - lat) / (lat_max - lat_min)) * mh
        return px, py

    def _px2ll(self, px, py):
        mx, my, mw, mh = self._map_rect()
        lat_min, lat_max, lon_min, lon_max = self._visible_bounds()
        lon = lon_min + ((px - mx) / mw) * (lon_max - lon_min)
        lat = lat_max - ((py - my) / mh) * (lat_max - lat_min)
        return lat, lon

    # ────────────────── Zoom / Pan ──────────────────

    def _set_zoom(self, z):
        self._zoom = max(1.0, min(z, 6.0))
        self._clamp_center()
        self.update()

    def _clamp_center(self):
        half_lat = 90.0 / self._zoom
        half_lon = 180.0 / self._zoom
        self._center_lat = max(-90 + half_lat, min(self._center_lat, 90 - half_lat))
        self._center_lon = max(-180 + half_lon, min(self._center_lon, 180 - half_lon))

    def _reset_view(self):
        self._zoom = 1.0
        self._center_lat = 20.0
        self._center_lon = 0.0
        self.update()

    def wheelEvent(self, event: QWheelEvent):
        delta = event.angleDelta().y()
        if delta == 0:
            return
        # Zoom toward cursor position
        pos = event.position()
        lat_before, lon_before = self._px2ll(pos.x(), pos.y())

        factor = 1.25 if delta > 0 else 1 / 1.25
        self._zoom = max(1.0, min(self._zoom * factor, 6.0))

        # Adjust center so the point under cursor stays fixed
        lat_after, lon_after = self._px2ll(pos.x(), pos.y())
        self._center_lat += lat_before - lat_after
        self._center_lon += lon_before - lon_after
        self._clamp_center()
        self.update()

    # ────────────────── Mouse Events ──────────────────

    def mousePressEvent(self, event):
        pos = event.position()
        mx, my, mw, mh = self._map_rect()

        if not (mx <= pos.x() <= mx + mw and my <= pos.y() <= my + mh):
            return

        # Right-click or middle-click = start pan drag
        if event.button() in (Qt.MouseButton.RightButton, Qt.MouseButton.MiddleButton):
            self._dragging = True
            self._drag_start = pos
            self._drag_center_lat = self._center_lat
            self._drag_center_lon = self._center_lon
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            return

        # Left-click = select location
        if event.button() == Qt.MouseButton.LeftButton:
            if self.is_resolving:
                return
            self._select_at(pos)

    def mouseMoveEvent(self, event):
        pos = event.position()
        if self._dragging and self._drag_start is not None:
            dx = pos.x() - self._drag_start.x()
            dy = pos.y() - self._drag_start.y()
            _, _, mw, mh = self._map_rect()
            lon_span = 360.0 / self._zoom
            lat_span = 180.0 / self._zoom
            self._center_lon = self._drag_center_lon - (dx / mw) * lon_span
            self._center_lat = self._drag_center_lat + (dy / mh) * lat_span
            self._clamp_center()
            self.update()
            return

        # Hover detection on capitals
        found = None
        for city in MAJOR_CITIES:
            cx, cy = self._ll2px(city['lat'], city['lon'])
            if math.hypot(pos.x() - cx, pos.y() - cy) < 14:
                found = city
                break
        if found != self._hover_city:
            self._hover_city = found
            self.update()

    def mouseReleaseEvent(self, event):
        if self._dragging:
            self._dragging = False
            self.setCursor(Qt.CursorShape.CrossCursor)

    def leaveEvent(self, event):
        self._hover_city = None
        self.update()

    def _select_at(self, pos):
        # Snap to nearest capital
        snapped = None
        for city in MAJOR_CITIES:
            cx, cy = self._ll2px(city['lat'], city['lon'])
            if math.hypot(pos.x() - cx, pos.y() - cy) < 14:
                snapped = city
                break

        if snapped:
            self.target_lat, self.target_lon = snapped['lat'], snapped['lon']
            self._status.setText(f"📍 {snapped['name']}, {snapped['country']}")
            self._status.setStyleSheet("font-family:'Outfit';font-size:10px;color:#e2e8f0;font-weight:bold;background:transparent;")
        else:
            lat, lon = self._px2ll(pos.x(), pos.y())
            self.target_lat = max(-90, min(lat, 90))
            self.target_lon = max(-180, min(lon, 180))
            self._status.setText(f"🔍 Resolving {self.target_lat:.2f}°, {self.target_lon:.2f}°…")
            self._status.setStyleSheet("font-family:'Outfit';font-size:10px;color:#e2e8f0;font-weight:bold;background:transparent;")

        self._pulse_r, self._pulse_a = 5.0, 255
        self._pulse_timer.start(30)
        self.is_resolving = True
        self._geocode_worker = MapReverseGeocodeWorker(self.target_lat, self.target_lon)
        self._geocode_worker.success.connect(self._on_geo_ok)
        self._geocode_worker.failure.connect(self._on_geo_fail)
        self._geocode_worker.start()

    def _on_geo_ok(self, city_dict):
        self.is_resolving = False
        self._status.setText(f"📍 {city_dict['name']}, {city_dict['country']}")
        self._status.setStyleSheet("font-family:'Outfit';font-size:10px;color:#10b981;font-weight:bold;background:transparent;")
        self.city_selected.emit(city_dict)

    def _on_geo_fail(self, err):
        self.is_resolving = False
        self._status.setText("❌ Could not resolve location. Try again.")
        self._status.setStyleSheet("font-family:'Outfit';font-size:10px;color:#ef4444;font-weight:bold;background:transparent;")

    # ────────────────── Pulse animation ──────────────────

    def _tick_pulse(self):
        self._pulse_r += 1.5
        self._pulse_a = max(0, self._pulse_a - 10)
        if self._pulse_a <= 0:
            self._pulse_timer.stop()
        self.update()

    # ────────────────── External API ──────────────────

    def update_weather_hud(self, city_name, country, temp, weather_code, is_fahrenheit):
        self.hud_city_name = city_name
        self.hud_country = country
        self.hud_temp = temp
        self.hud_weather_code = weather_code
        self.hud_is_fahrenheit = is_fahrenheit
        self.update()

    def set_active_coordinates(self, lat, lon):
        self.target_lat, self.target_lon = lat, lon
        self._status.setText(f"📍 {lat:.2f}°, {lon:.2f}°")
        self._status.setStyleSheet("font-family:'Outfit';font-size:10px;color:#38bdf8;font-weight:500;background:transparent;")
        self._pulse_r, self._pulse_a = 5.0, 255
        self._pulse_timer.start(30)
        self.update()

    # ────────────────── Paint ──────────────────

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        mx, my, mw, mh = self._map_rect()

        # Card
        p.setPen(QPen(QColor(255, 255, 255, 15), 1))
        p.setBrush(QBrush(QColor(15, 23, 42, 140)))
        p.drawRoundedRect(QRectF(0, 0, w - 1, h - 1), 16, 16)

        # Title
        p.setPen(QColor(148, 163, 184))
        p.setFont(QFont("Outfit", 11, QFont.Weight.DemiBold))
        p.drawText(QRectF(16, 10, 250, 18), Qt.AlignmentFlag.AlignLeft, "🗺  WORLD MAP")

        # Zoom badge
        if self._zoom > 1.05:
            p.setFont(QFont("Outfit", 8))
            p.setPen(QColor(56, 189, 248))
            p.drawText(QRectF(w - 80, 10, 60, 16), Qt.AlignmentFlag.AlignRight, f"{self._zoom:.1f}×")

        # Map bg
        map_rect = QRectF(mx, my, mw, mh)
        bg = QLinearGradient(mx, my, mx, my + mh)
        bg.setColorAt(0.0, QColor(8, 16, 35, 210))
        bg.setColorAt(1.0, QColor(4, 10, 25, 230))
        p.setPen(QPen(QColor(56, 189, 248, 20), 1))
        p.setBrush(QBrush(bg))
        p.drawRoundedRect(map_rect, 10, 10)

        # Clip painting to map rect
        p.setClipRect(map_rect)

        # Grid
        self._paint_grid(p, mx, my, mw, mh)

        # Continents
        self._paint_continents(p)

        # City markers
        self._paint_cities(p)

        # Target pin
        self._paint_pin(p)

        p.setClipping(False)

        # HUD overlay
        self._paint_hud(p, w)

        # Hint
        if self.target_lat is None and self._zoom < 1.05:
            p.setPen(QColor(148, 163, 184, 80))
            p.setFont(QFont("Outfit", 9))
            p.drawText(QRectF(mx, my + mh - 26, mw, 22),
                       Qt.AlignmentFlag.AlignCenter,
                       "🖱 Left-click to search · Scroll to zoom · Right-drag to pan")

    def _paint_grid(self, p, mx, my, mw, mh):
        lat_min, lat_max, lon_min, lon_max = self._visible_bounds()

        # Choose grid spacing based on zoom
        if self._zoom < 2:
            lat_step, lon_step = 30, 60
        elif self._zoom < 4:
            lat_step, lon_step = 15, 30
        else:
            lat_step, lon_step = 10, 20

        grid_pen = QPen(QColor(56, 189, 248, 12), 1, Qt.PenStyle.DotLine)
        p.setPen(grid_pen)

        # Latitude lines
        lat_start = int(math.floor(lat_min / lat_step)) * lat_step
        lat = lat_start
        while lat <= lat_max:
            _, py = self._ll2px(lat, 0)
            if my <= py <= my + mh:
                p.drawLine(int(mx), int(py), int(mx + mw), int(py))
                # Label
                p.setFont(QFont("Outfit", 7))
                p.setPen(QColor(100, 116, 139, 100))
                lbl = f"{abs(lat)}°{'N' if lat >= 0 else 'S'}"
                p.drawText(QRectF(mx + 3, py - 6, 40, 12), Qt.AlignmentFlag.AlignLeft, lbl)
                p.setPen(grid_pen)
            lat += lat_step

        # Longitude lines
        lon_start = int(math.floor(lon_min / lon_step)) * lon_step
        lon = lon_start
        while lon <= lon_max:
            px, _ = self._ll2px(0, lon)
            if mx <= px <= mx + mw:
                p.drawLine(int(px), int(my), int(px), int(my + mh))
                p.setFont(QFont("Outfit", 7))
                p.setPen(QColor(100, 116, 139, 100))
                lbl = f"{abs(lon)}°{'E' if lon >= 0 else 'W'}"
                p.drawText(QRectF(px - 15, my + mh - 12, 40, 12), Qt.AlignmentFlag.AlignCenter, lbl)
                p.setPen(grid_pen)
            lon += lon_step

    def _paint_continents(self, p):
        fill = QColor(56, 189, 248, 18)
        outline = QColor(56, 189, 248, 35)
        p.setPen(QPen(outline, 0.7))
        p.setBrush(QBrush(fill))

        def draw(coords):
            if len(coords) < 3:
                return
            path = QPainterPath()
            px, py = self._ll2px(coords[0][0], coords[0][1])
            path.moveTo(px, py)
            for la, lo in coords[1:]:
                px, py = self._ll2px(la, lo)
                path.lineTo(px, py)
            path.closeSubpath()
            p.drawPath(path)

        # North America
        draw([(70,-170),(72,-130),(70,-100),(60,-95),(55,-80),(50,-60),(45,-65),
              (30,-80),(25,-100),(20,-105),(15,-90),(10,-85),(15,-75),
              (30,-115),(35,-120),(50,-125),(60,-140),(65,-165)])
        # South America
        draw([(10,-75),(5,-80),(0,-80),(-5,-80),(-10,-75),(-15,-75),(-20,-65),
              (-25,-65),(-35,-57),(-45,-65),(-55,-68),(-55,-72),(-50,-75),
              (-40,-73),(-30,-70),(-20,-60),(-15,-50),(-10,-40),(-5,-35),
              (0,-50),(5,-60),(10,-68)])
        # Europe
        draw([(72,-25),(72,0),(70,30),(65,40),(60,30),(55,25),(50,5),(47,0),
              (43,-10),(36,-10),(36,0),(38,15),(40,20),(45,30),(50,40),
              (55,40),(60,45),(65,50),(70,50),(72,40)])
        # Africa
        draw([(37,-10),(35,10),(30,32),(22,37),(12,44),(0,42),(-10,40),
              (-15,35),(-25,33),(-35,20),(-35,18),(-30,18),(-20,25),
              (-10,15),(0,10),(5,-5),(5,-10),(10,-15),(15,-17),(25,-15),
              (32,-5),(36,-5)])
        # Asia
        draw([(72,40),(72,100),(70,140),(65,170),(55,160),(50,140),(40,130),
              (35,120),(25,120),(20,105),(10,100),(5,105),(0,100),(-8,110),
              (5,95),(15,75),(25,60),(30,50),(35,35),(40,30),(45,40),
              (50,50),(55,50),(60,60),(65,55)])
        # Australia
        draw([(-12,130),(-15,140),(-20,148),(-25,153),(-30,153),(-35,150),
              (-38,145),(-38,140),(-35,135),(-30,115),(-25,113),(-20,115),
              (-15,125)])

    def _paint_cities(self, p):
        p.setFont(QFont("Outfit", 8))
        for city in MAJOR_CITIES:
            cx, cy = self._ll2px(city['lat'], city['lon'])

            is_focused = (self.target_lat is not None and
                          abs(self.target_lat - city['lat']) < 0.5 and
                          abs(self.target_lon - city['lon']) < 0.5)
            is_hover = (self._hover_city and city['name'] == self._hover_city['name'])

            if is_focused:
                continue

            # Halo
            p.setPen(Qt.PenStyle.NoPen)
            if is_hover:
                p.setBrush(QBrush(QColor(56, 189, 248, 50)))
                p.drawEllipse(QPointF(cx, cy), 10, 10)
                p.setBrush(QBrush(QColor(56, 189, 248, 90)))
                p.drawEllipse(QPointF(cx, cy), 6, 6)
            else:
                p.setBrush(QBrush(QColor(56, 189, 248, 35)))
                p.drawEllipse(QPointF(cx, cy), 4.5, 4.5)

            # Core dot
            p.setBrush(QBrush(QColor(56, 189, 248, 210)))
            p.drawEllipse(QPointF(cx, cy), 2, 2)

            # Label (only if zoom >= 1 and enough room)
            if self._zoom >= 1:
                col = QColor(220, 230, 245) if is_hover else QColor(148, 163, 184, 150)
                p.setPen(col)
                p.drawText(QRectF(cx + 7, cy - 7, 100, 14),
                           Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                           city['name'])

    def _paint_pin(self, p):
        if self.target_lat is None:
            return
        px, py = self._ll2px(self.target_lat, self.target_lon)

        # Pulse ring
        if self._pulse_a > 0:
            p.setPen(QPen(QColor(56, 189, 248, self._pulse_a), 1.5))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawEllipse(QPointF(px, py), self._pulse_r, self._pulse_r)

        # Glow
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(QColor(56, 189, 248, 50)))
        p.drawEllipse(QPointF(px, py), 9, 9)

        # Core
        p.setPen(QPen(QColor(15, 23, 42, 200), 1.5))
        p.setBrush(QBrush(QColor('#38bdf8')))
        p.drawEllipse(QPointF(px, py), 5, 5)

        # Inner dot
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(QColor(255, 255, 255, 200)))
        p.drawEllipse(QPointF(px, py), 1.5, 1.5)

    def _paint_hud(self, p, w):
        if not self.hud_city_name:
            return
        hud_w, hud_h = min(260, w - 40), 32
        hud_x, hud_y = w - hud_w - 16, 10

        rect = QRectF(hud_x, hud_y, hud_w, hud_h)
        p.setPen(QPen(QColor(56, 189, 248, 40), 1))
        p.setBrush(QBrush(QColor(15, 23, 42, 230)))
        p.drawRoundedRect(rect, 8, 8)

        cond = get_weather_condition(self.hud_weather_code, True)
        u = 'F' if self.hud_is_fahrenheit else 'C'
        txt = f"📍 {self.hud_city_name} · {round(self.hud_temp)}°{u} {cond['icon']}"

        p.setPen(QColor(255, 255, 255))
        p.setFont(QFont("Outfit", 9, QFont.Weight.Bold))
        p.drawText(rect, Qt.AlignmentFlag.AlignCenter, txt)
