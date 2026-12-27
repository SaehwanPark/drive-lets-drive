"""Aperture shape versus rear spoiler. Each reference describes the pictured trim."""

import json, sys
from pathlib import Path
import numpy as np
from scipy.ndimage import label, find_objects

sys.path.insert(0, str(Path(__file__).resolve().parent))
from outline import estimate as prior
from stand import area
from search import loss


def disks(p, y):
  h, w = p.shape
  low = round((y - 0.079) * h)
  high = round((y + 0.081) * h)
  width = round(0.348 * w)
  patch = np.minimum(p[low:high, :width], p[low:high, ::-1][:, :width])
  # Only count round luminous apertures present on both sides. Ignore
  # the white matte outside the painted body.
  lit = (patch > np.quantile(patch, 0.45) + 44) & (patch < 255)
  n = 0
  for row, col in find_objects(label(lit)[0]):
    a, b = row.stop - row.start, col.stop - col.start
    if 0.033 * w < b < 0.117 * w and 0.63 < a / b < 1.45 and lit[row, col].mean() > 0.33:
      n += 1
  return n


def estimate(buf, refs, method):
  observations = prior(buf, [r[:16] for r in refs], 'datum')
  f = observations['features']
  if not f or f.get('hatch'):
    return observations
  chase = 'feet' not in f
  if chase:
    strip = f.get('strip') or f.get('center')
    if not strip or not f.get('lamps'):
      return observations
    x, y, w, h = f['lamps'][0]
    if method == 'bulbs':
      f['disks'] = disks(area(buf), y)
  result = []
  for _, i, terms in observations['rank']:
    r = refs[i]
    wing, rounds = r[16]
    if chase and strip[1] < 0.242:
      # The centre lamp in the roof lip distinguishes a hatch, not its
      # generation. Measure the outer lamps relative to the body too.
      terms['inset'] = loss((x - r[7][0]) / 0.021)
      if method == 'bulbs':
        terms['aperture'] = loss((w - 0.8 * r[8]) / 0.034) + loss((h - r[9]) / 0.029)
      else:
        terms['unit'] = loss((x + w / 2 - r[7][0] - 0.42 * r[8]) / 0.041)
    elif wing is not None and 'wing' not in terms:
      if not chase or method == 'bridge':
        terms['airgap'] = 2.4 if wing != (f.get('foil') is not None) else 0
    if chase and method == 'bulbs' and rounds is not None and f['disks'] >= 2 and not rounds:
      terms['disks'] = 3.1
    result.append([sum(terms.values()), i, terms])
  result.sort()
  best, i, _ = result[0]
  return dict(features=f, rank=result, index=i if best < 10 and result[1][0] - best > 0.075 else None)


if __name__ == '__main__':
  refs, images = json.load(sys.stdin)
  print(json.dumps([estimate(x, refs, sys.argv[1]) for x in images], allow_nan=False))
