import json, sys
from pathlib import Path
import numpy as np
import pyloudnorm as pyln

M = pyln.Meter(48000)


def levels(path, otherRun='reserve'):
  data = json.loads((path / 'measure.json').read_text())
  raw = [v['originalLUFS'] for i in ['r32', 'nsx'] for v in data[i]['clips'].values()]
  other = [np.fromfile(path / (i + '-' + otherRun + '.pcm'), '<f4').reshape(-1, 2) for i in ['r32', 'nsx']]
  fixed = np.fromfile(path / 'fixed.pcm', '<f4')
  return np.array(
    raw + [M.integrated_loudness(x) for x in [*other, fixed[48000:192000], fixed[240000:288000]]]
  )


if __name__ == '__main__':
  root = Path(sys.argv[1])
  newer = '--map' in sys.argv
  test = 'check' if newer else 'reserve'
  base = levels(root / ('reference/running' if newer else 'integration/running'), test)
  folder = root / ('mapping' if newer else 'balance')
  rows = json.loads((folder / 'comparison.json').read_text())
  gaps = [
    (levels(folder / name, test) - base).round(4).tolist()
    for name in (['plate', 'map'] if newer else ['fixed', 'taper'])
  ]
  print([gaps[i] for i in rows[0]['xy']])
  (folder / 'gap.json').write_text(json.dumps(gaps))
