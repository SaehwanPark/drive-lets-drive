"""Seal the owned frames, blind audio and decision inputs for Phase 69."""

from pathlib import Path
import sys, shutil, subprocess
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from six.audit import seal, read, digest, verify_audio, board, canonical

home = Path(__file__).resolve().parents[1]
pairs = {
  'plans': ['pipes', 'series'],
  'paths': ['delay', 'ports'],
  'mounts': ['case', 'runner'],
  'rescue': ['spacing', 'flows'],
  'finalsound': ['prior', 'fitted'],
}
judges = ['flanks', 'period']
car = 'gc8'
rivals = ['evo6', 'awd_rally']
phase = '69a'
rematch = []
road_cars = [car, 'evo6', 'r32']
shifts = [249, 475]
if '--evo6' in sys.argv:
  phase = '69b'
  car = 'evo6'
  rivals = ['ae86', 'gc8']
  road_cars = [car, *rivals]
  shifts = [298, 473, 923]
  pairs = {
    'scroll': ['chambers', 'sweep'],
    'valves': ['gates', 'fins'],
    'throat': ['leaf', 'cavity'],
    'liner': ['elastic', 'vent'],
    'rescue': ['spacing', 'flows'],
    'roughsound': ['prior', 'fitted'],
    'finalsound': ['prior', 'fitted'],
  }
  judges = ['rotation', 'interval']
  rematch = ['elastic', 'vent']

if '--ae86' in sys.argv:
  phase = '69c'
  car = 'ae86'
  rivals = ['evo6', 'gc8']
  road_cars = [car, *rivals, 'nsx', 'r32']
  shifts = [329, 785]
  pairs = {
    'cam': ['window', 'primaries'],
    'tracts': ['plenum', 'ducts'],
    'rescue': ['spacing', 'flows'],
    'finalsound': ['prior', 'fitted'],
  }
  judges = ['balance', 'modulation']
  rematch = ['manifold', 'blend']


def orders(file):
  raw = np.fromfile(file, '<f4').reshape(384000, -1).astype(float)
  result = []
  for y in raw.T:
    x = y[48000:192000]
    spec = abs(np.fft.rfft(x * np.hanning(len(x))))
    bands = 20 * np.log10(spec[np.arange(1, 9) * 100] / spec[400])
    result.append(
      {
        'relative': bands.round(3).tolist(),
        'air': round(float(20 * np.log10(np.linalg.norm(spec[4500:]) / np.linalg.norm(spec))), 3),
      }
    )
  return {'sha': digest(file.read_bytes()), 'sources': result}


def save(src, root):
  def keep(f):
    dest = root / f.relative_to(src)
    dest.parent.mkdir(exist_ok=True, parents=True)
    if dest.exists():
      assert dest.read_bytes() == f.read_bytes(), dest
    else:
      shutil.copyfile(f, dest)

  if phase != '69a':
    for f in (src / 'rpm').iterdir():
      if f.suffix == '.json' or (f.suffix == '.wav' and f.stem[-1].isdigit()):
        keep(f)
  for name in [
    'recover.json',
    'haruna-audio.txt',
    'timbre.json',
    'rivals/order.json' if phase == '69a' else 'lab/timbre.json',
  ]:
    keep(src / name)
  for id in [car, *rivals]:
    keep(src / 'base' / (id + '.json'))
    if id != car and phase == '69a':
      keep(src / 'rivals' / id / 'measure.json')
      keep(src / 'rivals' / id / (id + '-pedal.wav'))
  motion = {}
  for stage, options in pairs.items():
    d = src / stage
    keep(d / 'comparison.json')
    if (d / 'requests.json').exists():
      keep(d / 'requests.json')
    for name in options + (['native'] if stage == 'finalsound' else []):
      path = d / name
      keep(path / 'measure.json')
      for p in ['shift', 'pedal']:
        keep(path / (car + '-' + p + '.wav'))
      if name != 'native':
        for n in [1, 4]:
          keep(path / f'{car}{n}.jpg')
      for f in ['separate.pcm', 'fixed.pcm']:
        file = path / f
        if file.exists():
          motion[str(file.relative_to(src))] = orders(file)
  (root / 'orders.json').write_bytes(canonical(motion))
  for name in [*judges, *rematch, 'ear'] + (['coarse'] if phase == '69c' else []):
    for f in (src / name).rglob('*'):
      if f.suffix in ('.json', '.jpg') or (name == 'ear' and f.suffix == '.wav'):
        keep(f)
  (root / 'hashes.json').write_bytes(canonical(seal(root)))


