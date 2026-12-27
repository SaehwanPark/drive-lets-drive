"""Studio length from contact spans. Rear lamps measured as housings or glass cutouts."""

import sys, json, math
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d

sys.path.insert(0, str(Path(__file__).resolve().parent))
from body import estimate as read
from stand import area
from search import loss


def wheel(f, r, baseline):
  l, h, w, b, t = r[:5]
  if len(f['feet']) == 2:
    span = f['width']
    base = f['axle']
  else:
    if baseline:
      # Camera yaw with a common track/axle prior: the view being
      # reconstructed must not move when comparing two candidates.
      theta = math.atan2(f['axle'] * 0.57, f['track'])
    else:
      theta = math.atan2(f['axle'] * t, f['track'] * b)
    sine = math.sin(theta)
    span = (f['width'] - math.cos(theta) * w + r[11]) / sine
    base = f['axle'] / sine
  if baseline:
    return dict(
      body=loss((span - l) / 104), height=loss((f['height'] - h - 32) / 90), base=loss((base - b) / 154)
    )
  return dict(
    body=loss((span - l) / 61), height=loss((f['height'] - h - 32) / 97), feet=loss((base - b) / 145)
  )


def housing(p, y):
  # Follow the lower border of the dark surround behind both lamps.
  # Use the last upward gradient before the number plate, not the
  # high-contrast edge of a bulb inside the cluster.
  h, w = p.shape
  a, b = round((y - 0.018) * h), round((y + 0.056) * h)
  s = round(0.37 * w)
  band = np.minimum(p[a:b, :s], p[a:b, ::-1][:, :s])
  dark = np.quantile(band, 0.18, axis=0)
  gradient = gaussian_filter1d(dark, w * 0.012, order=1)
  edges = np.flatnonzero((gradient > max(1, gradient.max() * 0.45)) & (np.arange(s) > 0.185 * w))
  return float(edges[-1] / w) if edges.size else None


def estimate(buf, refs, method):
  prior = read(buf, refs, 'mounts')
  f = prior['features']
  if not f:
    return prior
  survey = method == 'datum'
  if 'feet' in f:
    if (
      f['hatch']
      or len(f['feet']) not in (2, 4)
      or 'axle' not in f
      or (len(f['feet']) == 4 and 'track' not in f)
    ):
      return prior
  else:
    strip = f.get('strip') or f.get('center')
    if not strip or not f.get('lamps'):
      return prior
    x, y, w, h = f['lamps'][0]
    high = strip[1] < 0.242
    if not survey:
      f['housing'] = housing(area(buf), y)
  scores = []
  for _, i, terms in prior['rank']:
    r = refs[i]
    if 'feet' in f:
      cost = wheel(f, r, survey)
      for name in ('arch', 'back', 'wing'):
        if name in terms:
          cost[name] = terms[name]
    else:
      cost = dict(header=6 if high != (r[-1] == 'hatch') else 0)
      if 'wing' in terms:
        cost['wing'] = terms['wing']
      cost['width'] = loss((f['ratio'] - 0.86 * r[2] / r[1]) / 0.086)
      cost['separation'] = loss((x - r[7][0]) / 0.038)
      cost['tail'] = loss((y - r[10]) / 0.08)
      if not r[12]:
        cost['missing'] = 6
      else:
        cost['strip'] = loss((strip[0] - r[12][0]) / 0.025)
        cost['rise'] = loss((y - strip[1] - r[12][1]) / 0.055)
      if survey:
        # Top of the glass is foreshortened. Use it independently of
        # rear glass colour or any contrast reflected onto it.
        cost['cabin'] = loss((f['top'] / f['ratio'] - 0.83 * r[6]) / 0.048)
      elif f['housing'] and len(f['lamps']) == len(r[7]) == 1:
        cost['housing'] = loss((f['housing'] - r[7][0] - r[8] / 2) / 0.035)
        cost['height'] = loss((h - r[9]) / 0.029)
      if len(r[7]) != len(f['lamps']):
        cost['cluster'] = 2.9
    scores.append([sum(cost.values()), i, cost])
  scores.sort()
  best, i, _ = scores[0]
  return dict(features=f, rank=scores, index=i if best < 10 and scores[1][0] - best > 0.075 else None)


if __name__ == '__main__':
  refs, images = json.load(sys.stdin)
  print(json.dumps([estimate(x, refs, sys.argv[1]) for x in images], allow_nan=False))
