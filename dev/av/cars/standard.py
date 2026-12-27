"""Single production view. Keep old evidence intact and test the edited behavior once."""

from hashlib import sha256
import json


def hull(model):
  # The driver-only trim changed after the arch fix. Its parent is excluded
  # by fit.py, so match everything else including the wheel and hinge origins.
  h = sha256()
  for key, xyz in sorted(model.geometry.items()):
    parent = model.parents[key]
    while parent and parent != 'InnerTrim':
      parent = model.parents[parent]
    if parent:
      continue
    h.update(key.encode())
    h.update(model.world[key].astype('<f8').tobytes())
    h.update(xyz.astype('<f8').tobytes())
  return h.hexdigest()


def record_electric(root, src, master, model, load, take):
  for asset in ['wing/angles.json', 'wing/open.jpg', 'wing/closed.jpg', 'seal/spline/fit.json']:
    take(asset)
  for pic in (src / 'contrast').glob('*.jpg'):
    if not pic.name.startswith('comparison'):
      take(pic.relative_to(src))
  original = src / 'seal/spline'
  prior = model(original / 'idr.glb', True)
  priorSHA = sha256((original / 'idr.blend').read_bytes()).hexdigest()
  assert priorSHA == load(original / 'fit.json')['source']
  digest = hull(master)
  assert hull(prior) == digest
  (root / 'hull.json').write_text(
    json.dumps(dict(outer=digest, checked=priorSHA, normalized=master.hash)) + '\n'
  )


def check_electric(root, meta, load):
  src = root / 'seal/spline/fit.json'
  fit = load(src)
  certified = load(root / 'hull.json')
  assert fit['source'] == certified['checked'] and certified['normalized'] == meta['normalized']['sha256']
  assert abs(fit['size'][1] - 2 * meta['contract']['halfWidth']) < 0.001
  assert {(v['wheel'], v['turn'], v['travel']) for v in fit['cases']} == {
    (w, a, 0.04) for w in ['FL', 'FR'] for a in (-35, -17.5, 17.5, 35)
  }
  opened, closed = load(root / 'wing/angles.json')
  assert opened['speed'] > 200 and abs(opened['drag'] + 0.035) < 1e-6 and not opened['brake']
  assert closed['brake'] and closed['drag'] == -0.37 and closed['tick'] == opened['tick'] + 2
  assert all(r['drag'] == -r['targetDrag'] for r in [opened, closed])
  assert load(root / 'blind/verdict.json')['calibrated'] == 'foreshorten'
  return fit
