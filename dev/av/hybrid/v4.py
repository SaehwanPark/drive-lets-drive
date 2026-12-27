"""Two acoustic blueprints. Use the same original control recording and listen blind."""

from pathlib import Path
import gzip, json, sys
import numpy as np
from scipy.signal import butter, sosfilt

sys.path.insert(0, 'dev/av/electric')
from voices import compare


def make(rows, key):
  t = np.arange(16 * 48000) / 48000

  def at(k):
    return np.interp(t * 120, np.arange(len(rows)), rows[:, k])

  def angle(x):
    return (2 * np.pi / 48000) * np.cumsum(x / 60)

  def soften(x):
    return sosfilt(butter(2, 20, fs=48000, output='sos'), x)

  cycle = angle(at(20))
  shaft = angle(at(8))
  rear = soften(at(21) / 529.56)
  charge = soften(at(10) / 360)
  motor = soften(at(23) / 323.62)

  def plane(seed):
    noise = np.random.default_rng(seed).normal(size=len(t))
    air = sosfilt(butter(2, [311, 2033], btype='bandpass', fs=48000, output='sos'), noise)
    if key == 'collector':
      pulse = cycle + 0.037 * air
      low = sum(
        v * np.sin(i * pulse + 0.07 * i * i)
        for i, v in enumerate([0, 0.51, 1, 0.36, 0.34, 0.16, 0.38, 0.16, 0.23, 0.12, 0.11, 0.055, 0.037])
      )
      return (
        (0.037 + 0.081 * rear) * low * (1 + 0.18 * air)
        + (0.011 * motor + 0.023 * charge) * np.sin(shaft * 4)
        + 0.13 * rear * air
      )
    spool = sosfilt(butter(2, [1025, 1820], btype='bandpass', fs=48000, output='sos'), noise)
    texture = (0.052 + 0.072 * rear) * (
      np.sin(2 * cycle) + 0.36 * np.sin(cycle) + 0.26 * np.sin(4 * cycle) + air
    )
    whine = (0.044 * motor + 0.018 * charge) * np.sin(4 * shaft) + 0.048 * charge * np.cos(2 * shaft)
    return texture + whine + 0.12 * spool * at(28)

  return np.stack([plane(102), plane(313)], axis=1)


if __name__ == '__main__':
  folder = Path(sys.argv[1])
  if len(sys.argv) == 2:
    rows = np.array(json.loads(gzip.decompress((folder / 'power/power.json.gz').read_bytes())))
    pair = {k: make(rows, k) for k in ('collector', 'inertia')}
    target = folder / 'principle'
  else:
    target = folder / sys.argv[2]
    pair = {k: np.fromfile(target / (k + '.pcm'), '<f4').reshape(-1, 2).astype(float) for k in sys.argv[3:]}
  compare(target, pair, (2.71, 8.82))
