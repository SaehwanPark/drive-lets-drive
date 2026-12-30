"""Author and inspect independent exercise and circuit modules in local metric space."""

import importlib
import sys
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(HERE.parent / 'philadelphia')]
from workshop import export, study


def build(module, source):
  bpy.ops.wm.read_factory_settings(use_empty=True)
  scene = bpy.context.scene
  scene.unit_settings.system = 'METRIC'
  scene['coordinates'] = 'X across the course, Y up, Z towards the approach in game metres.'
  scene['provenance'] = 'Local construction and vertex colours. No photo textures.'
  scene['course'] = module.__doc__
  for parts, position in module.components():
    for part in parts:
      obj = part.finish(position)
      obj['anchor'] = 'Course-local origin. Display separation removed on instancing.'
  bpy.context.preferences.filepaths.save_version = 0
  bpy.context.view_layer.update()
  source.parent.mkdir(exist_ok=True, parents=True)
  assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(source), compress=True)


if __name__ == '__main__':
  name = sys.argv[sys.argv.index('--') + 1]
  if name not in (
    'yard',
    'pitlane',
    'foxhole',
    'muellenbach',
    'skills',
    'campus',
    'grandprix',
    'eifel',
    'nordschleife',
    'ahr',
    'sued',
    'hohe',
  ):
    raise ValueError(name)
  module = importlib.import_module(name)
  source = ROOT / ('assets/source/courses/' + name + '.blend')
  if '--generate' in sys.argv:
    build(module, source)
  export(source, ROOT / ('assets/normalized/av/venues/' + name + '.glb'))
  if '--inspect' in sys.argv:
    folder = ROOT / 'artifacts/av'
    if name in (
      'yard',
      'skills',
      'pitlane',
      'foxhole',
      'muellenbach',
      'grandprix',
      'nordschleife',
      'sued',
    ):
      folder /= '416'
    study(module, source, folder / name / 'study')
