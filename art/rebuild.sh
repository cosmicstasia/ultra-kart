#!/usr/bin/env bash
# Regenerate every .blend, portrait and icon from the Python scripts, then export.
# This overwrites edits made to the .blend files by hand.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p blend ../assets/portraits ../assets/icons ../assets/cups
run="blender -b -t 4 --factory-startup --python-exit-code 1"
{
  for n in ferris tux gopher konqi zero godette gnu wilber duke suzanne fennick cog zib lottie finley trixie; do
    echo "$run -P characters.py -- $n \$PWD/../assets/portraits/$n.png 64"
  done
  echo "$run -P karts.py --"
  echo "$run -P logo.py -- logo \$PWD/../assets/logo.png 960 256"
  echo "$run -P logo.py -- icon \$PWD/../assets/icon.png 512 256"
  for n in common rocks machines coast canyon neon frost jungle items cups; do echo "$run -P props.py -- $n"; done
  for n in foundry sunken haunted volcano meadow candy space sakura desert sky circuit western metro polar swamp; do echo "$run -P worlds.py -- $n"; done
} | xargs -P 6 -d '\n' -I{} sh -c '{} > /dev/null'
./audit.sh
./export.sh
