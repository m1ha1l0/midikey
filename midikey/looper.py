"""Two-track MIDI looper.

The first loop closed sets the loop length; the other track records on top of it,
in sync, and closes itself after one full loop. Loops are stored as MIDI events
and played by FluidSynth's sequencer, so their timing is sample-exact and does
not depend on Python or the UI being responsive.

Track 1 plays on MIDI channel 1, track 2 on channel 2 (live playing is channel 0),
so each keeps the instrument it was recorded with.
"""
import ctypes
import threading
import time

from . import synth as fs

AHEAD_MS = 1000   # schedule this far into the future
EDGE_MS = 5       # notes still held when a loop closes are released this early
MIN_LOOP_MS = 250


class Track:
    def __init__(self, chan):
        self.chan = chan
        self.state = "empty"  # empty | recording | playing | muted
        self.program = 0
        self.effects = {}     # volume/reverb/chorus frozen when recording started
        self.events = []      # (offset_ms, msg) inside one loop
        self.source = None    # sequencer client id, to cancel this track's events
        self.next_cycle = 0


class Looper:
    def __init__(self, synth, log, cancel):
        """log(mono_time, msg) and cancel(mono_time, chan) feed the WAV recorder."""
        self.synth, self.log, self.cancel = synth, log, cancel
        self.seq = fs.new_sequencer(0)  # 0: time follows the audio clock
        self.dest = fs.seq_register_synth(self.seq, synth.synth)
        self.event = fs.new_event()
        self.tracks = [Track(1), Track(2)]
        for i, t in enumerate(self.tracks):
            t.source = fs.seq_register_client(self.seq, f"loop{i + 1}".encode(), None, None)
        self.lock = threading.Lock()
        self.length = None  # ms; set by the first loop
        self.origin = 0     # sequencer tick where loop cycle 0 starts
        self.pending = []   # (tick, msg) scheduled and not yet played, for recordings started mid-loop

    # ── clock ──
    def now(self):
        return fs.seq_tick(self.seq), time.monotonic()

    def to_mono(self, tick):
        t, m = self.now()
        return m + (tick - t) / 1000

    def phase(self, tick):
        return (tick - self.origin) % self.length

    # ── input from the keyboard (MIDI thread) ──
    def input(self, msg):
        with self.lock:
            tick = fs.seq_tick(self.seq)
            for t in self.tracks:
                if t.state != "recording":
                    continue
                if self.length is None:          # defining loop: offset from its start
                    offset = tick - t.start
                elif tick - t.start >= self.length:
                    continue                     # one full loop is all an overdub takes
                else:
                    offset = self.phase(tick)
                ch = [(msg[0] & 0xF0) | t.chan] + list(msg[1:])
                t.events.append((offset, ch))
                kind = msg[0] & 0xF0
                if kind == 0x90 and msg[2]:
                    t.held.add(msg[1])
                elif kind in (0x80, 0x90):
                    t.held.discard(msg[1])
                elif kind == 0xB0 and msg[1] == 64:
                    t.pedal = msg[2] >= 64

    # ── buttons ──
    def press(self, i, program, effects):
        t = self.tracks[i]
        if t.state == "empty":
            with self.lock:
                t.events, t.held, t.pedal = [], set(), False
                t.program = program
                t.effects = dict(effects)
                t.start = fs.seq_tick(self.seq)
                t.state = "recording"
        elif t.state == "recording":
            self.close(i)
        elif t.state == "playing":
            self.stop(i)
            t.state = "muted"
        elif t.state == "muted":
            t.state = "playing"
            t.next_cycle = self.cycle(fs.seq_tick(self.seq))
            self.schedule()

    def clear(self, i):
        t = self.tracks[i]
        if t.state == "playing":
            self.stop(i)
        t.state, t.events = "empty", []
        if all(x.state == "empty" for x in self.tracks):
            self.length = None

    def close(self, i):
        t = self.tracks[i]
        with self.lock:
            tick = fs.seq_tick(self.seq)
            if self.length is None:
                self.length = max(MIN_LOOP_MS, tick - t.start)
                self.origin = t.start + self.length  # cycle 0 starts right now
                end = self.length - EDGE_MS
                first = True
            else:
                end = (self.phase(min(tick, t.start + self.length)) - EDGE_MS) % self.length
                first = False
            t.events += [(end, [0x80 | t.chan, k, 0]) for k in t.held]
            if t.pedal:
                t.events.append((end, [0xB0 | t.chan, 64, 0]))
            t.events.sort(key=lambda e: e[0])
            t.state = "playing"
        self.synth.set_program(t.program, t.chan)
        self.synth.set_effects(**t.effects, chan=t.chan)
        now = time.monotonic()
        self.log(now, ("program", (t.program, t.chan)))
        self.log(now, ("effects", (t.effects, t.chan)))
        t.next_cycle = 0 if first else self.cycle(tick)
        self.schedule()

    def stop(self, i):
        """Silence a track now and drop everything it had scheduled."""
        t = self.tracks[i]
        fs.seq_remove(self.seq, t.source, -1, -1)
        now = time.monotonic()
        for msg in ([0xB0 | t.chan, 64, 0], [0xB0 | t.chan, 123, 0]):  # pedal up, all notes off
            self.synth.raw(msg)
            self.log(now, ("midi", msg))
        self.cancel(now, t.chan)
        self.pending = [p for p in self.pending if p[1][0] & 0x0F != t.chan]

    # ── scheduling (UI timer, every 50 ms) ──
    def cycle(self, tick):
        return max(0, (tick - self.origin) // self.length)

    def tick(self):
        """Close overdubs that ran a full loop, keep loops scheduled ahead. True if state changed."""
        changed = False
        now = fs.seq_tick(self.seq)
        for i, t in enumerate(self.tracks):
            if t.state == "recording" and self.length and now - t.start >= self.length:
                self.close(i)
                changed = True
        self.schedule()
        return changed

    def schedule(self):
        if self.length is None:
            return
        now = fs.seq_tick(self.seq)
        horizon = now + AHEAD_MS
        self.pending = [p for p in self.pending if p[0] >= now]
        for t in self.tracks:
            if t.state != "playing":
                continue
            while self.origin + t.next_cycle * self.length < horizon:
                base = self.origin + t.next_cycle * self.length
                for offset, msg in t.events:
                    at = base + offset
                    if at >= now:
                        self._send(t.source, msg, at)
                        self.pending.append((at, msg))
                        self.log(self.to_mono(at), ("midi", msg))
                t.next_cycle += 1

    def _send(self, source, msg, at):
        e, kind, chan = self.event, msg[0] & 0xF0, msg[0] & 0x0F
        fs.event_source(e, source)
        fs.event_dest(e, self.dest)
        if kind == 0x90 and msg[2]:
            fs.event_noteon(e, chan, msg[1], msg[2])
        elif kind in (0x80, 0x90):
            fs.event_noteoff(e, chan, msg[1])
        elif kind == 0xB0:
            fs.event_cc(e, chan, msg[1], msg[2])
        elif kind == 0xE0:
            fs.event_bend(e, chan, msg[1] | (msg[2] << 7))
        elif kind == 0xD0:
            fs.event_pressure(e, chan, msg[1])
        else:
            return
        fs.seq_send_at(self.seq, e, at, 1)

    # ── for the UI and the recorder ──
    def state(self):
        now = fs.seq_tick(self.seq)
        rec = next((t for t in self.tracks if t.state == "recording" and self.length is None), None)
        return {
            "loops": [{"state": t.state, "program": t.program} for t in self.tracks],
            "loopLength": self.length,
            # position inside the loop right now (or time since the first loop started)
            "loopPos": self.phase(now) if self.length else (now - rec.start if rec else None),
        }

    def playing_settings(self):
        """{channel: (program, effects)} of loops that exist, for a recording that starts now."""
        return {t.chan: (t.program, t.effects) for t in self.tracks if t.state in ("playing", "muted")}

    def upcoming(self):
        """Already-scheduled events, as (mono_time, msg), for a recording that starts now."""
        return [(self.to_mono(at), msg) for at, msg in self.pending]

    def close_all(self):
        fs.delete_event(self.event)
        fs.delete_sequencer(self.seq)
