"""Measure switch continuity on full rate game audio and a steady reference."""

import gzip, json, sys
import numpy as np
from pathlib import Path
import measure
from measure import digest, canonical

woods = ['down-1926', 'up-2021', 'down-2021', 'up-1926']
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
  forest = root.name == 'woods'
  examples = woods if forest else reviews
  for name in ['mean', 'twin'] if forest else ['mirror', 'granite']:
    out = root / name
    out.mkdir(exist_ok=True)
    for d in ['down', 'up']:
      folder = root / d
      meta = json.loads(gzip.decompress((folder / 'run.json.gz').read_bytes()))
      x, tone = [np.fromfile(folder / (name + ext + '.pcm'), '<f4').reshape(-1, 2) for ext in ['', '-tone']]
      assert len(x) == meta['size']
      stats = evaluate(x, tone, meta['events'])
      if forest:
        # One full 200 Hz cycle per block, excluding the view change itself.
        # Compare the 0.3–1.3 s interval either side of each edge.
        stats['edges'] = {}
        poses = np.asarray(meta['poses'])
        for event in meta['events']:
          if event['k'] not in (1926, 2021):
            continue
          j = event['at'] * 400

          def wobble(y):
            levels = np.sqrt(np.mean(y.reshape(-1, 240, 2) ** 2, axis=1))
            return float(abs(np.diff(levels, axis=0)).max())

          stats['edges'][str(event['k'])] = max(
            wobble(tone[j + 14400 : j + 62400]), wobble(tone[j - 62400 : j - 14400])
          )
        if name == 'mean':
          stats['jump'] = float(abs(np.diff(poses[:, 2])).max())
        else:
          stats['jump'] = max(
            float(abs(np.diff(poses[:, i]))[poses[1:, 4 if i == 11 else 5] > 0].max()) for i in [11, 12, 13]
          )
      report[d + '-' + name] = stats
      for change in meta['events']:
        k = change['k']
        key = d + '-' + str(k)
        if key not in examples:
          continue
        j = change['at'] * 400
        (out / (key + '.pcm')).write_bytes(x[j - 72000 : j + 72000].tobytes())
        (out / (key + '.jpg')).write_bytes((folder / (str(k) + '.jpg')).read_bytes())
        (out / (key + '.json')).write_bytes(canonical(change))
    measure.examples = examples
    measure.render(out)
  (root / 'switches.json').write_bytes(canonical(report))


if __name__ == '__main__':
  measure_drive(Path(sys.argv[1]) / ('woods' if '--woods' in sys.argv else 'drive'))
