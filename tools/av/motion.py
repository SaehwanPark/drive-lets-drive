"""Sweep each articulated assembly against stationary body triangles."""

import hashlib
import json
import sys
from math import degrees
from pathlib import Path

import bpy
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fit import bvh, poly


def sweep(folder):
  model = json.loads((folder / 'contract.json').read_bytes())
  source = folder / (model['id'] + '.blend')
  bpy.ops.wm.open_mainfile(filepath=str(source.resolve()), load_ui=False, use_scripts=False)
  bpy.context.view_layer.update()
  shell = bpy.data.objects['Body']
  results = {}
  for node in shell.children_recursive:
    if 'openRadians' not in node:
      continue
    moving = set(node.children_recursive)
    omitted, verify = set(), None
    if node.name == 'FlapPivot' and bpy.data.objects['Coupe'].get('build') == 'hoheacht-2026':
      from hoheacht.clearance import linkage

      omitted, verify = linkage(bpy.data.objects, node)
    still = [o for o in shell.children_recursive if o not in moving and o not in omitted]
    points, indices, stationary = poly(still)
    fixed = bvh(points, indices)
    vertices, triangles, names = poly(sorted(moving, key=lambda ob: ob.name))
    origin = node.matrix_world.translation
    states = []
    for i in range(33):
      angle = node['openRadians'] * i / 32
      delta = Matrix.Rotation(angle, 3, 'X')
      moved = [delta @ (v - origin) + origin for v in vertices]
      foil = bvh(moved, triangles)
      hits = {stationary[a] + ' / ' + names[b] for a, b in fixed.overlap(foil)}
      if verify:
        hits.update(verify(delta, origin, fixed, stationary, foil, names))
      hits = sorted(hits)
      states.append([degrees(angle), max(p.z for p in moved) + model['ride'], hits])
    results[node.name] = states
  return {'sha256': hashlib.sha256(source.read_bytes()).hexdigest(), 'motions': results}


if __name__ == '__main__':
  where, file = sys.argv[sys.argv.index('--') + 1 :]
  report = sweep(Path(where))
  Path(file).write_text(json.dumps(report, indent=2) + '\n')
  assert report['motions']
  problems = [
    x for motion in report['motions'].values() for angle, top, hits in motion for x in hits
  ]
  print('CONFLICTS', len(problems), sorted(set(problems))[:12])
  assert not problems
