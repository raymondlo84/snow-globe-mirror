#!/usr/bin/env bash
# publish-pages.sh — sync the latest day site to the PUBLIC GitHub Pages branch.
#
# GitHub Pages 404s every node_modules/ path, so three.js is published under
# vendor/three/ and the importmap in the copied index.html is rewritten
# (./node_modules/three/ -> ./vendor/three/). Local dev is untouched: the
# main tree stays on master with its node_modules symlink; this builds a
# throwaway detached worktree, de-symlinks the site, and force-pushes gh-pages.
#
# Usage:  ./scripts/publish-pages.sh      (run after a validated day round)
# URL:    https://raymondlo84.github.io/snow-globe-mirror/
set -euo pipefail

REPO="$(cd "$(dirname "$0")/.." && pwd)"
WT="$(mktemp -d)/sgm-pages"
cd "$REPO"

cleanup() { git worktree remove --force "$WT" 2>/dev/null || true; }
trap cleanup EXIT

git worktree add --detach "$WT" >/dev/null 2>&1
cd "$WT"

# start from an empty tree
git rm -rf --quiet .

# de-symlinked site: real files only
mkdir -p src assets vendor/three/build vendor/three/examples/jsm
# always publish the newest day (fail loud if the symlink is missing/broken)
LATEST_T="$(readlink "$REPO/latest")" || { echo "publish-pages: $REPO/latest is not a symlink" >&2; exit 1; }
DAY="$(basename "$LATEST_T")"
[ -d "$REPO/$DAY/src" ] || { echo "publish-pages: latest -> '$DAY' has no src/ under $REPO" >&2; exit 1; }
cp "$REPO/$DAY/index.html" .
sed -i 's|\./node_modules/three/|./vendor/three/|g' index.html
cp -r "$REPO/$DAY/src/."    src/
cp -r "$REPO/$DAY/assets/." assets/
cp "$REPO/node_modules/three/build/three.module.js"      vendor/three/build/
cp -r "$REPO/node_modules/three/examples/jsm/."          vendor/three/examples/jsm/

git add -A
git -c user.email=agent@local -c user.name=agent commit -q \
  -m "GitHub Pages: sync site ($(date -u +%Y-%m-%dT%H:%MZ))"
git push -q --force origin HEAD:refs/heads/gh-pages

echo "Published: https://raymondlo84.github.io/snow-globe-mirror/"