"""Detect end plates that mask the usual gap beneath a rear wing.
Two independent observations. Shuffled scalar references and grey pixels only.
"""

from pathlib import Path
import sys, json
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stand import area
from search import loss
from projection import read
from relief import inspect


def tips(mask):
  h, w = mask.shape
  band = np.flatnonzero(mask.mean(axis=1) > 0.925)
  if not len(band) or not 0.16 * h < band[0] < 0.445 * h:
    return
  y = int(band[0])
  # Look for elevated end plates on both sides, separated from the
  # shoulder by a notch. Do not equate a thin roof lip with an end plate.
  cuts = []
  for piece in (mask, mask[:, ::-1]):
    top = piece.argmax(axis=0)
    top[~piece.any(axis=0)] = h
    x = int(np.argmin(top[: int(0.066 * w)]))
    start = int(top[x])
    if y - start < 0.023 * h or max(top[x : int(0.105 * w)]) < y - 0.015 * h:
      return
    if piece[start : y + round(0.11 * h), x].mean() < 0.88:
      return
    cuts.append([x, start, y])
  return cuts


def crowns(mask):
  h, w = mask.shape
  top = mask.argmax(axis=0)
  spans = []
  for piece in (top, top[::-1]):
    a, b = int(w * 0.245), int(w * 0.35)
    if np.median(piece[a:b]) > 0.052 * h:
      return
    spans.append([a, b, round(0.052 * h)])
  return spans


def estimate(buf, refs, method):
  old = read(buf, [row[:14] for row in refs], 'foreshorten')
  f = old['features']
  if not f or 'feet' in f or 'wingBelow' in f:
    return old
  mask = area(buf) != 255
  spans = (tips if method == 'fences' else crowns)(mask)
  if not spans:
    return inspect(buf, refs, 'scoop')
  f[method] = spans
  rows = []
  for _, i, prev in old['rank']:
    ref = refs[i]
    part = {k: v for k, v in prev.items() if k == 'lamps'}
    if not ref[13]:
      part['foil'] = 12
    else:
      part['outline'] = loss((f['ratio'] - ref[2] / (ref[1] + ref[0] / 12)) / 0.105)
    rows.append([sum(part.values()), i, part])
  rows.sort()
  cost, choice, _ = rows[0]
  return dict(features=f, rank=rows, index=choice if cost < 10 and rows[1][0] - cost > 0.075 else None)


if __name__ == '__main__':
  refs, pictures = json.load(sys.stdin)
  print(json.dumps([estimate(p, refs, sys.argv[1]) for p in pictures], allow_nan=False))
