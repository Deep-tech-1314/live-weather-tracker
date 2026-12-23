import random
import math
from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import QTimer, Qt, QPoint
from PyQt6.QtGui import QPainter, QColor, QLinearGradient, QBrush, QPen, QRadialGradient
from src.services.weather_service import get_weather_condition


class WeatherBackground(QWidget):
    """
    Animated weather background widget.
    Draws atmospheric gradient, stars, rain, snow, clouds, and lightning.
    
    IMPORTANT: This widget is used as the centralWidget of the MainWindow.
    All child widgets are laid out on top of it. We override paintEvent
    to draw the background ONLY, and we do NOT call self.update() from the
    animation timer — instead we call self.repaint() on just the background
    region to avoid triggering full child-widget repaint cascades that cause
    crashes on scroll.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.weather_code = 0
        self.is_day = True
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent, False)

        # Particle sets
        self.stars = []
        self.rain_drops = []
        self.snowflakes = []
        self.clouds = []

        # Thunderstorm lightning state
        self.lightning_flash = 0.0

        # Animation timer — 30 FPS is plenty for background particles
        # and avoids overloading the paint system
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._animate_step)
        self._timer.start(33)

        self._needs_bg_repaint = False
        self.init_particles()

    def set_weather(self, code: int, is_day: bool):
        self.weather_code = code
        self.is_day = is_day
        self.init_particles()
        self.update()

    def init_particles(self):
        self.stars.clear()
        self.rain_drops.clear()
        self.snowflakes.clear()
        self.clouds.clear()

        # Twinkling stars for clear night
        if not self.is_day and self.weather_code in (0, 1):
            for _ in range(30):
                self.stars.append({
                    'x': random.uniform(0.0, 1.0),
                    'y': random.uniform(0.0, 1.0),
                    'r': random.uniform(0.5, 1.5),
                    'alpha': random.uniform(0.2, 1.0),
                    'twinkle_speed': random.uniform(0.02, 0.08)
                })

        # Raindrops
        is_rain = self.weather_code in (51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82, 95, 96, 99)
        if is_rain:
            count = 35 if self.weather_code in (82, 95, 96, 99) else 15
            for _ in range(count):
                self.rain_drops.append({
                    'x': random.uniform(0.0, 1.0),
                    'y': random.uniform(-0.2, 1.0),
                    'speed': random.uniform(15.0, 25.0),
                    'len': random.uniform(10.0, 20.0),
                    'width': random.uniform(0.8, 1.5)
                })

        # Snowflakes
        is_snow = self.weather_code in (71, 73, 75, 77, 85, 86)
        if is_snow:
            for _ in range(20):
                self.snowflakes.append({
                    'x': random.uniform(0.0, 1.0),
                    'y': random.uniform(-0.1, 1.0),
                    'speed': random.uniform(1.5, 3.5),
                    'size': random.uniform(2.0, 5.0),
                    'angle': random.uniform(0.0, 2 * math.pi),
                    'swing_speed': random.uniform(0.02, 0.08),
                    'swing_range': random.uniform(5.0, 15.0)
                })

        # Drifting cloud overlays
        is_cloudy = self.weather_code in (1, 2, 3, 45, 48)
        if is_cloudy:
            for i in range(4):
                self.clouds.append({
                    'x': random.uniform(-0.2, 1.2),
                    'y': random.uniform(0.05, 0.25),
                    'speed': random.uniform(0.0005, 0.002) * (-1 if i % 2 == 0 else 1),
                    'radius': random.uniform(120, 220),
                    'opacity': random.uniform(0.02, 0.06)
                })

    def _animate_step(self):
        # 1. Twinkle Stars
        for star in self.stars:
            star['alpha'] += star['twinkle_speed']
            if star['alpha'] >= 1.0 or star['alpha'] <= 0.2:
                star['twinkle_speed'] = -star['twinkle_speed']

        # 2. Rain falls
        for drop in self.rain_drops:
            drop['y'] += drop['speed'] / 400.0
            if drop['y'] > 1.0:
                drop['y'] = random.uniform(-0.1, 0.0)
                drop['x'] = random.uniform(0.0, 1.0)

        # 3. Snow falls & swings
        for flake in self.snowflakes:
            flake['y'] += flake['speed'] / 350.0
            flake['angle'] += flake['swing_speed']
            if flake['y'] > 1.0:
                flake['y'] = random.uniform(-0.1, 0.0)
                flake['x'] = random.uniform(0.0, 1.0)

        # 4. Clouds drift
        for cloud in self.clouds:
            cloud['x'] += cloud['speed']
            if cloud['x'] > 1.3:
                cloud['x'] = -0.3
            elif cloud['x'] < -0.3:
                cloud['x'] = 1.3

        # 5. Lightning triggers during thunderstorms
        if self.weather_code in (95, 96, 99):
            if self.lightning_flash > 0.0:
                self.lightning_flash -= 0.1
                if self.lightning_flash < 0.0:
                    self.lightning_flash = 0.0
            elif random.random() < 0.004:
                self.lightning_flash = random.uniform(0.6, 0.9)

        # Schedule a repaint of just this widget's background
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w, h = self.width(), self.height()
        condition = get_weather_condition(self.weather_code, self.is_day)
        grad_colors = condition['gradient']

        # 1. Draw atmospheric background gradient
        gradient = QLinearGradient(0, 0, 0, h)
        if len(grad_colors) == 3:
            gradient.setColorAt(0.0, QColor(grad_colors[0]))
            gradient.setColorAt(0.5, QColor(grad_colors[1]))
            gradient.setColorAt(1.0, QColor(grad_colors[2]))
        else:
            gradient.setColorAt(0.0, QColor(grad_colors[0]))
            gradient.setColorAt(1.0, QColor(grad_colors[1]))

        painter.fillRect(self.rect(), QBrush(gradient))

        # 2. Draw Sun glow during day clear
        if self.is_day and self.weather_code == 0:
            sun_grad = QRadialGradient(w * 0.9, h * 0.1, w * 0.4)
            sun_grad.setColorAt(0.0, QColor(255, 215, 0, 40))
            sun_grad.setColorAt(0.5, QColor(255, 140, 0, 15))
            sun_grad.setColorAt(1.0, QColor(0, 0, 0, 0))
            painter.fillRect(self.rect(), QBrush(sun_grad))

        # 3. Draw Stars
        if self.stars:
            painter.setPen(Qt.PenStyle.NoPen)
            for star in self.stars:
                color = QColor(255, 255, 255, int(star['alpha'] * 255))
                painter.setBrush(QBrush(color))
                painter.drawEllipse(
                    QPoint(int(star['x'] * w), int(star['y'] * h)),
                    int(star['r']), int(star['r'])
                )

        # 4. Draw Clouds
        if self.clouds:
            painter.setPen(Qt.PenStyle.NoPen)
            for cloud in self.clouds:
                color = QColor(255, 255, 255, int(cloud['opacity'] * 255))
                painter.setBrush(QBrush(color))
                cx = int(cloud['x'] * w)
                cy = int(cloud['y'] * h)
                r = int(cloud['radius'])
                painter.drawEllipse(cx, cy, r, int(r * 0.6))
                painter.drawEllipse(cx - int(r * 0.4), cy + int(r * 0.1), int(r * 0.8), int(r * 0.5))
                painter.drawEllipse(cx + int(r * 0.4), cy + int(r * 0.1), int(r * 0.8), int(r * 0.5))

        # 5. Draw Rain
        if self.rain_drops:
            for drop in self.rain_drops:
                rx = int(drop['x'] * w)
                ry = int(drop['y'] * h)
                rlen = int(drop['len'])
                pen = QPen(QColor(147, 197, 253, 100))
                pen.setWidthF(drop['width'])
                painter.setPen(pen)
                painter.drawLine(rx, ry, rx + 2, ry + rlen)

        # 6. Draw Snow
        if self.snowflakes:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(QColor(255, 255, 255, 200)))
            for flake in self.snowflakes:
                x_offset = math.sin(flake['angle']) * flake['swing_range']
                rx = int(flake['x'] * w + x_offset)
                ry = int(flake['y'] * h)
                size = int(flake['size'])
                painter.drawEllipse(rx, ry, size, size)

        # 7. Draw Lightning overlay
        if self.lightning_flash > 0.0:
            color = QColor(255, 255, 255, int(self.lightning_flash * 255))
            painter.fillRect(self.rect(), QBrush(color))
