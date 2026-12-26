"""Recheck the selected images, visibility masks, tyre traces and contacts."""

import gzip, json, sys, math
from pathlib import Path
from hashlib import sha256

columns = {
  'design': ['revetment', 'aperture'],
  'implementation': ['masonry', 'basalt'],
  'ridge': ['masonry', 'basalt'],
  'meadow': ['heath', 'bluff'],
  'shade': ['short', 'inset'],
  'short': ['running', 'fallback'],
  'seat': ['bead', 'post'],
  'final': ['running', 'fallback'],
}


def read(p):
  return json.loads(p.read_bytes())


def sha(file):
  return sha256(file.read_bytes()).hexdigest()


def index(root):
  return {
    str(p.relative_to(root)): sha(p)
    for p in sorted(root.rglob('*'))
    if p.is_file() and p.name != 'hashes.json'
  }


def archive(src, root):
  def store(rel, data):
    out = root / rel
    out.parent.mkdir(exist_ok=True, parents=True)
    if out.is_file():
      assert out.read_bytes() == data, out
    else:
      out.write_bytes(data)

  def keep(p):
    store(p.relative_to(src), p.read_bytes())

  keep(src / 'contact.json')
  keep(src / 'places.json')
  for file in (src / 'journey').glob('*/*'):
    if file.suffix == '.gz' or (
      file.suffix == '.jpg' and file.stem.split('-')[-1] in ['1909', '1940', '1981', '1986', '2044']
    ):
      keep(file)
  chosen = set()
  for stage in columns:
    for board in (src / stage).glob('*.json'):
      if board.stem not in ['comparison', 'counter']:
        continue
      keep(board)
      for row in read(board):
        chosen.update(row['hashes'])
  takes = {}
  for stage in ['before', *columns, 'fit']:
    for p in sorted((src / stage).glob('*/*/[0-9]*.json')):
      photo = p.with_suffix('.jpg')
      key = str(p.relative_to(src).with_suffix(''))
      jpg = sha(photo)
      takes[key] = [jpg, read(p)]
      name = p.parent.name
      if (
        jpg in chosen
        or (stage == 'final' and 'gl-' not in name and ('/running/' in key or '/damage/' in key))
        or (stage == 'before' and p.stem in {'1909', '1940', '1976', '1986', '1990'})
        or (stage in ['fit', 'short', 'final'] and p.stem == '1981' and name.endswith('up-day'))
      ):
        keep(photo)
  store('takes.json.gz', gzip.compress(json.dumps(takes, separators=(',', ':')).encode(), mtime=0))
  store('hashes.json', json.dumps(index(root), separators=(',', ':')).encode())


def pixels(runs):
  assert len(runs) % 2 == 0 and runs == sorted(runs) and all(0 <= n <= 1440 * 900 for n in runs)
  return {k for a, b in zip(runs[::2], runs[1::2]) for k in range(a, b)}


def images(root, takes):
  count = 0
  for stage, plans in columns.items():
    boards = ['comparison']
    if stage in ['implementation', 'ridge', 'meadow', 'short', 'final']:
      boards.append('counter')
    for stem in boards:
      data = read(root / stage / (stem + '.json'))
      assert len(data) == (5 if stem == 'comparison' else 4)
      for item in data:
        assert item['xy'] == item['yx'][::-1] and sorted(item['xy']) == [0, 1]
        assert len(set(item['hashes'])) == 2
        found = []
        for plan, digest in zip(plans, item['hashes'], strict=True):
          match = [k for k, (h, _) in takes.items() if h == digest and k.startswith(f'{stage}/{plan}/')]
          assert len(match) == 1, match
          key = match[0]
          assert sha(root / (key + '.jpg')) == digest
          found.append(key.split('/', 2)[2])
        assert found[0] == found[1]
        count += 1
  return count


