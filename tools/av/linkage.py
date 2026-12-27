"""Check the two physical end stops and one intermediate DRS position.
Read-only check of both moving-to-fixed and moving-to-moving pairs.
"""

from pathlib import Path
from itertools import combinations
from hashlib import sha256
import sys, json, bpy
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fit import poly, bvh


def articulation(folder):
  spec = json.loads((folder / 'contract.json').read_text())
  car = spec['id']
  src = folder / (car + '.blend')
  bpy.ops.wm.open_mainfile(filepath=str(src.resolve()), load_ui=False, use_scripts=False)
  bpy.context.view_layer.update()
  limit = 0.49 if car == 'one' else 0.105
  pins = ['DragPivot'] + (
    ['Vent' + s + str(i) for s in ['L', 'R'] for i in range(5)] if car == 'one' else ['DiffuserPivot']
  )
  fixed = set(bpy.data.objects['Body'].children_recursive)
  tracks = {}
  for tag in pins:
    pivot = bpy.data.objects[tag]
    moving = sorted(pivot.children_recursive, key=lambda o: o.name)
    fixed.difference_update(moving)
    tracks[tag] = (pivot.matrix_world.translation.copy(), *poly(moving))
  v, faces, names = poly(sorted(fixed, key=lambda o: o.name))
  ref = (bvh(v, faces), names)
  results = []
  for opening in [0, 0.5, 1]:
    tests = {'body': ref}
    for tag, (origin, points, triangles, parts) in tracks.items():
      angle = -(0.37 - 0.335 * opening) if tag == 'DragPivot' else -limit * (1 - opening)
      matrix = Matrix.Rotation(angle, 3, 'X')
      xyz = [matrix @ (v - origin) + origin for v in points]
      tests[tag] = (bvh(xyz, triangles), parts)
    hits = set()
    for (x, a), (y, b) in combinations(tests.values(), 2):
      hits.update(a[i] + ' / ' + b[j] for i, j in x.overlap(y))
    results.append(dict(opening=opening, hits=sorted(hits)))
  return dict(master=sha256(src.read_bytes()).hexdigest(), pins=pins, positions=results)


def carry(before, folder):
  # The previous casing and blade path survive a cabin-only correction.
  # Compare every part that enters the swept longitudinal range.
  prior = json.loads((before / 'motion.json').read_text())
  assert all(not r['hits'] for r in prior['positions'])

  def stamp(where):
    source = where / 'one.blend'
    bpy.ops.wm.open_mainfile(filepath=str(source.resolve()), load_ui=False, use_scripts=False)
    bpy.context.view_layer.update()
    digest = sha256()
    for tag in prior['pins']:
      node = bpy.data.objects[tag]
      center = node.matrix_world.translation
      points, _, _ = poly(node.children_recursive)
      radius = max((v.yz - center.yz).length for v in points)
      assert -center.y + radius < -1 or -center.y - radius > 2
      digest.update(repr([tag, tuple(center)]).encode())
    for node in sorted(bpy.data.objects['Body'].children_recursive, key=lambda n: n.name):
      if node.type != 'MESH':
        continue
      pts, tris, _ = poly([node])
      if any(-v.y <= -1 or -v.y >= 2 for v in pts):
        digest.update(repr([node.name, [tuple(v) for v in pts], tris]).encode())
    return sha256(source.read_bytes()).hexdigest(), digest.hexdigest()

  old, a = stamp(before)
  new, b = stamp(folder)
  assert old == prior['master'] and a == b
  return dict(prior, master=new, checked=old, geometry=a)


if __name__ == '__main__':
  root = Path(sys.argv[sys.argv.index('--') + 1])
  result = carry(Path(sys.argv[-1]), root) if '--reuse' in sys.argv else articulation(root)
  (root / 'motion.json').write_text(json.dumps(result, indent=2) + '\n')
  print('CONTACTS', result['positions'])
  assert not any(r['hits'] for r in result['positions'])
