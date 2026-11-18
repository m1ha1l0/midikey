"""Thin ctypes wrapper around libfluidsynth (Ubuntu ships no Python binding)."""
import ctypes
import math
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
# Sequencer: plays loop events at exact sample times, from the audio thread.
_H, _U = ctypes.c_short, ctypes.c_uint
new_sequencer = _fn("new_fluid_sequencer2", _P, _I)
seq_register_synth = _fn("fluid_sequencer_register_fluidsynth", _H, _P, _P)
seq_register_client = _fn("fluid_sequencer_register_client", _H, _P, _S, _P, _P)
seq_tick = _fn("fluid_sequencer_get_tick", _U, _P)
seq_send_at = _fn("fluid_sequencer_send_at", _I, _P, _P, _U, _I)
seq_remove = _fn("fluid_sequencer_remove_events", None, _P, _H, _H, _I)
delete_sequencer = _fn("delete_fluid_sequencer", None, _P)
new_event = _fn("new_fluid_event", _P)
delete_event = _fn("delete_fluid_event", None, _P)
event_source = _fn("fluid_event_set_source", None, _P, _H)
event_dest = _fn("fluid_event_set_dest", None, _P, _H)
event_noteon = _fn("fluid_event_noteon", None, _P, _I, _H, _H)
event_noteoff = _fn("fluid_event_noteoff", None, _P, _I, _H)
event_cc = _fn("fluid_event_control_change", None, _P, _I, _H, _I)
event_bend = _fn("fluid_event_pitch_bend", None, _P, _I, _I)
event_pressure = _fn("fluid_event_channel_pressure", None, _P, _I, _I)
all_sounds_off = _fn("fluid_synth_all_sounds_off", _I, _P, _I)
delete_driver = _fn("delete_fluid_audio_driver", None, _P)
delete_synth = _fn("delete_fluid_synth", None, _P)
delete_settings = _fn("delete_fluid_settings", None, _P)

# Lower = more responsive, but too low crackles. 64 frames @ 48 kHz ≈ 1.3 ms per period.
PERIOD_SIZE = int(os.environ.get("MIDIKEY_PERIOD", "64"))
PERIODS = 2
FX_GROUPS = 3  # channel n uses effects group n % 3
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
        # 3 reverb/chorus units: channel 0 (live), 1 and 2 (loops) each get their own,
        # so a loop keeps the effect levels it was recorded with.
        set_int(self.settings, b"synth.effects-groups", FX_GROUPS)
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
        self._setup_channels()

    def _setup_channels(self):
        # Full effect send on every channel; each group's level is the slider.
        set_gain(self.synth, 1.0)  # loudness is per channel (CC7), see set_effects
        for chan in range(16):
            cc(self.synth, chan, 91, 127)
            cc(self.synth, chan, 93, 127)
        reverb_roomsize(self.synth, -1, 0.7)
        self.fx = {}      # group -> (reverb, chorus) levels, for fx_units(True)
        self.volumes = {}  # channel -> CC7 value, restored after a reset

    def fx_units(self, on):
        """All reverb/chorus units silent (tails die instantly) or back to their levels."""
        for group in range(FX_GROUPS):
            r, c = self.fx.get(group, (0, 0)) if on else (0, 0)
            reverb_level(self.synth, group, r / 100)
            chorus_level(self.synth, group, c / 25)  # FluidSynth allows 0-10; 4 is plenty

    def _open_output(self):
        _pipewire_init()
        for name in (b"pipewire", b"pulseaudio", b"alsa"):  # first one that opens wins
            set_str(self.settings, b"audio.driver", name)
            self.driver = new_driver(self.settings, self.synth)
            if self.driver:
                self.backend = name.decode()
                return
        raise RuntimeError("Could not open any audio output")

    def reset(self):
        """Panic: cut every note now, reset controllers, silence reverb/chorus tails
        (units off; the caller turns them back on a moment later), reopen the output.
        Channel volumes are kept."""
        self.held.clear()
        all_sounds_off(self.synth, -1)
        for chan in range(16):
            cc(self.synth, chan, 64, 0)    # sustain pedal up
            cc(self.synth, chan, 121, 0)   # reset controllers: pitch bend, mod wheel...
            cc(self.synth, chan, 91, 127)  # ...but keep full effect sends
            cc(self.synth, chan, 93, 127)
        for chan, volume in self.volumes.items():
            cc(self.synth, chan, 7, volume)
        self.fx_units(False)
        if self.driver:
            delete_driver(self.driver)
            self.driver = None
            self._open_output()

    def render(self, frames):
        """Offline only: the next `frames` of 16-bit stereo audio as bytes."""
        buf = (ctypes.c_int16 * (2 * frames))()
        write_s16(self.synth, frames, buf, 0, 2, buf, 1, 2)
        return bytes(buf)

    def set_effects(self, reverb, chorus, volume, chan=0):
        """All three 0-100, for one channel (0 = live playing, 1-2 = loops)."""
        self.fx[chan % FX_GROUPS] = (reverb, chorus)
        reverb_level(self.synth, chan % FX_GROUPS, reverb / 100)
        chorus_level(self.synth, chan % FX_GROUPS, chorus / 25)
        # Channel volume: loudness follows (cc/127)^2, so sqrt keeps the slider linear.
        # 100 is the General MIDI default channel volume (what the old master gain used).
        self.volumes[chan] = round(100 * math.sqrt(volume / 100))
        cc(self.synth, chan, 7, self.volumes[chan])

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
