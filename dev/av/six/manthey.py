"""Replay the two closed ballots and the matched shaft, recovery and field checks."""

import sys, shutil, subprocess
import numpy as np
from pathlib import Path

home = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(home))
from six.audit import read, board, verify_audio, digest, seal, canonical
from six.rpm import check as check_rpm

pairs = {
  'banks': ['orders', 'reflection'],
  'headers': ['ports', 'tracts'],
  'resonators': ['mouths', 'bridge'],
  'horns': ['valves', 'columns'],
  'silencers': ['skin', 'vanes'],
  'pressure': ['events', 'walls'],
  'rescue': ['spacing', 'flows'],
  'finalsound': ['prior', 'fitted'],
}
cars = {'gt2': [181, 312, 531], 'gt3': [238, 422, 838]}
candidates = {'width': 'edge', 'pulse': 'rimedge', 'tubes': 'sheenedge', 'veins': 'upperedge'}


def phases(car):
  return {k: v for k, v in pairs.items() if k != 'silencers' or car == 'gt2'}


def trials(car):
  return {k: v for k, v in candidates.items() if k != 'tubes' or car == 'gt2'}


def save(src, root):
  def keep(p, dest):
    f = root / dest
    f.parent.mkdir(exist_ok=True, parents=True)
    if f.exists():
      assert p.read_bytes() == f.read_bytes(), p
    else:
      shutil.copyfile(p, f)

  a = src / 'audio'
  for f in (a / 'duet').rglob('*'):
    if f.suffix in ('.json', '.jpg'):
      keep(f, f.relative_to(a))
  keep(a / 'recover.json', 'recover.json')
  for f in (src / 'rpm').rglob('*'):
    if f.suffix == '.json' or (f.suffix == '.wav' and f.stem[-1].isdigit()):
      keep(f, f.relative_to(src))
  for car in cars:
    loc = a / car
    keep(loc / 'base' / (car + '.json'), Path(car) / 'base.json')
    # Chrome may differ in the low float bits across offline contexts.
    # Compare every sample of both 8s outputs, retaining both source hashes.
    delta = {}
    for k in [car, 'fixed']:
      files = [loc / d / (k + '.pcm') for d in ['rescue/spacing', 'finalsound/native']]
      x, y = [np.fromfile(p, '<f4').astype(float) for p in files]
      assert x.shape == y.shape and len(x) == 384000 * (2 if k == car else 1)
      delta[k] = dict(
        hashes=[digest(p.read_bytes()) for p in files],
        peak=float(np.max(abs(x - y))),
        rms=float(np.std(x - y)),
      )
    (root / car / 'rounding.json').write_bytes(canonical(delta))
    orders = {}
    for phase, options in phases(car).items():
      d = loc / phase
      for metadata in ('comparison.json', 'requests.json'):
        if (d / metadata).exists():
          keep(d / metadata, (d / metadata).relative_to(a))
      for name in options + (['native'] if phase == 'finalsound' else []):
        path = d / name
        files = ['measure.json', car + '-shift.wav', car + '-pedal.wav']
        if name != 'native':
          files.extend([car + '1.jpg', car + '4.jpg'])
        for file in files:
          keep(path / file, (path / file).relative_to(a))
        for kind in ('separate', 'fixed', 'dry'):
          f = path / (kind + '.pcm')
          if not f.is_file():
            continue
          x = np.fromfile(f, '<f4').astype(float).reshape(384000, -1)
          assert np.max(abs(x)) < 1
          value = dict(sha=digest(f.read_bytes()), peak=round(float(np.max(abs(x))), 6))
          if kind != 'dry':
            p = abs(np.fft.rfft(x[48000:192000] * np.hanning(144000)[:, None], axis=0))
            value['relative'] = (20 * np.log10(p[np.arange(1, 11) * 300] / p[600])).round(3).T.tolist()
          orders[str(f.relative_to(loc))] = value
    (root / car / 'orders.json').write_bytes(canonical(orders))
    for name in [*trials(car), *trials(car).values(), 'ear', 'split', 'transients']:
      d = loc / name
      for f in d.rglob('*'):
        if (
          f.suffix == '.json'
          or f.name in ('sound.jpg', 'control.jpg')
          or (name == 'ear' and f.suffix == '.wav')
        ):
          keep(f, f.relative_to(a))
  (root / 'hashes.json').write_bytes(canonical(seal(root)))


