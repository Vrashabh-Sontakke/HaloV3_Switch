#!/usr/bin/env bash
# Exports the printable parts. Needs a 2024+ OpenSCAD with the manifold backend.
set -e; cd "$(dirname "$0")"
x(){ "${OPENSCAD:-openscad}" --backend=manifold --export-format binstl -o "stl/$1.stl" "${@:2}" cad/halo.scad 2>&1 | grep -iE 'warning|error:' || true; }
for p in housing base plug stem_mx stem_choc; do x $p -D "part=\"$p\"" & done
for h in 2 3; do x plug_${h}mm -D 'part="plug"' -D low_h=$h & done                      # for thicker bottom magnets
for s in 0.02 0.04; do for p in stem_mx stem_choc; do x ${p}_shave_$s -D "part=\"$p\"" -D shave=$s & done; done   # looser stems, for picking the best fit
wait
