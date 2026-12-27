"""Compare the regularity of combustion and the high-frequency valve envelope.
Only common sweeps, anonymous PCM and numeric or mechanical specifications.
"""

from pathlib import Path
import sys, json
import numpy as np
from scipy.signal import butter, sosfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from divided import spectrum, loss
from manifold import pressure, sidebands
from search import RATE, T, EPS, extract


def envelope(x, hz):
  bright = sosfilt(butter(3, [2000, 5000], fs=RATE, output='sos', btype='bandpass'), x)
  power = bright**2
  # Coherent peak of the fluctuations in mechanical sound. Widen the
  # band for changing speed and use an integral number of periods.
  values = []
  for t, f in zip(T, hz, strict=True):
    n = round(t * RATE)
    half = round(max(3, round(f * 0.065)) * RATE / f)
    a = power[n - half : n + half]
    win = np.hanning(len(a))
    v = abs(np.fft.rfft((a - a.mean()) * win, n=RATE))
    k = round(f)
    band = max(3, round(f * 0.04))
    values.append(v[k - band : k + band + 1].max() / max(EPS, np.sum(a * win)))
  return float(20 * np.log10(max(EPS, np.median(values))))


def score(a, s, lag):
  spec, train = s[:-1], s[-1]
  cost = loss(a, spec)
  if a['cylinders'] != 4 or s[0] != 4:
    return cost
  if not lag:
    # A common collector has no alternating banks. Use residual pressure
    # variation after a single undivided fixed cam event. Allow half the
    # spread of an undivided pair of independently actuated lobes.
    if train == 'fixed':
      for key, expected, sigma in [('rotation', 0.065, 5), ('pair', 0.044, 6)]:
        d = a[key] - 20 * np.log10(expected)
        cost += ((d + 20 * np.log10(2)) / sigma) ** 2 - (d / sigma) ** 2
  else:
    # First moment of the valve-power envelope. A pair of opening and
    # closing impacts 240 crank degrees apart has a resultant of one half.
    # Multiple cam profiles and a turbine smear the train progressively.
    fraction = {'fixed': abs(np.cos(240 * np.pi / 180)), 'lift': 1 / 3, 'phase': 1 / 4}.get(train, 1 / 6)
    cost += ((a['modulation'] - 20 * np.log10(fraction)) / 6) ** 2
  return cost


def identify(raw, fixtures, refs, lag):
  a = extract(raw, fixtures)
  if a is None:
    return [None, [], {}]
  if a['cylinders'] == 4:
    x, f, peaks = pressure(raw, fixtures, 4)
    a['rotation'] = spectrum(x, f, peaks)
    a['pair'] = sidebands(x, f, peaks)
    if lag:
      a['modulation'] = envelope(x, f)
    else:
      a['balance'] = (a['rotation'] + a['pair']) / 2
  ranking = sorted((round(float(score(a, s, lag)), 5), i) for i, s in enumerate(refs))
  value, i = ranking[0]
  return [
    i if value < 12 and ranking[1][0] - value >= 0.04 else None,
    ranking[:3],
    {k: round(float(v), 3) for k, v in a.items()},
  ]


if __name__ == '__main__':
  samples, fixtures, refs = json.load(sys.stdin)
  print(json.dumps([identify(v, fixtures, refs, '--lag' in sys.argv) for v in samples], allow_nan=False))
