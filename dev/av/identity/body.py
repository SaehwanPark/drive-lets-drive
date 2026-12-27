"""Street-car proportions. Match external catalogues, without importing the game.
An orthographic shot is free to vary in scale. Chase views use lamp spacing,
a high brake strip and the rear window. No model id or camera pose is supplied.
"""

import sys, json, math
from pathlib import Path
import numpy as np
from scipy.ndimage import label, find_objects

sys.path.insert(0, str(Path(__file__).resolve().parent))
from search import loss, compare
from stand import area
from fence import estimate as prior


def high_level(p):
  # Reject bright plates and window outlines. The upper edge may be on
  # the roof spoiler, outside the old central detector's vertical crop.
  h, w = p.shape
  zone = p[: round(h * 0.46), round(0.25 * w) : round(0.75 * w)]
  best = []
  for y, x in find_objects(label((zone > 105) & (zone < 255))[0]):
    dy, dx = y.stop - y.start, x.stop - x.start
    if not 0.062 * w <= dx <= 0.423 * w or dx < 4 * dy or dy < 0.003 * w:
      continue
    if abs(x.stop + x.start - zone.shape[1]) > 0.053 * w or y.start < 2:
      continue
    before = zone[max(0, y.start - 3) : y.start, x]
    after = zone[y.stop : y.stop + 3, x]
    if not after.size:
      continue
    contrast = np.median(zone[y, x]) - max(np.median(before), np.median(after))
    if contrast > 36:
      best.append((contrast, dx / w, (y.stop + y.start) / 2 / h))
  return list(max(best)[1:]) if best else None


def studio(f, r, side, relative):
  length, height, width, base, track, window, roof = r[:7]
  # In a profile the far wheels are slightly elevated. At a diagonal,
  # solve for the angle from the relative separation of all four feet.
  raw = f['height'] - (15 if side else 0)
  if side:
    w = length
    support = [(f['axle'], base)]
  else:
    angle = math.atan2(f['axle'] / base, f['track'] / track)
    s, c = math.sin(angle), math.cos(angle)
    w = length * s + width * c - r[11]
    support = [(f['axle'], base * s), (f['track'], track * c)]
  # Compare a common scale estimated by averaging the projection ratios with a height-only
  # estimate. Allow longitudinal restyling, especially on old short axles.
  pairs = [(raw, height), (f['width'], w)] + support
  scale = raw / height if relative else sum(a / b for a, b in pairs) / len(pairs)
  cost = dict(
    scale=loss((scale - 1) / 0.075),
    outline=loss((f['width'] / scale - w) / 146),
    height=loss((raw / scale - height) / 54),
    support=sum(loss((a / scale - b) / 93) for a, b in support),
  )
  if not side:
    cost['angle'] = loss(max(0, abs(math.degrees(angle) - 45) - 4) / 2)
  else:
    cost['axle'] = 0.47 * loss((f['axle'] - base) / 65)
  if relative:
    if f['hatch'] != (r[-1] == 'hatch'):
      cost['back'] = 7.2
    if f['hatch']:
      cost['header'] = loss((f['top'] - window - (0 if side else 0.12)) / 0.047)
      cost['stance'] = loss((f['glassline'] - roof + (0.06 if side else -0.07)) / 0.086)
    elif f['round'] != (r[-1] == 'arch'):
      cost['arch'] = 3.2
    if r[13] and f.get('foil') is None:
      cost['wing'] = 4
  return cost


def chase(f, r, relative):
  terms = compare(f, r[:12])
  if not relative:
    return terms
  strip = f.get('strip')
  lamps = f.get('lamps', [])
  if lamps:
    x, y, w, h = lamps[0]
    # Reflections on a bumper are vertically displaced copies. A twin
    # circular cluster has two different horizontal centres.
    if len(lamps) > 1 and max(t[0] for t in lamps) - min(t[0] for t in lamps) < 0.055:
      terms = compare({**f, 'lamps': [lamps[0]]}, r[:12])
    if strip and r[12]:
      terms['high'] = loss((strip[0] - r[12][0]) / 0.047) + loss(
        ((y - strip[1]) / f['ratio'] - r[12][1]) / 0.061
      )
    elif strip:
      terms['high'] = 7
  if strip and strip[1] < 0.23 and r[-1] != 'hatch':
    terms['header'] = 5
  if r[13] and f.get('foil') is None:
    terms['wing'] = 5
  return terms


def estimate(buf, refs, method):
  old = prior(buf, [r[:15] for r in refs], 'fences')
  f = old['features']
  if not f:
    return old
  p = area(buf)
  h, w = p.shape
  feet = f.get('feet', [])
  relative = method != 'scale'
  if 'feet' in f:
    side = len(feet) == 2 and f.get('axle', 0) > 2020
    if not side and len(feet) != 4:
      return old
    top = (p < 255).argmax(axis=0) / h
    aft = min(np.median(a[round(w * 0.106) : round(w * 0.146)]) for a in (top, top[::-1]))
    f['rearFall'] = float(aft)
    f['glassline'] = float(np.mean(top <= 0.22))
    f['hatch'] = bool(aft < (0.169 if side else 0.112) and f['top'] > (0.30 if side else 0.38))
    f['round'] = bool(f['top'] < (0.27 if side else 0.376) and aft > 0.206)
    scores = [studio(f, r, side, relative) for r in refs]
    if side and method in ('mounts', 'belt'):
      for score, r in zip(scores, refs):
        del score['support'], score['axle']
        if method == 'mounts':
          # Axle spacing can be preserved even where the cabin was stretched.
          score['mounts'] = loss((f['axle'] - r[3]) / 45)
        else:
          # Discard the running gear. Fraction occupied by the upper
          # cabin is measured at the middle of the sloping pillars.
          score['belt'] = loss((f['glassline'] - r[6] + 0.055) / 0.046)
  else:
    f['strip'] = high_level(p)
    scores = [chase(f, r, relative) for r in refs]
  rows = sorted([sum(v.values()), i, v] for i, v in enumerate(scores))
  cost, i, _ = rows[0]
  return dict(features=f, rank=rows, index=i if cost < 10 and rows[1][0] - cost > 0.075 else None)


if __name__ == '__main__':
  refs, images = json.load(sys.stdin)
  print(json.dumps([estimate(x, refs, sys.argv[1]) for x in images], allow_nan=False))
