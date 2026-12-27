"""Recount movements, light sources, review media and blind decisions, independent of labels in the HUD."""

from pathlib import Path
from hashlib import sha256
import gzip
import json
import sys
import shutil
import subprocess
import wave
import numpy as np
from PIL import Image

here = Path(__file__).resolve().parent
root = Path('docs/data/av/68c')
roles = ['r32-0', 'r32-1', 'nsx-0', 'nsx-1']
stages = {'design': ['attention', 'load'], 'light': ['rim', 'lens'], 'work': ['ray', 'facet']}
sites = [1909, 1926, 1942, 1956, 1966, 1974, 1978, 1981, 1985, 1990, 1999, 2010, 2021, 2040]


def read(path):
  raw = path.read_bytes()
  return json.loads(gzip.decompress(raw) if path.suffix == '.gz' else raw)


def sha(path):
  return sha256(path.read_bytes()).hexdigest()


def inventory():
  return {
    str(p.relative_to(root)): sha(p)
    for p in sorted(root.rglob('*'))
    if p.is_file() and p.name != 'hashes.json'
  }


def copy(src):
  def take(f):
    target = root / f.relative_to(src)
    target.parent.mkdir(exist_ok=True, parents=True)
    if target.exists():
      assert sha(f) == sha(target), target
    else:
      shutil.copyfile(f, target)

  for p in [
    'integration.json',
    '*-node.gz',
    'survey/*.json',
    'return.json',
    'verdict.json',
    'playback.json',
    'buses.json',
    'hud.json',
    'menu/*/*',
    'lamps/*/*/*',
    'recovery/**/*',
    'v1/*/blind/**/*',
    'take1/**/*.json',
    'take1/**/*.wav',
    'ride/*/*/review.mp4',
    'ride/*/*/drive.wav',
    'ride/*/*/*.json',
    'ride/*/*/*.gz',
    'ride/*/*/comparison.txt',
    'design/base/*/trace.json.gz',
    'selected/final/*/frames.json.gz',
    'fallback/final/*/frames.json.gz',
    'selected/final/*/*.jpg',
    'fallback/final/*/*.jpg',
    'work/ray/*/*.jpg',
    'design/base/*/1966.jpg',
    'design/base/*/1981.jpg',
    'design/base/*/2040.jpg',
    'design/base/*/1978.jpg',
  ]:
    for f in src.glob(p):
      if f.is_file() and 'preview' not in f.name:
        take(f)
  for v in read(src / 'hud.json'):
    for digest in v['hashes']:
      f = next(p for p in (src / 'ride').glob('*/*/*.jpg') if sha(p) == digest)
      take(f)
  needed = set()
  for label in ['integration', *(s + '/' + tag for s in stages for tag in ['counter', 'comparison'])]:
    file = src / (label + '.json')
    take(file)
    for row in read(file):
      needed.update(row['hashes'])
    if label != 'integration':
      take(src / (label + '-audio.json'))
  for k in stages:
    for f in (src / k).glob('*/*/*.jpg'):
      if sha(f) in needed:
        take(f)
    for f in (src / k).glob('*/*/*.wav'):
      take(f)
  # The full master and rejected edits stay out of Git. Preserve enough
  # metadata to authenticate local sources and all pre-selection traces.
  manifest = {}
  for key in ['design', 'light', 'work', 'selected', 'fallback']:
    for path in (src / key).glob('*/*/done.json'):
      d = path.parent
      manifest[str(d.relative_to(src))] = dict(
        info=read(path),
        trace=sha(d / 'trace.json.gz'),
        frames=sha(d / 'frames.json.gz'),
        audio=sha(d / 'ride.pcm'),
        photos={str(k): sha(d / (str(k) + '.jpg')) for k in sites},
      )
  (root / 'inputs.json').write_text(json.dumps(manifest, indent=2, sort_keys=True) + '\n')
  (root / 'hashes.json').write_text(json.dumps(inventory(), indent=2, sort_keys=True) + '\n')


