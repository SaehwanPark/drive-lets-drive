"""Search 18 anonymous physical descriptions. Test breath noise and the
synchronous cooling fan separately. No case index, engine label, RPM
telemetry or emissions from the game engine enter the references.
"""

from pathlib import Path
import json, sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from search import extract, distance, db, EPS, RATE, T
from manifold import pressure, sidebands
from divided import spectrum, loss
from induction import envelope
from throats import flute
from cadence import observe


def fan(x, hz, order):
  # Resolve a narrow line as the car passes by. Derive the local change
  # in speed from the pressure peak before measuring an off-crank order.
  t = (np.arange(1920) - 960) / 12000
  a = x[np.rint(T[:, None] * RATE).astype(int) + np.rint(t * RATE).astype(int)]
  a *= np.hanning(len(t))
  phase = -2j * np.pi * (hz[:, None] * t + 0.5 * np.gradient(hz, T)[:, None] * t * t)

  def peak(r):
    return abs(np.sum(a * np.exp(phase * r), axis=1)) ** 2

  sweep = np.arange(0.953, 1.048, 0.003)
  fundamental = np.array([peak(r) for r in sweep])
  shift = sweep[fundamental.argmax(axis=0)][:, None]

  def track(q):
    return np.max([peak(shift * q * (1 + delta)) for delta in (-0.004, 0, 0.004)], axis=0)

  level = track(order)
  sides = np.median([track(order + q) for q in [-0.72, -0.28, 0.31, 0.77]], axis=0)
  contrast = db(level / np.maximum(sides, EPS))
  gain = db(level / np.maximum(fundamental.max(axis=0), EPS))
  return float(np.median(contrast)), float(np.median(gain))


def four(a, spec, breath):
  n, cc, layout, pos, feed, rpm, pipe, train, _ = spec
  value = loss(a, spec[:7])
  if n != 4:
    return value
  turbo = feed != 'air'
  if breath:
    # Estimate the increase in turbulent sound from a similarly sized
    # runner at peak flow. This is a broad dipole model, not an SPL claim.
    # Larger chambers have a lower mechanical spectrum. A turbine masks
    # the abrupt valve event. Compare ratios, not the master gain.
    octave = 60 * np.log10(rpm / 6500)
    bore = 10 * np.log10((cc / n) / 400)
    expected = -21 + octave - bore - (3 if turbo else 0)
    value += ((a['air'] - expected) / 5) ** 2
    value += ((a['crest'] - expected - 3) / 7) ** 2
    # A short direct runner exposes impacts. Weak envelope coherence
    # alone cannot establish boost.
    if train == 'fixed':
      value += ((a['modulation'] + 6) / 6) ** 2
    elif train == 'lift':
      value += ((a['modulation'] + 10) / 9) ** 2
  else:
    # Alternative: search for a coasting shaft above engine orders and
    # judge opening/closing from the phase coherence in the 2-5 kHz band.
    value += ((a['flute'] - (17 if turbo else 8)) / 7) ** 2
    fraction = {'fixed': 0.5, 'lift': 1 / 3, 'phase': 0.25}.get(train, 1 / 6)
    value += ((a['modulation'] - 20 * np.log10(fraction)) / 6) ** 2
  return value


def identify(raw, fixtures, refs, breath):
  a = extract(raw, fixtures)
  if not a:
    return [None, [], {}]
  if a['cylinders'] == 4:
    x, hz, peaks = pressure(raw, fixtures, 4)
    a.update(rotation=spectrum(x, hz, peaks), pair=sidebands(x, hz, peaks), modulation=envelope(x, hz))
    if not breath:
      a['flute'] = flute(x, hz)
    scores = [four(a, s, breath) for s in refs]
  else:
    # Shaft speed and number of vanes are from the air-cooled reference.
    # A free turbine is not expected to follow 12 x 1.6 crank order.
    x, hz, _ = pressure(raw, fixtures, 6)
    contrast, level = fan(x, hz, 12 * 1.6 / 3)
    baseline = observe(raw, fixtures, refs, False)
    if contrast < 6 or level < -38:
      baseline[2].update(fan=round(contrast, 2), bladeLevel=round(level, 2))
      return baseline
    a.update(fan=contrast, bladeLevel=level)
    scores = [distance(a, s[:6]) + (0 if s[4] == 'fan' else min(10, (contrast / 4) ** 2)) for s in refs]
  ranks = sorted((round(float(v), 5), i) for i, v in enumerate(scores))
  cost, i = ranks[0]
  return [
    i if cost < 12 and ranks[1][0] - cost >= 0.04 else None,
    ranks[:3],
    {k: round(float(v), 3) for k, v in a.items()},
  ]


if __name__ == '__main__':
  samples, fixtures, refs = json.load(sys.stdin)
  print(json.dumps([identify(r, fixtures, refs, '--breath' in sys.argv) for r in samples], allow_nan=False))
