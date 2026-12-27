"""Compare synchronous fan evidence with the slope of the exhaust harmonics.
Anonymous PCM, the full bank of possible sweeps and shuffled physical data.
"""

from pathlib import Path
import sys, json
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from road import identify, fan
from manifold import pressure
from search import extract, distance, db, EPS
from rotors import lateral, observe
from flow import whistle


def listen(raw, fixtures, refs, slope):
  # Reduce ambiguity between a stationary rev sweep and a higher
  # firing rate sweeping past one ear. Do not use sample order.
  options = lateral(raw, fixtures, True) if slope else observe(raw, fixtures)
  a = extract(raw, options)
  if not a or a['cylinders'] != 6:
    return identify(raw, options, refs, False)
  x, f, peaks = pressure(raw, options, 6)
  ref = np.maximum(peaks(f), EPS)

  def peak(order):
    return float(np.median(db(peaks(order * f) / ref)))

  contrast, level = fan(x, f, 12 * 1.6 / 3)
  high = np.median([peak(n) for n in (3, 4, 5)])
  a.update(runner=high, falloff=high - peak(2), shaft=whistle(x, f), fan=contrast, bladeLevel=level)

  def score(r):
    n, _, _, _, feed, _, _, _, intakes = r
    base = distance(a, r[:6])
    if n != 6:
      return base
    turbo = feed in ('parallel', 'sequential', 'assisted')
    independent = intakes == 'individual'
    # The air-cooled fan, unlike a free rotor, must stay locked to the
    # firing order. Look for a raised line against the local noise floor.
    locked = contrast > 6 and level > -38
    if locked != (feed == 'fan'):
      base += 5 if locked else 1.8
    if slope:
      # Relative to the second order to avoid a loud fundamental
      # obscuring an otherwise open intake path.
      delta = -3 if independent else -15 if turbo else -10
      base += ((a['falloff'] - delta) / 5.5) ** 2
    else:
      # A common plenum broadens pressure pulses. Turbine attenuation
      # extends this effect into lower orders and adds rotor noise.
      target = -8 if independent else -22 if turbo else -16
      base += ((a['runner'] - target) / 5) ** 2
      base += ((a['shaft'] - (17 if turbo else 9)) / 8) ** 2
    return base

  ranks = sorted((round(float(score(r)), 5), i) for i, r in enumerate(refs))
  best, i = ranks[0]
  return [
    i if best < 12 and ranks[1][0] - best >= 0.04 else None,
    ranks[:3],
    {k: round(float(v), 3) for k, v in a.items()},
  ]


if __name__ == '__main__':
  takes, fixtures, refs = json.load(sys.stdin)
  print(json.dumps([listen(raw, fixtures, refs, '--slope' in sys.argv) for raw in takes], allow_nan=False))
