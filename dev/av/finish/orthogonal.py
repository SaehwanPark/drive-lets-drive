"""Recover wheelbase and track on the calibrated stand without a pose label."""

import json, sys, math
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from axles import infer


def classify(image, refs, mode):
  _, measure, ranking = infer(image, refs)
  if not ranking:
    return None, measure, []
  a, b, h = measure
  rows = []
  for i, (length, track, roof) in enumerate(refs):
    if a and b:
      # Convert the nominal 45-degree estimate back into screen distances.
      x, y = a / math.sqrt(2), b / math.sqrt(2)
      if mode == 'angle':

        def cost(theta):
          return ((x - length * math.sin(theta)) / 7.1) ** 2 + ((y - track * math.cos(theta)) / 7.1) ** 2

        value = min(cost(math.radians(44 + 0.02 * k)) for k in range(101))
      else:
        # Norm of the projected spans for two perpendicular baselines.
        sigma = 2 * math.hypot(x * 7.1 / length**2, y * 7.1 / track**2)
        value = (((x / length) ** 2 + (y / track) ** 2 - 1) / sigma) ** 2
    else:
      value = ((a - length) / 7.1) ** 2 if a else ((b - track) / 7.1) ** 2
    if roof:
      # The existing placeholder roof can differ from the catalogue.
      value += ((h - roof) / 62) ** 2
    rows.append([value, i])
  rows.sort()
  cost, idx = rows[0]
  return idx if cost < 10 and rows[1][0] - cost > 0.5 else None, measure, rows


if __name__ == '__main__':
  refs, images = json.load(sys.stdin)
  print(json.dumps([classify(image, refs, sys.argv[1]) for image in images]))
