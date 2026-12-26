"""Three unnamed designs measured on a single calibrated stand."""

import sys, json
from io import BytesIO
from base64 import b64decode
from PIL import Image
import numpy as np
from scipy.ndimage import find_objects, label


def infer(raw, refs):
  image = np.array(Image.open(BytesIO(b64decode(raw))).convert('L'))
  m = image < 255
  y, x = np.where(m)
  bottom = m[y.max() - 4 : y.max() + 1].any(0)
  feet = [(s.start + s.stop) * 2.5 for (s,) in find_objects(label(bottom)[0]) if s.stop - s.start >= 6]
  height = int(y.max() - y.min() + 1) * 5
  base = track = None
  if len(feet) == 4:
    a, b, c, d = feet
    # The two oblique views are 45 degrees plus or minus one.
    base = (c + d - a - b) / 2**0.5
    track = (b + d - a - c) / 2**0.5
  if len(feet) == 2:
    span = feet[1] - feet[0]
    if span > 2000:
      base = span
    else:
      track = span
  if not (base or track):
    return [None, feet, []]
  scores = []
  for i, (length, width, roof) in enumerate(refs):
    # First reject a chassis outside its axle or tread-width tolerance.
    # The fictional car has no real-world roof height.
    loss = 0
    if base:
      loss += ((base - length) / (46 if track else 26)) ** 2
    if track:
      loss += ((track - width) / (38 if base else 29)) ** 2
    if roof:
      loss += ((height - roof) / 62) ** 2
    scores.append((loss, i))
  scores.sort()
  cost, i = scores[0]
  return [i if cost < 10 and scores[1][0] - cost > 0.5 else None, [base, track, height], scores]


if __name__ == '__main__':
  standards, data = json.load(sys.stdin)
  print(json.dumps([infer(x, standards) for x in data]))
