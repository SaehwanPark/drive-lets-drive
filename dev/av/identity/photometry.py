"""Find a paired brake lens masked by a broad, bright reflection.
Only input pixels and numeric profiles enter this process."""

from pathlib import Path
from io import BytesIO
from base64 import b64decode
import sys
import json
import numpy as np
from scipy.ndimage import grey_opening, gaussian_filter
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from perspective import rate as spacing
from search import features, compare, loss
from lenses import paired


def relief(image, valid):
  # An exposed LED row is narrower than its vertical surroundings.
  a = gaussian_filter(np.where(valid, image, 0).astype(float), 0.67)
  sill = grey_opening(a, size=(max(5, round(a.shape[0] * 0.144)), 1))
  return (a - sill > 34) & (a > 99) & valid


def levels(image, valid):
  # Two independent populations across the outer portions of the lamp bay.
  h, w = image.shape
  y, x = np.indices(image.shape)
  sample = valid & (y > h * 0.48) & (y < h * 0.72) & (abs(x / w - 0.5) > 0.13)
  n = np.bincount(image[sample], minlength=256).astype(float)
  mass = n.cumsum()
  moment = (n * np.arange(256)).cumsum()
  variance = (moment[-1] * mass - moment * mass[-1]) ** 2 / np.maximum(1, mass * (mass[-1] - mass))
  level = int(variance.argmax())
  return valid & (image > max(99, level))


def polarity(image, valid):
  from scipy.ndimage import minimum_filter1d

  h, w = image.shape
  k = max(6, round(h * 0.087))
  a = gaussian_filter(np.where(valid, image, 255).astype(float), 0.58)
  above = minimum_filter1d(a, k, axis=0, origin=(k - 1) // 2)
  below = minimum_filter1d(a, k, axis=0, origin=-((k - 1) // 2))
  return valid & (a > 100) & (a - above > 46) & (a - below > 33)


def gutter(image, valid):
  from scipy.ndimage import maximum_filter1d, uniform_filter1d

  a = uniform_filter1d(image.astype(float), 3, axis=1)
  k = max(5, round(image.shape[0] * 0.078))
  rim = (a < 58) & valid
  follows = maximum_filter1d(rim, k, axis=0, origin=(k - 1) // 2)
  return follows & (a > 109) & valid


def horizontal(image, valid):
  from scipy.ndimage import gaussian_filter1d

  h, w = image.shape
  ridge = polarity(image, valid)
  yy, xx = np.indices(image.shape)
  use = (yy < h * 0.717) & (yy > h * 0.482) & (abs(xx / w - 0.5) > 0.129)
  support = gaussian_filter1d(np.sum(ridge & use, axis=1).astype(float), h * 0.021)
  center = int(support.argmax())
  return ridge & (abs(yy - center) < h * 0.046)


def step_edge(image, valid):
  from scipy.ndimage import uniform_filter1d, binary_dilation

  h, w = image.shape
  a = uniform_filter1d(image.astype(float), 3, axis=1)
  bottom = np.roll(a, 1, axis=0)
  starts = (a - bottom > 39) & (bottom < 74) & (a > 103) & valid
  line = uniform_filter1d(starts.astype(float), 5, axis=1) > 0.395
  cover = binary_dilation(
    line, structure=np.ones((3, 3)), iterations=max(2, round(h * 0.063)), mask=valid & (a > 104)
  )
  return cover & (a > 104)


def bands(buf, method):
  p = np.asarray(Image.open(BytesIO(b64decode(buf))).convert('L'))
  y, x = np.where(p < 255)
  p = p[y.min() : y.max() + 1, x.min() : x.max() + 1]
  mask = method(p, p < 255)
  sides = iter([mask, mask[:, ::-1]])

  def split(window):
    return paired(next(sides)[:, : window.shape[1]])

  return features(buf, split)['lamps']


def rate(buf, standards, mode):
  answer = spacing(buf, standards, 'spacing')
  f = answer['features']
  if 'lamps' not in f or f['lamps'] or not f.get('center'):
    return answer
  f['lamps'] = bands(
    buf,
    {
      'relief': relief,
      'levels': levels,
      'gutter': gutter,
      'polarity': polarity,
      'horizontal': horizontal,
      'step': step_edge,
    }[mode],
  )
  if not f['lamps']:
    return answer
  # Same widths, vertical spacing, confidence and rejection criteria as
  # the locked spacing search. The new observation only fills an empty pair.
  width, y = f['center']
  gap = (sum(r[1] for r in f['lamps']) / len(f['lamps']) - y) / f['ratio']
  rank = []
  for i, reference in enumerate(standards):
    detail = compare(f, reference[:12])
    mark = reference[12]
    if gap > 0.035:
      detail['center'] = (
        min(6, loss((gap - mark[1]) / 0.041) + 0.74 * loss((width - mark[0]) / 0.066)) if mark else 2.5
      )
    rank.append([sum(detail.values()), i, detail])
  rank.sort()
  cost, i, _ = rank[0]
  return dict(index=i if cost < 10 and rank[1][0] - cost > 0.075 else None, features=f, rank=rank)


if __name__ == '__main__':
  refs, images = json.load(sys.stdin)
  print(json.dumps([rate(i, refs, sys.argv[1]) for i in images], allow_nan=False))
