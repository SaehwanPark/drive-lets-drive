"""Separate a raised wing from a hatch by looking under the upper contour."""

from pathlib import Path
import sys, json
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from top import estimate as prior
from outline import wheel
from stand import area
from search import loss


def classify(buf, refs, method):
  original = prior(buf, refs, 'skylight')
  f = original['features']
  if not f:
    return original
  studio = 'feet' in f
  axles = method == 'axles'
  if studio:
    if 'axle' not in f or len(f['feet']) not in (2, 4):
      return original
    side = len(f['feet']) == 2
    if not side and 'track' not in f:
      return original
    p = area(buf)
    h, w = p.shape
    # A shelf projects beyond the rear glass and leaves a strip of the
    # background below it. A roof over an upright tail does not.
    band = p[: round(0.34 * h)]
    exists = band < 255
    gaps = (np.maximum.accumulate(exists, axis=0) & ~exists).sum(axis=0)
    f['gapDepth'] = float(
      max(np.quantile(a[round(0.036 * w) : round(0.155 * w)], 0.67) for a in (gaps, gaps[::-1])) / h
    )
    wing = f['gapDepth'] > 0.038
    if not wing and not f.get('lip', 0) > 0.073:
      return original
  elif len(f.get('lamps', [])) != 1 or f.get('strip') or f.get('center'):
    return original
  scores = []
  for _, i, terms in original['rank']:
    r = refs[i]
    if studio:
      terms = wheel(f, r, True)
      terms['foil'] = 5 if r[16][0] is False else 0
      if axles:
        # Catalogue overhangs vary by trim. At a true side view the
        # wheel centres constrain the running gear far more accurately.
        terms['base'] *= 4 if side else 1.36
        terms['body'] *= 0.23
        terms['height'] = loss((f['height'] - r[1] - (52 if side else 22)) / 56)
      else:
        terms['roof'] = loss((f['glassline'] - r[6] + (0.054 if side else -0.07)) / 0.057)
    else:
      x, y, d, q = f['lamps'][0]
      if axles:
        # A narrow lit C can occupy only part of its housing. Its vertical
        # extent is more stable than its width when the middle is dark.
        terms['rise'] = loss((q - r[9]) / 0.017)
      else:
        terms['aspect'] = loss((d / q - r[8] / r[9]) / 0.49)
    scores.append([sum(terms.values()), i, terms])
  scores.sort()
  best, i, _ = scores[0]
  return dict(features=f, rank=scores, index=i if best < 10 and scores[1][0] - best > 0.075 else None)


if __name__ == '__main__':
  refs, batch = json.load(sys.stdin)
  print(json.dumps([classify(buf, refs, sys.argv[1]) for buf in batch], allow_nan=False))
