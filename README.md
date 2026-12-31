# midikey

**Plug in a USB MIDI keyboard, open midikey, play.** A small Linux app that turns any USB MIDI keyboard into an instrument, with 128 sounds, a 2-track looper and recording to WAV. No setup and no audio routing.

<p align="center">
  <img src="docs/screenshot.png" alt="The midikey window: a connected keyboard, the instrument picker with Rec, transpose, a looper with 2 playing tracks, and volume, reverb and chorus sliders" width="440">
</p>

<p align="center">
  <a href="https://github.com/m1ha1l0/midikey/releases/latest"><b>Download the latest release</b></a>
  ·
  <a href="#install">Install</a>
  ·
  <a href="#use">Use</a>
  ·
  <a href="#troubleshooting">Troubleshooting</a>
</p>

## Features

- **Plug and play:** finds USB MIDI keyboards by itself, also when you plug one in later or swap it
- **128 instruments:** the full General MIDI set, sorted A–Z and searchable by typing
- **Transpose:** up to 4 octaves up or down, for very deep and very high sounds
- **2-track looper:** each loop keeps the instrument, volume, reverb and chorus it was recorded with
- **Volume, reverb and chorus** sliders that react right away
- **Rec:** records everything you hear, loops included, to a WAV file in `~/Music/midikey/`
- **Reset:** stops every sound at once when a note hangs
- **Low latency:** about 1.3 ms of audio buffer, sound through PipeWire, PulseAudio or ALSA
- **Velocity, sustain pedal, pitch bend and mod wheel** on any MIDI channel
- **Remembers** your instrument and sliders between launches

## Install

For **Ubuntu 24.04** and systems based on it, like Kubuntu, TUXEDO OS and Linux Mint 22.

