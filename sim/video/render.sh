#!/usr/bin/env bash
# Renders docs/halo_v3.mp4 and docs/halo_v3.webp from the STL files (about 30 minutes on a 4-core laptop; finished frames are kept in $1).
# Needs Blender 4.4, ffmpeg, and Python with numpy, trimesh, manifold3d and pillow.
set -e; cd "$(dirname "$0")/../.."; W="$(realpath -m "${1:-/tmp/halo_video}")"; mkdir -p "$W/mesh" "$W/frames"
python3 sim/video/prep.py "$W/mesh"
nice -n 19 "${BLENDER:-blender}" -b --factory-startup -P sim/video/scene.py -- "$W/mesh" "$W/frames" final 720 540 20 all | grep FRAME
python3 sim/video/seq.py "$W/frames" docs/halo_v3.webp
ffmpeg -y -v error -f concat -safe 0 -i "$W/list.txt" -vf fps=25 -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -movflags +faststart docs/halo_v3.mp4
