"""Build each Philadelphia district independently, in local shop coordinates."""

import importlib
import sys
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(HERE.parent / 'haruna33')]
from assemble import export


def build(name, module, source):
  bpy.ops.wm.read_factory_settings(use_empty=True)
  scene = bpy.context.scene
  scene.unit_settings.system = 'METRIC'
  scene['coordinates'] = 'Metres. Game X along facade, Y up, Z towards the street.'
  if name == 'planting':
    scene['coordinates'] = 'Metres. Game X across the footway, Y up, Z along the curb.'
  scene['district'] = name
  scene['provenance'] = 'First-party geometry and vertex colour. No external images or meshes.'
  for index, parts in enumerate(module.components()):
    for part in parts:
      obj = part.finish(((index % 4) * 8, 0, (index // 4) * 7))
      obj['anchor'] = 'See placement in the ' + name + ' street builder.'
  bpy.context.preferences.filepaths.save_version = 0
  bpy.context.view_layer.update()
  source.parent.mkdir(exist_ok=True, parents=True)
  assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(source), compress=True)


def study(module, source, directory):
  bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False, use_scripts=False)
  scene = bpy.context.scene
  for obj in list(scene.objects):
    obj.hide_render = True

  def place(keys, x=0, y=0, z=0, scale=(1, 1, 1), angle=0):
    for key in keys.split():
      obj = scene.objects[key].copy()
      scene.collection.objects.link(obj)
      obj.hide_render = False
      obj.location = (x, -z, y)
      obj.rotation_euler.x = angle
      obj.scale = (scale[0], scale[2], scale[1])

  eye, aim = module.exhibit(place)
  scene.render.engine = 'CYCLES'
  scene.cycles.samples = 12
  scene.cycles.use_denoising = True
  scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = (
    1440,
    900,
    100,
  )
  scene.render.image_settings.file_format = 'PNG'
  scene.world = bpy.data.worlds.new('Sky')
  scene.world.color = (0.51, 0.56, 0.65)
  sun = bpy.data.lights.new('Afternoon', 'SUN')
  sun.energy = 2.7
  sun.angle = 0.119
  lamp = bpy.data.objects.new('Sun', sun)
  scene.collection.objects.link(lamp)
  lamp.rotation_euler = Vector((0.64, 0.69, -1)).to_track_quat('-Z', 'Y').to_euler()
  bpy.ops.mesh.primitive_plane_add(size=175, location=(0, 0, -0.02))
  floor = bpy.data.materials.new('Stone')
  floor.diffuse_color = (0.155, 0.149, 0.142, 1)
  bpy.context.object.data.materials.append(floor)
  lens = bpy.data.cameras.new('Study')
  lens.lens = 46
  scene.camera = bpy.data.objects.new('Eye', lens)
  scene.collection.objects.link(scene.camera)
  scene.camera.location = eye
  scene.camera.rotation_euler = (Vector(aim) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler()
  directory.mkdir(parents=True, exist_ok=True)
  scene.render.filepath = str(directory / 'parts')
  bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
  name = sys.argv[sys.argv.index('--') + 1]
  if name not in ('center', 'old', 'banks', 'park', 'planting'):
    raise ValueError(name)
  module = importlib.import_module(name)
  source = ROOT / ('assets/source/philadelphia/' + name + '.blend')
  target = ROOT / ('assets/normalized/av/venues/' + name + '.glb')
  if '--generate' in sys.argv:
    build(name, module, source)
  export(source, target)
  if '--inspect' in sys.argv:
    directory = ROOT / 'artifacts/av'
    folder = directory / 'city-ecotopes' if name == 'planting' else directory / '415' / name
    study(module, source, folder / 'study')
