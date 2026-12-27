"""Two ways to read a rear deck on anonymous catalogue portraits."""

import sys, json
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from body import estimate as read_body, area, loss
from search import runs


def grille(p):
  # Look between the rear glass and tail stripe. A louver inset has two lateral
  # edges at body colour, with a painted gap before the darker tail trim.
  h, w = p.shape

  def band(a, b):
    return np.median(p[:, round(w * a) : round(w * b)], axis=1)

  core = band(0.35, 0.65).astype(float)
  ends = np.minimum(band(0.16, 0.22), band(0.78, 0.84))
  for a, b in runs((ends - core > 32) & (ends < 235), max(2, round(0.04 * w))):
    if 0.34 * h <= a < b <= 0.57 * h and b - a < 0.14 * w:
      if np.percentile(core[b : b + round(0.06 * h)], 75) - np.median(core[a:b]) > 22:
        return True
  return False


def estimate(buf, refs, method):
  result = read_body(buf, refs, 'belt')
  f = result['features']
  if not f or 'feet' in f and len(f['feet']) != 4:
    return result
  inset = method == 'louver'
  if 'feet' not in f:
    f['grille'] = grille(area(buf))
  rows = []
  for _, i, old in result['rank']:
    r = refs[i]
    score = old.copy()
    if 'feet' in f:
      if inset:
        # A modified chassis may have longer axles and wider tyres.
        # The projected outer envelope and the roof retain their scale.
        score['support'] *= 0.23
        score['crown'] = loss((f['glassline'] - r[6]) / 0.072)
      else:
        # Compare the arc independently of running gear.
        del score['support']
        score['crown'] = loss((f['top'] - r[5] - 0.048) / 0.08)
    elif inset and f['grille'] and not f.get('foil'):
      if r[-1] not in ('arch', 'low'):
        score['rear_engine'] = 5
      elif r[-1] == 'arch':
        # Distinguish a narrow arch from a wide one by its projected height.
        # The sloping body adds depth to a slightly elevated rear view.
        score['arch'] = loss((1 / f['ratio'] - (r[1] + 0.07 * r[0]) / r[2]) / 0.052)
    elif not inset and f.get('lamps'):
      # Clear units in daylight expose only part of a continuous lamp.
      # An unlit extension can increase its apparent width at night.
      x, y, w, h = f['lamps'][0]
      if len(r[7]) == 1 and len(f['lamps']) == 1:
        score['lamps'] = (
          loss((r[7][0] - x) / 0.05)
          + loss((r[9] - h) / 0.031)
          + loss((r[10] - y) / 0.068)
          + loss(max(0, w - r[8]) / 0.052)
        )
    rows.append([sum(score.values()), i, score])
  rows.sort()
  cost, i, _ = rows[0]
  return dict(features=f, rank=rows, index=i if cost < 10 and rows[1][0] - cost > 0.075 else None)


if __name__ == '__main__':
  refs, images = json.load(sys.stdin)
  print(json.dumps([estimate(b, refs, sys.argv[1]) for b in images], allow_nan=False))
