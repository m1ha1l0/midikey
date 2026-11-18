import sys

from PyQt6.QtWidgets import QApplication

from .window import App


def main():
    qt = QApplication(sys.argv)
    qt.setApplicationName("midikey")
    qt.setDesktopFileName("midikey")
    app = App()
    app.view.show()
    code = qt.exec()
    app.close()
    sys.exit(code)


if __name__ == "__main__":
    main()
