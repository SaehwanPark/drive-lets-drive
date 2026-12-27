"""Known 5 mm orthographic samples and local contrast on perspective images.
No input identifiers. Retains the 66C score and its rejection margin."""

from pathlib import Path
import sys, json, base64
from io import BytesIO
from PIL import Image
from scipy.ndimage import label, find_objects
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from spacing import rate
from search import compare, loss


def area(buf):
  pix = np.asarray(Image.open(BytesIO(base64.b64decode(buf))).convert('L'), dtype=float)
  y, x = np.where(pix < 255)
  return pix[y.min() : y.max() + 1, x.min() : x.max() + 1]


def center(img, mode):
  # In a short exposure the lamp can be brighter than the surround but
  # still not bright enough to cross a global luminance threshold.
  h, w = img.shape
  q = max(2, round(0.022 * w))
  zone = img[int(h * 0.13) : int(h * 0.54), int(w * 0.24) : int(w * 0.76)]
  if mode == 'stand':
    # Detect a bar bounded by dark material at its left and right ends.
    floor = np.median(np.column_stack((zone[:, :q], zone[:, -q:])), axis=1)
    high = (zone - floor[:, None] > 49) & (zone > 105) & (zone < 255)
  else:
    high = (
      (zone - np.maximum(np.roll(zone, q, axis=0), np.roll(zone, -q, axis=0)) > 39)
      & (zone < 255)
      & (zone > 100)
    )
  choices = []
  for y, x in find_objects(label(high)[0]):
    width = x.stop - x.start
    height = y.stop - y.start
    if width < 3 * height or not 0.06 * w <= width <= 0.43 * w or not 0.004 * w <= height <= 0.044 * w:
      continue
    if abs(x.start + x.stop - zone.shape[1]) > 0.053 * w:
      continue
    if high[y, x].mean() < 0.73:
      continue
    cut = zone[y, x]
    bounds = np.concatenate((zone[y, max(0, x.start - q) : x.start], zone[y, x.stop : x.stop + q]), axis=1)
    if not bounds.size or np.mean(cut) - np.mean(bounds) < 41:
      continue
    choices.append((width * height, width / w, ((y.start + y.stop) * 0.5 + int(h * 0.13)) / h))
  return list(max(choices)[1:]) if choices else None


def estimate(buf, refs, mode):
  out = rate(buf, refs, 'horizon')
  f = out['features']
  if not f:
    return out
  side = len(f.get('feet', [])) == 2 and f.get('axle', 0) > 2020
  if side and mode == 'bead':
    # The dark rubber around a window is visible through highlights.
    p = area(buf)
    h, w = p.shape
    band = p[int(0.12 * h) : int(0.26 * h)]
    masks = (band < 84) & (band > 9)
    spans = []
    for row in masks:
      x = np.where(row)[0]
      if len(x) > w * 0.07:
        spans.append((x[-1] - x[0] + 1) / w)
    if spans:
      f['glass'] = float(np.median(spans))
  elif not side:
    if not f.get('lamps') or f.get('center'):
      return out
    pos = center(area(buf), mode)
    if pos is None:
      return out
    gap = (sum(a[1] for a in f['lamps']) / len(f['lamps']) - pos[1]) / f['ratio']
    if gap < 0.035:
      return out
    f['center'] = pos
  rows = []
  for i, ref in enumerate(refs):
    part = compare(f, ref[:12])
    if side and mode == 'stand':
      # Two contact centres, each uncertain by one 5 mm pixel. Double
      # the RSS estimate to allow for tread shading and rounded shoulders.
      part['axle'] = loss((f['axle'] - ref[3]) / (10 * 2**0.5))
    elif not side:
      mark = ref[12]
      part['center'] = (
        min(6, loss((gap - mark[1]) / 0.041) + 0.74 * loss((pos[0] - mark[0]) / 0.066)) if mark else 2.5
      )
    rows.append([sum(part.values()), i, part])
  rows.sort()
  best, i, _ = rows[0]
  return dict(index=i if best < 10 and rows[1][0] - best > 0.075 else None, features=f, rank=rows)


if __name__ == '__main__':
  refs, images = json.load(sys.stdin)
  print(json.dumps([estimate(i, refs, sys.argv[1]) for i in images], allow_nan=False))
