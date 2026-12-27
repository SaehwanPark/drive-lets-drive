"""Distinguish electric propulsion from a four-stroke with electrical assist.
Only anonymous PCM and the common catalogue enter the judge.
"""

from pathlib import Path
import base64, sys, json
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from search import RATE, EPS, windows, db, classify


def listen(raw, method):
  stereo = np.frombuffer(base64.b64decode(raw), '<i2').reshape(-1, 2).astype(float) / 32768
  mono = stereo.mean(axis=1)
  signal = windows(mono)
  p = abs(np.fft.rfft(signal * np.hanning(signal.shape[1]), axis=1)) ** 2
  hz = np.fft.rfftfreq(signal.shape[1], 1 / RATE)
  power = float(np.mean(mono * mono))
  if power < 1e-8:
    return False, {'silent': 1}
  if method == 'floor':
    # An electrical order sits above tyre roar. Four-stroke exhaust gaps
    # leave a much deeper valley between the first and second order.
    low = p[:, (hz > 48) & (hz < 900)]
    broadband = p[:, (hz > 1000) & (hz < 2000)]
    ratio = float(np.median(db(np.mean(broadband, axis=1) / np.maximum(low.max(axis=1), EPS))))
    depth = float(np.median(db(np.percentile(low, 30, axis=1) / np.maximum(low.max(axis=1), EPS))))
    return -40 < depth < -10 and ratio > -41, dict(depth=depth, ratio=ratio)
  if method == 'ridge':
    # Follow each narrow upper line through a noisy spectrogram. Compare
    # against adjacent bands per ear, rather than picking the loudest bin.
    # Fixed carrier with sidebands must coexist with broadband rolling noise.
    h = windows(stereo)
    q = abs(np.fft.rfft(h * np.hanning(h.shape[1])[None, :, None], axis=1)) ** 2
    q = q.sum(axis=2)
    band = q[:, (hz > 2350) & (hz < 7400)]
    from scipy.ndimage import median_filter, maximum_filter1d

    prominence = db(band / np.maximum(median_filter(band, size=(1, 37)), EPS))
    valid = (prominence > 14) & (band > q.max(axis=1)[:, None] * 1e-5)
    # Allow slip, switching spread and the change of Doppler at a pass.
    support = maximum_filter1d(valid.astype(float), size=31, axis=1).mean(axis=0)
    stability = float(np.max(support))
    lower = q[:, (hz > 56) & (hz < 1300)]
    valley = float(np.median(db(np.mean(lower, axis=1) / np.maximum(np.median(lower, axis=1), EPS))))
    return stability > 0.46 and 1.4 < valley < 18, dict(stability=stability, valley=valley)
  if method == 'orders':
    # Shaft energy at the second and fourth electrical harmonics,
    # against an audible mechanical floor below the carrier.
    band = np.flatnonzero((hz >= 60) & (hz <= 1550))
    principal = p[:, band].argmax(axis=1) + band[0]

    def partial(r):
      bins = (principal[:, None] * r + np.arange(-2, 3)).round().astype(int)
      return np.take_along_axis(p, bins, axis=1).max(axis=1)

    first = partial(1)
    second = db(partial(2) / np.maximum(first, EPS))
    sub = db(partial(0.5) / np.maximum(first, EPS))
    harmonic = float(np.median(second))
    minor = float(np.median(sub))
    return -18 < harmonic < -1 and minor < -9, dict(harmonic=harmonic, minor=minor)
  # A switched drive has an audible narrow upper carrier which persists
  # through changes of load. Look for a line over a broad audible interval,
  # independent of any exact controller frequency or rotational order.
  band = np.flatnonzero((hz > 2350) & (hz < 7400))
  top = p[:, band]
  peaks = top.max(axis=1)
  contrast = db(peaks / np.maximum(EPS, np.median(top, axis=1)))
  power = db(peaks / np.maximum(EPS, p.max(axis=1)))
  usable = (contrast > 14) & (power > -46)
  centers = hz[top.argmax(axis=1) + band[0]]
  center = np.median(centers)
  stable = float(np.mean(usable & (abs(centers - center) < center * 0.072)))
  spread = float(np.median(contrast))
  low = p[:, (hz > 60) & (hz < 960)]
  line = float(np.median(db(low.max(axis=1) / np.maximum(EPS, np.median(low, axis=1)))))
  return stable > 0.6 and spread > 14 and 9 < line < 38, dict(stable=stable, contrast=spread, line=line)


def assess(raw, fixtures, refs, method):
  electric, reading = listen(raw, method)
  # Retain the independent combustion order search for all other engines.
  choice, near, metrics = classify(raw, fixtures, [s[:6] for s in refs])
  ev = next(i for i, s in enumerate(refs) if s[0] == 0)
  metrics.update({k: round(m, 4) for k, m in reading.items()})
  if electric:
    return [ev, [[0, ev]] + [[1 + d, i] for d, i in near if i != ev][:2], metrics]
  return [choice if choice != ev else None, [[d, i] for d, i in near if i != ev], metrics]


if __name__ == '__main__':
  audio, fixtures, refs = json.load(sys.stdin)
  print(
    json.dumps(
      [
        assess(
          v,
          fixtures,
          refs,
          next((k for k in ['orders', 'carrier', 'floor'] if '--' + k in sys.argv), 'ridge'),
        )
        for v in audio
      ],
      allow_nan=False,
    )
  )
