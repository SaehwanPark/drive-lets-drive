"""Measure switch continuity on full rate game audio and a steady reference."""

import gzip, json, sys
import numpy as np
from pathlib import Path
import measure
from measure import digest, canonical

reviews = ['down-1909', 'up-2044', 'down-2044', 'up-1909']


def evaluate(x, tone, events):
  assert np.isfinite(x).all() and np.isfinite(tone).all() and x.shape == tone.shape
  step = abs(np.diff(x, axis=0)).max(axis=1)
  slope = abs(np.diff(tone, axis=0)).max(axis=1)
  rms = np.sqrt(np.mean(x[4800 : len(x) // 480 * 480].reshape(-1, 480, 2) ** 2, axis=(1, 2)))
  ratios = []
  for e in events:
    j = e['at'] * 400
    area = step[j - 97 : j + 96].max()
    adjacent = max(step[j - 2400 : j - 97].max(), step[j + 96 : j + 2400].max())
    ratios.append(float(area / adjacent))
  return dict(
    peak=float(abs(x).max()),
    minRMS=float(rms.min()),
    step=float(step.max()),
    toneStep=float(slope.max()),
    ratios=ratios,
    raw=digest(x.tobytes()),
    tone=digest(tone.tobytes()),
  )


def measure_drive(root):
  report = {}
  for name in ['mirror', 'granite']:
    out = root / name
    out.mkdir(exist_ok=True)
    for d in ['down', 'up']:
      folder = root / d
      meta = json.loads(gzip.decompress((folder / 'run.json.gz').read_bytes()))
      x, tone = [np.fromfile(folder / (name + ext + '.pcm'), '<f4').reshape(-1, 2) for ext in ['', '-tone']]
      assert len(x) == meta['size']
      stats = evaluate(x, tone, meta['events'])
      report[d + '-' + name] = stats
      for change in meta['events']:
        k = change['k']
        key = d + '-' + str(k)
        if key not in reviews:
          continue
        j = change['at'] * 400
        (out / (key + '.pcm')).write_bytes(x[j - 72000 : j + 72000].tobytes())
        (out / (key + '.jpg')).write_bytes((folder / (str(k) + '.jpg')).read_bytes())
        (out / (key + '.json')).write_bytes(canonical(change))
    measure.examples = reviews
    measure.render(out)
  (root / 'switches.json').write_bytes(canonical(report))


if __name__ == '__main__':
  measure_drive(Path(sys.argv[1]) / 'drive')
