"""Find MIDI keyboards and keep them connected as they come and go."""
import re

import rtmidi

# Ports that are never a real keyboard.
IGNORE = ("Midi Through", "PipeWire", "RtMidi", "midikey")


def _clean(port):
    # "Keystation 49:Keystation 49 MIDI 1 20:0" -> "Keystation 49"
    return re.sub(r"\s+\d+:\d+$", "", port).split(":")[0].strip()


class Keyboards:
    """Call scan() regularly. It opens new ports and drops vanished ones."""

    def __init__(self, on_message):
        self.on_message = on_message
        self.open = {}  # port name -> MidiIn
        self.probe = rtmidi.MidiIn(rtmidi.API_LINUX_ALSA, "midikey")

    def scan(self):
        """Returns True when the set of connected keyboards changed."""
        # Keep each port's real index: open_port() counts every port, ignored ones too.
        ports = {name: i for i, name in enumerate(self.probe.get_ports()) if not name.startswith(IGNORE)}
        changed = False
        for name in list(self.open):
            if name not in ports:
                self.open.pop(name).close_port()
                changed = True
        for name, index in ports.items():
            if name not in self.open:
                port = rtmidi.MidiIn(rtmidi.API_LINUX_ALSA, "midikey")
                port.ignore_types(sysex=True, timing=True, active_sense=True)
                port.set_callback(lambda event, _: self.on_message(event[0]))
                port.open_port(index, "in")
                self.open[name] = port
                changed = True
        return changed

    def names(self):
        return sorted({_clean(p) for p in self.open})

    def close(self):
        for port in self.open.values():
            port.close_port()
        self.open.clear()
