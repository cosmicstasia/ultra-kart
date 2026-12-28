#!/usr/bin/env bash
# Look every model over for faults: loose points, holes in the colour, flickering or inside-out
# faces, and parts that hang in the air. Prints one line per fault and fails if there are any.
#   art/audit.sh [NAME...]
set -euo pipefail
cd "$(dirname "$0")"
names=("$@")
[ ${#names[@]} -gt 0 ] || names=($(cd blend && printf '%s\n' *.blend | sed 's/\.blend$//'))
out=$(printf '%s\n' "${names[@]}" | xargs -P 8 -I{} sh -c 'blender -b -t 1 --factory-startup --python-exit-code 1 blend/{}.blend -P audit.py 2>&1 || true')
echo "$out" | grep -E 'FAULT|Error' && exit 1
echo "$out" | awk -v want=${#names[@]} '/ models$/ { n += $2; p++ } END { print n " models in " p+0 " packs" (p == want ? ", no faults" : ", but asked for " want); exit p != want }'