def comparisons(files):
  source = read(root / 'inputs.json')
  assert len(source) == 36
  for role in roles:
    samples = [v for k, v in source.items() if k.endswith('/' + role)]
    assert len(samples) == 9
    assert {s['trace'] for s in samples} == {sha(root / 'design/base' / role / 'trace.json.gz')}
    assert all(len(s['photos']) == 14 and s['info']['plates'] >= 2 for s in samples)
  ids = set(files.values())
  for k in ['hud', 'integration', *(s + '/' + tag for s in stages for tag in ['comparison', 'counter'])]:
    board = read(root / (k + '.json'))
    assert len(board) == (4 if k.endswith('/comparison') or k == 'hud' else 6)
    for row in board:
      assert sorted(row['xy']) == [0, 1] and row['xy'] == row['yx'][::-1]
      assert len(set(row['hashes'])) == 2 and set(row['hashes']) <= ids
      u, f = row['refs']
      assert u in [0, 1] and f in [2, 3, 5]
    if k in ['hud', 'integration']:
      continue
    stereo = read(root / (k + '-audio.json'))
    for row, pair in zip(board, stereo, strict=True):
      assert len(pair) == 2 and pair[0]['at'] == pair[1]['at']
      for i, v in enumerate(pair):
        assert v['sha'] in ids and abs(v['luFS'] + 23) < 0.05
        assert any(
          q['audio'] == v['raw'] and row['hashes'][i] in q['photos'].values() for q in source.values()
        )
  return source


def image(path):
  with Image.open(path) as im:
    assert im.size == (1440, 900)
    return np.asarray(im.convert('RGB'), dtype=np.float32)


def answer():
  for label in ['verdict', 'return']:
    games = read(root / (label + '.json'))
    assert [g['role'] for g in games] == roles
    for g in games:
      first, second = g['original'], g['swapped']
      role = g['role']
      assert first['hash'] == g['repeat'] and g['stop'] == 2144
      assert first['leader'] == int(role[-1]) and first['leader'] + second['leader'] == 1
      assert first['round'] == 1 and second['round'] == 2
      for segment in [first, second]:
        assert segment['decision'] == 'swap' and segment['gates'] == [15, 15]
        assert np.ceil(max(segment['finish'])) == segment['ticks']
      path = root / 'survey' / (('up-' if label == 'return' else 'down-') + role + '-section.json')
      check = read(path)
      assert check['finish'] == first['finish'] and check['verdict'] == 'swap'
      if label == 'verdict':
        trip = read(root / 'survey' / ('down-' + role + '-full.json'))
        assert min(trip['finish']) > 0 and trip['verdict'] == 'swap' and not any(trip['faults'])
        assert (
          first['head'] == sha256(gzip.decompress((root / (role + '-node.gz')).read_bytes())).hexdigest()
        )
    print(label, [g['original']['ticks'] for g in games])


def restore():
  for role in roles:
    ui = read(root / 'menu' / role / 'session.json')
    assert not ui['errors'] and ui['storage'] and '복구' in ui['verdict']
    assert {'r32.glb', 'nsx.glb', 'bend.glb'} <= set(ui['models'])
    assert ('후행' if role.endswith('1') else '선행') in ui['role']
  for backend in ['gpu', 'gl']:
    for car in ['r32', 'nsx']:
      state = read(root / 'lamps' / backend / car / 'info.json')
      assert state['count'] == ([4, 2] if car == 'r32' else [2, 4])
      assert state['attempts'] == ['wrong', 'short', 'normal', 'late']
      assert max(map(abs, state['gap'] + state['gap1'])) < 0.001
      assert state['trace'][1][5] == 2.6 and state['trace'][1][4] < 0.5
      assert state['backend'] == ('WebGPU' if backend == 'gpu' else 'WebGPU→WebGL2')
  for d in ['up', 'down']:
    session = read(root / 'recovery' / d / 'live.json')
    assert len(session) == 12
    for v in session:
      a, b, c = v['rms']
      phase = v['phase']
      assert (a < 1e-6) == (phase == 'pause')
      assert (b < 1e-6) == (phase == 'solo')
      assert (c < 1e-6) == (phase in ['blocked', 'retry', 'quiet', 'fold'])
      if phase in ['restore', 'return', 'resume', 'restart']:
        assert v['voices'] == [1, 1]
      if phase in ['missing', 'blocked']:
        assert v['voices'] == [4, 4]
      if phase == 'fault':
        assert v['voices'] == [1, 4]
  assert read(root / 'recovery/network.json')['blocked'] == 2


