"""Read a free standing high wing without treating the upper plane as the roof."""

from pathlib import Path
import sys, json
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exposure import view
from stand import area
from search import loss


def crown(mask):
  h, w = mask.shape
  edge = np.minimum(np.arange(w), np.arange(w)[::-1])
  top = mask.argmax(axis=0)
  outer = int(min(top[edge < 0.105 * w]))
  inner = int(min(top[edge > 0.40 * w]))
  if outer > 0.065 * h:
    return None
  return (inner - outer) * 5


def planes(mask):
  # Find sheets that start above the side windows, then expose background
  # before hitting a fender. Use both sides to reject a stray mirror.
  h, w = mask.shape
  heads = mask[: round(h * 0.29)].sum(axis=1) > 0.875 * w
  if heads.sum() < 0.016 * h:
    return None
  y = int(np.where(heads)[0][-1]) + 1
  below = mask[y : round(h * 0.42)]
  if any(
    (~below[:, a:b]).mean() < 0.19
    for a, b in [(round(0.04 * w), round(0.12 * w)), (round(0.88 * w), round(0.96 * w))]
  ):
    return None
  return float(heads.sum() / w)


def clearance(mask):
  # Use daylight *under* the high assembly and above the deck. The
  # overlapping nose and tail remain anonymous in both projections.
  h, w = mask.shape
  val = mask[: round(h * 0.43)]
  gap = np.maximum.accumulate(val, axis=0) & ~val
  gap[: round(0.075 * h)] = False
  x = np.where((val[: round(0.06 * h)].sum(axis=0) > 0) & (gap.sum(axis=0) > 0.045 * h))[0]
  if len(x) < 0.022 * w:
    return None
  return float(len(x) / w)


def continuity(panel):
  # A rear strip has positive local contrast *through* the centre of
  # the car. Require dark returns above and below the emitting surface.
  h, w = panel.shape
  mid = np.median(panel[round(h * 0.43) : round(h * 0.7), round(w * 0.38) : round(w * 0.62)], axis=1)
  n = max(2, round(0.018 * w))
  return float((mid[n:-n] - np.maximum(mid[: -2 * n], mid[2 * n :])).max())


def observe(buf, refs, mode):
  result = view(buf, [r[:13] for r in refs], 'absence')
  f = result['features']
  if not f:
    return result
  scene = area(buf)
  mask = scene != 255
  studio = 'feet' in f
  if mode == 'apex':
    reading = crown(mask) if studio else planes(mask)
  elif studio:
    reading = clearance(mask)
  else:
    h, w = mask.shape
    # Look for an isolated transverse element in both end sections,
    # without imposing a thickness or requiring uninterrupted paint.
    columns = mask[:, [int(w * x) for x in (0.065, 0.935)]]
    cuts = np.diff(columns.astype(int), axis=0)
    reading = (
      continuity(scene)
      if all(
        np.any(cuts[: round(h * 0.28), i] < 0) and np.any(cuts[round(h * 0.28) : round(h * 0.48), i] > 0)
        for i in range(2)
      )
      else None
    )
  f['foil'] = reading
  if reading is None:
    return result
  rows = []
  for _, i, part in result['rank']:
    wing = refs[i][13]
    if studio:
      if wing:
        # The reference distinguishes the factory roof height from a
        # projecting kit. Allow one camera pixel plus the usual tilt.
        part['height'] = loss((f['height'] - refs[i][1] - wing[0]) / 39)
        if mode == 'apex':
          part['foil'] = min(4, loss((reading - wing[0]) / 52))
        else:
          part['foil'] = 0
      else:
        part['foil'] = 4
    else:
      # The wing occupies the window sampling band and occludes the
      # centre stop lamp. Retain measured light pairs and body ratio.
      for key in ('glass', 'upper', 'center'):
        part.pop(key, None)
      if wing:
        if mode == 'apex':
          part['foil'] = min(4, loss((reading - 0.031 * wing[1]) / 0.016))
        else:
          part['foil'] = 3 * int(bool(reading > 48) != wing[2])
      else:
        part['foil'] = 5
    rows.append([sum(part.values()), i, part])
  rows.sort()
  low, i, _ = rows[0]
  return dict(features=f, rank=rows, index=i if low < 10 and rows[1][0] - low > 0.075 else None)


if __name__ == '__main__':
  refs, pictures = json.load(sys.stdin)
  print(json.dumps([observe(img, refs, sys.argv[1]) for img in pictures], allow_nan=False))
