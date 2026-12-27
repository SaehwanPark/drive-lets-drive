"""Projection from wheel prints and from the visible rear plane.

The evaluator receives grey pixels and shuffled numeric references. A chase
camera sees the top of a prototype's forebody *above* the tall rear wing.
The roof of a road car is an unreliable guide to this geometry.
"""

from pathlib import Path
import json, math, sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from aero import observe
from stand import area
from search import loss


def plane(mask):
  h, w = mask.shape
  rows = mask.mean(axis=1)
  # Find the first full-width section below the two front shoulders.
  band = np.flatnonzero(rows > 0.925)
  if not len(band) or not 0.185 * h < band[0] < 0.46 * h:
    return None
  y = int(band[0])
  above = mask[:y]
  # A windscreen has continuous width. Full-width foils start abruptly
  # and leave air at both ends below the leading edge.
  if np.quantile(above.mean(axis=1), 0.6) > 0.825:
    return None
  for x in (slice(int(w * 0.05), int(w * 0.11)), slice(int(w * 0.89), int(w * 0.95))):
    if mask[y + 1 : y + int(h * 0.25), x].mean() > 0.955:
      return None
  return float((h - y) / w)


def oblique(f, ref, part, method):
  length, _, width, base, track = ref[:5]
  if method == 'foreshorten':
    # Oblique shoulders and rounded corners hide the true maximum width.
    # Search only angles allowed by the photographic stand.
    def fit(d):
      a = math.radians(d / 4)
      u, v = math.sin(a), math.cos(a)
      return (
        loss((f['axle'] - base * u) / 18)
        + loss((f['track'] - track * v) / (0.045 * width))
        + loss((f['width'] - (length * u + width * v - ref[11])) / 146)
      )

    part['projection'] = min(fit(i) for i in range(164, 197))
    for key in ('axle', 'range', 'outline'):
      part.pop(key, None)
  else:
    # Infer azimuth from wheelbase alone. Track is a noisy observation
    # of the two contact patches, whose transverse positions vary by rig.
    s = f['axle'] / base
    a = math.asin(min(1, s))
    c = math.cos(a)
    part['axle'] = loss(max(0, s - 1) / 0.025)
    part['range'] = loss(max(0, abs(math.degrees(a) - 45) - 4))
    part['track'] = loss((f['track'] - track * c) / (0.064 * width))
    part['outline'] = loss((f['width'] - (length * s + width * c - ref[11])) / 146)


def read(buf, refs, method):
  old = observe(buf, refs, 'daylight')
  f = old['features']
  if not f:
    return old
  front = len(f.get('feet', [])) == 4
  if front:
    if not f.get('foil'):
      return old
  elif 'feet' not in f:
    ratio = plane(area(buf) != 255)
    if ratio is None:
      return old
    f['wingBelow'] = ratio
  else:
    return old
  rows = []
  for _, i, part in old['rank']:
    row = refs[i]
    if front:
      oblique(f, row, part, method)
    else:
      # A wing that occupies the window band invalidates window- and
      # roof-based height estimates. Keep the rear-lamp measurements.
      part = {k: v for k, v in part.items() if k == 'lamps'}
      if not row[13]:
        part['foil'] = 12
      elif method == 'foreshorten':
        # A sight line near 1:6 compresses the front half of the car.
        part['outline'] = loss((f['ratio'] - row[2] / (row[1] + row[0] / 12)) / 0.105)
      else:
        # The bottom and top of the rear plane have comparable depth.
        # Project its aspect into the camera allowing for a pitched floor.
        part['span'] = loss((ratio - 0.95 * (row[1] + row[13][0]) / row[2]) / 0.032)
    rows.append([sum(part.values()), i, part])
  rows.sort()
  value, index, _ = rows[0]
  return dict(features=f, rank=rows, index=index if value < 10 and rows[1][0] - value > 0.075 else None)


if __name__ == '__main__':
  refs, pictures = json.load(sys.stdin)
  print(json.dumps([read(img, refs, sys.argv[1]) for img in pictures], allow_nan=False))
