"""Recheck the anonymous stereo comparison and 120 Hz/48 kHz receipts."""

from pathlib import Path
import sys, gzip, json, shutil, math
import numpy as np
from listen import data, score
from measure import canonical, digest, examples
from changes import woods, reviews
from protocol import METER

stages = {
  'design': (['face', 'chamber'], examples),
  'build': (['courses', 'scatter'], examples),
  'folds': (['arc', 'sight'], ['down-turn', 'up-exit', 'down-long', 'up-long']),
  'adjust': (
    ['mirror', 'granite'],
    ['down-near', 'up-near', 'down-left', 'up-right', 'down-rear', 'up-rear'],
  ),
  'drive': (['mirror', 'granite'], reviews),
  'woods': (['mean', 'twin'], woods),
}
root = Path('docs/data/av/68b')


def read(path):
  return json.loads(path.read_bytes())


def index():
  return {
    str(p.relative_to(root)): digest(p.read_bytes())
    for p in sorted(root.rglob('*'))
    if p.is_file() and p.name != 'hashes.json'
  }


def copy(src):
  def keep(p):
    q = root / p.relative_to(src)
    q.parent.mkdir(parents=True, exist_ok=True)
    if q.exists():
      assert q.read_bytes() == p.read_bytes(), q
    else:
      shutil.copyfile(p, q)

  for stage in [*stages, 'final/woods', 'final/adjust']:
    d = src / stage
    plans, keys = stages[d.name]
    keep(d / 'comparison.json')
    for plan in plans:
      for key in keys:
        keep(d / plan / (key + '-review.jpg'))
        keep(d / plan / (key + '.wav'))
    if d.name in ('woods', 'drive'):
      keep(d / 'switches.json')
      for direction in ['down', 'up']:
        keep(d / direction / 'run.json.gz')
  for p in src.rglob('measure.json'):
    keep(p)
  for p in src.rglob('responses.json'):
    keep(p)
  for prefix in ['', 'final/']:
    for p in (src / prefix / 'recovery').rglob('*'):
      if p.suffix in ('.jpg', '.json'):
        keep(p)
  for plan in ['design/dry', 'final/build/scatter', 'reserved/dry', 'final/reserved/scatter']:
    for p in (src / plan).glob('*.wav'):
      if not p.stem.endswith('1940'):
        keep(p)
  for plan in ['design/dry', 'folds/dry']:
    for key in stages[plan.split('/')[0]][1]:
      keep(src / plan / (key + '.wav'))
      keep(src / plan / (key + '.jpg'))
  (root / 'mountain.txt').write_text((src / 'mountain.log').read_text())
  (root / 'hashes.json').write_bytes(canonical(index()))


def audio():
  count = 0
  for f in sorted(root.rglob('measure.json')):
    meta = read(f)
    for v in meta.values():
      assert 0 < v['peak'] < 1 and 0 < v['peak4x'] < 1 and abs(v['luFS'] + 23) <= 0.5
    for wav in f.parent.glob('*.wav'):
      v = meta[wav.stem]
      assert digest(wav.read_bytes()) == v['audio']
      x = np.frombuffer(data(wav), '<i2').reshape(-1, 2) / 32768.0
      assert abs(METER.integrated_loudness(x) - v['luFS']) < 0.0001
      blocks = x.reshape(-1, 4800)
      np.testing.assert_allclose(
        v['rmsPeak50ms'],
        np.column_stack((np.sqrt((blocks**2).mean(axis=1)), abs(blocks).max(axis=1))),
        atol=1e-6,
        rtol=0,
      )
      count += 1
  for stage in [*stages, 'final/woods', 'final/adjust']:
    d = root / stage
    plans, keys = stages[d.name]
    for row, key in zip(read(d / 'comparison.json'), keys, strict=True):
      assert sorted(row['xy']) == [0, 1] and row['xy'] == row['yx'][::-1]
      assert row['hashes'] == [digest((d / p / (key + '-review.jpg')).read_bytes()) for p in plans]
  print('stereo 48 kHz', count)


def places():
  dry = read(root / 'design/dry/measure.json')
  wall = read(root / 'final/build/scatter/measure.json')
  assert len(dry) == len(wall) == 48
  offsets = []
  for key, t in wall.items():
    s = t['scene']
    assert s == dry[key]['scene'] or all(
      s[k] == dry[key]['scene'][k] for k in ['eye', 'trace', 'id', 'k', 'view', 'up']
    )
    assert len(s['trace']) == 12
    if s['wall'] == 1:
      sign = (-1 if s['up'] else 1) * (1 if s['k'] == 1909 else -1)
      assert sign * s['side'] > 0.99
      offsets.append(sign * (t['balance'] - wall[key[:-4] + '1981']['balance']))
  assert len(offsets) == 24 and min(offsets) > 1
  for bank, hold, expected in [
    ('design/dry', 'reserved/dry', 8),
    ('final/build/scatter', 'final/reserved/scatter', 24),
  ]:
    rows = score(root / bank, root / hold)
    assert rows == read(root / hold / 'responses.json')
    assert len(rows) == 24 and sum(v['expected'] == v['answer'] for v in rows.values()) == expected
  print(
    'direction',
    len(offsets),
    round(min(offsets), 3),
    round(max(offsets), 3),
    'camera and space 8 -> 24 of 24',
  )


