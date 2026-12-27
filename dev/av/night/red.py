"""Measure brake response on decoded, uncut video. No overlays or telemetry in the crop."""

import gzip, json, subprocess, sys
from pathlib import Path
import numpy as np


def measure(d):
  # Exclude the instrument strip and the two HUD side panels.
  y = 485 if d.name == 'on' else 546
  data = []
  with subprocess.Popen(
    [
      'ffmpeg',
      '-hide_banner',
      '-v',
      'error',
      '-threads',
      '3',
      '-i',
      str(d / 'review.mp4'),
      '-an',
      '-vf',
      f'crop=500:300:470:{y},scale=250:150:flags=area,format=rgb24',
      '-f',
      'rawvideo',
      'pipe:1',
    ],
    stdout=subprocess.PIPE,
  ) as proc:
    for j in range(1440):
      rgb = np.frombuffer(proc.stdout.read(250 * 150 * 3), dtype='uint8').reshape(150, 250, 3)
      r, g, b = rgb.astype(np.int16).transpose((2, 0, 1))
      warm = (r > 200) & (r > g + 70) & (r > b + 82)
      # Traffic is outside the crop. Keep the edges at x=595 and 845
      # to include both of the rear units even while leaning into the bend.
      red = np.maximum(0, r - np.maximum(g, b))
      signal = red * (r > 200)
      data.append(
        [
          int(warm.sum()),
          int(signal.sum()),
          int(np.max(red)),
          int(signal[:, :125].sum()),
          int(signal[:, 125:].sum()),
        ]
      )
    assert not proc.stdout.read() and proc.wait() == 0
  return np.array(data)


if __name__ == '__main__':
  root = Path(sys.argv[1])
  for d in sorted((root / 'ride').glob('*/*')):
    if not (d / 'review.mp4').exists():
      continue
    out = d / 'response.gz'
    x = measure(d)
    if out.exists():
      assert np.array_equal(x, json.loads(gzip.decompress(out.read_bytes())))
    else:
      out.write_bytes(gzip.compress(json.dumps(x.tolist()).encode(), mtime=0))
    flag = np.array(json.loads(gzip.decompress((d / 'frames.json.gz').read_bytes()))['lamps'])[:, 1] > 1
    print(
      d.parent.name,
      d.name,
      int(flag.sum()),
      np.percentile(x[~flag, 0], [5, 50, 95, 100]),
      np.percentile(x[flag, 0], [0, 5, 50, 95]),
      np.percentile(x[~flag, 1], [50, 100]),
      np.percentile(x[flag, 1], [0, 50]),
      flush=True,
    )
