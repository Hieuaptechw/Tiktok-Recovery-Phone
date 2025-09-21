import sys
from PyQt6.QtWidgets import QApplication, QMainWindow
from ui.main_window import TikTokMainWindow

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TikTokMainWindow()
    window.show()
    sys.exit(app.exec()) 