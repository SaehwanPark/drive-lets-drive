"""Blender 5.3.1, no preferences, linked paths, drivers or startup scripts."""

from pathlib import Path
import json, sys
import bpy

if bpy.app.version != (5, 3, 1) or bpy.app.build_hash != b'6dba84d904e6':
  raise ValueError('Blender build mismatch')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from furniture import safety, reflector


def make(folder, choice):
  import masonry, basalt

  bpy.ops.wm.read_factory_settings(use_empty=True)
  scene = bpy.context.scene
  scene.unit_settings.system = 'METRIC'
  scene.unit_settings.scale_length = 1
  source = {'masonry': masonry, 'basalt': basalt}[choice]
  scene['design'] = choice
  scene['local_axes'] = 'X roadside, Y height, Z forward from 0 to 3 m'
  scene['seed'] = 71
  layers = safety() + reflector() + source.build()
  for p in layers:
    group = {'Rail': 0, 'Drain': 0, 'Frame': 1, 'Reflector': 1, 'Cut': 2, 'Crown': 3, 'Trunk': 3}[
      p.name.rstrip('01')
    ]
    p.finish((group * 15, 0, int(p.name[-1]) * 16 if p.name[-1].isdigit() else 0))
  bpy.context.view_layer.update()
  bpy.context.preferences.filepaths.save_version = 0
  result = bpy.ops.wm.save_as_mainfile(filepath=str(folder / 'bend.blend'), compress=True)
  if 'FINISHED' not in result:
    raise ValueError('save')


def export(folder, dest):
  result = bpy.ops.wm.open_mainfile(filepath=str(folder / 'bend.blend'), load_ui=False, use_scripts=False)
  if 'FINISHED' not in result:
    raise ValueError('open')
  bpy.context.view_layer.update()
  scene = bpy.context.scene
  assert scene.unit_settings.scale_length == 1
  meta = {}
  for obj in scene.objects:
    m = obj.data
    assert obj.type == 'MESH' and not obj.parent and not obj.modifiers
    assert obj.matrix_world.to_3x3().is_identity and obj.scale[:] == (1.0, 1.0, 1.0)
    assert len(m.uv_layers) == len(m.color_attributes) == 1
    assert min(p.area for p in m.polygons) > 1e-10 and all(p.normal.length > 0.999 for p in m.polygons)
    m.calc_loop_triangles()
    meta[obj.name] = len(m.loop_triangles)
  assert set(meta) == set('Rail Drain Frame Reflector Cut0 Cut1 Crown0 Crown1 Trunk0 Trunk1'.split())
  dest.mkdir(exist_ok=True, parents=True)
  result = bpy.ops.export_scene.gltf(
    filepath=str(dest / 'bend.glb'),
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
  if 'FINISHED' not in result:
    raise ValueError('export')
  data = dict(modules=meta, triangles=sum(meta.values()), design=scene['design'], seed=scene['seed'])
  print(json.dumps(data))
  (dest / 'modules.json').write_text(json.dumps(data, indent=2, sort_keys=True) + '\n')


if __name__ == '__main__':
  folder, dest, *choice = sys.argv[sys.argv.index('--') + 1 :]
  root = Path(folder).resolve()
  if choice:
    root.mkdir(exist_ok=True, parents=True)
    make(root, choice[0])
  export(root, Path(dest).resolve())