def folds():
  def samples(path):
    return {k: v['scene'] for k, v in read(root / path / 'measure.json').items()}

  dry = samples('folds/dry')

  def side(v):
    return 20 * math.log10(v['levels'][1][1] / v['levels'][0][1])

  errors = []
  for plan in ['mirror', 'granite']:
    cases = samples('final/adjust/' + plan)
    assert len(cases) == len(dry) == 22
    deltas = []
    blocked = 0
    for k, v in cases.items():
      assert v['trace'] == dry[k]['trace'] and v['view'] == dry[k]['view']
      scene = v['key']
      if scene in ('above', 'below', 'opposite', 'turn', 'exit'):
        assert v['weight'] == 0 and v['selected'] == -1 and v['wake'] == 0
        assert (
          all(level[2] == 0 for level in v['levels'])
          and max(level[2] for level in dry[k]['levels']) > 0.00001
        )
        blocked += 1
      else:
        assert (
          v['weight'] > 0.75 and v['selected'] == 0 and max(level[2] for level in v['levels']) > 0.00001
        )
        if scene in ('left', 'right'):
          assert side(v) * (-1 if scene == 'left' else 1) > 8 and v['wake'] > 0
          deltas.append(abs(side(v) - side(dry[k])))
        if scene == 'rear':
          assert side(v) < -8
        if scene == 'near':
          assert side(v) * side(dry[k]) > 0
    assert blocked == 10 and len(deltas) == 4
    errors.append(round(sum(deltas) / 4, 3))
  assert errors[0] < errors[1]
  print('isolated 10 silent, 12 audible, passing errors', errors)


def moving():
  original = root.parent / '68a/journey'
  for d in ['down', 'up']:
    baseline = json.loads(gzip.decompress((original / d / 'running.json.gz').read_bytes()))['trace']
    run = json.loads(gzip.decompress((root / 'final/woods' / d / 'run.json.gz').read_bytes()))
    assert run['size'] == 400 * len(baseline) and len(run['events']) == 11
    positions = np.array(run['poses'])
    assert np.array_equal(positions[:, 0], np.array(baseline)[1::2, 0])
    assert np.all(positions[:, 7] > 0.99)
    report = read(root / 'final/woods/switches.json')
    a, b = [report[d + '-' + name] for name in ['mean', 'twin']]
    assert all(
      v['peak'] < 1
      and v['minRMS'] > 1e-5
      and v['toneStep'] < 0.01
      and v['jump'] < 0.2
      and len(v['ratios']) == 11
      and max(v['ratios']) < 2
      for v in [a, b]
    )
    assert all(b['edges'][k] < a['edges'][k] for k in ['1926', '2021'])
    jump = max(
      float(abs(np.diff(positions[:, i]))[positions[1:, 4 if i == 11 else 5] > 0].max())
      for i in [11, 12, 13]
    )
    assert jump == b['jump']
    game = read(root / 'final/recovery' / d / 'live.json')
    assert len(game) == 12
    for v in game:
      key = v['phase']
      master, own, remote = v['rms']
      assert (master < 1e-6) == (key == 'pause') and (own < 1e-6) == (key == 'solo')
      assert (remote < 1e-6) == (key in ['blocked', 'retry', 'quiet', 'fold'])
      if key in ['return', 'resume', 'restore', 'restart']:
        assert v['voices'] == [1, 1]
      if key in ['missing', 'blocked']:
        assert v['voices'] == [4, 4]
      if key == 'fault':
        assert v['voices'] == [1, 4]
    print(d, len(baseline), round(jump, 6), round(max(b['ratios']), 4))
  net = read(root / 'final/recovery/network.json')
  assert net['blocked'] == 2 and sum('attempt=1' in u for u in net['urls']) == 2
  assert (root / 'mountain.txt').read_text().count('menu returned, audio context closed') == 3


if __name__ == '__main__':
  if len(sys.argv) == 2:
    copy(Path(sys.argv[1]))
  files = index()
  assert files == read(root / 'hashes.json')
  audio()
  places()
  folds()
  moving()
  print('hashes', len(files))
