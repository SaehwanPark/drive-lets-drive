"""Resolve a wheel order next to a crank harmonic on a driven roller.
Both hypotheses use only mixed PCM, common sweeps and physical candidates.
"""

from pathlib import Path
import sys, json
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from search import extract, schedule, T, EPS, RATE, db
from manifold import pressure, sidebands
from divided import spectrum, loss


def compare_orders(x, f, fixtures, cycles, drive, octave):
  sweep = min(fixtures, key=lambda row: np.linalg.norm(schedule(row) * cycles / 120 - f))
  wheel = schedule(sweep)
  if sweep[0] == 'shift':
    _, a, b, *_ = sweep
    wheel = np.where(T < 1.45, a + (b - a) * T / 1.45, b + 540 * (T - 1.45))
  # Remove the sweep before resolving the two nearby tones. Estimate
  # small speed deviations from the strongest firing pulse in each block.
  t = (np.arange(2400) - 1200) / 8000
  at = np.rint(T[:, None] * RATE).astype(int) + np.rint(t * RATE).astype(int)
  frames = x[at]
  window = np.hanning(len(t))
  window /= window.sum()

  def turn(hz):
    return 2j * np.pi * (hz[:, None] * t + 0.5 * np.gradient(hz, T)[:, None] * t**2)

  crank = turn(f)

  def energy(angle):
    return abs(np.sum(frames * window * np.exp(-angle), axis=1)) ** 2

  offsets = np.arange(-0.04, 0.041, 0.002)
  fine = np.array([energy(crank * (1 + d)) for d in offsets])
  fix = 1 + offsets[fine.argmax(axis=0)]
  ref = np.maximum(fine.max(axis=0), EPS)
  reduction, radius, order = drive
  freq = wheel * 0.0039 * reduction * order / (2 * np.pi * radius)
  phase = turn(freq) * fix[:, None]
  if octave:
    # The octave doubles the separation from the nearest integer order.
    level = db(energy(phase * 2) / ref)
    contrast = db(2 * energy(phase * 2) / np.maximum(EPS, energy(phase * 1.89) + energy(phase * 2.11)))
    return level, contrast
  # Project out the nearest firing harmonic. A wide stationary Fourier
  # band alone counts the third harmonic as an electrically driven axle.
  near = np.rint(freq / f)
  carrier = np.exp(crank * (near * fix)[:, None])
  signal = frames - np.sum(frames * window * carrier.conj(), axis=1)[:, None] * carrier

  def power(theta):
    return abs(np.sum(signal * window * np.exp(-theta), axis=1)) ** 2

  level = db(power(phase) / ref)
  opposite = crank * (2 * near * fix)[:, None] - phase
  contrast = db(power(phase) / np.maximum(power(opposite), EPS))
  return level, contrast


def identify(raw, fixtures, physical, octave=False):
  a = extract(raw, fixtures)
  if a is None:
    return [None, [], {}]
  n = a['cylinders']
  x, f, peaks = pressure(raw, fixtures, n)
  a.update(rotation=spectrum(x, f, peaks), pair=sidebands(x, f, peaks))

  def compare(p):
    error = loss(a, p[:7])
    if p[0] != n or not p[-1]:
      return error
    level, contrast = compare_orders(x, f, fixtures, n, p[-3:], octave)
    merit = np.median(np.minimum(level + (36 if octave else 31), contrast - 4))
    a.update(frontDb=np.median(level), contrast=np.median(contrast), merit=merit)
    return 0.24 * error + 1.3 + np.clip(-merit, 0, 10)

  ranks = [(compare(p), i) for i, p in enumerate(physical)]
  ranked = sorted(
    (
      round(
        float(s + (np.clip(a['merit'], 0, 8) if physical[i][0] == n and not physical[i][-1] else 0)), 5
      ),
      i,
    )
    for s, i in ranks
  )
  low, c = ranked[0]
  if low >= 12 or ranked[1][0] - low < 0.04:
    c = None
  return [c, ranked[:3], {k: round(float(v), 3) for k, v in a.items()}]


if __name__ == '__main__':
  samples, fixtures, standards = json.load(sys.stdin)
  print(
    json.dumps([identify(x, fixtures, standards, '--octave' in sys.argv) for x in samples], allow_nan=False)
  )
