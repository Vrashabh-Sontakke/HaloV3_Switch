#!/usr/bin/env bash
# Exports the printable parts. Needs a 2024+ OpenSCAD with the manifold backend.
set -e; cd "$(dirname "$0")"
command -v "${OPENSCAD:-openscad}" >/dev/null || { echo "OpenSCAD not found; set OPENSCAD=/path/to/openscad"; exit 1; }
x(){ "${OPENSCAD:-openscad}" --backend=manifold --export-format binstl -o "stl/$1.stl" "${@:2}" cad/halo.scad 2>&1 | grep -iE 'warning|error:' || true; }
for p in housing base stem_mx stem_choc; do x $p -D "part=\"$p\"" & done
for s in 0.02 0.04; do for p in stem_mx stem_choc; do x ${p}_shave_$s -D "part=\"$p\"" -D shave=$s & done; done   # looser stems, for picking the best fit
for p in stem_mx stem_choc; do x ${p}_tight_0.02 -D "part=\"$p\"" -D shave=-0.02 & done                    # least wobble, if your printer can hold it
mkdir -p stl/no_top_oring; for p in stem_mx stem_choc; do for v in :0 _shave_0.02:0.02 _shave_0.04:0.04 _tight_0.02:-0.02; do   # the same stems for use without the top O-ring
  x no_top_oring/$p${v%:*} -D "part=\"$p\"" -D shave=${v#*:} -D top_ring=false & done; done
wait
