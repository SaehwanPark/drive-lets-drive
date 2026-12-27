"""Three anonymous stems. All get identical RPM, load, gear and event ticks."""

import json, sys, wave, secrets
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'blind'))
from protocol import normalize, canonical, digest

ids = ['ae86', 'gc8', 'evo6']


def stats(x):
  # Fundamental and order ratios, plus independent 50ms high-frequency levels.
  x = x.mean(axis=1)
  base = x[12000:36000]
  n = 3 * 48000
  p = abs(np.fft.rfft(base * np.hanning(len(base)), n=n)) ** 2

  def level(hz):
    return round(float(10 * np.log10(np.sum(p[hz - 14 : hz + 15]) / np.sum(p[386:415]))), 2)

  frames = x.reshape(60, 2400) * np.hanning(2400)
  power = abs(np.fft.rfft(frames)) ** 2 / (2400**2)
  return dict(
    hz=round(float(np.argmax(p) / 3), 3),
    rotation=level(200),
    second=level(800),
    air=(10 * np.log10(np.maximum(1e-14, power[:, 75:365].sum(axis=1)))).round(3).tolist(),
  )


def write(root):
  order = list(ids)
  secrets.SystemRandom().shuffle(order)
  manifest = {}
  for n, name in enumerate(order):
    x = np.fromfile(root / (name + '.pcm'), '<f4').reshape(384000, 2).astype(float)
    assert np.isfinite(x).all() and abs(x).max() < 1
    for label, start in [('shift', 48000), ('pedal', 208000)]:
      file = label + str(n) + '.wav'
      wav, meta = normalize(x[start : start + 144000])
      (root / file).write_bytes(wav)
      data = np.frombuffer(wav[-576000:], '<i2').reshape(-1, 2).astype(float) / 32768
      manifest[file] = dict(**meta, **stats(data), sha=digest(wav))
  (root / 'levels.json').write_bytes(canonical(manifest))
  (root / 'order.json').write_bytes(canonical([order, order[::-1]]))
  # Only the listening order is randomized, including the reverse.
  for label in ('shift', 'pedal'):
    for direction, indices in [('xy', [0, 1, 2]), ('yx', [2, 1, 0])]:
      with wave.open(str(root / (label + direction + '.wav')), 'wb') as w:
        w.setparams((2, 2, 48000, 0, 'NONE', 'PCM'))
        for i in indices:
          w.writeframes((root / (label + str(i) + '.wav')).read_bytes()[-576000:])


def check(root, verify):
  read = lambda p: json.loads((root / p).read_text())
  names, reverse = read('order.json')
  assert set(names) == set(ids) and reverse == names[::-1]
  levels = read('levels.json')
  fixed = None
  for i, name in enumerate(names):
    report = read(name + '.json')
    a = np.array(report['pressures'])
    assert a.shape == (480, 6) and np.all(a[:, 2] == 4000)
    if fixed is not None:
      assert np.array_equal(fixed, a[:, :4])
    fixed = a[:, :4]
    road = np.array(report['road'])
    assert road.shape == (480, 5) and np.array_equal(road[:, 0], np.arange(2, 961, 2))
    if name == 'ae86':
      if report['worklet']:
        for tick in read('../base/' + name + '.json')['shifts']:
          index = tick // 2
          assert road[index - 1, 2] > 0.98 and road[index, 0] - tick in (1, 2)
          assert road[index, 2] == 0 and road[index + 4, 2] > 0.98
      assert report['induction'] == 'natural' and not np.any(a[:, 4:]) and not np.any(road[:, 3:])
    else:
      assert report['induction'] == 'turbo' and report['worklet']
      assert a[119, 4] > 0.95 and a[122, 4] < 0.31 and a[120, 5] > 0.95
      assert a[123, 4] < 0.36 and a[158, 4] > 0.93 and a[158, 5] < 0.003
      assert a[368, 4] < 1e-6 and a[400, 4] > 0.9
      for tick in read('../base/' + name + '.json')['shifts']:
        # Shift events precede the new gear in the next snapshot. Controls
        # observe the first even tick strictly after the event.
        index = tick // 2
        assert road[index - 1, 2] > 0.98 and road[index, 0] - tick in (1, 2)
        assert road[index, 2] == 0 and road[index, 4] > 0.9
        assert road[index + 2, 3] < 0.31 and road[min(index + 18, 479), 3] > 0.76
    for label in ('shift', 'pedal'):
      file = label + str(i) + '.wav'
      record = levels[file]
      verify(root / file, record)
      buf = (root / file).read_bytes()
      assert record['sha'] == digest(buf)
      measured = stats(np.frombuffer(buf[-576000:], '<i2').reshape(-1, 2).astype(float) / 32768)
      assert all(record[k] == v for k, v in measured.items())
      assert abs(record['hz'] - 4000 / 30) < 2
      print(name, label, record['hz'], record['rotation'], record['second'], record['air'][18:25])


if __name__ == '__main__':
  sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
  from six.audit import verify_audio

  root = Path(sys.argv[1])
  if not (root / 'order.json').exists():
    write(root)
  check(root, verify_audio)
