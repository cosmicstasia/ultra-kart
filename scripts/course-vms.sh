#!/usr/bin/env bash
# Run the game's own kart simulation in disposable, diskless QEMU/KVM guests.
# Dependencies on Linux x86-64: cc, cpio, binutils, QEMU, Cargo, Python 3.
set -euo pipefail
cd "$(dirname "$0")/.."
kernel=${KERNEL:-/usr/lib/modules/$(uname -r)/vmlinuz}
out=${1:-target/course-vms}
mkdir -p "$out"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
guest=$work/root
mkdir -p "$guest"/{dev,proc,tmp}
binary=$(cargo test --offline --no-run --message-format=json | python3 -c '
import json, sys
for line in sys.stdin:
    obj = json.loads(line)
    if obj.get("executable") and obj["profile"]["test"] and obj["target"]["name"] == "ultra-kart":
        print(obj["executable"])
')
strip -o "$guest/tests" "$binary"
# PID 1 forwards the requested test filter and reboots the ephemeral VM on exit.
cc -Os -x c -o "$guest/init" - <<'C'
#include <stdio.h>
#include <sys/mount.h>
#include <sys/reboot.h>
#include <sys/wait.h>
#include <unistd.h>
int main(int argc, char **argv) {
    mount("proc", "/proc", "proc", 0, NULL);
    mount("devtmpfs", "/dev", "devtmpfs", 0, NULL);
    pid_t pid = fork();
    if (pid == 0) {
        execl("/tests", "tests", argv[1], "--nocapture", "--test-threads=1", NULL);
        _exit(127);
    }
    int status;
    if (pid > 0 && waitpid(pid, &status, 0) == pid && status == 0)
        puts("COURSE TEST PASSED");
    fflush(NULL);
    reboot(RB_AUTOBOOT);
    return 1;
}
C
for lib in $(ldd "$guest/init" "$guest/tests" | awk '/=> \// {print $3} /^[[:space:]]*\// && !/:$/ {print $1}' | sort -u); do
    install -D "$lib" "$guest$lib"
done
(cd "$guest" && find . -print0 | cpio --null -o -H newc --quiet > "$work/boot.cpio")
run_guest() {
    local log="$out/$1.log"
    timeout 180 qemu-system-x86_64 -machine microvm,accel=kvm -cpu host -smp 4 -m 768 \
        -kernel "$kernel" -initrd "$work/boot.cpio" -no-reboot -nodefaults -nic none \
        -display none -serial stdio -monitor none \
        -append "console=ttyS0 quiet panic=1 reboot=t -- $1" > "$log" 2>&1
    grep -q 'COURSE TEST PASSED' "$log" || { tail -20 "$log"; return 1; }
    echo "Passed $1 ($log)"
}
pids=()
for test in ai_laps_every_track ai_laps_in_every_class ai_laps_with_the_tide_in flights_land_whatever_the_player_does; do
    run_guest "$test" &
    pids+=("$!")
done
status=0
for pid in "${pids[@]}"; do wait "$pid" || status=1; done
exit "$status"
