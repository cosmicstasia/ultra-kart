# Sourced by the scripts that run this game's tests in disposable, diskless QEMU/KVM microVMs.
# Dependencies on Linux x86-64: cc, cpio, binutils, QEMU, Cargo, Python 3.
kernel=${KERNEL:-/usr/lib/modules/$(uname -r)/vmlinuz}
work=$(mktemp -d)
trap 'rm -rf "${work:?}"' EXIT

# Pack the tests, and an init that runs those it is told to, into a boot image.
build_guest() {
    local guest=$work/root binary lib
    mkdir -p "$guest"/{dev,proc,tmp}
    binary=$(cargo test --offline --no-run --message-format=json | python3 -c '
import json, sys
for line in sys.stdin:
    obj = json.loads(line)
    if obj.get("executable") and obj["profile"]["test"] and obj["target"]["name"] == "ultra-kart":
        print(obj["executable"])
')
    strip -o "$guest/tests" "$binary"
    # PID 1 forwards its arguments to the tests and reboots the ephemeral VM on exit. Any NAME=value on
    # the kernel command line is in its environment.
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
        argv[0] = "tests";
        execv("/tests", argv);
        _exit(127);
    }
    int status;
    if (pid > 0 && waitpid(pid, &status, 0) == pid && status == 0)
        puts("GUEST PASSED");
    fflush(NULL);
    reboot(RB_AUTOBOOT);
    return 1;
}
C
    for lib in $(ldd "$guest/init" "$guest/tests" | awk '/=> \// {print $3} /^[[:space:]]*\// && !/:$/ {print $1}' | sort -u); do
        install -D "$lib" "$guest$lib"
    done
    (cd "$guest" && find . -print0 | cpio --null -o -H newc --quiet > "$work/boot.cpio")
}

# run_guest LOG CPUS "NAME=value ..." TEST-ARGUMENTS...
run_guest() {
    local log=$1 cpus=$2 env=$3
    shift 3
    timeout "${LIMIT:-180}" qemu-system-x86_64 -machine microvm,accel=kvm -cpu host -smp "$cpus" -m 768 \
        -kernel "$kernel" -initrd "$work/boot.cpio" -no-reboot -nodefaults -nic none \
        -display none -serial stdio -monitor none \
        -append "console=ttyS0 quiet panic=1 reboot=t $env -- $* --nocapture --test-threads=1" < /dev/null > "$log" 2>&1
    grep -q 'GUEST PASSED' "$log" || { tail -20 "$log"; return 1; }
}
