"""Closed set: infer the camera and the wall from stereo alone."""

import numpy as np
import sys, json
from measure import scan


def describe(pcm):
  x = np.frombuffer(pcm, '<i2').reshape(-1, 2) / 32768.0
  assert len(x) == 144000
  v = scan(x)
  # Discard absolute level, take equal steps per 4 dB of band energy,
  # 1 dB of lateral pressure or 5 dB of side energy.
  return np.array([v['balance'], max(-50, v['width']) / 5, *[b / 4 for b in v['bands'][:-1]]])


def identify(pool, sample):
  distances = {}
  for group, feature in pool:
    d = float(np.linalg.norm(sample - feature))
    distances[group] = min(distances.get(group, float('inf')), d)
  (score, name), (next_best, _) = sorted((d, k) for k, d in distances.items())[:2]
  return dict(
    answer=name if score < 4 and next_best - score > 0.1 else '?',
    error=round(score, 5),
    margin=round(next_best - score, 5),
  )


if __name__ == '__main__':
  # A fixed number of interleaved frames. No filenames or scene metadata.
  source = sys.stdin.buffer
  groups = json.loads(source.readline())
  bank = [(group, describe(source.read(576000))) for group in groups]
  while raw := source.read(576000):
    print(json.dumps(identify(bank, describe(raw))), flush=True)