def sight_sound():
  prior = set()
  for stage in ['66a', '66b', '66c']:
    for ledger in (root.parent / stage).rglob('blind/private/register.json'):
      prior.update(v['sha256'] for v in read(ledger)['register'].values())
  for car in ['r32', 'nsx']:
    path = root / 'v1' / car / 'blind'
    verdict = read(path / 'verdict.json')
    assert verdict['horizon'] and not verdict['development']
    assert prior <= set(read(path / 'private/exclusions.json'))
    photos = {sha(f) for f in (path / 'questions').rglob('*.png')}
    durations = read(path / 'show.json')
    assert len(photos) == len(durations) == 14
    assert not prior.intersection(photos) and all(k in photos and t >= 3000 for k, t in durations)
    subprocess.run(
      [sys.executable, '-B', here.parent / 'identity/judge.py', path, '--verify'],
      check=True,
      stdout=subprocess.DEVNULL,
    )
    rows = verdict['result']['trials']
    assert len(rows) == 14 and all(a == b == car for _, _, a, b in rows)
  path = root / 'take1'
  prior = set()
  for i in [1, 2]:
    prior.update(read(root.parent / '67b' / f'take{i}' / 'levels.json'))
  assert len(prior) == 84 and not prior.intersection(read(path / 'levels.json'))
  subprocess.run([sys.executable, '-B', here.parent / 'timbre/lock.py', path], check=True)
  print('V', len(photos) * 2, 'S', len(read(path / 'levels.json')))


def stills(source, role):
  gpu = root / 'selected/final' / role
  gl = root / 'fallback/final' / role
  base = root / 'work/ray' / role
  assert read(gpu / 'frames.json.gz') == read(gl / 'frames.json.gz')
  diff = []
  for i in sites:

    def shot(path):
      file = path / f'{i}.jpg'
      assert sha(file) == source[str(path.relative_to(root))]['photos'][str(i)]
      return image(file)

    a, b, c = shot(gpu), shot(gl), shot(base)
    assert abs(a - c).mean() < 0.001
    diff.append(float(abs(a - b).mean()))
  assert max(diff) < 2
  return max(diff)


def movie(role, tag, ref, serial, shifts):
  d = root / 'ride' / role / tag
  record = read(d / 'encoding.json')
  assert sha(d / 'review.mp4') == record['copy'] and sha(d / 'drive.wav') == record['sound']
  assert len(record['master']) == 64 and record['frames'] == 1440
  score = d / 'comparison.txt'
  assert sha(score) == record['stats']
  values = [float(row.split('All:')[1].split()[0]) for row in score.read_text().splitlines()]
  assert len(values) == 1440 and min(values) == record['low'] > 0.91
  times = gzip.decompress((d / 'decode.gz').read_bytes()).decode()
  assert '#tb 0: 1/60' in times and '#dimensions 0: 1440x900' in times
  table = [s.split(',') for s in times.splitlines() if not s.startswith('#')]
  assert len(table) == len({v[-1] for v in table}) == 1440
  assert all([int(x) for x in v[1:4]] == [i, i, 1] for i, v in enumerate(table))
  with wave.open(str(d / 'drive.wav'), 'rb') as f:
    assert f.getparams()[:4] == (2, 3, 48000, 1440 * 800)
    x = np.frombuffer(f.readframes(f.getnframes()), np.uint8).reshape(-1, 3).astype(np.int32)
    samples = ((x[:, 2] << 24) + (x[:, 1] << 16) + (x[:, 0] << 8)).astype(float).reshape(1440, 800, 2) / (
      2**31
    )
    assert np.min(np.mean(samples**2, axis=1)) > 1e-8 and abs(samples).max() < 0.98
    assert np.mean(abs(samples[:, :, 0] - samples[:, :, 1])) > 0.001
  receipt = read(d / 'done.json')
  assert receipt['backend'] == 'WebGPU' and receipt['role'] == role and receipt['hud'] == (tag == 'on')
  assert receipt['trace'] == serial and receipt['info']['shifts'] == shifts
  assert len(receipt['sounds']) == 4 and (receipt['sounds'][0] == receipt['sounds'][1]) == (tag == 'off')
  assert receipt['info']['path'] == ('/audio/after-hours.ogg' if tag == 'on' else '')
  assert all((s['rms'] > 0) == (tag == 'on') for s in receipt['info']['stats'][6:])
  r = read(d / 'frames.json.gz')
  assert len(r['hashes']) == len(set(r['hashes'])) == 1440
  f = np.array(r['frames'])
  assert np.array_equal(f[:, :7], ref[:, :7]) and np.array_equal(f[:, 14:], ref[:, 14:])
  assert np.linalg.norm(np.diff(f[360:, 7:10], axis=0), axis=1).max() < 0.55
  lamps = np.array(r['lamps'])
  assert lamps.shape == (1440, 6) and np.all(lamps[:, 4] == int(tag == 'on'))
  assert np.array_equal(lamps[:, 0], np.arange(722, 3601, 2))
  assert np.array_equal(lamps[:, 1:3] > 1, ref[360:, 3:5].astype(bool))
  assert np.allclose(lamps[:, 3], 83.52)
  red = np.array(read(d / 'response.gz'))
  assert red.shape == (1440, 5)
  braking = lamps[:, 1] > 1
  assert 0 < braking.sum() < 1440
  assert np.all(red[braking, 0] > 250) and np.all(red[~braking, 0] < 200)
  return min(values), int(braking.sum()), int(red[~braking, 0].max()), int(red[braking, 0].min())


