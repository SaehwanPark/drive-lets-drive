"""Unlabelled oblique views with four feet, or a rear brake triangle."""

import sys, math, json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from parallax import corrected
from search import compare, loss


def measure(buf, refs, mode):
  original = corrected(buf, refs, 'span')
  f = original['features']
  oblique = len(f.get('feet', [])) == 4
  if not oblique:
    if mode == 'ellipse' or not f.get('center') or not f.get('lamps'):
      return original
    n = len(f['lamps'])
    span = 1 - 2 * sum(v[0] for v in f['lamps']) / n
    if span < 0.28:
      return original
    height = (sum(v[1] for v in f['lamps']) / n - f['center'][1]) / f['ratio']
    if height < 0.035:
      return original
    f['triangle'] = [f['center'][0] / span, height / span]
  rows = []
  for idx, ref in enumerate(refs):
    part = compare(f, ref[:12])
    if oblique:
      # Four endpoints on the ground give the two horizontal projections.
      # Allow a two-pixel error at either end for partial tread contact.
      s = f['axle'] / ref[3]
      c = f['track'] / ref[4]
      angle = math.atan2(s, c)
      if mode == 'ellipse':
        deviation = abs(math.hypot(s, c) - 1) * min(ref[3:5])
        part['axle'] = loss(deviation / (5 * math.sqrt(2)))
      else:
        first = math.asin(min(1, s))
        second = math.acos(min(1, c))
        part['axle'] = loss((first - second) / math.radians(0.85))
        angle = (first + second) * 0.5
      # Rounded corners have appreciable uncertainty even at known angle.
      projection = ref[0] * math.sin(angle) + ref[2] * math.cos(angle) - ref[11]
      part['outline'] = loss((f['width'] - projection) / 146)
      part['range'] = loss(max(0, abs(math.degrees(angle) - 45) - 4))
    else:
      mark = ref[12]
      if mark:
        gap = max(0.28, 1 - 2 * sum(ref[7]) / len(ref[7]))
        part['center'] = min(6, loss((f['triangle'][0] - mark[0] / gap) / 0.082)
                            + loss((f['triangle'][1] - mark[1] / gap) / 0.062))
      else:
        part['center'] = 2.5
    rows.append([sum(part.values()), idx, part])
  rows.sort()
  value, index, _ = rows[0]
  return dict(features=f, rank=rows, index=index if value < 10 and rows[1][0] - value > 0.075 else None)


if __name__ == '__main__':
  refs, photos = json.load(sys.stdin)
  print(json.dumps([measure(buf, refs, sys.argv[1]) for buf in photos], allow_nan=False))
