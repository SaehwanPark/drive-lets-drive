# Compare independent hypotheses for ambiguous spacing near the stop strip.
import sys, json
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d

sys.path.insert(0, str(Path(__file__).resolve().parent))
from photometry import rate as initial, bands, horizontal
from search import compare, loss


def rate(buf, standards, mode):
  result = initial(buf, standards, 'horizontal')
  f = result['features']
  if not f.get('center') or 'lamps' not in f:
    return result
  width, y = f['center']

  def spacing(regions):
    return (sum(r[1] for r in regions) / len(regions) - y) / f['ratio'] if regions else 0

  if spacing(f['lamps']) > 0.035:
    return result

  def lower(image, valid):
    h, w = image.shape
    yy, xx = np.indices(image.shape)
    gate = valid & (yy > h * y + w * 0.035) & (yy < h * 0.717) & (abs(xx / w - 0.5) > 0.129)
    energy = gaussian_filter1d(
      np.where(gate, image.astype(float) - 103, 0).clip(min=0).sum(axis=1), h * 0.013
    )
    center = int(energy.argmax())
    return gate & (abs(yy - center) < h * 0.041) & (image > 108)

  candidates = bands(buf, {'horizon': horizontal, 'lower': lower}[mode])
  gap = spacing(candidates)
  if gap <= 0.035:
    return result
  f['lamps'] = candidates
  rank = []
  for i, ref in enumerate(standards):
    detail = compare(f, ref[:12])
    mark = ref[12]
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
