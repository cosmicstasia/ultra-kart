#!/usr/bin/env bash
# Race the computer drivers against each other, thousands of times, in disposable microVMs, and sum up
# how the game plays: how close races are, what each item is worth, and where karts come to grief.
#   scripts/tune-vms.sh [NAME] [ROUNDS]    logs to target/tune/NAME. A round is 288 races
#   KARTS=mixed scripts/tune-vms.sh NAME   gives everyone parts at random, KARTS=stacked parts that all pull
#                                          one way, and KARTS=loose stats at random. scripts/balance.py sums these up
#   scripts/tune.py BEFORE AFTER           compares two
# The same races are run every time, so a change in the results comes from a change in the game.
set -euo pipefail
cd "$(dirname "$0")/.."
. scripts/vms.sh
name=${1:-now}
rounds=${2:-8}
out=target/tune/$name
vms=${VMS:-16}
[ ! -e "$out" ] || { echo "$out is already there; choose another name"; exit 1; }
mkdir -p "$out"
export CARGO_PROFILE_DEV_OPT_LEVEL=3
build_guest
fleet() {
    local pids=() status=0
    for ((i = 0; i < vms; i++)); do
        run_guest "$out/$1-$i.log" 1 "TUNE=$2$i/$vms/$rounds${KARTS:+/$KARTS}" tune::tune --ignored &
        pids+=("$!")
    done
    for pid in "${pids[@]}"; do wait "$pid" || status=1; done
    return "$status"
}
fleet races ""
if [ -n "${KARTS:-}" ]; then
    python3 scripts/balance.py "$name" "$KARTS"
else
    fleet parts "parts/"
    python3 scripts/tune.py "$name"
fi
