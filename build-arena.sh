#!/usr/bin/env bash
# Build in a fresh Blender process. Keep the uploaded source and existing scenes intact.
set -euo pipefail
cd "$(dirname "$0")"
output=${1:-Arena.blend}
if [[ -e "$output" || -L "$output" ]]; then
    echo "Choose a new output path: $output already exists" >&2
    exit 1
fi
temp=$(mktemp -d)
trap 'rm -f "$temp/07_FINAL.py"; rmdir "$temp"' EXIT
cp 07_FINAL.py "$temp/"
git apply --no-index --check camera-target.patch
(cd "$temp" && git apply --no-index - < "$OLDPWD/camera-target.patch")
export ARENA_OUTPUT="$(realpath -m -- "$output")"
blender -b --factory-startup -t 4 --python-exit-code 1 -P "$temp/07_FINAL.py" --python-expr '
import bpy, os
s = bpy.context.scene
assert s.camera and len(s.objects) > 100
assert "FINISHED" in bpy.ops.wm.save_as_mainfile(filepath=os.environ["ARENA_OUTPUT"], compress=True)
'
blender -b "$ARENA_OUTPUT" -t 4 --python-exit-code 1 --python-expr '
import bpy
s = bpy.context.scene
assert s.frame_end == 240 and s.render.fps == 30
assert len(s.objects["Кресла | индивидуальные"].data.vertices) > 6732
s.frame_set(1)
start = s.camera.location.copy()
s.frame_set(240)
assert (s.camera.location-start).length > 20
print("Verified", len(s.objects), start, s.camera.location)
'
