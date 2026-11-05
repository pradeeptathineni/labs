#!/usr/bin/env bash

# tests/check-restore.sh - Archive and restore disposable sample logs.
# Usage: bash niches/code/devops/roadmap-sh/02-log-archive-tool/tests/check-restore.sh

set -euo pipefail

# Keep the command path independent of the caller's working directory
lab_dir=$(cd "$(dirname "$0")/.." && pwd)
workspace=$(mktemp -d "${TMPDIR:-/tmp}/labs-restore.XXXXXX")

# Retain failed inputs for inspection, removing only a successful workspace
finish() {
    result=$?
    if [ "$result" -eq 0 ]; then
        rm -rf -- "$workspace"
    else
        printf 'Restore check failed; inspect: %s\n' "$workspace" >&2
    fi
}
trap finish EXIT

# Make bounded logs, including filenames that are easy to miss
mkdir -p "$workspace/sample logs/nested" "$workspace/expected"
printf 'started\n' > "$workspace/sample logs/app.log"
printf 'hidden\n' > "$workspace/sample logs/.hidden"
printf 'error\n' > "$workspace/sample logs/nested/error log.txt"
: > "$workspace/sample logs/empty.log"
cp -R "$workspace/sample logs/." "$workspace/expected/"

# Restore with a different tool and compare the whole directory
first=$(python3 "$lab_dir/src/log-archive" "$workspace/sample logs" "$workspace/archives")
mkdir "$workspace/first restore"
tar -xzf "$first" -C "$workspace/first restore"
diff -r "$workspace/expected" "$workspace/first restore/logs"
diff -r "$workspace/expected" "$workspace/sample logs"
printf 'PASS: restored hidden, nested, empty, and spaced filenames\n'

# Change the source and prove the earlier archive still has the earlier content
cp "$first" "$workspace/first-copy.tar.gz"
printf 'stopped\n' >> "$workspace/sample logs/app.log"
second=$(python3 "$lab_dir/src/log-archive" "$workspace/sample logs" "$workspace/archives")
test "$first" != "$second"
cmp "$first" "$workspace/first-copy.tar.gz"
mkdir "$workspace/second restore"
tar -xzf "$second" -C "$workspace/second restore"
diff -r "$workspace/sample logs" "$workspace/second restore/logs"
printf 'PASS: later changes leave the first archive unchanged\n'

# Exercise the path refusal, then recover without changing or deleting the logs
if python3 "$lab_dir/src/log-archive" "$workspace/sample logs" "$workspace/sample logs/archives" > "$workspace/refusal.out" 2> "$workspace/refusal.err"; then
    printf 'Unexpected success for output inside source\n' >&2
    exit 1
fi
cat "$workspace/refusal.err"
grep -F 'outside the log folder' "$workspace/refusal.err"
test ! -e "$workspace/sample logs/archives"
recovered=$(python3 "$lab_dir/src/log-archive" "$workspace/sample logs" "$workspace/recovery")
mkdir "$workspace/recovered"
tar -xzf "$recovered" -C "$workspace/recovered"
diff -r "$workspace/sample logs" "$workspace/recovered/logs"
printf 'PASS: unsafe output rejected; recovery archive restored\n'
