"""Build individual metric kits for a single course. No linked libraries or startup files."""

from pathlib import Path
from importlib import import_module
import bpy
import sys
import json

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(here.parent / 'haruna')]


def build(root, course, method):
  bpy.ops.wm.read_factory_settings(use_empty=True)
  scene = bpy.context.scene
  scene.unit_settings.system = 'METRIC'
  scene.unit_settings.scale_length = 1
  scene['course'] = course
  scene['study'] = method
  scene['axes'] = 'Metres: +X driver right, +Y up, +Z forward. Origins on road centre or foot of prop.'
  for obj, pos in import_module(course).parts(method):
    obj.finish(pos)
  bpy.context.view_layer.update()
  bpy.context.preferences.filepaths.save_version = 0
  root.mkdir(exist_ok=True, parents=True)
  assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(root / (course + '.blend')), compress=True)


def export(root, out, course):
  assert 'FINISHED' in bpy.ops.wm.open_mainfile(
    filepath=str(root / (course + '.blend')), load_ui=False, use_scripts=False
  )
  bpy.context.view_layer.update()
  scene = bpy.context.scene
  assert not bpy.data.libraries and scene.unit_settings.scale_length == 1 and scene['course'] == course
  counts = {}
  for obj in scene.objects:
    mesh = obj.data
    assert obj.type == 'MESH' and not obj.modifiers and not obj.parent and not obj.animation_data
    assert obj.scale[:] == (1, 1, 1) and obj.matrix_world.to_3x3().is_identity
    assert len(mesh.uv_layers) == len(mesh.color_attributes) == 1
    assert all(p.area > 1e-10 and p.normal.length > 0.999 for p in mesh.polygons), obj.name
    mesh.calc_loop_triangles()
    counts[obj.name] = len(mesh.loop_triangles)
  assert set(counts) == set(import_module(course).names)
  out.mkdir(exist_ok=True, parents=True)
  assert 'FINISHED' in bpy.ops.export_scene.gltf(
    filepath=str(out / (course + '.glb')),
    export_format='GLB',
    export_yup=True,
    export_texcoords=True,
    export_normals=True,
    export_materials='EXPORT',
    export_extras=True,
    export_lights=False,
    export_animations=False,
    export_cameras=False,
    export_skins=False,
    export_apply=False,
    export_vertex_color='ACTIVE',
  )
  meta = dict(components=counts, course=course, study=scene['study'], axes=scene['axes'])
  (out / (course + '.json')).write_text(json.dumps(meta, indent=2, sort_keys=True) + '\n')


if __name__ == '__main__':
  course, folder, dest, *study = sys.argv[sys.argv.index('--') + 1 :]
  assert bpy.app.version == (5, 3, 1) and bpy.app.build_hash == b'6dba84d904e6'
  assert course in {'gp', 'ring', 'market', 'river'}
  source = Path(folder).resolve()
  if study:
    build(source, course, study[0])
  export(source, Path(dest).resolve(), course)
