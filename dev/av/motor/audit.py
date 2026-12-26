"""Seal only local captures. The comparison sheets contain external stills."""

import gzip, json, sys, wave, shutil
from hashlib import sha256
from pathlib import Path
import numpy as np
from level import levels, M

STAGES = dict(
  design=['samples', 'orders'],
  implementation=['pulse', 'partials'],
  handoff=['overlap', 'valley'],
  integration=['running', 'missing'],
  balance=['fixed', 'taper'],
  mapping=['plate', 'map'],
  final=['running', 'missing'],
)
CARS = ['r32', 'nsx']


def digest(path):
  return sha256(path.read_bytes()).hexdigest()


def preserve(src, out):
  def keep(path):
    dest = out / path.relative_to(src)
    dest.parent.mkdir(exist_ok=True, parents=True)
    shutil.copyfile(path, dest)

  stats = {}
  for file in [
    'calibration.json',
    'final-faults.json',
    'integration/faults.json',
    'balance/gap.json',
    'mapping/gap.json',
    'handoff/join.json',
  ]:
    keep(src / file)
  for stage, names in {'base': ['.'], **STAGES}.items():
    if stage != 'base':
      keep(src / stage / 'comparison.json')
    for name in names:
      here = src / stage / name
      keep(here / 'measure.json')
      if stage == 'design':
        keep(here / 'recovery.json')
      for i, car in enumerate(CARS):
        for view in [0, 1, 2, 4, 6] if stage in ('base', 'final') else [[1], [4]][i]:
          keep(here / f'{car}{view}.jpg')
        for case in ['shift', 'pedal'] if stage in ('base', 'final') else [['shift'], ['pedal']][i]:
          keep(here / f'{car}-{case}.wav')
        pause = here / f'{car}-pause.pcm'
        if pause.exists():
          data = np.fromfile(pause, '<f4').reshape(-1, 2)
          stats[str(pause.relative_to(src))] = [
            digest(pause),
            *[
              float(np.max(abs(data[a:b])))
              for a, b in [(172800, 192000), (211200, 240000), (249600, 268800)]
            ],
          ]
  for car in CARS:
    for run in ['', '-check', '-reserve']:
      if run:
        a = src / 'final/running' / f'{car}{run}.json'
        assert digest(a) == digest(src / 'final/missing' / a.name)
      else:
        a = src / 'base' / f'{car}.json'
      (out / (a.name + '.gz')).write_bytes(gzip.compress(a.read_bytes(), mtime=0))
  gaps = {}
  for case in ['reserve', 'check']:
    gaps[case] = (
      (levels(src / 'final/missing', case) - levels(src / 'final/running', case)).round(4).tolist()
    )
  (out / 'gate.json').write_text(json.dumps(dict(gaps=gaps, pauses=stats), indent=2) + '\n')
  hashes = {
    str(p.relative_to(out)): digest(p)
    for p in sorted(out.rglob('*'))
    if p.is_file() and p.name != 'hashes.json'
  }
  (out / 'hashes.json').write_text(json.dumps(hashes, indent=2) + '\n')


def check(d):
  hashes = json.loads((d / 'hashes.json').read_text())
  assert all(digest(d / key) == v for key, v in hashes.items())
  result = json.loads((d / 'gate.json').read_text())
  assert all(abs(v) <= 0.5 for gap in result['gaps'].values() for v in gap)
  assert len(result['pauses']) == 24
  for _, before, during, after in result['pauses'].values():
    assert 0.01 < before < 1 and during < 1e-8 and 0.01 < after < 1
  for car, shifts in zip(CARS, [[342, 780], [404, 839]]):
    data = json.loads(gzip.decompress((d / f'{car}.json.gz').read_bytes()))
    assert data['shifts'] == shifts and data['backend'] == 'WebGPU'
    trace = data['trace']
    assert len(trace) == 960 and all(row[0] == i + 1 for i, row in enumerate(trace))
    assert [i for i in range(1, 960) if trace[i][5] != trace[i - 1][5]] == shifts
    assert trace[637][8] == 1 and trace[638][8] == 0 and trace[738][8] == 1
  for stage, variants in STAGES.items():
    for i, row in enumerate(json.loads((d / stage / 'comparison.json').read_text())):
      assert sorted(row['xy']) == [0, 1] and row['xy'][::-1] == row['yx']
      assert row['refs'] == [[0, 3], [1, 6]][i]
      assert row['hashes'] == [digest(d / stage / name / ['r321.jpg', 'nsx4.jpg'][i]) for name in variants]
  files = 0
  for path in d.rglob('*.wav'):
    car, clip = path.stem.split('-')
    stat = json.loads((path.parent / 'measure.json').read_text())[car]['clips'][clip]
    assert digest(path) == stat['sha'] and stat['peak4x'] < 1 and len(stat['rmsPeak50ms']) == 60
    with wave.open(str(path), 'rb') as w:
      assert (w.getnchannels(), w.getframerate(), w.getnframes()) == (2, 48000, 144000)
      x = np.frombuffer(w.readframes(144000), '<i2').astype(float).reshape(-1, 2) / 32768
    assert abs(M.integrated_loudness(x) + 23) <= 0.5
    files += 1
  faults = json.loads((d / 'final-faults.json').read_text())
  assert faults['blocked'] == 2 and len(faults['results']) == 2
  for r in faults['results']:
    assert r['energy'][-1] == 0 and min(r['energy'][:4]) > 0.01 and r['peak'] < 1
  print(len(hashes), 'sealed files,', files, 'normalized excerpts, gaps', result['gaps'])


if __name__ == '__main__':
  d = Path(sys.argv[1])
  if len(sys.argv) > 2:
    preserve(Path(sys.argv[2]), d)
  check(d)
