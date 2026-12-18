#!/usr/bin/env bash
# Fetch the engine at the commit in engine/BASE, apply engine/patches and build it.
# Run in the MSYS2 CLANG64 shell. Result: engine/work/mlb_pc/out/bb-probe.exe
set -euo pipefail
here=$(cd -- "$(dirname -- "$0")" && pwd)
repo=$(awk '$1=="repository"{print $2}' "$here/BASE")
commit=$(awk '$1=="commit"{print $2}' "$here/BASE")
work="$here/work/mlb_pc"

if [[ ! -d $work/.git ]]; then
    mkdir -p "$here/work"
    git clone "$repo" "$work"
fi
cd "$work"
# A fresh branch from the pinned commit, so a rebuild after an update starts clean.
git checkout -q -B international-classic "$commit"
git submodule update --init --recursive
git -c user.name=build -c user.email=build@localhost am -q --keep-cr "$here"/patches/*.patch
echo "Applied $(ls "$here"/patches/*.patch | wc -l) patches on $commit"

bash build.sh
echo "Engine: $work/out/bb-probe.exe"
