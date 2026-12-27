"""Transfer an existing exterior study only across a proved normal-only repair."""

import json
from hashlib import sha256
from glb import Model

EDGES = {'FenderLEdge', 'FenderREdge', 'ThroatL', 'ThroatR'}


class Earlier(Model):
  """Read raw attributes on the rejected draft. The shipped GLB goes through Model."""

  def read_mesh(self, node):
    pass


def digest(path):
  return sha256(path.read_bytes()).hexdigest()


def certificate(m):
  # Expand indices first. Splitting a normal can add a second vertex at
  # the same position, but cannot change any triangle or UV corner here.
  geometry = sha256(json.dumps(m.doc['materials'], sort_keys=True).encode())
  seams = {}
  for node in sorted(m.doc['nodes'], key=lambda n: n['name']):
    name = node['name']
    geometry.update(json.dumps({k: v for k, v in node.items() if k != 'mesh'}, sort_keys=True).encode())
    if 'mesh' not in node:
      continue
    primitives = m.doc['meshes'][node['mesh']]['primitives']
    assert len(primitives) == 1
    p = primitives[0]
    assert p.get('mode', 4) == 4
    geometry.update(str(p['material']).encode())
    indices = m.array(p['indices']).ravel()
    for key, index in sorted(p['attributes'].items()):
      raw = m.array(index)[indices].tobytes()
      if name in EDGES and key == 'NORMAL':
        seams[name] = sha256(raw).hexdigest()
      else:
        geometry.update(key.encode())
        geometry.update(raw)
  return geometry.hexdigest(), seams


def record(root, src, model, read):
  prior = src / 'mould/ramp'
  old = Earlier(prior / 'awd_rally.glb', True)
  before, first = certificate(old)
  after, last = certificate(model)
  assert before == after, (before, after)
  assert set(first) == set(last) == EDGES and all(first[k] != last[k] for k in first)
  assert old.hash == read(prior / 'shots.json.gz')['source']
  assert model.hash == read(src / 'bead/split/shots.json.gz')['source']
  checked = digest(prior / 'awd_rally.blend')
  assert checked == read(prior / 'fit.json')['source']
  packed = read(src / 'valid/blind/private/cases.json.gz')['model']['shell']
  assert packed['sha256'] == digest(prior / 'packed.glb')
  assert packed['bytes'] == (prior / 'packed.glb').stat().st_size
  report = dict(
    checked=checked,
    geometry=before,
    old=old.hash,
    normalized=model.hash,
    study=packed,
    before=first,
    after=last,
  )
  (root / 'shading.json').write_text(json.dumps(report, indent=2) + '\n')


def check(root, meta, read, model):
  report = read(root / 'shading.json')
  prior = root / 'mould/ramp'
  assert report['old'] == read(prior / 'shots.json.gz')['source']
  fit = read(prior / 'fit.json')
  assert fit['source'] == report['checked']
  assert report['normalized'] == meta['normalized']['sha256'] == model.hash
  assert certificate(model) == (report['geometry'], report['after'])
  assert set(report['before']) == set(report['after']) == EDGES
  assert all(report['before'][k] != report['after'][k] for k in EDGES)
  return fit, report['study']
