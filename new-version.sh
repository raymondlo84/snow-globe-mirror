#!/usr/bin/env bash
# Create the next numbered version (day1, day2, ...) and point `latest` at it.
# Older day folders are never removed.
set -euo pipefail
cd "$(dirname "$0")"

n=1
while [ -d "day$n" ]; do n=$((n + 1)); done

mkdir -p "day$n/src" "day$n/assets"
cp -a latest/index.html latest/README.md "day$n/" 2>/dev/null || true
cp -a latest/src/. "day$n/src/"
cp -a latest/assets/. "day$n/assets/" 2>/dev/null || true
ln -sfn ../node_modules "day$n/node_modules"
date -u +%Y-%m-%dT%H:%M:%SZ > "day$n/VERSION"

# Auto-bump the in-page version marker so it matches this day folder. The
# version-gate tests (test_sr_announce, test_keyboard_a11y) derive the
# expected version from the `latest` symlink, so a stale marker (copied
# verbatim from the previous day's src/) fails them. Guarded: only act when
# the marker pattern is present, so a future refactor of the debug hook
# skips the bump (with the tests still catching a real mismatch) instead of
# hard-failing version stamping under `set -e`.
if [ -f "day$n/src/main.js" ] && grep -q "version: 'day[0-9]*'" "day$n/src/main.js"; then
  sed -i "s/version: 'day[0-9]*'/version: 'day$n'/" "day$n/src/main.js"
fi

ln -sfn "day$n" latest
echo "created day$n ($(cat "day$n/VERSION")) -> latest"
