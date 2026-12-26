from pathlib import Path
import json, sys
import numpy as np
from scipy.signal import butter, sosfilt

rate = 48000


def db(x):
  return round(float(10 * np.log10(max(1e-12, np.mean(x**2)))), 3)


def orders(x):
  sp = np.abs(np.fft.rfft((x - x.mean()) * np.hanning(len(x)))) ** 2
  return dict(
    main=round(np.argmax(sp) * rate / len(x), 3),
    level=db(x),
    ratios=[
      round(
        float(10 * np.log10(max(1e-10, sp[round(f * len(x) / rate)] / sp[round(200 * len(x) / rate)]))), 2
      )
      for f in (100, 300, 400, 600)
    ],
  )


def held(path):
  raw = np.fromfile(path, '<f4').astype(float)
  assert len(raw) == rate * 8 and abs(raw).max() < 1 and np.isfinite(raw).all()
  upper = sosfilt(butter(4, [1500, 7500], btype='bandpass', fs=rate, output='sos'), raw)
  samples = [
    db(upper[round(s * rate) : round((s + 0.05) * rate)]) for s in [3.9, 4, 4.05, 4.15, 4.6, 6, 6.2]
  ]
  return dict(
    full=orders(raw[2 * rate : 4 * rate]),
    drag=orders(raw[5 * rate : 6 * rate]),
    upper=samples,
    release=round(samples[1] - samples[4], 3),
    peak=round(float(abs(raw).max()), 4),
  )


if __name__ == '__main__':
  root = Path(sys.argv[1])
  rows = json.loads((root / 'comparison.json').read_text())
  for i, name in enumerate(sys.argv[2:]):
    data = [held(root / name / f) for f in ['fixed.pcm', 'v.pcm']]
    (root / name / 'bands.json').write_text(json.dumps(data, indent=2))
    for j, row in enumerate(data):
      print(j, 'XY'[rows[j]['xy'].index(i)], row['full'], row['drag']['level'], row['upper'])
