"""Compare two induction hypotheses using unordered specs and PCM only."""

import sys, json
from pathlib import Path
import numpy as np
from scipy.ndimage import median_filter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from road import identify
from search import extract, db, EPS, RATE, windows
from manifold import pressure, sidebands
from divided import spectrum, loss
from induction import envelope


def whistle(x, f):
  # Keep the part of a narrow peak not coincident with crank orders.
  # A free rotor may cross those orders repeatedly as the engine revs.
  z = windows(x)
  p = abs(np.fft.rfft(z * np.hanning(z.shape[1]), axis=1)) ** 2
  hz = np.fft.rfftfreq(z.shape[1], 1 / RATE)
  zone = (hz > 820) & (hz < 4230)
  q = p[:, zone]
  level = db(q / np.maximum(EPS, p.max(axis=1)[:, None]))
  contrast = db(q / np.maximum(EPS, median_filter(q, size=(1, 33))))
  turn = hz[zone] / f[:, None] * 2
  mask = abs(turn - np.round(turn)) > 0.18
  scores = np.where(mask, np.minimum(contrast, level + 44), 0)
  return float(np.percentile(scores.max(axis=1), 78))


def score(a, s, duct):
  n, cc, _, _, feed, peak, branch, train, _ = s
  raw = loss(a, s[:7])
  if n != 4:
    return raw
  turbo = feed != 'air'
  # A split entry passes alternating pulses. A common low-speed
  # turbine leaves less coherent high-order content than the ports.
  if duct:
    ratio = 20 * np.log10(peak / 6500)
    response = -20 + 2 * ratio - 10 * np.log10(cc / 1600) - (2 if turbo else 0)
    raw += ((a['third'] - response) / 9) ** 2
    metal = -25 + ratio - (3 if turbo else 0)
    raw += ((a['overtone'] - metal) / 8) ** 2
  else:
    raw += ((a['whistle'] - (17 if turbo else 7)) / 6) ** 2
    cutoff = 20 * np.log10(peak / 6500)
    raw += ((a['air'] - (-22 + 2 * cutoff - 10 * np.log10(cc / 1800))) / 6) ** 2
  if not turbo:
    depth = {'phase': 0.24, 'fixed': 0.51, 'lift': 0.32}.get(train, 0.3)
    raw += ((a['modulation'] - 20 * np.log10(depth)) / 5) ** 2
  else:
    raw += ((a['modulation'] + 17) / 7) ** 2
  return raw


def listen(raw, fixtures, refs, duct):
  a = extract(raw, fixtures)
  if not a or a['cylinders'] != 4:
    return identify(raw, fixtures, refs, False)
  x, hz, peaks = pressure(raw, fixtures, 4)
  a.update(rotation=spectrum(x, hz, peaks), pair=sidebands(x, hz, peaks), modulation=envelope(x, hz))
  if duct:
    ref = np.maximum(peaks(hz), EPS)
    a.update(
      third=np.median(db(peaks(3 * hz) / ref)),
      overtone=np.median([db(peaks(hz * k) / ref) for k in [4, 5, 6]]),
    )
  else:
    a['whistle'] = whistle(x, hz)
  ranks = sorted((round(float(score(a, s, duct)), 5), i) for i, s in enumerate(refs))
  best, i = ranks[0]
  return [
    i if best < 12 and ranks[1][0] - best >= 0.04 else None,
    ranks[:3],
    {k: round(float(v), 3) for k, v in a.items()},
  ]


if __name__ == '__main__':
  samples, fixtures, refs = json.load(sys.stdin)
  print(json.dumps([listen(r, fixtures, refs, '--duct' in sys.argv) for r in samples], allow_nan=False))
