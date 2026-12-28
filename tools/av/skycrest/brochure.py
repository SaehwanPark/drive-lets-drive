"""One transparent mountain-selection plate from the actual assembled car."""

import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exterior
import mounts
import studio
from stations import MID, ROOT


def main():
  bpy.ops.wm.open_mainfile(filepath=str(mounts.SOURCE), load_ui=False, use_scripts=False)
  studio.setup(broad=True)
  exterior.light("menu")
  studio.VIEWS["menu"] = ((0, 614, MID), 49.4, 6.4, 4.91, 13.7, 0)
  scene = bpy.context.scene
  scene.camera = studio.camera("menu")
  scene.render.film_transparent = True
  scene.cycles.film_transparent_glass = True
  scene.cycles.film_transparent_roughness = 0.11
  for item in bpy.data.collections["Studio"].objects:
    if item.type == "MESH":
      item.is_shadow_catcher = True
  scene.cycles.samples = 64
  studio.softbox("Roof return", (0, -2.35, 2.6), (0, 0, -0.23), 156, (4.3, 0.32))
  studio.softbox("Wheel rim", (-3.4, -1.3, 0.38), (-0.74, 0, -0.68), 96, (5, 0.27))
  settings = scene.render.image_settings
  settings.file_format = "WEBP"
  settings.color_mode = "RGBA"
  settings.quality = 99
  scene.render.filepath = str(ROOT / "public/av/cars/skycrest.webp")
  bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
  main()
