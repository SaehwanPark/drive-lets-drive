"""Inspect a raised central duct or resolve individual lamps within a group.
Inputs remain 18 anonymous numeric references and unlabelled grey pixels."""

import sys, json
from pathlib import Path
import numpy as np
from scipy.ndimage import label, find_objects

sys.path.insert(0, str(Path(__file__).resolve().parent))
from projection import read
from stand import area
from search import loss


def step(p):
  # A raised scoop has two short, steep edges inside a continuous roof.
  height, width = p.shape
  top = (p < 255).argmax(axis=0)
  centre = width // 2
  k = max(2, round(width * 0.019))
  edges = []
  for side in [top[:centre][::-1], top[centre:]]:
    slopes = side[k:] - side[:-k]
    start = int(0.023 * width)
    j = start + int(np.argmax(slopes[start : int(0.13 * width)]))
    if slopes[j] < height * 0.022 or abs(int(side[0]) - int(side[j])) > height * 0.022:
      return None
    edges.append(j + k // 2)
  if abs(edges[0] - edges[1]) > width * 0.04:
    return None
  return edges


def channels(p):
  # Split bright blobs at a real gap. Demand that the two sides of
  # the rear fascia independently show the same number of cells.
  h, w = p.shape
  band = p[round(0.55 * h) : round(0.735 * h)]
  groups = []
  for side in [band, band[:, ::-1]]:
    test = side[:, : int(w * 0.336)]
    threshold = max(71, np.percentile(test[test < 255], 87))
    mask = (test >= threshold) & (test < 255)
    cells = []
    for y, x in find_objects(label(mask)[0]):
      if 0.031 * w < x.stop - x.start < 0.15 * w and 0.012 * w < y.stop - y.start < 0.08 * w:
        cells.append((x.start, x.stop))
    groups.append(sorted(cells))
  if len(groups[0]) < 2 or len(groups[0]) != len(groups[1]):
    return None
  if np.abs(np.array(groups[0]) - np.array(groups[1])).max() > 0.035 * w:
    return None
  return groups[0]


def inspect(buf, refs, mode):
  result = read(buf, [row[:14] for row in refs], 'foreshorten')
  f = result['features']
  if not f or 'feet' in f:
    return result
  p = area(buf)
  data = step(p) if mode == 'scoop' else channels(p)
  if not data:
    return result
  f[mode] = data
  rows = []
  for _, i, part in result['rank']:
    ref = refs[i]
    if mode == 'scoop':
      # The step, not the glass, is at the top. Bright close-set cells
      # can merge into one stripe. Compare the optical bay as a whole.
      part.pop('roof', None)
      part['duct'] = 0 if ref[14] else 6
      lights = ref[7]
      if lights and f.get('lamps'):
        x, y, dx, dy = max(f['lamps'], key=lambda x: x[2])
        part['lamps'] = (
          loss((x - np.mean(lights)) / 0.058)
          + loss((dx - (max(lights) - min(lights) + ref[8])) / 0.078)
          + 0.48 * loss((y - ref[10]) / 0.08)
        )
    else:
      centres = [(a + b) / (2 * p.shape[1]) for a, b in data]
      part['lamps'] = 2.9 * abs(len(ref[7]) - len(data)) + sum(
        min(loss((x - k) / 0.048) for k in ref[7]) for x in centres
      ) / len(data)
    rows.append([float(sum(part.values())), i, part])
  rows.sort()
  value, i, _ = rows[0]
  return dict(features=f, rank=rows, index=i if value < 10 and rows[1][0] - value > 0.075 else None)


if __name__ == '__main__':
  refs, images = json.load(sys.stdin)
  print(json.dumps([inspect(img, refs, sys.argv[1]) for img in images], allow_nan=False))
