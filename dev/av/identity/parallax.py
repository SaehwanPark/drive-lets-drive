"""Separate the horizontal measurement error from the orthographic tilt."""

import math, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stand import estimate
from search import compare, loss


def corrected(buf, refs, method):
  previous = estimate(buf, refs, 'bead')
  f = previous['features']
  if len(f.get('feet', ())) != 2 or f.get('axle', 0) < 2020:
    return previous
  interval = method == 'tilt'
  sigma = 5 * math.sqrt(2) * (2 if interval else 1)
  f['axleError'] = sigma
  rows = []
  for i, ref in enumerate(refs):
    part = compare(f, ref[:12])
    part['axle'] = loss((f['axle'] - ref[3]) / sigma)
    if interval:
      angle = math.radians(2)
      low = ref[1] * math.cos(angle)
      high = ref[1] + ref[4] * math.sin(angle) / 2
      part['height'] = loss(max(0, f['height'] - high, low - f['height']) / 34)
    rows.append([sum(part.values()), i, part])
  rows.sort()
  value, idx, _ = rows[0]
  return dict(index=idx if value < 10 and rows[1][0] - value > 0.075 else None, rank=rows, features=f)


if __name__ == '__main__':
  refs, images = json.load(sys.stdin)
  print(json.dumps([corrected(img, refs, sys.argv[1]) for img in images], allow_nan=False))
