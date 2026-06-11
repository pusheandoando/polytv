# polytv/__main__.py
import os
import sys
os.environ.setdefault("QT_MEDIA_BACKEND", "ffmpeg")

from PySide6.QtWidgets import QApplication

from polytv import router
from polytv.ui.main_window import MainWindow





def main():
    router.init()

    app = QApplication(sys.argv)
    app.setApplicationName("PolyTV")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("PolyTV")

    window = MainWindow()
    window.show()

    sys.exit(app.exec())





if __name__ == "__main__":
    main()