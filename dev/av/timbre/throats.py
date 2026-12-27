"""Six-cylinder search. Inputs are PCM, anonymous physical descriptions
and the complete, unordered set of possible sweeps. There is no case index.
"""

from pathlib import Path
import sys, json
import numpy as np
from scipy.ndimage import median_filter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stages import classify as grouped
from manifold import pressure
from search import extract, distance, db, EPS, RATE, windows


def flute(x, f):
  # A compressor can coast above the crank harmonics. Measure the strongest
  # narrow line clear of the paired orders, relative to its local floor.
  a = windows(x)
  p = abs(np.fft.rfft(a * np.hanning(a.shape[1]), axis=1)) ** 2
  hz = np.fft.rfftfreq(a.shape[1], 1 / RATE)
  band = (hz > 850) & (hz < 4950)
  order = hz[band][None, :] / f[:, None]
  background = median_filter(p[:, band], size=(1, 29))
  clear = np.abs(order * 2 - np.round(order * 2)) > 0.22
  peak = np.where(clear, p[:, band], 0.0)
  contrast = db(peak / np.maximum(background, EPS))
  level = db(peak / np.maximum(EPS, p.max(axis=1, keepdims=True)))
  return float(np.median(np.max(np.minimum(contrast, level + 48), axis=1)))


def classify(raw, fixtures, refs, edge):
  a = extract(raw, fixtures)
  if not a or a['cylinders'] != 6:
    return grouped(raw, fixtures, [s[:-1] for s in refs], False)
  x, f, peaks = pressure(raw, fixtures, 6)
  ref = np.maximum(peaks(f), EPS)
  upper = np.array([db(peaks(f * k) / ref) for k in (3, 4, 5)])
  # A short uncoupled runner preserves a sharp leading edge. A common
  # plenum spreads it in time, and the turbine takes out more of the highs.
  if edge:
    strength = float(np.median(upper[1:] - db(peaks(f * 2) / ref)))
  else:
    strength = float(np.median(upper))
  blade = flute(x, f)
  a.update(runner=strength, blade=blade)
  ranks = []
  for i, s in enumerate(refs):
    loss = distance(a, s[:6])
    if s[0] == 6:
      # Use broad ranges across microphone positions and operating points.
      # The span is a rough pulse-width prior, not a vehicle calibration.
      boosted = s[4] in ('parallel', 'sequential', 'assisted')
      individual = s[-1] == 'individual'
      expected = -8 if individual else -20 if boosted else -15
      if edge:
        expected += 5
      loss += ((strength - expected) / 7) ** 2
      loss += ((blade - (17 if boosted else 9)) / 8) ** 2
    ranks.append((round(float(loss), 5), i))
  ranks.sort()
  value, i = ranks[0]
  return [
    i if value < 12 and ranks[1][0] - value >= 0.04 else None,
    ranks[:3],
    {k: round(float(v), 3) for k, v in a.items()},
  ]


if __name__ == '__main__':
  samples, fixtures, refs = json.load(sys.stdin)
  print(json.dumps([classify(v, fixtures, refs, '--lag' in sys.argv) for v in samples], allow_nan=False))
