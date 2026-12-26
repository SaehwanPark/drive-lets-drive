"""Archive owned media only. Recompute the two S scores from the locked answers."""

from pathlib import Path
import json, shutil, sys, wave
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'timbre'))
from lock import canonical, digest, score, summarize, algorithm
from protocol import METER

stages = dict(
  design=['branches', 'flow'],
  implementation=['duct', 'modes'],
  space=['echo', 'direct'],
  cabin=['structure', 'partition'],
  outlet=['inertia', 'collector'],
  final=['fitted', 'native'],
)


def read(p):
  return json.loads(p.read_text())


def seal(root):
  return {
    str(f.relative_to(root)): digest(f.read_bytes())
    for f in sorted(root.rglob('*'))
    if f.is_file() and f.name != 'hashes.json'
  }


def save(src, root):
  def keep(p):
    dest = root / p.relative_to(src)
    dest.parent.mkdir(exist_ok=True, parents=True)
    if dest.exists():
      assert dest.read_bytes() == p.read_bytes(), dest
    else:
      shutil.copyfile(p, dest)

  for stage, names in stages.items():
    d = src / stage
    keep(d / 'comparison.json')
    for name in names:
      path = d / name
      for file in ['measure.json', 'listen.json', 'bands.json']:
        if (path / file).is_file():
          keep(path / file)
      if stage == 'final':
        for f in [*path.glob('*.jpg'), *path.glob('*.wav')]:
          keep(f)
      else:
        for file in [
          'r321.jpg',
          'r32-shift.wav',
          'r324.jpg' if stage == 'outlet' else 'nsx4.jpg',
          'r32-pedal.wav' if stage == 'outlet' else 'nsx-pedal.wav',
        ]:
          keep(path / file)
  for file in ['outlet/sweep.json', 'final/requests.json', 'duet/requests.json', 'duet/comparison.json']:
    keep(src / file)
  for folder in (src / 'duet').glob('*-*'):
    for f in folder.iterdir():
      if f.suffix in ['.json', '.jpg']:
        keep(f)
  for take in ['take1', 'take2']:
    for f in (src / take).rglob('*'):
      if f.suffix in ['.json', '.wav']:
        keep(f)
  for test in ['haruna-audio', 'haruna']:
    target = root / (test + '.txt')
    # Omit local paths and diagnostic stacks.
    target.write_text((src / (test + '.log')).read_text().split('node:internal')[0].rstrip() + '\n')
  (root / 'hashes.json').write_bytes(canonical(seal(root)))


def verify_audio(path, stat):
  with wave.open(str(path)) as w:
    assert (w.getsampwidth(), w.getframerate(), w.getnchannels(), w.getnframes()) == (2, 48000, 2, 144000)
    x = np.frombuffer(w.readframes(144000), '<i2').astype(float).reshape(-1, 2) / 32768
  level = METER.integrated_loudness(x)
  assert abs(level + 23) <= 0.5 and abs(level - stat['luFS']) < 0.0001 and 0 < stat['peak4x'] < 1
  blocks = x.reshape(-1, 4800)
  envelope = np.column_stack([np.sqrt((blocks**2).mean(axis=1)), abs(blocks).max(axis=1)])
  np.testing.assert_allclose(stat['rmsPeak50ms'], envelope, atol=0.000001, rtol=0)


def takes(root):
  seen = set()
  for n in [1, 2]:
    d = root / f'take{n}'
    receipts = read(d / 'receipts.json')
    assert (
      receipts['algorithm'] == algorithm
      and digest((d / 'diagnostic.json').read_bytes()) == receipts['diagnostic']
    )
    outcome, free = score(d, receipts['register'], receipts['locked'])
    counts = summarize(outcome)
    assert not free and read(d / 'results.json') == dict(counts=counts, matrix=outcome, free=None)
    assert all(r['passGate'] for r in counts.values()) == (n == 2)
    levels = read(d / 'levels.json')
    assert len(levels) == 42 and not seen.intersection(levels)
    for f in (d / 'questions').rglob('*.wav'):
      sha = digest(f.read_bytes())
      verify_audio(f, levels[sha])
      seen.add(sha)
    assert len(seen) == 42 * n
    print('S', n, [r['correct'] for r in counts.values()])


def board(row, files):
  assert sorted(row['xy']) == [0, 1] and row['xy'] == row['yx'][::-1]
  assert [digest(p.read_bytes()) for p in files] == row['hashes']


def road(root):
  for stage, variants in stages.items():
    d = root / stage
    rows = read(d / 'comparison.json')
    for row, file in zip(rows, ['r321.jpg', 'r324.jpg' if stage == 'outlet' else 'nsx4.jpg'], strict=True):
      board(row, [d / v / file for v in variants])
    for v in variants:
      folder = d / v
      info = read(folder / 'measure.json')
      for f in folder.glob('*.wav'):
        car, part = f.stem.split('-')
        clip = info[car]['clips'][part]
        assert clip['sha'] == digest(f.read_bytes())
        verify_audio(f, clip)
  assert read(root / 'final/requests.json')['blocked'] == 2
  final = root / 'final/fitted'
  for band in read(final / 'bands.json'):
    assert (
      band['full']['main'] == band['drag']['main'] == 200
      and band['full']['level'] > band['drag']['level'] + 4
    )
  position = read(final / 'listen.json')
  for car, sign in [('r32', 1), ('nsx', -1)]:
    m = position[car]
    for side in ['turn', 'high']:
      assert m[side][0] * sign > 2 and m[side][1] * sign < -2
    assert m['passBy'][0] > 2 and m['passBy'][1] < -2 and m['minRms'] > 0.003
    assert max(abs(v - 200) for v in m['pitch']) <= 2 and m['peak'] < 1


def duet(d):
  rows = read(d / 'comparison.json')
  board(rows[0], [d / 'gpu-r32' / f'{s}.jpg' for s in ['missing', 'restore']])
  board(rows[1], [d / 'gl-nsx' / f'{s}.jpg' for s in ['retry', 'error']])
  req = read(d / 'requests.json')
  assert req['blocked'] == 4 and sum('attempt=1' in s for s in req['urls']) == 4
  for id in ['r32', 'nsx']:
    a, b = [read(d / f'{backend}-{id}/session.json') for backend in ['gpu', 'gl']]
    assert a['trace'] == b['trace'] and len(a['trace']) == 96 and a['backend'] != b['backend']
    for sample in [a, b]:
      assert sample['closed'] == 'closed' and sample['silent'] < 1e-5 < sample['resumed']
      assert [p['voices'] for p in sample['frames']] == [[4, 4], [1, 1], [4, 1], [1, 1]]
      for p in sample['frames']:
        assert min(p['rms']) > 1e-5 and max(p['rms']) < 1
        src, other = p['sources']
        assert src['car'] == id and src['car'] != other['car']
        assert other['block'][0] > 0 and other['block'][1] < -5
        if p['view'] == 'cockpit':
          assert (src['block'][1] < 0) == (id == 'r32') and src['tail'][1] > 0


if __name__ == '__main__':
  root = Path('docs/data/av/67b')
  if len(sys.argv) > 1:
    save(Path(sys.argv[1]), root)
  expected = read(root / 'hashes.json')
  assert seal(root) == expected
  takes(root)
  road(root)
  duet(root / 'duet')
  print(len(expected), 'sealed files')
