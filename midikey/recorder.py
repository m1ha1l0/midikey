"""Recording: log what is played, then render it to a WAV on Stop.

Rendering the log offline with a second synth keeps Python off the live
audio path (no added latency) and gives a clean copy of exactly what was heard.
"""
import time
import wave
from datetime import datetime
from pathlib import Path

from .synth import RATE, Synth

FOLDER = Path.home() / "Music" / "midikey"
TAIL = 3.0   # seconds after Stop, so notes and reverb can ring out
CHUNK = 4096


class Recording:
    def __init__(self, program, effects):
        self.start = time.monotonic()
        self.program = program
        self.effects = dict(effects)
        self.events = []  # (seconds, kind, value); kind is "midi", "program" or "effects"

    def add(self, kind, value):
        self.events.append((time.monotonic() - self.start, kind, value))

    def elapsed(self):
        return time.monotonic() - self.start

    def save(self):
        """Render and write the WAV. Returns its path. Slow-ish: run off the UI thread."""
        length = self.elapsed() + TAIL
        FOLDER.mkdir(parents=True, exist_ok=True)
        path = FOLDER / f"midikey-{datetime.now():%Y-%m-%d_%H-%M-%S}.wav"

        synth = Synth(realtime=False)
        synth.set_program(self.program)
        synth.set_effects(**self.effects)
        done = 0  # frames written so far
        with wave.open(str(path), "wb") as out:
            out.setnchannels(2)
            out.setsampwidth(2)
            out.setframerate(RATE)
            for at, kind, value in self.events + [(length, None, None)]:
                target = int(at * RATE)
                while done < target:
                    n = min(CHUNK, target - done)
                    out.writeframes(synth.render(n))
                    done += n
                if kind == "midi":
                    synth.midi(value)
                elif kind == "program":
                    synth.set_program(value)
                elif kind == "effects":
                    synth.set_effects(**value)
        synth.close()
        return path
