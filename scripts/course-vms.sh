#!/usr/bin/env bash
# Run the game's own kart simulation in disposable, diskless QEMU/KVM guests.
set -euo pipefail
cd "$(dirname "$0")/.."
. scripts/vms.sh
out=${1:-target/course-vms}
mkdir -p "$out"
build_guest
pids=()
for test in ai_laps_every_track ai_laps_in_every_class ai_laps_with_the_tide_in flights_land_whatever_the_player_does; do
    { run_guest "$out/$test.log" 4 "" "$test" && echo "Passed $test ($out/$test.log)"; } &
    pids+=("$!")
done
status=0
for pid in "${pids[@]}"; do wait "$pid" || status=1; done
exit "$status"
