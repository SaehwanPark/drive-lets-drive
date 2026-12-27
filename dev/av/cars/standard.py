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


def check_hybrid(root, model, meta, fit, read):
  car = meta['car']
  count = 10 if car == 'one' else 1
  limit = 0.49 if car == 'one' else 0.105
  assert abs(fit['width'] - 2 * meta['contract']['halfWidth']) < 0.001
  motion = read((root / 'fascia2/fillet' if car == 'evo' else model) / 'motion.json')
  assert motion['master'] == fit['source'] and len(set(motion['pins'])) == count + 1
  if 'checked' in motion:
    first = read(root / 'fascia/lip/motion.json')
    assert motion['checked'] == first['master'] and motion['positions'] == first['positions']
  assert [r['opening'] for r in motion['positions']] == [0, 0.5, 1]
  assert all(not r['hits'] for r in motion['positions'])
  first, last = read(root / 'wing/angles.json')
  assert not first['brake'] and last['brake'] and last['tick'] == first['tick'] + 2
  for row, angle, front in [(first, 0.035, 0), (last, 0.37, limit)]:
    assert abs(row['targetDrag'] - angle) < 1e-6 and row['drag'] == -row['targetDrag']
    assert row['targetVent'] == front and row['vents'] == [-front] * count


def transfer(root, src, master, model, read):
  """Only the driver-facing trim changed. Reuse the checked wheel and flap geometry."""
  folder = src / 'fascia2/fillet'
  prior = model(folder / 'evo.glb', True)
  checked = sha256((folder / 'evo.blend').read_bytes()).hexdigest()
  assert checked == read(folder / 'fit.json')['source'] == read(folder / 'motion.json')['master']
  assert prior.hash == read(folder / 'shots.json.gz')['source']
  digest = hull(master)
  assert hull(prior) == digest
  (root / 'hull.json').write_text(
    json.dumps(dict(checked=checked, outer=digest, normalized=master.hash)) + '\n'
  )
