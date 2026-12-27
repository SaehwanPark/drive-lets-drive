"""At low gas speeds the upper orders soften even in a normally aspirated engine."""

import json, sys
import numpy as np
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from headers import listen
from search import distance
from manifold import pressure
from rotors import lateral


def observer(raw, fixtures, refs, load):
  result = listen(raw, fixtures, refs, True)
  a = result[-1]
  if not a or a['cylinders'] != 6 or 'falloff' not in a:
    return result
  _, f, _ = pressure(raw, lateral(raw, fixtures, True), 6)
  # Estimate either port speed from crank speed or flow from the
  # broadband roll-off. Both estimates are capped at high load.
  a['speed'] = round(float(np.median(f) * 20), 1)

  def score(r):
    n, _, _, _, feed, rev, _, _, inlet = r
    base = distance(a, r[:6])
    if n != 6:
      return base
    locked = a['fan'] > 6 and a['bladeLevel'] > -38
    if locked != (feed == 'fan'):
      base += 5 if locked else 1.8
    gas = np.clip((-19 - a['air']) / 9 if load else 1 - a['speed'] / (rev * 0.72), 0, 1)
    turbo = feed in ('parallel', 'sequential', 'assisted')
    delta = -3 if inlet == 'individual' else -15 if turbo else -10
    return base + ((a['falloff'] - delta + gas * 4.5) / 5.5) ** 2

  ranks = sorted((round(float(score(r)), 5), i) for i, r in enumerate(refs))
  best, i = ranks[0]
  return [i if best < 12 and ranks[1][0] - best >= 0.04 else None, ranks[:3], a]


if __name__ == '__main__':
  takes, fixtures, refs = json.load(sys.stdin)
  print(json.dumps([observer(raw, fixtures, refs, '--flow' in sys.argv) for raw in takes], allow_nan=False))
