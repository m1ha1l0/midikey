"""The window: a Qt WebEngine view showing the letbe-ds page in ui/."""
import json
import threading
from pathlib import Path

from PyQt6.QtCore import QObject, QSettings, QTimer, QUrl, pyqtSignal, pyqtSlot
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWebChannel import QWebChannel
from PyQt6.QtWebEngineCore import QWebEngineSettings
from PyQt6.QtWebEngineWidgets import QWebEngineView

from .midi import Keyboards
from . import recorder
from .synth import Synth

EFFECT_DEFAULTS = {"reverb": 30, "chorus": 0, "volume": 50}
UI = Path(__file__).parent / "ui" / "index.html"


class Bridge(QObject):
    """What the page can see and call (window.bridge in JavaScript)."""

    stateChanged = pyqtSignal(str)
    saved = pyqtSignal(str)  # path of a finished recording ("" if it failed)

    def __init__(self, app):
        super().__init__()
        self.app = app

    @pyqtSlot(result=str)
    def state(self):
        return json.dumps(self.app.state())

    @pyqtSlot(str, int)
    def setEffect(self, name, value):
        self.app.set_effect(name, value)

    @pyqtSlot(int)
    def setTranspose(self, semitones):
        self.app.synth.transpose = max(-12, min(12, semitones))

    @pyqtSlot(int)
    def setProgram(self, program):
        self.app.set_program(program)

    @pyqtSlot()
    def record(self):
        self.app.record()

    @pyqtSlot()
    def stop(self):
        self.app.stop()

    @pyqtSlot()
    def openFolder(self):
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(recorder.FOLDER)))


class App:
    def __init__(self):
        self.saved = QSettings("midikey", "midikey")  # ~/.config/midikey/midikey.conf
        self.program = int(self.saved.value("program", 0))
        self.synth = Synth()
        self.synth.set_program(self.program)
        self.effects = {k: int(self.saved.value(k, v)) for k, v in EFFECT_DEFAULTS.items()}
        self.synth.set_effects(**self.effects)
        self.recording = None
        self.keyboards = Keyboards(self.on_midi)
        self.bridge = Bridge(self)

        self.view = QWebEngineView()
        self.view.setWindowTitle("midikey")
        self.view.resize(440, 700)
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
        return {"keyboards": self.keyboards.names(), "program": self.program, **self.effects, "transpose": self.synth.transpose}

    def on_midi(self, msg):  # runs on the MIDI thread
        sounded = self.synth.play(msg)
        if sounded and self.recording:
            self.recording.add("midi", sounded)

    def set_program(self, program):
        self.program = max(0, min(127, program))
        self.synth.set_program(self.program)
        self.saved.setValue("program", self.program)
        if self.recording:
            self.recording.add("program", self.program)

    def record(self):
        if not self.recording:
            self.recording = recorder.Recording(self.program, self.effects)

    def stop(self):
        take, self.recording = self.recording, None
        if take:
            threading.Thread(target=self._save, args=(take,), daemon=True).start()

    def _save(self, take):  # worker thread; the Qt signal hops back to the UI
        try:
            path = str(take.save())
        except Exception as error:  # disk full, no permission...
            print("midikey: could not save recording:", error)
            path = ""
        self.bridge.saved.emit(path)

    def set_effect(self, name, value):
        if name in self.effects:
            self.effects[name] = max(0, min(100, value))
            self.synth.set_effects(**self.effects)
            self.saved.setValue(name, self.effects[name])
            if self.recording:
                self.recording.add("effects", dict(self.effects))

    def poll(self):
        if self.keyboards.scan():
            self.bridge.stateChanged.emit(json.dumps(self.state()))

    def close(self):
        if self.recording:  # window closed mid-take: keep it
            self._save(self.recording)
        self.timer.stop()
        self.keyboards.close()
        self.synth.close()
