#!/bin/sh
# Installed launcher. -B: never write __pycache__ into /usr/lib, so removal stays clean.
PYTHONPATH=/usr/lib/midikey exec python3 -B -m midikey "$@"