def check(root):
  assert seal(root) == read(root / 'hashes.json')
  stats = read(root / 'orders.json')
  for stage, options in pairs.items():
    d = root / stage
    for row, n in zip(read(d / 'comparison.json'), [1, 4], strict=True):
      board(row, [d / key / f'{car}{n}.jpg' for key in options])
    for key in options + (['native'] if stage == 'finalsound' else []):
      path = d / key
      report = read(path / 'measure.json')
      for k in ['shift', 'pedal']:
        f = path / f'{car}-{k}.wav'
        clip = report[car]['clips'][k]
        assert digest(f.read_bytes()) == clip['sha']
        verify_audio(f, clip)
      if key != 'prior':
        assert report['held']['sha'] == stats[stage + '/' + key + '/fixed.pcm']['sha']
  for k in ['native', 'fitted']:
    record = read(root / 'finalsound' / k / 'measure.json')['held']
    assert abs(record['drive'][0] - 4000 / 30) < 0.01 and abs(record['coast'][0] - 4000 / 30) < 1
  if phase == '69a':
    for s in stats['mounts/runner/separate.pcm']['sources']:
      assert -20 < s['relative'][2] < -8 and s['relative'][3] == 0
    order = read(root / 'rivals/order.json')
    assert order[0] == order[1][::-1] and {Path(p).name for p in order[0]} == {car, *rivals}
  else:
    from rpm import check as same_rpm

    same_rpm(root / 'rpm', verify_audio)
    if phase == '69b':
      for s in stats['liner/vent/separate.pcm']['sources']:
        assert -21 < s['relative'][1] < -10 and s['relative'][3] == 0
    else:
      assert read(root / 'rpm/ae86.json')['worklet']
      assert all(
        s['relative'][1] < -24 and s['relative'][3] == 0
        for s in stats['tracts/plenum/separate.pcm']['sources']
      )
      for trial in ['modulation', *rematch]:
        report = read(root / trial / 'recall.json')
        assert report['algorithm'] == read(root / trial / 'receipts.json')['algorithm']
        assert len(report['rows']) == 98
        assert all(
          value['choice'] != 'idr' for value in report['rows'].values() if value['kind'] != 'control'
        )
        passes = all(
          n >= (8 if key.endswith('sound') else 3) and n > control
          for key, (n, control) in report['summary'].items()
        )
        assert passes == (trial == 'manifold')
      assert (
        read(root / 'manifold/receipts.json')['algorithm'] == read(root / 'ear/receipts.json')['algorithm']
      )
      assert all(not row['passGate'] for row in read(root / 'coarse/results.json')['counts'].values())
    for row, name in zip(read(root / 'lab/timbre.json'), ['sound', 'control'], strict=True):
      board(row, [root / v / (name + '.jpg') for v in rematch])
    assert read(root / rematch[0] / 'variations.json') == read(root / rematch[1] / 'variations.json')
  for id in [car, *rivals]:
    info = read(root / 'base' / (id + '.json'))
    assert [t[0] for t in info['trace']] == list(range(1, 961))
    if id == car:
      assert info['shifts'] == shifts
    elif phase == '69a':
      d = root / 'rivals' / id
      verify_audio(d / (id + '-pedal.wav'), read(d / 'measure.json')[id]['clips']['pedal'])
  for id in road_cars:
    assert id + ' menu returned, audio context closed' in (root / 'haruna-audio.txt').read_text()
  rec = read(root / 'recover.json')
  assert rec['blocked'] == 1 and 'attempt=1' in rec['urls'][1]
  sample = rec['results'][0]
  for v in [sample, sample['outlet']]:
    a, b, c, d, e = v['energy']
    assert min(a, b, c, d) > 0.01 and abs(a - c) < 1e-5 and abs(b - d) < 1e-5 and e == 0 and v['peak'] < 1
  assert abs(sample['energy'][1] - sample['outlet']['energy'][1]) > 0.001
  for name, n in [('rescue', 4), ('finalsound', 2)]:
    assert read(root / name / 'requests.json')['blocked'] == n
  for row, name in zip(read(root / 'timbre.json'), ['sound', 'control'], strict=True):
    board(row, [root / v / (name + '.jpg') for v in judges])
  older = set()
  for v in [*judges, *rematch]:
    d = root / v
    receipt = read(d / 'receipts.json')
    assert digest((d / 'diagnostic.json').read_bytes()) == receipt['diagnostic']
    assert digest((d / 'private/locked.json').read_bytes()) == receipt['locked']
    assert digest((d / 'private/register.json').read_bytes()) == receipt['register']
    hashes = set(read(d / 'levels.json'))
    assert len(hashes) == 28
    if v in judges or phase == '69c':
      assert not older or hashes == older
    if phase == '69b' and v != 'interval':
      assert receipt['algorithm'] == read(root / 'ear/receipts.json')['algorithm']
      counts = read(d / 'results.json')['counts']
      assert all(s['passGate'] for s in counts.values()) == (v == 'vent')
    older.update(hashes)
  d = root / 'ear'
  levels = read(d / 'levels.json')
  assert len(levels) == 28 and not older.intersection(levels)
  assert len(list((d / 'questions').rglob('*.wav'))) == 28
  for file in (d / 'questions').rglob('*.wav'):
    verify_audio(file, levels[digest(file.read_bytes())])
  flags = ['--compound'] if phase == '69c' else []
  subprocess.run(
    [sys.executable, '-B', str(home / 'timbre/lock.py'), str(d), '--car=' + car, *flags], check=True
  )
  print(
    'Verified',
    len(seal(root)),
    'files, two 8s signals, 3 road traces,',
    len(pairs),
    'pairs, two channels and one independent holdout',
  )


if __name__ == '__main__':
  root = Path('docs/data/av') / phase / 'audio'
  if '--save' in sys.argv:
    save(Path(sys.argv[sys.argv.index('--save') + 1]), root)
  check(root)
