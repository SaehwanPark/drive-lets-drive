"""Two ways to account for perspective on vehicles with a separate boot."""

import json, math, sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from body import estimate as profile
from stand import area
from search import loss


def length(f, r, side):
  # The studio scale is common. Estimate yaw from the measured ratio of
  # support spans, not from the ratio of candidate height to body height.
  l, h, w, wb, t = r[:5]
  if side:
    span, base = f['width'], f['axle']
  else:
    angle = math.atan2(f['axle'] / wb, f['track'] / t)
    sn, cs = math.sin(angle), math.cos(angle)
    span = (f['width'] + r[11] - w * cs) / sn
    base = f['axle'] / sn
  return dict(
    length=loss((span - l) / 123), wheelbase=loss((base - wb) / 164), height=loss((f['height'] - h) / 77)
  )


def ends(f, r, side):
  # Orthogonal alternative. Fit wheelbase first and use overhang and
  # cabin height as fractions of the wheelbase.
  l, h, w, wb, t = r[:5]
  if side:
    tail = f['width'] / f['axle'] - 1
    rise = f['height'] / f['axle']
  else:
    tail = (f['width'] + r[11] - f['track'] * w / t) / f['axle'] - 1
    rise = f['height'] / math.hypot(f['axle'], f['track'] * wb / t)
  return dict(overhang=loss((tail - (l / wb - 1)) / 0.059), rise=loss((rise - h / wb) / 0.036))


def rim(p, y):
  # The bright emitters alone don't fill a smoked lens. Find the first
  # sustained boundary between the outboard housing and the painted lid.
  h, w = p.shape
  a, b = round((y - 0.025) * h), round((y + 0.025) * h)
  s = round(0.37 * w)
  band = np.minimum(p[a:b, :s], p[a:b, ::-1][:, :s])
  mid = np.median(band, axis=0)
  d = max(2, round(w * 0.025))
  edges = np.convolve(mid, np.r_[-np.ones(d), np.ones(d)] / d, mode='valid')
  x = np.argmax(edges[round(0.19 * w) :]) + round(0.19 * w)
  return float((x + d) / w) if edges[x] > 19 else None


def estimate(buf, refs, method):
  prior = profile(buf, refs, 'mounts')
  f = prior['features']
  if not f or f.get('hatch') or not f.get('lamps') and len(f.get('feet', [])) not in (2, 4):
    return prior
  if 'feet' in f and 'axle' not in f:
    return prior
  if 'feet' not in f:
    x, y, width, thick = f['lamps'][0]
    if method == 'spanfit':
      f['edge'] = rim(area(buf), y)
  scores = []
  for _, i, terms in prior['rank']:
    r = refs[i]
    if 'feet' in f:
      if len(f['feet']) == 4 and 'track' not in f:
        return prior
      cost = (length if method == 'spanfit' else ends)(f, r, len(f['feet']) == 2)
      for name in ['arch', 'back', 'wing']:
        if name in terms:
          cost[name] = terms[name]
    else:
      cost = terms.copy()
      if method == 'spanfit':
        # Use bumper width and height including the visible deck.
        cost['outline'] = loss((f['ratio'] + 0.16 - r[2] / r[1]) / 0.085)
        if f['edge'] and len(f['lamps']) == 1:
          cost['lamps'] *= 0.25
          cost['edge'] = loss((f['edge'] - r[7][0] - r[8] / 2) / 0.031) + loss((y - r[10]) / 0.044)
      else:
        # A centre light behind the glass recedes with the upper cabin.
        strip = f.get('strip')
        if strip and r[12]:
          cost['high'] = loss((strip[0] - r[12][0]) / 0.045) + loss((y - strip[1] - r[12][1]) / 0.042)
        cost['outline'] = loss((f['ratio'] - 0.86 * r[2] / r[1]) / 0.068)
    scores.append([sum(cost.values()), i, cost])
  scores.sort()
  best, i, _ = scores[0]
  return dict(features=f, rank=scores, index=i if best < 10 and scores[1][0] - best > 0.075 else None)


if __name__ == '__main__':
  refs, images = json.load(sys.stdin)
  print(json.dumps([estimate(x, refs, sys.argv[1]) for x in images], allow_nan=False))
