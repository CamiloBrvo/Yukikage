#!/bin/zsh
# builds, simplifies, checks and publishes public/models/props.glb and props_b.glb
cd "${0:A:h}/.." && T=$(mktemp -d) && tools/slot.sh /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P blender/props.py -- --out $T | grep "tris\|rror" | grep -v heavy
node blender/props_simplify.mjs $T/props.glb $T/f/props.glb 1.4 6000 && node blender/props_simplify.mjs $T/props_b.glb $T/f/props_b.glb 1.8 5800 && node tools/check-assets.mjs $T/f/props.glb $T/f/props_b.glb | tail -1 && [[ ${pipestatus[1]} == 0 ]] && mv $T/f/*.glb public/models/; ls -la public/models/props*
