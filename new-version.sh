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

ln -sfn "day$n" latest
echo "created day$n ($(cat "day$n/VERSION")) -> latest"
