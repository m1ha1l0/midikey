#!/bin/sh
# Run midikey from the source tree.
cd "$(dirname "$0")" && exec python3 -m midikey "$@"
