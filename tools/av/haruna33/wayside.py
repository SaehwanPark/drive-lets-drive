"""Build and inspect the pass modules. Use --generate to replace the source."""

import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assemble
import highland
import numanohara
import onsen

source = assemble.SOURCE.with_name('wayside.blend')
target = assemble.FILE.with_name('wayside.glb')


def prepare():
  bpy.ops.wm.read_factory_settings(use_empty=True)
  scene = bpy.context.scene
  scene.unit_settings.system = 'METRIC'
  scene['axis'] = 'X is away from the road, Y up and Z across frontage. Units are metres.'
  scene['location'] = 'Highland approach, stone cuts and an imagined inn below the winding forest.'
  scene['provenance'] = 'Original geometry and colour. No third-party models or images.'
  groups = [
    highland.wire_post(),
    highland.delineator(),
    [highland.sedge(0)],
    [highland.sedge(1)],
    [highland.stone_course(0)],
    [highland.stone_course(1)],
    [highland.inlet()],
    onsen.steps(),
    onsen.gallery(),
  ]
  for group, x in zip(groups, [0, 1, 2, 3, 4, 5, 6, 8, 19]):
    for part in group:
      obj = part.finish((x, 0, 0))
      obj['anchor'] = 'Road shoulder' if x < 8 else 'Entry landing'
  for k, form in enumerate((numanohara.silver_grass, numanohara.sasa, numanohara.talus)):
    for index in (0, 1):
      piece = form(index).finish((k * 3 + index * 1.4, 0, -4))
      piece['anchor'] = 'Local soil surface'
  bpy.context.preferences.filepaths.save_version = 0
  bpy.context.view_layer.update()
  assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(source), compress=True)


def study(name):
  bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False, use_scripts=False)
  scene = bpy.context.scene
  for obj in list(scene.objects):
    obj.hide_render = True

  def place(names, x=0, y=0, z=0):
    for item in names.split():
      clone = scene.objects[item].copy()
      scene.collection.objects.link(clone)
      clone.hide_render = False
      clone.location = (x, -z, y)

  if name == 'field':
    place('Susuki0', -1.48, 0, 0.16)
    place('Susuki1', -0.93, 0, -0.52)
    place('Sedge1', -0.69, 0, 0.46)
    place('Talus0', 0.15, 0, 0.61)
    place('Talus1', 0.31, 0, -0.43)
    place('Sasa0', 1.06, 0, 0.17)
    place('Sasa1', 1.68, 0, -0.44)
    eye, aim = (-1.76, -5.93, 2.04), (0, 0, 0.68)
  elif name == 'steps':
    place('Balcony Shoji Lamps Rails', 12.62, 3.4)
    place('Stairs Runlet StepLight')
    eye, aim = (-31.6, 28.2, 12.4), (11.4, 0, 9.77)
  else:
    place('CableShoe CableEye', 0, 0, 0.96)
    place('Upright Oblong', 0, 0, 0.07)
    place('Sedge0', 0.48, 0, -0.48)
    place('Sedge1', 0.61, 0, 0.33)
    place('Batter0', 1.01, 0, -1.52)
    place('Batter1', 1.23, 1, -1.52)
    place('Ditch', 0.0, 0, -1.5)
    eye, aim = (-3.51, 2.5, 1.86), (0.42, 0, 0.8)
  scene.render.engine = 'CYCLES'
  scene.cycles.samples = 10
  scene.cycles.use_denoising = True
  scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = (
    1440,
    900,
    100,
  )
  scene.render.image_settings.file_format = 'PNG'
  scene.world = bpy.data.worlds.new('Overcast fill')
  scene.world.color = (0.47, 0.51, 0.61)
  sun = bpy.data.lights.new('Afternoon', 'SUN')
  sun.energy = 2.65
  sun.angle = 0.152
  lamp = bpy.data.objects.new('Sun', sun)
  scene.collection.objects.link(lamp)
  lamp.rotation_euler = Vector((0.72, 0.52, -1)).to_track_quat('-Z', 'Y').to_euler()
  bpy.ops.mesh.primitive_plane_add(size=167, location=(0, 0, -0.004))
  floor = bpy.data.materials.new('Base')
  floor.diffuse_color = (0.132, 0.122, 0.118, 1)
  bpy.context.object.data.materials.append(floor)
  lens = bpy.data.cameras.new('Study')
  lens.lens = 47
  scene.camera = bpy.data.objects.new('Eye', lens)
  scene.collection.objects.link(scene.camera)
  scene.camera.location = eye
  scene.camera.rotation_euler = (Vector(aim) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler()
  root = 'ecotopes' if name == 'field' else '415'
  scene.render.filepath = str(assemble.ROOT / 'artifacts/av' / root / 'studies' / name)
  bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
  if '--generate' in sys.argv:
    prepare()
  assemble.export(source, target)
  if '--field' in sys.argv:
    study('field')
  if '--inspect' in sys.argv:
    study('cable')
    study('steps')
