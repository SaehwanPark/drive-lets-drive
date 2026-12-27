"""Separate loudness-matched studies on one unedited power trace."""

from pathlib import Path
import json, gzip, sys
import numpy as np
from scipy.signal import butter, sosfilt

sys.path.insert(0, 'dev/av/electric')
from voices import compare


def sound(rows, kind):
  t = np.arange(16 * 48000) / 48000

  def column(k):
    return np.interp(t * 120, np.arange(len(rows)), rows[:, k])

  def phase(hz):
    return (2 * np.pi / 48000) * np.cumsum(hz)

  def bend(x, f):
    return sosfilt(butter(2, f, fs=48000, output='sos'), x)

  crank = phase(column(20) / 60)
  load = bend(column(21) / 422, 35)

  def channel(seed):
    rng = np.random.default_rng(seed)
    air = rng.normal(size=t.size)
    if kind == 'pipes':
      vibration = crank + 0.013 * bend(air, 837)
      exhaust = sum(
        f * np.sin(1.5 * i * vibration + 0.19 * i * i)
        for i, f in enumerate([0, 0.48, 1, 0.18, 0.39, 0.114, 0.25, 0.27, 0.08, 0.097, 0.15])
      )
      shell = sosfilt(butter(2, [119, 853], btype='bandpass', fs=48000, output='sos'), air)
      return (0.043 + 0.078 * load) * exhaust * (1 + 0.32 * shell) + 0.13 * shell * (0.15 + load)
    spin = phase(column(8) / 60)
    front = bend(column(23) / 240 + column(10) / 295, 11)
    turbine = phase(540 + 1070 * column(28) + column(25) * 7)
    intake = sosfilt(butter(2, [379, 2180], btype='bandpass', fs=48000, output='sos'), air)
    rear = (0.045 + 0.081 * load) * (
      np.sin(3 * crank) + 0.21 * np.cos(crank * 6) + 0.3 * np.sin(1.5 * crank) + 1.2 * intake
    )
    return (
      rear
      + front * (0.072 * np.sin(2 * spin) + 0.019 * np.sin(6 * spin))
      + 0.039 * column(28) * np.sin(turbine)
    )

  return np.stack([channel(101), channel(197)], axis=1)


if __name__ == '__main__':
  root = Path(sys.argv[1])
  trace = np.array(json.loads(gzip.decompress((root / 'power/power.json.gz').read_bytes())))
  if len(sys.argv) == 2:
    compare(root / 'principle', {k: sound(trace, k) for k in ['pipes', 'transfer']})
  else:
    folder = root / sys.argv[2]
    compare(
      folder,
      {k: np.fromfile(folder / (k + '.pcm'), '<f4').reshape(-1, 2).astype(float) for k in sys.argv[3:]},
    )
