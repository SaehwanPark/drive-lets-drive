"""Recount RGB response, contact, recovery and blind runs. No external stills."""

import hashlib
from pathlib import Path
import shutil
import json
import sys
import subprocess
import numpy as np
from PIL import Image

from measure import read

here = Path(__file__).resolve().parent


def sha(path):
  return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
  return json.loads(path.read_text())


def save(path, data):
  path.parent.mkdir(parents=True, exist_ok=True)
  path.write_text(json.dumps(data, sort_keys=True, indent=2) + '\n')


def inventory(folder):
  return {
    str(file.relative_to(folder)): sha(file)
    for file in folder.rglob('*')
    if file.is_file() and file != folder / 'hashes.json'
  }


def archive(src, root):
  root.mkdir(exist_ok=True, parents=True)

  def take(file):
    dest = root / file.relative_to(src)
    dest.parent.mkdir(exist_ok=True, parents=True)
    shutil.copyfile(file, dest)

  # Include source images by digest; comparison screenshots contain reference media.
  needed = set()
  for file in src.glob('*/comparison.json'):
    take(file)
    for row in load(file):
      needed.update(row['hashes'])
  for file in src.rglob('*'):
    if file.suffix not in ['.jpg', '.png'] or 'comparison' in file.name:
      continue
    if sha(file) in needed:
      take(file)
  for pattern in [
    '*/rows.json.gz',
    'faults/*/*/*',
    'select/*.webp',
    'trio/*',
    'holdout/*/blind/**/*',
    'implementation/*/*/*/meta.json',
    'correction/*/*/*/meta.json',
    'integration/*/*/*/meta.json',
    'gate/gpu/*/*/*.jpg',
    'gate/*/*/*/strip.png',
    'gate/*/*/*/pulse.json',
    'load/*.json',
    'design/before/*/late_night/inside.jpg',
  ]:
    for file in src.glob(pattern):
      if file.is_file():
        take(file)
  for folder in [src / 'r32', *src.glob('blind-check/*'), *src.glob('rating/*')]:
    for name in [
      'verdict.json',
      'private/register.json',
      'private/locked.json',
      'ratings.json.gz',
      'show.json',
    ]:
      file = folder / 'blind' / name
      if file.is_file():
        take(file)
  for file in src.glob('gate/*/*/*/meta.json'):
    take(file)
    base = root / file.parent.relative_to(src)
    for p in load(file)['phases']:
      x, y = p['x'], p['y']
      for suffix in ['', '-control']:
        name = p['name'] + suffix + '.png'
        image = Image.open(file.parent / name)
        assert image.size == (1440, 900)
        image.crop((x - 82, y - 45, x + 82, y + 63)).save(base / name)
  for file in src.glob('gate/signal*/*/*/*-main.png'):
    dest = root / file.relative_to(src)
    dest.parent.mkdir(exist_ok=True, parents=True)
    Image.open(file).crop((679, 529, 761, 574)).save(dest)
  for file in src.glob('implementation/legacy/*/*/strip.png'):
    take(file)
  assert sha(root / 'select/approved.webp') == sha(Path('public/circuits/sports.webp'))
  save(root / 'metrics.json', metrics(root))
  save(root / 'hashes.json', inventory(root))


def metrics(root):
  rows = {}
  for f in root.glob('gate/*/*/*/meta.json'):
    route, id, time = f.parts[-4:-1]
    meta = load(f)
    data, _ = read(f.parent)
    assert len(meta['trace']) == 16
    assert meta['backend'] == ('WebGPU→WebGL2' if route.endswith('gl') else 'WebGPU')
    if route.startswith('reverse'):
      ref = root / 'gate/reverse' / id / time / 'meta.json'
    else:
      ref = root / 'implementation/legacy' / id / time / 'meta.json'
    assert meta['trace'] == load(ref)['trace']
    assert [p['braking'] for p in meta['phases']] == [False, True, False]
    assert [p['tick'] for p in meta['phases']] == [0, 1, 8]
    assert meta['phases'][0]['spacing'] == 10
    for p, report in zip(meta['phases'], data, strict=True):
      assert max(map(abs, p['touches'] + p['driver'])) < 1e-6
      assert abs(p['spacing'] - 10) < 0.01 and not report['white']
      assert all(p['lights'])
      for lens in report['responses']:
        assert lens['pixels'] >= 40 and lens['lit'][0] - lens['dim'][0] >= 25
        assert lens['lit'][1] - lens['dim'][1] >= 40
    rows['/'.join([route, id, time])] = data
  assert len(rows) == 16
  return rows


