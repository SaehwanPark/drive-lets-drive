"""Anonymous physical search for paired pulses. The input contains raw PCM,
the set of possible sweeps and a shuffled list of physical specifications."""

from pathlib import Path
import sys, json, base64
import numpy as np
from scipy.signal import butter, sosfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from search import extract, distance, schedule, RATE, T, db, EPS


# Sweep selection is internal. There is no telemetry or fixture index for
# the current sample. Re-estimate the fundamental independently of the score.
def pressure(raw, fixtures, cylinders):
  x = np.frombuffer(base64.b64decode(raw), '<i2').astype(float).reshape(-1, 2).mean(axis=1) / 32768
  width = int(RATE * 0.24)
  windows = np.array([x[round(t * RATE) - width // 2 : round(t * RATE) + width // 2] for t in T])
  spec = abs(np.fft.rfft(windows * np.hanning(width), n=RATE, axis=1)) ** 2

  def peaks(freq):
    band = np.arange(-1, 1.001, 0.125) * np.maximum(freq * 0.032, 3.0)[:, None]
    f = np.maximum(np.rint(freq[:, None] + band).astype(int), 1)
    return np.take_along_axis(spec, f, axis=1).max(axis=1)

  first = spec[:, 24:480].max(axis=1)
  estimates = [schedule(f) * cylinders / 120 for f in fixtures]
  f = max(estimates, key=lambda s: np.median(db(peaks(s) / np.maximum(first, EPS))))
  return x, f, peaks


def sidebands(x, f, peaks):
  # The flanking pair is displaced by one two-revolution cycle. At
  # low revs it approaches the skirts of the window. Do not count one
  # coincident resonance on its own as a strong pair.
  ref = np.maximum(peaks(f), EPS)
  a, b = [db(peaks(f * r) / ref) for r in (0.75, 1.25)]
  return float(np.median((a + b) / 2))


def imbalance(x, f, peaks):
  # One revolution swaps banks. A difference over this lag, corrected
  # for decorrelation after TWO rotations, discounts broadband noise.
  low = sosfilt(butter(4, 460, fs=RATE, output='sos'), x)
  s = []
  for t, hz in zip(T, f, strict=True):
    n = int(RATE * t)
    shift = round(RATE * 2 / hz)
    segment = low[n - 3600 : n + 3600]
    y = segment[shift:-shift]
    energy = np.mean(y * y)
    odd = np.mean((segment[: -2 * shift] - y) ** 2)
    diff = np.mean((segment[2 * shift :] - segment[: -2 * shift]) ** 2)
    s.append(db(max(EPS, odd - 0.5 * diff) / max(energy * 8, EPS)))
  return float(np.median(s))


def loss(a, physical):
  cylinders, cc, layout, pos, boost, rpm, collector = physical
  score = distance(a, physical[:-1])
  if cylinders != 4 or a['cylinders'] != 4:
    return score
  # With one group delayed, first-order pressure at each side of the
  # firing peak is proportional to relative path / firing period. Take a
  # wide range for phase, part load, crossover and cabin attenuation.
  typical = {'unequal': 0.20, 'separate': 0.074, 'common': 0.044, 'equal': 0.044}[collector]
  centre = 20 * np.log10(typical)
  return score + ((a['pair'] - centre) / 6) ** 2


def classify(raw, fixtures, standards, measure):
  a = extract(raw, fixtures)
  if a is None:
    return [None, [], {}]
  if a['cylinders'] == 4:
    a['pair'] = measure(*pressure(raw, fixtures, a['cylinders']))
  found = sorted((round(float(loss(a, s)), 5), i) for i, s in enumerate(standards))
  low, choice = found[0]
  if low >= 12 or found[1][0] - low < 0.04:
    choice = None
  return [choice, found[:3], {k: round(float(v), 3) for k, v in a.items()}]


if __name__ == '__main__':
  samples, fixtures, standards = json.load(sys.stdin)
  measure = imbalance if '--lag' in sys.argv else sidebands
  print(json.dumps([classify(v, fixtures, standards, measure) for v in samples], allow_nan=False))