def review(source):
  for role in roles:
    peak = stills(source, role)
    path = root / 'design/base' / role / 'trace.json.gz'
    serial = sha256(gzip.decompress(path.read_bytes())).hexdigest()
    a = np.array(read(path))
    b = np.array(read(root / (role + '-node.gz')))
    assert a.shape == b.shape == (3600, 45)
    assert np.array_equal(a[:, :44], b[:, :44]) and abs(a[:, 44] - b[:, 44]).max() < 1e-12
    f = np.array(read(root / 'selected/final' / role / 'frames.json.gz'))
    assert f.shape == (1800, 22)
    assert np.array_equal(a[1::2][:, [0, 4, 13, 17, 36]], f[:, [0, 1, 2, 3, 4]])
    assert np.all(a[:, [19, 20, 38, 39]] == 0)
    assert np.all(f[360:, 5] * (1 if role.endswith('1') else -1) > 0)
    assert np.all((f[360:, 15:18] > 0.99).sum(axis=0) > 300)
    assert np.all(abs(f[:, 14] - f[:, 1]) <= 1.001)
    assert np.all((f[360:, 19] >= 0) & (f[360:, 19] <= 1))
    assert np.allclose(f[:, 20], 1 + np.where(f[:, 3], 0.146, np.clip(a[1::2, 16], 0, 1) * 0.108))
    assert np.allclose(f[:, 21], 1 + np.where(f[:, 4], 0.25, np.clip(a[1::2, 35], 0, 1) * 0.14))
    entry, turn, exit = [f[f[:, 1] == k][0] for k in (1966, 1981, 1990)]
    assert entry[3] and entry[2] > 50 and turn[2] < 31 and exit[2] > 43 and not exit[3]
    # The event bus posts during field.step, before game.ticks increments.
    shifts = (np.flatnonzero(np.diff(a[:, 15])) + 1).tolist()
    print(role, round(peak, 4), [movie(role, tag, f, serial, shifts) for tag in ['off', 'on']])
  reader = read(root / 'playback.json')
  assert reader['blocked'] and not reader['errors'] and len(reader['result']) == 16
  assert len({(s['movie'], s['audio']) for s in reader['result']}) == 16
  assert all(s['delta'] < 0.085 and s['paused'] and not s['error'] for s in reader['result'])
  buses = read(root / 'buses.json')
  assert [b['id'] + '-' + str(b['leader']) for b in buses] == roles
  for row in buses:
    assert row['bypass']['peak'] == 0 and row['music']['rms'] > 0.01
    assert row['on']['shifts'] == row['off']['shifts']
    assert all(row[k]['samples'] == 2304000 and row[k]['peak'] < 1e-6 for k in ['dry', 'traffic'])


if __name__ == '__main__':
  if len(sys.argv) == 2:
    copy(Path(sys.argv[1]))
  files = inventory()
  assert files == read(root / 'hashes.json')
  answer()
  restore()
  review(comparisons(files))
  sight_sound()
  print('verified', len(files), 'files, 11520 decoded frames')
