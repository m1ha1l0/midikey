# midikey

Plug in a USB MIDI keyboard, open midikey, play. Sound comes from FluidSynth with the free General MIDI SoundFont. The window uses the letbe-ds design system (v1.24.0, bundled for offline use).

## Install

```sh
./build-deb.sh
sudo apt install ./midikey_1.1.1_all.deb
```

apt pulls in everything midikey needs: PyQt6 with WebEngine, python3-rtmidi, libfluidsynth3 and fluid-soundfont-gm. midikey then appears in the app menu under **Multimedia**, or you can run `midikey` in a terminal.

Uninstall with `sudo apt remove midikey`. Your recordings in `~/Music/midikey/` and your settings in `~/.config/midikey/` stay.

### Without internet

```sh
./build-offline.sh      # needs internet once, on this computer
```

This makes `midikey-<version>-offline.tar`, about 210 MB. It contains midikey and the 63 packages a fresh Ubuntu 24.04 desktop is missing for it, all taken from Ubuntu's own archive. On the other computer:

```sh
tar -xf midikey-1.1.1-offline.tar
cd midikey-1.1.1-offline
./install.sh
```

The installer works without internet. It adds only what that computer is missing and never removes anything. If midikey needs it, it updates a few base libraries to Ubuntu's own newer versions, the same as a normal `apt upgrade`. The build checks all of this against the official 24.04 desktop package list before it finishes.

Stock Ubuntu 24.04 has an older Qt web engine (6.4) than TUXEDO OS, so the dropdown shadow and the keyboard-focus ring don't draw there. Everything else looks and works the same.

## Use

- **Keyboard:** plug it in at any time. The badge shows **Connected** and the keyboard's name within a second. Unplugging and replugging works without a restart.
- **Instrument:** the 128 General MIDI instruments, in alphabetical order. Click the field and type to search: "pi" finds every instrument with a word starting with "pi", and "ac gu" finds the acoustic guitars. Pick with the arrow keys and Enter, or click.
- **Transpose:** shift what you play up to 48 semitones (4 octaves) up or down, enough for very deep and very high sounds. It starts at 0 on every launch.
- **Looper, 2 tracks:**
  - Press **Loop**, play, press **Close loop**. What you played repeats, and that first loop sets the length.
  - The other track then records one full loop on top, in sync, and closes by itself. You can also press **Close loop** early.
  - Each track keeps the sound it was recorded with: instrument, transpose, volume, reverb and chorus as they were when you pressed **Add loop**. Moving the sliders afterwards only changes what you play live and the next loop.
  - **Mute** and **Unmute** keep the loop in time. The trash button clears a track. Clearing both lets you start with a new length.
- **Volume, Reverb, Chorus:** take effect right away.
- **Reset** (top right): use it when a note hangs or the sound glitches.
  - Every sound stops at once and the sustain pedal, pitch bend and mod wheel reset.
  - Both loop tracks are cleared.
  - The audio output reconnects.
  - Reverb and chorus come back after 1 second. Your instrument and sliders stay as they are.
- **Rec:** the button right of Instrument. Press it, play, press **Stop**. The time shows in the button. Loops that are playing are recorded too. The WAV goes to `~/Music/midikey/midikey-YYYY-MM-DD_HH-MM-SS.wav`, and **Open folder** shows it in your file manager.
- **Remembered between launches:** the instrument and the 3 sliders.

Velocity, the sustain pedal, pitch bend and the mod wheel work on any channel the keyboard sends on.

## Troubleshooting

**No sound**
- Press **Reset** first. It reconnects the audio output.
- Start midikey from a terminal and read the first line. It should say `Using PipeWire audio driver`. PulseAudio or ALSA also work.
- Check that **FluidSynth** isn't muted in the system volume mixer, and that the Volume slider isn't at 0.
- `Could not load the SoundFont` means the sound file is missing. Fix it with `sudo apt install --reinstall fluid-soundfont-gm`.

**Keyboard not detected**
- Run `aconnect -l`. Your keyboard should be listed as a client, for example `'Keystation Mini 32 MK3'`. If it isn't, Linux doesn't see it: try another cable or USB port, and check `dmesg | tail` after plugging it in.
- Some keyboards have a power switch or a "USB MIDI" mode. Make sure it's on.

**Latency or crackles**
- The default buffer is 64 frames, about 1.3 ms at 48 kHz. If you hear crackles or dropouts, use a bigger buffer:
  ```sh
  MIDIKEY_PERIOD=128 midikey
  ```
  Try 256 if 128 still crackles.
- Close other heavy audio apps. Bluetooth headphones always add delay, so use wired output for playing.

**Harmless terminal messages**
- `pw_stream_destroy called from wrong context` appears on exit. It comes from FluidSynth 2.3's cleanup and does no harm.

## Develop

```sh
./run.sh          # run from the source tree
./build-deb.sh    # build the package
```

| File | Does |
|---|---|
| `midikey/synth.py` | FluidSynth through ctypes (Ubuntu has no Python binding in apt) |
| `midikey/midi.py` | Keyboard discovery and hot-plug, polled every second |
| `midikey/recorder.py` | Logs what is played, renders it to a WAV on Stop |
| `midikey/looper.py` | 2-track looper, played by FluidSynth's sequencer on channels 1 and 2 |

Live playing is MIDI channel 0 and the loops are channels 1 and 2. Each has its own effects group (`synth.effects-groups = 3`) and its own channel volume (CC7), so a loop keeps the settings it was recorded with.
| `midikey/window.py` | Qt WebEngine window and the bridge the page talks to |
| `midikey/ui/` | The letbe-ds page (`index.html`, `app.js`, `app.css`, `gm.js`) |

Recording logs what you play and re-renders it with a second synth instead of capturing live audio. This keeps Python off the audio path, so recording adds no latency. Gaps found in letbe-ds go in `letbe-ds-findings.md`.
