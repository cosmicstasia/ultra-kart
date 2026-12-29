#!/usr/bin/env bash
# Capture one eight-kart race per course with the headless renderer.
# Pass an output directory followed by optional track indices, e.g. target/course-films 2 23.
# Use JOBS=2 for two concurrent races on a GPU with room to spare.
set -euo pipefail
cd "$(dirname "$0")/.."
export LC_ALL=C
out=${1:-target/course-films}
mkdir -p "$out"
cargo build --offline
export out
film_course() (
    set -euo pipefail
    local track=$1
    local dir
    dir=$(mktemp -d "$out/frames.XXXXXXXX")
    trap 'rm -rf "$dir"' EXIT
    target/debug/ultra-kart --shots "$dir" --track "$track" --laps 1 --hz 20 \
        --at "$(seq -s, 4 0.1 72)" --moments cut,glide,fell,lock,hover,surge > "$out/$track.log" 2>&1
    grep -q 'screen=Results' "$out/$track.log" || { echo "Unfinished lap on $track" >&2; exit 1; }
    for moment in cut glide fell lock hover surge; do
        rm -f "$out/$track-$moment.png"
        if [[ -f "$dir/$moment.png" ]]; then mv "$dir/$moment.png" "$out/$track-$moment.png"; fi
    done
    ffmpeg -loglevel error -nostdin -y -threads 2 -framerate 10 -pattern_type glob \
        -i "$dir/[0-9]*.png" -filter_threads 2 -vf scale=960:600 -c:v libx264 \
        -threads 3 -preset veryfast -crf 17 -pix_fmt yuv420p "$out/$track.mp4"
    echo "Finished $track"
)
export -f film_course
if (( $# )); then shift; fi
if (( ! $# )); then set -- {0..31}; fi
for track in "$@"; do
    [[ "$track" =~ ^([0-9]|[12][0-9]|3[01])$ ]] || { echo "Invalid track $track" >&2; exit 1; }
done
# shellcheck disable=SC2016 # The worker shell expands its own positional argument.
printf '%s\n' "$@" | xargs -P "${JOBS:-1}" -n1 bash -c 'film_course "$1"' _
