#!/bin/sh
# Build every track into assets/courses, or only those named:
#   art/courses.sh            all of them, a few at a time, in about two minutes
#   art/courses.sh metro floe
cd "$(dirname "$0")/.." || exit 1
[ $# -gt 0 ] || set -- $(sed -n 's/^static FILES.*files!\[\(.*\)\];/\1/p' src/course.rs | tr -d '"')
printf '%s\n' "$@" | xargs -P4 -I{} sh -c 'blender -b --factory-startup --python-exit-code 1 -P art/{}.py >/tmp/course-{}.log 2>&1 && echo "built {}" || { echo "{} failed:"; tail -5 /tmp/course-{}.log; exit 1; }'
