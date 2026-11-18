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
    def __init__(self, program, effects, loop_settings=None):
        self.start = time.monotonic()
        self.program = program
        self.loop_settings = dict(loop_settings or {})  # channel -> (program, effects) of loops
        self.effects = dict(effects)
        self.events = []  # (seconds, kind, value); kind is "midi", "program" or "effects"
        self.stopped = None

    def add(self, kind, value, at=None):
        """`at` is a time.monotonic() value; loops log events ahead of time."""
        self.events.append(((time.monotonic() if at is None else at) - self.start, kind, value))

    def cancel(self, at, chan):
        """A loop was muted: forget its events scheduled after `at`."""
        after = at - self.start
        self.events = [e for e in self.events
                       if not (e[1] == "midi" and e[0] > after and e[2][0] & 0x0F == chan)]

    def elapsed(self):
        return (self.stopped or time.monotonic()) - self.start

    def stop(self):
        self.stopped = time.monotonic()

    def save(self):
        """Render and write the WAV. Returns its path. Slow-ish: run off the UI thread."""
        end = self.elapsed()
        length = end + TAIL
        FOLDER.mkdir(parents=True, exist_ok=True)
        path = FOLDER / f"midikey-{datetime.now():%Y-%m-%d_%H-%M-%S}.wav"

        synth = Synth(realtime=False)
        synth.set_program(self.program)
        synth.set_effects(**self.effects)
        for chan, (program, effects) in self.loop_settings.items():
            synth.set_program(program, chan)
            synth.set_effects(**effects, chan=chan)
        done = 0  # frames written so far
        with wave.open(str(path), "wb") as out:
            out.setnchannels(2)
            out.setsampwidth(2)
            out.setframerate(RATE)
            # Loop events are logged ahead of time: keep only what happened before Stop,
            # then release the loop channels there.
            events = sorted((e for e in self.events if e[0] <= end), key=lambda e: e[0])
            for chan in (1, 2):
                events += [(end, "midi", [0xB0 | chan, 64, 0]), (end, "midi", [0xB0 | chan, 123, 0])]
            for at, kind, value in events + [(length, None, None)]:
                at = max(0.0, at)
                target = int(at * RATE)
                while done < target:
                    n = min(CHUNK, target - done)
                    out.writeframes(synth.render(n))
                    done += n
                if kind == "midi":
                    synth.raw(value)
                elif kind == "program":  # int (live) or (program, channel) for a loop
                    synth.set_program(*value) if isinstance(value, tuple) else synth.set_program(value)
                elif kind == "effects":  # dict (live) or (dict, channel) for a loop
                    synth.set_effects(**value[0], chan=value[1]) if isinstance(value, tuple) else synth.set_effects(**value)
                elif kind == "reset":
                    synth.reset()
                elif kind == "fx_on":
                    synth.fx_units(True)
        synth.close()
        return path
