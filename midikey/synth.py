"""Thin ctypes wrapper around libfluidsynth (Ubuntu ships no Python binding)."""
import ctypes
import ctypes.util
import os

SOUNDFONT = "/usr/share/sounds/sf2/FluidR3_GM.sf2"

_lib = ctypes.CDLL(ctypes.util.find_library("fluidsynth") or "libfluidsynth.so.3")
_P, _I, _D, _S = ctypes.c_void_p, ctypes.c_int, ctypes.c_double, ctypes.c_char_p


def _fn(name, res, *args):
    f = getattr(_lib, name)
    f.restype, f.argtypes = res, list(args)
    return f


new_settings = _fn("new_fluid_settings", _P)
set_str = _fn("fluid_settings_setstr", _I, _P, _S, _S)
set_int = _fn("fluid_settings_setint", _I, _P, _S, _I)
set_num = _fn("fluid_settings_setnum", _I, _P, _S, _D)
new_synth = _fn("new_fluid_synth", _P, _P)
new_driver = _fn("new_fluid_audio_driver", _P, _P, _P)
sfload = _fn("fluid_synth_sfload", _I, _P, _S, _I)
program_select = _fn("fluid_synth_program_select", _I, _P, _I, _I, _I, _I)
noteon = _fn("fluid_synth_noteon", _I, _P, _I, _I, _I)
noteoff = _fn("fluid_synth_noteoff", _I, _P, _I, _I)
cc = _fn("fluid_synth_cc", _I, _P, _I, _I, _I)
pitch_bend = _fn("fluid_synth_pitch_bend", _I, _P, _I, _I)
channel_pressure = _fn("fluid_synth_channel_pressure", _I, _P, _I, _I)
set_gain = _fn("fluid_synth_set_gain", None, _P, ctypes.c_float)
reverb_level = _fn("fluid_synth_set_reverb_group_level", _I, _P, _I, _D)
reverb_roomsize = _fn("fluid_synth_set_reverb_group_roomsize", _I, _P, _I, _D)
chorus_level = _fn("fluid_synth_set_chorus_group_level", _I, _P, _I, _D)
write_s16 = _fn("fluid_synth_write_s16", _I, _P, _I, _P, _I, _I, _P, _I, _I)
delete_driver = _fn("delete_fluid_audio_driver", None, _P)
delete_synth = _fn("delete_fluid_synth", None, _P)
delete_settings = _fn("delete_fluid_settings", None, _P)

# Lower = more responsive, but too low crackles. 64 frames @ 48 kHz ≈ 1.3 ms per period.
PERIOD_SIZE = int(os.environ.get("MIDIKEY_PERIOD", "64"))
PERIODS = 2
RATE = 48000


def _pipewire_init():
    """FluidSynth's PipeWire output needs the host program to call pw_init()."""
    try:
        pw = ctypes.CDLL("libpipewire-0.3.so.0")
        pw.pw_init.argtypes = [_P, _P]
        pw.pw_init(None, None)
    except OSError:
        pass  # no PipeWire: the PulseAudio/ALSA fallback takes over


class Synth:
    """One FluidSynth instance playing everything on channel 0."""

    def __init__(self, realtime=True):
        self.settings = new_settings()
        set_num(self.settings, b"synth.sample-rate", float(RATE))
        set_int(self.settings, b"audio.period-size", PERIOD_SIZE)
        set_int(self.settings, b"audio.periods", PERIODS)
        set_str(self.settings, b"audio.pipewire.media-role", b"Music")
        self.synth = new_synth(self.settings)
        self.sfid = sfload(self.synth, SOUNDFONT.encode(), 1)
        if self.sfid < 0:
            raise RuntimeError(f"Could not load the SoundFont {SOUNDFONT}")
        self.driver = None
        if realtime:
            self._open_output()
        self.set_program(0)
        self.transpose = 0
        self.held = {}  # pressed key -> key actually sounding
        # Full effect send on every channel (live + loop tracks); the sliders set the level.
        for chan in range(16):
            cc(self.synth, chan, 91, 127)
            cc(self.synth, chan, 93, 127)
        reverb_roomsize(self.synth, -1, 0.7)

    def _open_output(self):
        _pipewire_init()
        for name in (b"pipewire", b"pulseaudio", b"alsa"):  # first one that opens wins
            set_str(self.settings, b"audio.driver", name)
            self.driver = new_driver(self.settings, self.synth)
            if self.driver:
                self.backend = name.decode()
                return
        raise RuntimeError("Could not open any audio output")

    def render(self, frames):
        """Offline only: the next `frames` of 16-bit stereo audio as bytes."""
        buf = (ctypes.c_int16 * (2 * frames))()
        write_s16(self.synth, frames, buf, 0, 2, buf, 1, 2)
        return bytes(buf)

    def set_effects(self, reverb, chorus, volume):
        """All three are 0-100."""
        reverb_level(self.synth, -1, reverb / 100)
        chorus_level(self.synth, -1, chorus / 25)  # FluidSynth allows 0-10; 4 is plenty
        set_gain(self.synth, volume / 100)

    def set_program(self, program, chan=0):
        program_select(self.synth, chan, self.sfid, 0, program)

    def play(self, msg):
        """Live input: move to channel 0, apply transpose, play it.

        Returns the message as it was actually sounded (for loops and recording),
        or None if it was ignored.
        """
        if not msg:
            return None
        kind = msg[0] & 0xF0
        if kind in (0x80, 0x90) and len(msg) > 2:
            key = msg[1]
            if kind == 0x90 and msg[2]:
                # Remember the sounding key so the release matches even if transpose changes meanwhile.
                self.held[key] = sound = max(0, min(127, key + self.transpose))
            else:
                sound = self.held.pop(key, max(0, min(127, key + self.transpose)))
            out = [kind, sound, msg[2]]
        elif kind in (0xB0, 0xE0) and len(msg) > 2:
            out = [kind, msg[1], msg[2]]
        elif kind == 0xD0 and len(msg) > 1:
            out = [kind, msg[1]]
        else:
            return None
        self.raw(out)
        return out

    def raw(self, msg):
        """Play a message exactly as given, on its own channel."""
        kind, chan = msg[0] & 0xF0, msg[0] & 0x0F
        if kind == 0x90 and msg[2]:
            noteon(self.synth, chan, msg[1], msg[2])
        elif kind in (0x80, 0x90):
            noteoff(self.synth, chan, msg[1])
        elif kind == 0xB0:
            cc(self.synth, chan, msg[1], msg[2])
        elif kind == 0xE0:
            pitch_bend(self.synth, chan, msg[1] | (msg[2] << 7))
        elif kind == 0xD0:
            channel_pressure(self.synth, chan, msg[1])

    def close(self):
        if self.driver:
            delete_driver(self.driver)
        delete_synth(self.synth)
        delete_settings(self.settings)
