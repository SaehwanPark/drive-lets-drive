"""Two material-neutral studies of the saved hardware, before the game fitting."""

import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assemble


def studio(scene):
  scene.render.engine = "CYCLES"
  scene.cycles.samples = 11
  scene.cycles.use_denoising = True
  scene.render.resolution_x = 1440
  scene.render.resolution_y = 900
  scene.render.resolution_percentage = 100
  scene.render.image_settings.file_format = "PNG"
  scene.world = bpy.data.worlds.new("Shade")
  scene.world.color = (0.46, 0.49, 0.53)
  lamp = bpy.data.lights.new("Soft box", "AREA")
  lamp.shape = "DISK"
  lamp.energy = 720
  lamp.size = 3.7
  light = bpy.data.objects.new(lamp.name, lamp)
  scene.collection.objects.link(light)
  light.location = (-1.1, 3.6, 5.5)
  light.rotation_euler = (Vector((0, 0, 0.6)) - light.location).to_track_quat("-Z", "Y").to_euler()
  bpy.ops.mesh.primitive_plane_add(size=58, location=(0, 0, 0))
  floor = bpy.data.materials.new("Neutral grey")
  floor.diffuse_color = (0.142, 0.13, 0.112, 1)
  bpy.context.object.data.materials.append(floor)
  lens = bpy.data.cameras.new("Study")
  lens.lens = 52
  scene.camera = bpy.data.objects.new("Camera", lens)
  scene.collection.objects.link(scene.camera)


def examine(view):
  bpy.ops.wm.open_mainfile(filepath=str(assemble.SOURCE), load_ui=False, use_scripts=False)
  scene = bpy.context.scene
  for obj in list(scene.objects):
    obj.hide_render = True

  def mount(names, x, z):
    for name in names.split():
      source = scene.objects[name]
      part = source.copy()
      scene.collection.objects.link(part)
      part.hide_render = False
      part.location = (x, -z, 0)

  studio(scene)
  if view == "press":
    for i in [-3, 0, 3]:
      mount("Beam Stanchion Sump", 0, i)
      mount("Grate" if i == 0 else "Cover", 0, i)
    mount("Splice Stud StudGlass", 0, 0)
    eye = (-2.46, -2.12, 1.68)
    aim = (0, -0.17, 0.47)
  elif view.startswith("reverse"):
    mount("RouteBack RouteFace", 0, 0)
    eye = (2.38, 2.66, 2.12)
    aim = (1.2, 0, 2.47)
  else:
    mount("Arrow ArrowBack", 0, -1.3)
    mount("Convex Sleeves", 0, 0)
    mount("RouteBack RouteFace", 0, 1.07)
    eye = (-5.71, -5.86, 3.61)
    aim = (0.63, -0.13, 1.85)
  camera = scene.camera
  camera.location = eye
  camera.rotation_euler = (Vector(aim) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
  scene.render.filepath = str(assemble.ROOT / "artifacts/av/78e/steel" / view)
  bpy.ops.render.render(write_still=True)


for name in sys.argv[sys.argv.index("--") + 1 :]:
  examine(name)
