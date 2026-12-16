#!/bin/sh
# Build midikey_<version>_all.deb in this folder. Usage: ./build-deb.sh
set -eu
cd "$(dirname "$0")"
VERSION=1.1.2
ROOT=build/midikey_${VERSION}_all
rm -rf build && mkdir -p "$ROOT/DEBIAN"

# App code and the vendored letbe-ds UI
mkdir -p "$ROOT/usr/lib/midikey"
cp -r midikey "$ROOT/usr/lib/midikey/"
find "$ROOT" -name __pycache__ -prune -exec rm -rf {} +

install -Dm755 packaging/midikey.sh      "$ROOT/usr/bin/midikey"
install -Dm644 packaging/midikey.desktop "$ROOT/usr/share/applications/midikey.desktop"
install -Dm644 packaging/midikey.svg     "$ROOT/usr/share/icons/hicolor/scalable/apps/midikey.svg"
install -Dm644 README.md                 "$ROOT/usr/share/doc/midikey/README.md"
install -Dm644 LICENSE                   "$ROOT/usr/share/doc/midikey/copyright"

cat > "$ROOT/DEBIAN/control" <<CONTROL
Package: midikey
Version: $VERSION
Architecture: all
Section: sound
Priority: optional
Maintainer: midikey <noreply@localhost>
Depends: python3 (>= 3.10), python3-pyqt6, python3-pyqt6.qtwebengine, python3-pyqt6.qtwebchannel, python3-rtmidi, libfluidsynth3, fluid-soundfont-gm
Installed-Size: $(du -sk "$ROOT/usr" | cut -f1)
Description: Plug-and-play MIDI keyboard player
 Plug in a USB MIDI keyboard and play: FluidSynth with the General MIDI
 SoundFont, instrument picker, reverb, chorus, volume and recording to WAV.
CONTROL

dpkg-deb --root-owner-group --build "$ROOT" . >/dev/null
echo "Built midikey_${VERSION}_all.deb"
