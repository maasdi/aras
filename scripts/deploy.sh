#!/usr/bin/env bash
# Checks and builds the website, then publishes it to the gh-pages branch.
set -euo pipefail

cd "$(dirname "$0")/.."

if [[ -n "$(git status --porcelain)" ]]; then
  echo "Commit your changes first, so the published site matches the code." >&2
  exit 1
fi

npm run check
git fetch origin gh-pages

index_file="$(mktemp -u)"
trap 'rm -f "$index_file"' EXIT
GIT_INDEX_FILE="$index_file" git --work-tree=dist add --all --force .
tree="$(GIT_INDEX_FILE="$index_file" git write-tree)"
commit="$(git commit-tree "$tree" -p FETCH_HEAD -m "${1:-Publish $(git rev-parse --short HEAD)}")"
git push origin "$commit:refs/heads/gh-pages"
