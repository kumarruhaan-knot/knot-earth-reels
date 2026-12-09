#!/bin/bash
# Usage: ./render.sh VIDEO [STEP]   -> VIDEO/out/VIDEO.mp4
# Renders every STEP-th frame per segment with Blender (bpy), fills the in-between
# frames with motion interpolation per segment (no blending across cuts), then runs post.py.
set -e
V=$1; STEP=${2:-2}; R=/root/r/$V; ROOT=$(cd "$(dirname "$0")" && pwd)
mkdir -p $R/frames $ROOT/$V/out
NSEG=$(python3 -c "import json;print(len(json.load(open('$ROOT/$V/timing.json'))['segs']))")
for ((s=0; s<NSEG; s++)); do
  read F0 NF <<< $(python3 -c "import json;S=json.load(open('$ROOT/$V/timing.json'))['segs'][$s];print(S['f0'],S['frames'])")
  if [ ! -f $R/s$s.done ]; then
    rm -rf $R/s$s; python3 $ROOT/$V/build.py $s $R/s$s $STEP > $R/s$s.log 2>&1; touch $R/s$s.done
  fi
  rm -rf $R/i$s; mkdir -p $R/i$s
  if [ "$STEP" -gt 1 ]; then
    ffmpeg -loglevel error -y -framerate $((24 / STEP)) -pattern_type glob -i "$R/s$s/*.png" \
      -vf "minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1" -start_number $F0 $R/i$s/f%05d.png
  else
    cp $R/s$s/*.png $R/i$s/
  fi
  # pad / trim to exactly NF frames
  python3 - <<PY
import glob, os, shutil
fs = sorted(glob.glob("$R/i$s/*.png")); f0, nf = $F0, $NF
for i in range(nf):
    dst = "$R/frames/f%05d.png" % (f0 + i)
    shutil.copy(fs[min(i, len(fs) - 1)], dst)
PY
done
python3 $ROOT/post.py $ROOT/$V $R/frames $ROOT/$V/out/$V.mp4
echo "RENDERED $V"
