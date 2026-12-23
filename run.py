import sys
import os
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QIcon

# Ensure we can import from the root project directory
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from src.ui.main_window import MainWindow

def main():
    # 1. Enable High-DPI scaling for sharp screen rendering
    os.environ["QT_AUTO_SCREEN_SCALE_FACTOR"] = "1"

    app = QApplication(sys.argv)

    # 2. Set application icon
    icon_path = os.path.join(os.path.dirname(__file__), 'src', 'assets', 'icon.png')
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))

    # 3. Configure premium typography fallbacks
    default_font = QFont("Segoe UI", 10)
    default_font.setStyleHint(QFont.StyleHint.SansSerif)
    app.setFont(default_font)

    # 4. Load and apply the global glassmorphic QSS stylesheet
    qss_path = os.path.join(os.path.dirname(__file__), 'src', 'styles.qss')
    if os.path.exists(qss_path):
        try:
            with open(qss_path, 'r', encoding='utf-8') as f:
                app.setStyleSheet(f.read())
        except Exception as e:
            print(f"Warning: Failed to load global QSS. Error: {e}")

    # 5. Construct and present the Main Window
    window = MainWindow()
    window.show()
    window.raise_()
    window.activateWindow()

    # 6. Boot the Qt Event Loop
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
