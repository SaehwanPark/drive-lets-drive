"""Build the original roadside study and export its individual local meshes."""

import sys
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(HERE.parent / "haruna")]

import roadside
import steel

SOURCE = ROOT / "assets/source/haruna33/roadside.blend"
FILE = ROOT / "assets/normalized/av/haruna/roadside.glb"


def prepare():
  bpy.ops.wm.read_factory_settings(use_empty=True)
  scene = bpy.context.scene
  scene.unit_settings.system = "METRIC"
  scene["axis"] = "Game coordinates in metres. +X outboard, +Y upward, +Z downhill chord."
  scene["image_sources"] = "No external geometry or pictures"
  scene["location"] = "Gunma 33. Local instances only for stations 1889 to 2069."
  groups = [
    steel.guard() + steel.marker(),
    steel.trough(),
    steel.convex(),
    roadside.signs(),
    roadside.marker33(),
    roadside.pole(),
  ]
  for j, parts in enumerate(groups):
    for part in parts:
      position = (j * 4, 0, 4 if part.name == "Cover" else 0)
      obj = part.finish(position)
      obj["origin"] = "Road edge" if j != 5 else "Pole footing"
  bpy.context.preferences.filepaths.save_version = 0
  bpy.context.view_layer.update()
  SOURCE.parent.mkdir(exist_ok=True, parents=True)
  assert "FINISHED" in bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE), compress=True)


def export(source=SOURCE, target=FILE):
  assert "FINISHED" in bpy.ops.wm.open_mainfile(
    filepath=str(source), load_ui=False, use_scripts=False
  )
  bpy.context.view_layer.update()
  for obj in bpy.context.scene.objects:
    assert not obj.parent and obj.type == "MESH" and not obj.modifiers
    assert obj.matrix_world.to_3x3().is_identity
    assert len(obj.data.uv_layers) == len(obj.data.color_attributes) == 1
    assert all(f.area > 1e-10 and f.normal.length > 0.999 for f in obj.data.polygons), obj.name
  target.parent.mkdir(exist_ok=True, parents=True)
  result = bpy.ops.export_scene.gltf(
    filepath=str(target),
    export_format="GLB",
    export_yup=True,
    export_materials="EXPORT",
    export_vertex_color="ACTIVE",
    export_texcoords=True,
    export_normals=True,
    export_extras=True,
    export_animations=False,
    export_skins=False,
    export_cameras=False,
    export_lights=False,
  )
  assert "FINISHED" in result


if __name__ == "__main__":
  if "--generate" in sys.argv:
    prepare()
  export()
