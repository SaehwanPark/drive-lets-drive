import sys, json
from pathlib import Path
import numpy as np


def jump(path, at):
  data = np.fromfile(path, '<f4').reshape(-1, 2).mean(axis=1)
  region = data[round((at - 0.12) * 48000) : round((at + 0.25) * 48000)]
  curve = np.sqrt(np.mean(region.reshape(-1, 480) ** 2, axis=1))
  gain = 20 * np.log10(curve)
  assert np.isfinite(gain).all()
  return [
    round(float(n), 4)
    for n in [gain.min(), gain.max(), abs(np.diff(gain)).max(), np.max(abs(np.diff(region)))]
  ]


def report(root, order):
  data = {}
  for p in order:
    data[p] = {car: jump(root / p / f'{car}.pcm', t) for car, t in [('r32', 2.8), ('nsx', 5.28)]}
  refs = json.loads((root / 'comparison.json').read_text())
  print([[data[order[index]][car] for index in refs[i]['xy']] for i, car in enumerate(['r32', 'nsx'])])
  (root / 'join.json').write_text(json.dumps(data))


if __name__ == '__main__':
  report(Path(sys.argv[1]), sys.argv[2:])
