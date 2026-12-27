"""One observer for independent manifolds, including high-frequency mechanical modulation."""

from pathlib import Path
import sys, json
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from induction import envelope, score
from manifold import pressure, sidebands
from divided import spectrum, loss
from search import extract


def classify(raw, fixtures, refs, soft):
  a = extract(raw, fixtures)
  if a is None:
    return [None, [], {}]
  # Work from one of two pressure observations. An alternating block or
  # split entry gives a step each revolution. A common pipe averages it out.
  weight = 0.0
  if a['cylinders'] == 4:
    x, f, peaks = pressure(raw, fixtures, 4)
    a['rotation'] = spectrum(x, f, peaks)
    a['pair'] = sidebands(x, f, peaks)
    a['modulation'] = envelope(x, f)
    if soft:
      common, divided = 20 * np.log10([0.065, 0.2])
      weight = float(np.clip((divided - a['rotation']) / (divided - common), 0, 1))
      a['confidence'] = weight
    else:
      # Compare groups before looking for a coherent high cam signature.
      ordered = sorted((loss(a, s[:-1]), s[-2]) for s in refs if s[0] == 4)
      weight = float(ordered[0][1] == 'common')
      a['margin'] = min(d for d, g in ordered if g != ordered[0][1]) - ordered[0][0]
  ranks = []
  for i, s in enumerate(refs):
    base = loss(a, s[:-1])
    total = base + weight * (score(a, s, True) - base)
    ranks.append((round(float(total), 5), i))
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
