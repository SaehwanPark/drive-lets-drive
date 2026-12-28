"""Build the actual combinations of trunks, boughs, forks and terminal shoots."""

import sys
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import assemble
import cedar
import deciduous

SOURCE = assemble.SOURCE.with_name("grove.blend")
TARGET = assemble.FILE.with_name("grove.glb")


def prepare():
  bpy.ops.wm.read_factory_settings(use_empty=True)
  scene = bpy.context.scene
  scene.unit_settings.system = "METRIC"
  scene["site"] = "Eastern hairpin 1889 to 2069, Gunma 33"
  scene["leaf_uv"] = "4 by 4 local shoot studies. Laminae and needles are drawn at runtime."
  groups = [("canopy", 6), ("cedar", 4), ("sapling", 4), ("shrub", 3)]
  index = 0
  for row, (group, count) in enumerate(groups):
    for k in range(count):
      parts = cedar.conifer(index) if group == "cedar" else deciduous.crown(index, group)
      for part in parts:
        obj = part.finish((k * 17, 0, row * 18))
        obj["growth"] = group
      index += 1
  bpy.context.preferences.filepaths.save_version = 0
  bpy.context.view_layer.update()
  assert "FINISHED" in bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE), compress=True)


if __name__ == "__main__":
  if "--generate" in sys.argv:
    prepare()
  assemble.export(SOURCE, TARGET)
