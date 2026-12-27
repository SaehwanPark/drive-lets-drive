"""Canopy gaps and paired lamp dimensions versus footprint and stop position."""

import sys, json
from pathlib import Path
import numpy as np
from scipy.ndimage import label, find_objects

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fast import estimate as prior
from stand import area
from search import loss


def opening(p):
  # Find white gaps under continuous upper trim. Ignore plate flares,
  # the space below an outboard wing, and the outside of the body.
  h, w = p.shape
  mask = p[: round(0.387 * h)] == 255
  amount = 0.0
  for y, x in find_objects(label(mask)[0]):
    if y.start == 0 or x.start < 0.18 * w or x.stop > 0.82 * w:
      continue
    if y.start < 0.2 * h and x.stop - x.start > 0.058 * w:
      amount += mask[y, x].sum() / (w * h)
  return float(amount)


def estimate(buf, refs, method):
  res = prior(buf, refs, 'pedestal')
  f = res['features']
  if not f:
    return res
  studio = 'feet' in f
  if studio:
    if len(f['feet']) != 4 or 'track' not in f or 'axle' not in f:
      return res
  elif not f.get('lamps') or len(f['lamps']) > 1:
    return res
  roof = method != 'footprint'
  track = method in ('railspan', 'header')
  f['gap'] = opening(area(buf))
  if track and not studio and f['top'] > 0.38 and (f.get('rake', 0) > 0.22 or f['lamps'][0][2] > 0.25):
    # A continuous roof over a broad tail remains the original case.
    return res
  out = []
  for _, i, original in res['rank']:
    r = refs[i]
    l, h, w, b, t = r[:5]
    arch = r[15] == 'arch'
    opened = f['gap'] > 0.004
    if track and not studio:
      # The windshield header can merge with one end of the arch.
      # Measure the top against the glass shoulder even if sky leaks
      # through the gap. The second observer uses the absolute span.
      opened |= f['top'] < (0.43 * f['glass'] if method == 'header' else 0.28)
    terms = {}
    if studio:
      if roof:
        # Corner rounding and the swept ends of the bumpers perturb
        # the overall projected length more than the wheel centres.
        terms.update(
          {k: v for k, v in original.items() if k in ('blade', 'platform', 'base', 'arch', 'foil', 'back')}
        )
        terms['length'] = original.get('body', 0) * 0.28
        terms['height'] = loss((f['height'] - h - 0.018 * h) / 56)
        if opened:
          terms['opening'] = loss((r[5] - 0.232) / 0.052)
        if track and f.get('round') and f.get('deck', 0) > 0.28:
          # The virtual camera sees a shortened run of dark glass when
          # the rear window is divided from the windshield by sky.
          span = f['glass'] + 0.082 if method == 'header' else f['top'] - 0.021
          terms['roofline'] = loss((r[5] - span) / 0.058)
      else:
        # In an orthographic image the visible track is T cos(yaw)
        # and the visible wheelbase is B sin(yaw).
        a = f['axle'] / b
        c = f['track'] / t
        norm = np.hypot(a, c)
        terms['agreement'] = loss((norm - 1) / 0.054)
        terms['sweep'] = loss(((a * l + c * w) / norm - r[11] - f['width']) / 167)
        terms['span'] = loss((h - f['height']) / 65)
        terms['curves'] = 4 if arch != (f.get('round', False) and f.get('deck', 0) > 0.296) else 0
    else:
      x, y, d, q = f['lamps'][0]
      strip = f.get('strip') or f.get('center')
      if roof:
        if opened:
          # View onto the sky between the leading rail and the arch.
          # Small span, swept narrow light units, no racing wing.
          terms['opening'] = loss((r[5] - 0.235) / 0.048)
          terms['arch'] = 2.5 if not arch else 0
          terms['tilt'] = loss((q - abs(f.get('rake', 0)) * d * 1.67 - r[9]) / 0.045)
        else:
          terms['depth'] = loss((q - r[9]) / 0.021)
          terms['span'] = loss((d - 0.79 * r[8]) / 0.038)
        terms['position'] = loss((x - r[7][0]) / 0.032) + loss((y - r[10]) / 0.041)
        if strip:
          terms['lens'] = loss((strip[0] - r[12][0]) / 0.028) if r[12] else 3
        terms['unit'] = 3 if len(r[7]) != 1 else 0
      else:
        terms['corners'] = loss((x + d * 0.5 - r[7][0] - 0.412 * r[8]) / 0.026)
        terms['ratio'] = loss((q / d - r[9] / r[8]) / 0.153)
        terms['level'] = loss((y - r[10]) / 0.042)
        if strip and r[12]:
          terms['stop'] = loss((strip[0] - r[12][0]) / 0.021) + loss((strip[1] - r[12][1]) / 0.098)
    out.append([sum(terms.values()), i, terms])
  out.sort()
  best, i, _ = out[0]
  return dict(features=f, rank=out, index=i if best < 10 and out[1][0] - best > 0.075 else None)


if __name__ == '__main__':
  refs, batch = json.load(sys.stdin)
  print(json.dumps([estimate(buf, refs, sys.argv[1]) for buf in batch], allow_nan=False))
