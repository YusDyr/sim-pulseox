#!/usr/bin/env bash
# Render enclosure.scad for every variant with OpenSCAD on another Mac over SSH, and fetch the STL.
#   SCAD_HOST=dyr@MacBook-Pro-Anna.local tools/scad_remote.sh [out_dir]
# The remote needs OpenSCAD in /Applications (brew install --cask openscad@snapshot) and key login.
# Commands run through /bin/bash -c, so the remote login shell (fish there) does not matter.
set -euo pipefail
host=${SCAD_HOST:?set SCAD_HOST=user@host}
out=${1:-/tmp/scad-remote}
here=$(cd "$(dirname "$0")/.." && pwd)
mkdir -p "$out"
ssh -o BatchMode=yes "$host" "/bin/bash -c 'mkdir -p ~/sim-pulseox'"
scp -q "$here/hardware/enclosure.scad" "$host:sim-pulseox/"
ssh -o BatchMode=yes "$host" /bin/bash -s <<'REMOTE'
set -e
cd ~/sim-pulseox
S=/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD
for v in supermini:oled xiao:oled xiao:tft; do
  b=${v%:*}; d=${v#*:}
  for p in top_cover bottom_shell top_plate; do
    "$S" --backend=manifold -D "part=\"$p\"" -D "board=\"$b\"" -D "display=\"$d\"" -o "$b-$d-$p.stl" enclosure.scad 2>log.txt \
      && echo "ok $b-$d-$p" || { echo "FAIL $b-$d-$p"; tail -5 log.txt; }
  done
done
REMOTE
scp -q "$host:sim-pulseox/*.stl" "$out/"
echo "STL in $out"
