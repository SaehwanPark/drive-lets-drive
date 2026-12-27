"""Preserve synchronized stem measurements from the design take, not a second drive."""

from pathlib import Path
import gzip, json, sys
from shutil import copyfile
import numpy as np

sys.path.insert(0, 'dev/av/electric')
from proof import digest, take


def changes(root, path, order):
  telemetry = np.array(json.loads(gzip.decompress((root / 'power/power.json.gz').read_bytes())))
  raw = np.fromfile(path, '<f4').reshape(-1, 2).astype(float)
  shifts = (
    np.where((np.diff(telemetry[:, 7]) > 0) & (telemetry[1:, 1] > 0.7) & (telemetry[1:, 3] > 30))[0] + 1
  )
  rows = []
  for i in shifts:
    row = telemetry[i]
    blocks = []
    assert row[23] > 0
    for dt in [-12, 0, 12]:
      index = i + 1 + dt
      start = 400 * index - 1200
      sample = raw[start : start + 2400]
      peaks = np.argmax(
        abs(np.fft.rfft(sample * np.hanning(len(sample))[:, None], n=48000, axis=0)), axis=0
      )
      rms = np.sqrt((sample**2).mean(axis=0))
      predicted = order * telemetry[index - 1, 8] / 60
      assert rms[0] > 0.001 and abs(peaks[0] - predicted) < 0.055 * predicted, (index, peaks, predicted)
      blocks.append(
        dict(
          offsetMs=round(dt / 120 * 1000),
          rms=rms.tolist(),
          peak=abs(sample).max(axis=0).tolist(),
          hz=peaks.tolist(),
          expectedHz=predicted,
        )
      )
    rows.append(dict(tick=int(row[0]), gear=int(row[7]), power=row[21:24].tolist(), windows=blocks))
  assert rows
  return rows


def save(root, out, stem, order):
  out.mkdir(parents=True, exist_ok=True)
  paths = [root / 'power/power.json.gz']
  for folder in ('principle', 'instrument', 'detail', 'ear', 'inside', 'bank', 'diagnose'):
    paths.extend(path for path in (root / folder).rglob('*') if path.suffix in ('.wav', '.json'))
  for path in paths:
    dest = out / path.relative_to(root)
    dest.parent.mkdir(parents=True, exist_ok=True)
    copyfile(path, dest)
  report = {}
  for name in ('before', 'after', 'stems'):
    path = root / ('power/' + name + '.pcm' if name != 'stems' else stem + '-stems.pcm')
    if name == 'stems':
      report['shifts'] = changes(root, path, int(order))
    _, report[name] = take(path, out / (name + '.ogg'))
  (out / 'mix.json').write_text(json.dumps(report) + '\n')
  (out / 'hashes.json').write_text(
    json.dumps(
      {
        str(path.relative_to(out)): digest(path)
        for path in sorted(out.rglob('*'))
        if path.is_file() and path != out / 'hashes.json'
      },
      indent=2,
    )
    + '\n'
  )
  print([(x['tick'], x['windows'][1]['hz']) for x in report['shifts']])


if __name__ == '__main__':
  save(Path(sys.argv[1]), Path(sys.argv[2]), *sys.argv[3:])