def compare(takes):
  pairs = loss = extra = mirrors = road = damage = 0
  worst = 0
  for k, (_, m) in takes.items():
    stage, plan, name, station = k.split('/')
    assert int(station) == m['k'] and m['id'] in name
    assert m['up'] == ('-up-' in name) and m['night'] == name.endswith('night')
    assert m['backend'] == ('WebGPU→WebGL2' if name.startswith('gl-') else 'WebGPU')
    base = takes[f'before/road/{name.removeprefix("gl-")}/{station}'][1]
    for field in ['trace', 'eye', 'glow']:
      assert m[field] == base[field], (k, field)

    # NDC depth is -1..1 in WebGL and 0..1 in WebGPU.
    def points(record):
      yield record['mirror']
      for row in record['road']:
        yield from row

    for u, v in zip(points(m), points(base), strict=True):
      assert u[:2] == v[:2]
      z = (u[2] + 1) / 2 if name.startswith('gl-') else u[2]
      assert abs(z - v[2]) < 1e-10, (k, z, v[2])
    assert len(m['trace']) == 12 and m['trace'][-1][-1] == 4
    if stage != 'final':
      continue
    assert m['requests'] == 1 and m['fitted'] == (plan == 'running')
    assert m['patches'] == 4
    worst = max(worst, max(map(abs, m['miss'])))
    if plan == 'fallback':
      assert m['media'] == 404
      continue
    b = takes[f'final/fallback/{name}/{station}'][1]
    p = takes[f'final/running/{name}/{station}'][1]
    assert m['miss'] == b['miss']
    if plan == 'damage':
      assert len(m['media']) == 64 and m['media'] != p['media'] and m['mask'] == b['mask']
      damage += 1
      continue
    assert p['media'] == 'e1922e18c6b96bf95aa494ddf68f2db8eca26ef1bceb42723238e94107be613e'
    pairs += 1
    for kind in ['road', 'mirror']:
      old, now = [pixels(r['mask']['seen'][kind]) for r in (b, m)]
      a, bare = [pixels(r['mask']['all'][kind]) for r in (b, m)]
      assert a == bare, (k, kind)
      if kind == 'road':
        road += len(now)
        assert len(old) > 400
      else:
        mirrors += len(now)
        extra += len(now - old)
        if m['up'] and 1981 <= m['k'] <= 1990:
          assert len(now) > 100, (k, len(now))
      loss += len(old - now)
      assert old <= now, (k, kind, len(old - now))
  assert pairs == 124 and damage == 16 and loss == 0 and worst < 0.002
  return dict(pairs=pairs, damage=damage, road=road, glass=mirrors, extra=extra, loss=loss, worst=worst)


def contact(root):
  data = read(root / 'contact.json')
  assert len(data['approaches']) == 2 and {a['up'] for a in data['approaches']} == {True, False}
  for a in data['approaches']:
    assert a['segments'] == 360 and a['samples'] == 42120 and a['worst'] < 0.0001
  rows = data['rows']
  assert len(rows) == len({(r['up'], r['id'], r['k'], r['side']) for r in rows}) == 96
  for row in rows:
    assert row['initial'] > 0.035 and row['impulse'] > 0 and 0 < row['tick'] <= 35
    assert max(row['visible'], row['physical']) < 0.002
  return len(rows), max(row['visible'] for row in rows)


def drive(root):
  for direction, size in [('up', 5776), ('down', 5720)]:
    d = root / 'journey' / direction
    a, b = [
      json.loads(gzip.decompress((d / (p + '.json.gz')).read_bytes())) for p in ['fallback', 'running']
    ]
    assert a == b and len(a['trace']) == size and len(a['frames']) == size // 8
    assert all(row[-2:] == [4, 0] for row in a['trace'])
    # A clamped segment projection can share an endpoint for two ticks.
    # The chassis itself must keep moving even when s ties.
    switches = []
    for i, (u, v) in enumerate(zip(a['trace'], a['trace'][1:])):
      assert v[2] >= u[2] and 0.095 < math.dist(u[3:6], v[3:6]) < 0.105
      if v[1] < u[1]:
        assert u[1] - v[1] == 1 and u[2] == v[2]
        switches.append(i)
      else:
        assert v[1] - u[1] in (0, 1)
    assert switches == ([2990, 3021, 3053, 3085, 3117, 3208] if direction == 'up' else [])
    assert a['trace'][-1][2] - a['trace'][0][2] > 560
    print(direction, size, a['trace'][-1][2] - a['trace'][0][2])


def places(root, takes):
  sheet = read(root / 'places.json')
  assert len(set(sheet['order'])) == 12
  expected = ''
  for path in sheet['order']:
    file = root / 'final' / 'running' / path
    assert sha(file) == takes[str(file.relative_to(root).with_suffix(''))][0]
    k = int(file.stem)
    expected += (
      'W' if k in [1908, 2040] else 'F' if k in [1942, 1944] else 'V' if k in [1978, 1984] else '?'
    )
  assert expected == sheet['forward'] == sheet['reverse'][::-1] and '?' not in expected
  return expected


def audit(root):
  assert index(root) == read(root / 'hashes.json')
  takes = json.loads(gzip.decompress((root / 'takes.json.gz').read_bytes()))
  print(len(index(root)), len(takes), images(root, takes), places(root, takes), contact(root))
  print(compare(takes))
  drive(root)


if __name__ == '__main__':
  root = Path('docs/data/av/68a')
  if len(sys.argv) == 3 and sys.argv[1] == '--baseline':
    audit(root)
    target = Path(sys.argv[2])
    takes = json.loads(gzip.decompress((root / 'takes.json.gz').read_bytes()))
    for key, (_, record) in takes.items():
      if not key.startswith('before/road/'):
        continue
      out = target / (key + '.json')
      out.parent.mkdir(parents=True, exist_ok=True)
      with out.open('x') as f:
        json.dump(record, f)
  else:
    if len(sys.argv) > 1:
      archive(Path(sys.argv[1]), root)
    audit(root)
