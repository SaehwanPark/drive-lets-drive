"""Compare the two real-time controls and audio outputs on the same shaft.
Audition clips without the manifest and retain both listening orders.
"""

from pathlib import Path
import sys, secrets, wave
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from six.audit import read, digest, canonical, verify_audio
from protocol import normalize

cases = [('shift', 48000), ('pedal', 208000)]


def measure(path, rpm):
  x = np.frombuffer(path.read_bytes()[-576000:], '<i2').reshape(-1, 2).mean(axis=1) / 32768
  y = x[12000:36000]
  spectral = abs(np.fft.rfft(y * np.hanning(len(y)), n=144000)) ** 2
  peak = round(float(np.argmax(spectral)) / 3, 2)

  def level(order):
    hz = round(rpm * 3 / 20 * order)
    return float(spectral[hz - 16 : hz + 17].sum())

  return dict(
    hz=peak, orders=[round(10 * np.log10(level(j) / level(1)), 2) for j in [0.5, 1, 1.5, 2, 3, 4, 5]]
  )


def write(root, rpm):
  order = ['gt2', 'gt3']
  secrets.SystemRandom().shuffle(order)
  levels = {}
  for i, name in enumerate(order):
    f = root / (name + '.pcm')
    x = np.fromfile(f, '<f4').astype(float).reshape(-1, 2)
    assert len(x) == 384000 and np.max(abs(x)) < 1
    for case, start in cases:
      wav, meta = normalize(x[start : start + 144000])
      p = root / (case + str(i) + '.wav')
      p.write_bytes(wav)
      levels[p.name] = dict(**meta, **measure(p, rpm), sha=digest(wav), raw=digest(f.read_bytes()))
  (root / 'levels.json').write_bytes(canonical(levels))
  (root / 'order.json').write_bytes(canonical([order, order[::-1]]))
  for case, _ in cases:
    for label, indices in [('xy', [0, 1]), ('yx', [1, 0])]:
      with wave.open(str(root / (case + label + '.wav')), 'wb') as w:
        w.setparams((2, 2, 48000, 0, 'NONE', 'PCM'))
        for i in indices:
          w.writeframes((root / (case + str(i) + '.wav')).read_bytes()[-576000:])


def check(root, rpm):
  names, reverse = read(root / 'order.json')
  assert sorted(names) == ['gt2', 'gt3'] and reverse == names[::-1]
  levels = read(root / 'levels.json')
  common = None
  high = {}
  for i, name in enumerate(names):
    result = read(root / (name + '.json'))
    rows = np.array(result['pressures'])
    assert result['worklet'] and rows.shape == (480, 6)
    assert np.all(rows[:, 2] == rpm) and list(rows[:, 0]) == list(range(0, 960, 2))
    if common is None:
      common = rows[:, :4]
    else:
      np.testing.assert_array_equal(common, rows[:, :4])
    road = np.array(result['road'])
    assert list(road[:, 0]) == list(range(2, 961, 2))
    if name == 'gt2':
      assert result['induction'] == 'twin-turbo'
      for off, on in [(120, 123), (320, 369)]:
        assert rows[off - 1, 4] > 0.90 and rows[off, 5] > 0.9 and rows[off + 2, 4] < 0.34
        assert rows[on + 33, 4] > 0.88 and rows[on + 33, 5] < 0.01
      assert rows[367, 4] < 0.001
    else:
      assert result['induction'] == 'natural' and np.all(rows[:, 4:] == 0) and np.all(road[:, 3:] == 0)
    for case, _ in cases:
      p = root / (case + str(i) + '.wav')
      s = levels[p.name]
      verify_audio(p, s)
      assert digest(p.read_bytes()) == s['sha'] and abs(s['hz'] - rpm / 20) < 4
      assert all(s[k] == v for k, v in measure(p, rpm).items())
      high[name, case] = s['orders'][-2]
      print(rpm, name, case, s['hz'], s['orders'])
  for case, _ in cases:
    assert high['gt3', case] > high['gt2', case] + 6


if __name__ == '__main__':
  for rpm in [4000, 7000]:
    root = Path(sys.argv[1]) / str(rpm)
    if not (root / 'order.json').exists():
      write(root, rpm)
    check(root, rpm)
