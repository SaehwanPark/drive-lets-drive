"""Regenerate the two ridge studies or re-export the retained Blender source."""

from pathlib import Path
import json
import sys
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))


def workshop(root, plan):
  from inn import village
  from caldera import skyline, plume, wall, maple

  bpy.ops.wm.read_factory_settings(use_empty=True)
  scene = bpy.context.scene
  scene.unit_settings.system = 'METRIC'
  scene.unit_settings.scale_length = 1
  scene['plan'] = plan
  scene['local_axes'] = 'X outward, Y up, Z forward, metres (export axes)'
  scene['source'] = 'Original Haruna v1 dressing, station centres in public/circuits/haruna.json'
  shelf = plan == 'shelf'
  import shrine_lane, garden

  assert shelf or plan in ('crown', 'street', 'garden')
  finish = {'street': shrine_lane, 'garden': garden}.get(plan)
  for i in range(2):
    wall(i, shelf).finish((0, 0, 5 * i))
    plume(i, shelf).finish((-4, 0, 6 * i))
    for obj in maple(i, shelf):
      obj.finish((-13, 0, 13 * i))
    pair = village(i, shelf)
    if finish:
      finish.entrance(*pair, i)
    for obj in pair:
      obj.finish((20, 0, 25 * i))
  ridge = skyline(shelf)
  if finish:
    finish.horizon(ridge)
  ridge.finish((230, 0, 0))
  bpy.context.view_layer.update()
  bpy.context.preferences.filepaths.save_version = 0
  root.mkdir(exist_ok=True, parents=True)
  assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(root / 'landscape.blend'), compress=True)


def export(root, dest):
  assert 'FINISHED' in bpy.ops.wm.open_mainfile(
    filepath=str(root / 'landscape.blend'), load_ui=False, use_scripts=False
  )
  bpy.context.view_layer.update()
  scene = bpy.context.scene
  assert scene.unit_settings.scale_length == 1 and not bpy.data.libraries
  tally = {}
  for obj in scene.objects:
    geo = obj.data
    assert obj.type == 'MESH' and not obj.parent and not obj.modifiers
    assert obj.matrix_world.to_3x3().is_identity
    assert len(geo.uv_layers) == len(geo.color_attributes) == 1
    assert min(p.area for p in geo.polygons) > 1e-10 and all(
      p.normal.length > 0.999 for p in geo.polygons
    ), obj.name
    geo.calc_loop_triangles()
    tally[obj.name] = len(geo.loop_triangles)
  assert set(tally) == {'Summit'} | {
    p + str(i) for i in range(2) for p in 'Crag Grass Bole Spray Inn Room'.split()
  }
  dest.mkdir(exist_ok=True, parents=True)
  assert 'FINISHED' in bpy.ops.export_scene.gltf(
    filepath=str(dest / 'landscape.glb'),
    export_format='GLB',
    export_yup=True,
    export_texcoords=True,
    export_normals=True,
    export_materials='EXPORT',
    export_extras=True,
    export_cameras=False,
    export_lights=False,
    export_animations=False,
    export_skins=False,
    export_apply=False,
    export_vertex_color='ACTIVE',
  )
  data = dict(modules=tally, triangles=sum(tally.values()), design=scene['plan'], axes=scene['local_axes'])
  (dest / 'landscape.json').write_text(json.dumps(data, indent=2, sort_keys=True) + '\n')


if __name__ == '__main__':
  assert bpy.app.version == (5, 3, 1) and bpy.app.build_hash == b'6dba84d904e6'
  folder, out, *plan = sys.argv[sys.argv.index('--') + 1 :]
  root = Path(folder).resolve()
  if plan:
    workshop(root, plan[0])
  export(root, Path(out).resolve())