1. Download `midikey_1.1.3_all.deb` from the [latest release](https://github.com/m1ha1l0/midikey/releases/latest), or in a terminal:
   ```sh
   wget https://github.com/m1ha1l0/midikey/releases/download/v1.1.3/midikey_1.1.3_all.deb
   ```
2. Install it from the folder you downloaded it to:
   ```sh
   sudo apt install ./midikey_1.1.3_all.deb
   ```
   apt downloads what midikey needs (PyQt6 with WebEngine, python3-rtmidi, FluidSynth and the General MIDI sounds), so the computer needs internet during the install.
3. Open midikey from the app menu under **Multimedia**, or run `midikey` in a terminal.

To uninstall, run `sudo apt remove midikey`. Your recordings in `~/Music/midikey/` and your settings in `~/.config/midikey/` stay.

If the install stops with `Could not get lock`, the system's software updater is busy. Wait until it finishes, or close Discover or the Software app, then run the install again.

Stock Ubuntu 24.04 has an older Qt web engine (6.4) than TUXEDO OS, so the dropdown shadow and the keyboard-focus ring don't draw there. Everything else looks and works the same.

## Use

- **Keyboard:** plug it in at any time. The badge shows **Connected** and the keyboard's name within a second. Unplugging and replugging works without a restart.
- **Instrument:** click the field and type to search. "pi" finds every instrument with a word starting with "pi", and "ac gu" finds the acoustic guitars. Pick with the arrow keys and Enter, or click.
- **Transpose:** shifts what you play by up to 48 semitones up or down. It starts at 0 on every launch.
- **Looper, 2 tracks:**
  - Press **Add loop**, play, then press **Close loop**. What you played repeats, and that first loop sets the length.
  - The other track then records 1 full loop on top, in sync, and closes by itself. You can also press **Close loop** early.
  - Each track keeps the sound it was recorded with: instrument, transpose, volume, reverb and chorus as they were when you pressed **Add loop**. Moving the sliders afterwards only changes what you play live and the next loop.
  - **Mute** and **Unmute** keep the loop in time. The trash button clears a track. Clear both to start again with a new length.
- **Volume, Reverb, Chorus:** take effect right away.
- **Reset** (top right): use it when a note hangs or the sound glitches.
  - Every sound stops at once, and the sustain pedal, pitch bend and mod wheel reset.
  - Both loop tracks are cleared.
  - The audio output reconnects.
  - Reverb and chorus come back after 1 second. Your instrument and sliders stay as they are.
- **Rec:** press it, play, press **Stop**. The time shows in the button. Loops that are playing are recorded too. The file is saved as `~/Music/midikey/midikey-YYYY-MM-DD_HH-MM-SS.wav`, and **Open folder** shows it in your file manager.

## Troubleshooting

**No sound**
- Press **Reset** first. It reconnects the audio output.
- Start midikey from a terminal and read the first line. It should say `Using PipeWire audio driver`. PulseAudio or ALSA also work.
- Check that **FluidSynth** isn't muted in the system volume mixer, and that the Volume slider isn't at 0.
- `Could not load the SoundFont` means the sound file is missing. Fix it with `sudo apt install --reinstall fluid-soundfont-gm`.

**Keyboard not detected**
- Run `aconnect -l`. Your keyboard should be listed as a client. If it isn't, Linux doesn't see it. Try another cable or USB port, and check `dmesg | tail` after plugging it in.
- Many USB cables only charge and carry no data. Use one you know works for data.
- Some keyboards have a power switch or a "USB MIDI" mode. Make sure it's on.

**Latency or crackles**
- The default buffer is 64 frames, about 1.3 ms at 48 kHz. If you hear crackles or dropouts, start midikey with a bigger buffer:
  ```sh
  MIDIKEY_PERIOD=128 midikey
  ```
  Try 256 if 128 still crackles.
- Close other heavy audio apps. Bluetooth headphones always add delay, so use wired output for playing.

**Harmless terminal messages**
- `pw_stream_destroy called from wrong context` appears on exit. It comes from FluidSynth 2.3's cleanup and does no harm.
- `mesa-intel: warning: ... vulkan support is incomplete` appears on older Intel graphics. midikey doesn't use Vulkan.

## Develop

```sh
sudo apt install python3-pyqt6 python3-pyqt6.qtwebengine python3-pyqt6.qtwebchannel python3-rtmidi libfluidsynth3 fluid-soundfont-gm
./run.sh          # run from the source tree
./build-deb.sh    # build midikey_<version>_all.deb
```

Python 3 and PyQt6, with every dependency from Ubuntu's own packages and nothing from pip.

| File | Does |
|---|---|
| `midikey/synth.py` | FluidSynth through ctypes, since Ubuntu has no Python binding in apt |
| `midikey/midi.py` | Keyboard discovery and hot-plug, checked every second |
| `midikey/looper.py` | 2-track looper, played by FluidSynth's sequencer on channels 1 and 2 |
| `midikey/recorder.py` | Logs what is played and renders it to a WAV on Stop |
| `midikey/window.py` | Qt WebEngine window and the bridge the page talks to |
| `midikey/ui/` | The interface (`index.html`, `app.js`, `app.css`, `gm.js`) |
| `midikey/ui/theme/` | midikey's letbe-ds theme (`theme.css`, a generated file) and its fonts |
| `packaging/` | Launcher, menu entry and icon for the .deb |

- **Channels:** live playing is MIDI channel 0 and the loops are channels 1 and 2. Each has its own effects group (`synth.effects-groups = 3`) and its own channel volume (CC7), so a loop keeps the settings it was recorded with.
- **Recording** logs what you play and renders it again with a second synth, instead of capturing live audio. This keeps Python off the audio path, so recording adds no latency.
- **Interface:** built with the [letbe-ds](https://github.com/m1ha1l0/letbe-ds) design system, v1.28.1, bundled in `midikey/ui/` so the app works offline. midikey's own theme (`midikey/ui/theme/`) gives it the pink accent, rounded fields and the Nunito and Baloo 2 fonts, which are bundled too.

## License

[MIT](LICENSE). The bundled letbe-ds code (`midikey/ui/letbe-ds@1.28.1/`) is also MIT and keeps its own `LICENSE`. All 4 bundled fonts are under the SIL Open Font License 1.1, each with its licence file next to it: Inter and Roboto Mono from letbe-ds in `midikey/ui/letbe-ds@1.28.1/assets/fonts/`, and Nunito and Baloo 2 from midikey's theme in `midikey/ui/theme/fonts/`. The bundled icons are from Lucide, Simple Icons and Bootstrap Icons, with their licences in `midikey/ui/letbe-ds@1.28.1/assets/icons/` and `THIRD-PARTY-LICENSES.md` in the letbe-ds folder. The General MIDI sounds come from Ubuntu's `fluid-soundfont-gm` package and are not part of this repository.