def replay(root):
  assert read(root / 'hashes.json') == seal(root)
  for speed in [4000, 7000]:
    check_rpm(root / 'rpm' / str(speed), speed)
  failure = read(root / 'recover.json')
  assert failure['blocked'] == 2 and sum('attempt=1' in x for x in failure['urls']) == 2
  assert [s['id'] for s in failure['results']] == list(cars)
  for s in failure['results']:
    for v in (s, s['outlet']):
      a, b, c, d, e = v['energy']
      assert min(a, b, c, d) > 0.01 and abs(a - c) < 1e-5 and abs(b - d) < 1e-5 and e == 0 and v['peak'] < 1
    assert abs(s['energy'][1] - s['outlet']['energy'][1]) > 0.001
  requests = read(root / 'duet/requests.json')
  assert requests['blocked'] == 4 and sum('attempt=1' in x for x in requests['urls']) == 4
  seen = set()
  for car, shifts in cars.items():
    loc = root / car
    base = read(loc / 'base.json')
    assert base['shifts'] == shifts and [v[0] for v in base['trace']] == list(range(1, 961))
    trace = None
    for key, backend in [('gpu', 'WebGPU'), ('gl', 'WebGPU→WebGL2')]:
      path = root / 'duet' / (key + '-' + car)
      field = read(path / 'session.json')
      assert (
        field['closed'] == 'closed'
        and field['backend'] == backend
        and field['silent'] < 1e-5 < field['resumed']
      )
      assert len(field['trace']) == 96 and (trace is None or trace == field['trace'])
      trace = field['trace']
      for record, label, voices in zip(
        field['frames'],
        ['missing', 'retry', 'error', 'restore'],
        [[4, 4], [1, 1], [4, 1], [1, 1]],
        strict=True,
      ):
        assert (
          record['stage'] == label and record['voices'] == voices and (path / (label + '.jpg')).is_file()
        )
        assert all(1e-5 < n < 1 for n in record['rms'])
        sources = record['sources']
        assert [v['car'] for v in sources] == [car, 'gt3' if car == 'gt2' else 'gt2']
        row = trace[record['at'] - 1]
        assert sources[0]['rpm'] == row[1] and abs(sources[1]['rpm'] / row[3] - 1) < 0.03
        assert all(v['block'][1] < v['tail'][1] for v in sources)
    for name, n in [('rescue', 4), ('finalsound', 2)]:
      assert read(loc / name / 'requests.json')['blocked'] == n
    stats = read(loc / 'orders.json')
    for phase, options in phases(car).items():
      d = loc / phase
      for row, n in zip(read(d / 'comparison.json'), [1, 4], strict=True):
        board(row, [d / key / (car + str(n) + '.jpg') for key in options])
      for name in options + (['native'] if phase == 'finalsound' else []):
        p = d / name
        report = read(p / 'measure.json')
        if name != 'prior':
          assert report['held']['sha'] == stats[phase + '/' + name + '/fixed.pcm']['sha']
        for k in ('shift', 'pedal'):
          file = p / (car + '-' + k + '.wav')
          clip = report[car]['clips'][k]
          assert digest(file.read_bytes()) == clip['sha']
          verify_audio(file, clip)
    parts = [loc / 'rescue/spacing', loc / 'finalsound/native']
    stats = read(loc / 'rounding.json')
    for k, stem, attr in [(car, car, 'raw'), ('fixed', 'held', 'sha')]:
      assert stats[k]['hashes'] == [read(d / 'measure.json')[stem][attr] for d in parts]
      assert stats[k]['peak'] <= 4 * np.finfo(np.float32).eps and stats[k]['rms'] < 1e-7
    for k in ['shift', 'pedal']:
      x, y = [
        np.frombuffer((d / (car + '-' + k + '.wav')).read_bytes()[-576000:], '<i2').astype(int)
        for d in parts
      ]
      assert np.max(abs(x - y)) <= 1
    for first, second in trials(car).items():
      for row, k in zip(read(loc / first / 'timbre.json'), ['sound', 'control'], strict=True):
        board(row, [loc / v / (k + '.jpg') for v in [first, second]])
      for k in ['levels.json', 'variations.json']:
        assert read(loc / first / k) == read(loc / second / k)
    for name in [*trials(car), *trials(car).values(), 'split', 'transients']:
      d = loc / name
      rec = read(d / 'receipts.json')
      for f, k in [
        ('diagnostic', 'diagnostic'),
        ('private/register', 'register'),
        ('private/locked', 'locked'),
      ]:
        assert digest((d / (f + '.json')).read_bytes()) == rec[k]
      levels = read(d / 'levels.json')
      assert len(levels) == 28
      seen.update(levels)
    for speed in [4000, 7000]:
      pressure = read(root / 'rpm' / str(speed) / (car + '.json'))['road']
      for tick in shifts:
        k = tick // 2
        assert pressure[k][0] - tick in (1, 2) and pressure[k][2] == 0
        if car == 'gt2':
          assert pressure[k][4] > 0.9
  for name in ['width', 'edge', 'veins', 'upperedge']:
    p = root / 'gt2' / name
    report = read(p / 'recall.json')
    assert len(report['rows']) == 126 and report['algorithm'] == read(p / 'receipts.json')['algorithm']
    assert all(
      n > control and n >= (8 if key.endswith('sound') else 3)
      for key, (n, control) in report['summary'].items()
    )
  for car in cars:
    d = root / car / 'ear'
    levels = read(d / 'levels.json')
    assert len(levels) == 28 and not seen.intersection(levels)
    seen.update(levels)
    for f in (d / 'questions').rglob('*.wav'):
      verify_audio(f, levels[digest(f.read_bytes())])
    assert read(d / 'receipts.json')['algorithm'] == read(root / 'gt2/veins/recall.json')['algorithm']
    subprocess.run(
      [
        sys.executable,
        '-B',
        str(home / 'timbre/lock.py'),
        str(d),
        '--car=' + car,
        '--throats',
        '--cadence',
      ],
      check=True,
    )
  print('Verified', len(seal(root)), 'owned files, four fields, two matched speeds, 56 held-out clips')


if __name__ == '__main__':
  root = Path('docs/data/av/70a/audio')
  if '--save' in sys.argv:
    save(Path(sys.argv[sys.argv.index('--save') + 1]), root)
  replay(root)
