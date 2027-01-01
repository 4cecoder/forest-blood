#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export TMPDIR="$PWD" XDG_CACHE_HOME="$PWD/.cache"
# Keep Blood's compiler cache outside its checkout and inside this project.
stage=$(mktemp -d "$PWD/.build.XXXXXXXX")
trap 'rm -rf -- "$stage"' EXIT
cp -R src rules cli runtime viewer live vendor "$stage/"
cp workspace.blood "$stage/workspace.blood"
(
    cd "$stage"
    "$HOME/.blood/bin/blood" "${@:-test}"
)
# blood build -o writes into the stage dir, which the EXIT trap deletes;
# copy the built binary back to the project root so it can be launched.
if [ -f "$stage/forest-view" ]; then cp "$stage/forest-view" "$PWD/forest-view"; fi
