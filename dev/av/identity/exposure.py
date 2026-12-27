"""Evidence of an unlit upper panel during braking, from the image alone."""

import sys, json
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from intersection import measure
from stand import area


def projected(panel, mark, y, white):
  h, w = panel.shape
  # Skip invalid pixels, plate and lower lamp. A real horizontal light
  # has positive contrast against the trim both above and below it.
  x = round(0.5 * w * mark[0])
  cx = w // 2
  stem = round(y * h - mark[1] * w)
  q = max(2, round(0.022 * w))
  dx = round(0.044 * w)
  rows = panel[max(0, stem - dx - q) : min(round(y * h) - q, stem + dx + q), cx - x : cx + x]
  if len(rows) <= q * 2 or (rows == 255).mean() > 0.15:
    return 0.0
  center = rows[q:-q]
  surroundings = np.maximum(rows[: -2 * q], rows[2 * q :])
  edge = np.where(center < 255, center - surroundings, 0)
  strength = float(np.max(np.median(edge, axis=1)))
  return float(np.clip(white / 138, 0, 1) * np.clip(1 - max(0, strength) / 49, 0, 1))


def view(buf, refs, mode):
  previous = measure(buf, refs, 'ellipse')
  f = previous['features']
  lamps = f.get('lamps')
  if f.get('center') or not lamps or 'feet' in f:
    return previous
  panel = area(buf)
  h, w = panel.shape
  brightness = []
  for x, y, dx, dy in lamps:
    for col in (x, 1 - x):
      patch = panel[
        max(0, round(y * h - dy * w * 0.35)) : round(y * h + dy * w * 0.35),
        round((col - dx * 0.3) * w) : round((col + dx * 0.3) * w),
      ]
      if not patch.size or (patch == 255).mean() > 0.1:
        return previous
      brightness.append(float(np.median(patch)))
  white = min(brightness)
  if mode == 'absence':
    # Same penalty as an unexpected high stop lamp. Require a single
    # bright symmetric pair and an unobstructed upper panel.
    clear = panel[round(0.18 * h) : round(0.54 * h), round(0.34 * w) : round(0.66 * w)]
    certainty = float(len(lamps) == 1 and white >= 100 and np.all(clear != 255))

    def reliability(mark):
      return certainty
  else:
    mid = sum(p[1] for p in lamps) / len(lamps)

    def reliability(mark):
      return projected(panel, mark, mid, white)

  costs = []
  rows = []
  for value, i, part in previous['rank']:
    mark = refs[i][12]
    if mark:
      factor = reliability(mark)
      costs.append(factor)
      part['upper'] = 2.5 * factor
      value += part['upper']
    rows.append([value, i, part])
  f['evidence'] = sum(costs) / len(costs) if costs else 0.0
  rows.sort()
  score, i, _ = rows[0]
  return dict(index=i if score < 10 and rows[1][0] - score > 0.075 else None, rank=rows, features=f)


if __name__ == '__main__':
  refs, pictures = json.load(sys.stdin)
  print(json.dumps([view(pic, refs, sys.argv[1]) for pic in pictures], allow_nan=False))