def verify(root):
  files = inventory(root)
  assert files == load(root / 'hashes.json')
  shown = set(files.values())
  for f in root.glob('*/comparison.json'):
    for row in load(f):
      assert row['hashes'][0] != row['hashes'][1] and set(row['hashes']) <= shown
      assert row['xy'] == row['yx'][::-1] and sorted(row['xy']) == [0, 1]
  reports = metrics(root)
  assert reports == load(root / 'metrics.json')
  lamps = [l for v in reports.values() for p in v for l in p['responses']]
  for driver in ('r32', 'nsx'):
    old = root / 'implementation/legacy' / driver / 'late_night/strip.png'
    raw = np.array(Image.open(old))[1::3, 1::3, :3]
    for frame in np.hsplit(raw, 3):
      assert np.count_nonzero(frame[34:78, 41:123].min(2) >= 245) > 500
  for path in ['signal', 'signal-gl']:
    for stage in ['midday', 'late_night']:
      d = root / 'gate' / path / 'nsx' / stage
      a, b, c = [
        np.asarray(Image.open(d / (name + '-main.png')), dtype='int16')[:, :, :3]
        for name in ('clear', 'hazard', 'off')
      ]
      assert np.array_equal(a, c) and not np.any(a.min(2) >= 245)
      for window in np.hsplit(b - a, 2):
        assert np.count_nonzero(window[:, :, 0] >= 20) >= 5
  for id in ('r32', 'nsx'):
    for backend in ('pulse', 'pulse-gl'):
      pulse = load(root / 'gate' / backend / id / 'late_night/pulse.json')
      assert [x['tick'] for x in pulse] == list(range(5))
      assert [x['expected'] for x in pulse] == [False, True, False, True, False]
      for side in (0, 1):
        values = [x['colors'][side][1] for x in pulse]
        assert min(values[1::2]) - max(values[::2]) >= 45
    gpu, gl = [load(root / 'faults' / g / id / 'info.json') for g in ('gpu', 'gl')]
    assert gpu['trace'] == gl['trace']
    for row in (gpu, gl):
      assert len(row['eye']) == 32 and row['attempts'] == ['wrong', 'short', 'normal', 'late']
      assert max(map(abs, row['gap'] + row['gap1'])) < 1e-6
      assert row['released']['leased'] == 7 and row['released']['maps'] == 2
      assert row['trace'][1][5] == 2.6 and row['trace'][1][4] < 0.4
      assert [r[0] for r in row['trace']] == [0, *range(1, 30, 2)]
      angles = [r[7 if id == 'r32' else 6] for r in row['trace']]
      assert angles[0] == angles[-1] == 0.47 and min(angles) == 0
    blind = root / 'holdout' / id / 'blind'
    prior = set()
    for folder in [root / 'r32', *root.glob('blind-check/*'), *root.glob('rating/*')]:
      prior.update(r['sha256'] for r in load(folder / 'blind/private/register.json')['register'].values())
    assert prior <= set(load(blind / 'private/exclusions.json'))
    assert load(blind / 'verdict.json')['horizon']
    check_show(blind, blind.glob('questions/*/*.png'))
    subprocess.run(
      [sys.executable, '-B', here.parent / 'identity/judge.py', blind, '--verify'],
      check=True,
      stdout=subprocess.DEVNULL,
    )
  check_show(root / 'trio', (root / 'trio').glob('*.png'))
  subprocess.run([sys.executable, '-B', here / 'trio.py', root / 'trio'], check=True)
  assert sha(root / 'select/approved.webp') != sha(root / 'select/previous.webp')
  for geometry in ('gpu', 'gl'):
    measured = load(root / 'load' / (geometry + '.json'))
    assert len(measured['results']) == 11 and len(measured['faults']) == 28
  print(
    len(files),
    'files',
    len(lamps),
    'lenses',
    min(l['pixels'] for l in lamps),
    max(l['pixels'] for l in lamps),
    'minimum delta R',
    min(l['lit'][0] - l['dim'][0] for l in lamps),
  )


def check_show(folder, images):
  items = load(folder / 'show.json')
  assert sorted(x[0] for x in items) == sorted(sha(f) for f in images)
  assert all(3000 <= delta < 3300 for _, delta in items)


if __name__ == '__main__':
  root = Path(sys.argv[1])
  if len(sys.argv) > 2:
    archive(Path(sys.argv[2]), root)
  verify(root)
