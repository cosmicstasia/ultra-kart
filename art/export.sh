#!/usr/bin/env bash
# Pack the .blend files into the game's model files. Run this after editing in Blender.
#   art/export.sh [NAME...]
set -euo pipefail
cd "$(dirname "$0")"
names=("$@")
[ ${#names[@]} -gt 0 ] || names=($(cd blend && printf '%s\n' *.blend | sed 's/\.blend$//'))
printf '%s\n' "${names[@]}" | xargs -P 6 -I{} blender -b -t 2 --factory-startup --python-exit-code 1 blend/{}.blend -P export.py -- ../assets/models |
  grep -vE '^(Blender|Read|$)|quit'
