"""Winged profiles and swept rear lamps, measured off anonymous plates."""

import sys, json
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from aperture import estimate as initial
from outline import wheel
from stand import area
from search import loss


def crown(p, f):
  h, w = p.shape
  silhouette = (p < 255).argmax(0) / h

  # Pick the end with the higher deck, independently of travel direction.
  def sample(t, x):
    return float(np.median(t[round(w * (x - 0.009)) : round(w * (x + 0.009))]))

  back = min((silhouette, silhouette[::-1]), key=lambda t: sample(t, 0.105))
  f['deck'] = sample(back, 0.084)
  f['lip'] = max(0.0, sample(back, 0.128) - sample(back, 0.058))
  f['crest'] = min(sample(back, x) for x in (0.062, 0.094, 0.126))


def rake(p, x, y, w, h):
  rows, cols = p.shape
  # Average mirror images to suppress highlights on a quarter panel.
  a, b = round((y - 0.7 * h) * rows), round((y + 0.7 * h) * rows)
  c, d = round((x - 0.36 * w) * cols), round((x + 0.36 * w) * cols)
  patch = np.minimum(p[a:b, c:d], p[a:b, ::-1][:, c:d])
  if patch.size == 0:
    return 0.0
  weights = np.maximum(patch - np.quantile(patch, 0.68), 0)
  u = np.arange(d - c, dtype=float)
  v = (weights.T @ np.arange(b - a)) / (weights.sum(0) + 1e-6)
  keep = weights.sum(0) > 12
  return float(np.polyfit(u[keep], v[keep], 1)[0]) if keep.sum() > 7 else 0.0


def estimate(buf, refs, method):
  prior = initial(buf, refs, 'bulbs')
  f = prior['features']
  if not f:
    return prior
  contour = method != 'transom'
  studio = 'feet' in f
  if studio:
    side = len(f['feet']) == 2
    if not (side or len(f['feet']) == 4 and 'track' in f) or 'axle' not in f:
      return prior
    crown(area(buf), f)
    # Isolated blade near the roofline, with a separate hatchback test.
    high = (f['lip'] > 0.084 if side else f['foil'] is not None) and f['crest'] < 0.105
    if f['hatch'] and not high:
      return prior
  else:
    strip = f.get('strip') or f.get('center')
    if not strip or strip[1] < 0.242 or not f.get('lamps'):
      return prior
    x, y, w, h = f['lamps'][0]
    f['rake'] = rake(area(buf), x, y, w, h)
    pair = len(f['lamps']) == 2 and f.get('disks', 0) >= 2
  scores = []
  for _, i, terms in prior['rank']:
    r = refs[i]
    wing, rounds = r[16]
    if studio:
      terms = wheel(f, r, contour)
      if contour:
        # A straight sill and a short flat deck above the wheel are
        # different from a continuous arch flowing down to the bumper.
        terms['arch'] = 3.2 if (f['deck'] > 0.3 and f['round']) != (r[15] == 'arch') else 0
        if high:
          terms['foil'] = 6 if not wing else 0
          terms['blade'] = 4 if r[15] in ('notch', 'low') else 0
        elif wing and f.get('foil') is None and f['lip'] < 0.055:
          terms['blade'] = 2.6
      else:
        terms['glassline'] = loss((f['glassline'] - r[6] + (0.055 if side else -0.07)) / 0.069)
        if wing is not None:
          terms['foil'] = 4 if wing != (f['crest'] < 0.2) else 0
      if r[15] == 'hatch':
        terms['back'] = 5
    elif pair:
      # Outer flashers and white reversing lights stay dark under braking.
      # Any adjoining pair in a round lamp group can be the red pair.
      gaps = np.diff(r[7])
      if len(gaps):
        terms.pop('cluster', None)
        if contour:
          terms['pitch'] = loss(min(abs(f['lamps'][1][0] - x - gaps)) / 0.022)
          terms['separation'] = loss(min(abs(x - u) for u in r[7]) / 0.043)
        else:
          terms['span'] = loss((f['lamps'][1][0] - x + w - r[8] - np.median(gaps)) / 0.025)
        terms['diameter'] = loss((w - r[8]) / 0.016)
      else:
        terms['pair'] = 5
    elif w > 0.145:
      if contour:
        # Downward sweep toward the plate on a short deck versus
        # horizontal strips on arches and upright taillight housings.
        slope = f['rake']
        terms['taper'] = 5 if slope > 0.115 and r[15] != 'notch' else 0
      else:
        terms['area'] = loss((w * h - r[8] * r[9]) / 0.006)
        terms['edge'] = loss((x + w * 0.5 - r[7][0] - r[8] * 0.5) / 0.024)
    if method in ('bevel', 'pedestal', 'sill'):
      if studio and not high:
        # A low pedestal wing can fall entirely against the windscreen
        # in three-quarter view. Check for the level top of the blade.
        level = abs(f['crest'] - f['deck']) < 0.024 and f['deck'] < 0.225
        if level or f['lip'] > 0.08:
          terms['blade'] = 0 if wing else 3
          # Low level platform seen against rear glass or continuous
          # pointed fastback profile. Body style, not lamp brightness.
          if method == 'pedestal' and level and wing:
            terms['platform'] = 3 if r[15] == 'fast' else 0
          if method == 'sill':
            terms['rise'] = loss((f['height'] - r[1] - 10) / 32)
      if not studio and not pair:
        if f['disks'] and w < 0.2:
          # Detached round bulbs in the mask can masquerade as a slope.
          terms.pop('taper', None)
        if strip[0] > 0.25:
          terms['width'] *= 0.25
          terms['housing'] = loss((w - r[8]) / 0.05)
    if method == 'flare':
      if studio:
        terms['stance'] = loss((f['height'] - r[1] - 10) / 38)
      elif not pair:
        terms['glass'] = loss((strip[0] - r[12][0]) / 0.021) if r[12] else 4
        terms['shape'] = loss((w / r[8] - 1) / 0.2)
    scores.append([sum(terms.values()), i, terms])
  scores.sort()
  best, i, _ = scores[0]
  return dict(features=f, rank=scores, index=i if best < 10 and scores[1][0] - best > 0.075 else None)


if __name__ == '__main__':
  refs, images = json.load(sys.stdin)
  print(json.dumps([estimate(buf, refs, sys.argv[1]) for buf in images], allow_nan=False))
