"""The window: a Qt WebEngine view showing the letbe-ds page in ui/."""
import json
from pathlib import Path

from PyQt6.QtCore import QObject, QSettings, QTimer, QUrl, pyqtSignal, pyqtSlot
from PyQt6.QtWebChannel import QWebChannel
from PyQt6.QtWebEngineCore import QWebEngineSettings
from PyQt6.QtWebEngineWidgets import QWebEngineView

from .midi import Keyboards
from .synth import Synth

UI = Path(__file__).parent / "ui" / "index.html"


class Bridge(QObject):
    """What the page can see and call (window.bridge in JavaScript)."""

    stateChanged = pyqtSignal(str)

    def __init__(self, app):
        super().__init__()
        self.app = app

    @pyqtSlot(result=str)
    def state(self):
        return json.dumps(self.app.state())

    @pyqtSlot(int)
    def setProgram(self, program):
        self.app.set_program(program)


class App:
    def __init__(self):
        self.saved = QSettings("midikey", "midikey")  # ~/.config/midikey/midikey.conf
        self.program = int(self.saved.value("program", 0))
        self.synth = Synth()
        self.synth.set_program(self.program)
        self.keyboards = Keyboards(self.synth.midi)
        self.bridge = Bridge(self)

        self.view = QWebEngineView()
        self.view.setWindowTitle("midikey")
        self.view.resize(440, 360)
        s = self.view.settings()
        s.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessFileUrls, True)
        channel = QWebChannel(self.view.page())
        channel.registerObject("bridge", self.bridge)
        self.view.page().setWebChannel(channel)
        self.view.load(QUrl.fromLocalFile(str(UI)))

        self.timer = QTimer(interval=1000, timeout=self.poll)
        self.timer.start()
        self.poll()

    def state(self):
        return {"keyboards": self.keyboards.names(), "program": self.program}

    def set_program(self, program):
        self.program = max(0, min(127, program))
        self.synth.set_program(self.program)
        self.saved.setValue("program", self.program)

    def poll(self):
        if self.keyboards.scan():
            self.bridge.stateChanged.emit(json.dumps(self.state()))

    def close(self):
        self.timer.stop()
        self.keyboards.close()
        self.synth.close()
