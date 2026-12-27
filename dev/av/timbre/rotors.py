"""Independent crank-order and gas-flow models, given stereo and unordered engine specs."""

import sys, json, base64
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from manifold import pressure, sidebands
from divided import loss, spectrum
from flow import whistle
from induction import envelope
from search import EPS, db, extract, windows, T


def rank(a, s, duct):
  n, cc, layout, _, feed, peak, collector, cam, _ = s
  if n != a['cylinders']:
    return 24
  # Air flow and bank imbalance are correlated. A 6-cylinder with
  # sequential turbines feeds one common pipe at low flow, while a pair
  # of isolated 3-cylinder groups emphasise the intervening half orders.
  speed = 20 * np.log10(peak / 6500)
  shared = collector == 'common'
  turbo = feed in ('parallel', 'sequential', 'single', 'assisted')
  value = loss(dict(a, air=-21, crest=-17, lift=False), s[:7])
  if duct:
    expect = -20 + speed - 10 * np.log10(cc / (450 * n))
    value += ((a['air'] - expect) / 7) ** 2
    value += ((a['whistle'] - (17 - speed if turbo else 10)) / 5) ** 2
    value += ((a['third'] - (-16 + speed - (3 if turbo else 0))) / 6) ** 2
  else:
    # Compare the integer crank order to firing frequency. The ratio is
    # 1/3 for six and 1/2 for four. Use the outer shoulders around the
    # second harmonic as a separate test of collector leakage.
    if n == 6:
      base = 20 * np.log10(0.136 if shared else 0.04)
      value += ((a['shaft'] - base) / 5) ** 2
      value += ((a['shoulder'] - (-27 if shared else -19)) / 7) ** 2
    else:
      spread = -28 + (-5 * speed if turbo else 0) if shared else -20
      value += ((a['shoulder'] - spread) / 5) ** 2
      value += ((a['second'] - (-11 - 2.5 * speed if turbo else -9)) / 7) ** 2
    value += ((a['whistle'] - (17 if turbo else 10)) / 6) ** 2
  if n == 4:
    depth = {'fixed': 0.51, 'phase': 0.25, 'lift': 1 / 3}.get(cam, 0.16)
    value += ((a['modulation'] - 20 * np.log10(depth)) / 7) ** 2
  return value


def observe(raw, fixtures):
  # Differentiate a drive-by from a fixed listener by the symmetric
  # near-field peak. A turning head reverses the interaural difference.
  data = np.frombuffer(base64.b64decode(raw), '<i2').astype(float).reshape(-1, 2) / 32768
  bands = db(np.mean(windows(data) ** 2, axis=1))
  peak = np.median(bands[(T > 1.3) & (T < 1.7)]) - max(
    np.median(bands[T < 0.58]), np.median(bands[T > 2.41])
  )
  spread = np.ptp(np.percentile(bands[:, 1] - bands[:, 0], [10, 90]))
  if peak > 6.0:
    return [f for f in fixtures if f[0] == 'pass']
  if spread > 1.8:
    return [f for f in fixtures if f[4] == 'cockpit']
  return [f for f in fixtures if f[4] == 'chase']


def lateral(raw, fixtures, reversal=False):
  stereo = np.frombuffer(base64.b64decode(raw), '<i2').astype(float).reshape(-1, 2) / 32768
  energy = db(np.mean(windows(stereo) ** 2, axis=1))
  pan = energy[:, 1] - energy[:, 0]
  # Stable sign and a sharp excursion to one side at the closest point.
  fixed = min(abs(pan)) > 0.8 if not reversal else (np.min(pan) > 0.8 or np.max(pan) < -0.8)
  if np.ptp(pan) > 4 and abs(np.median(pan)) > 2 and fixed:
    side = 'left' if np.median(pan) < 0 else 'right'
    return [f for f in fixtures if f[4] == side]
  if np.ptp(pan) > 2:
    return [f for f in fixtures if f[4] == 'cockpit']
  return [f for f in fixtures if f[4] == 'chase']


def measure(raw, fixtures, refs, duct):
  spatial = '--space' in sys.argv
  orbit = '--orbit' in sys.argv
  relief = '--relief' in sys.argv
  bank = '--bank' in sys.argv or orbit or relief
  voiced = '--voice' in sys.argv
  if spatial:
    fixtures = observe(raw, fixtures)
  if bank:
    narrowed = lateral(raw, fixtures, orbit)
    # A large Doppler shift inferred from a head turn can be implausible
    # against the underlying comb. Discard that hypothesis independently.
    if not relief or extract(raw, narrowed)['fit'] > -8:
      fixtures = narrowed
  a = extract(raw, fixtures)
  if not a:
    return [None, [], {}]
  n = a['cylinders']
  x, hz, peaks = pressure(raw, fixtures, n)
  ref = np.maximum(EPS, peaks(hz))

  def at(k):
    return db(peaks(k * hz) / ref)

  a.update(
    rotation=spectrum(x, hz, peaks),
    pair=sidebands(x, hz, peaks),
    modulation=envelope(x, hz),
    whistle=whistle(x, hz),
    shaft=np.median(at(2 / n)),
    shoulder=np.median([at(q) for q in (1.5, 2.5, 3.5)]),
    third=np.median(at(3)),
    upper=np.median([at(q) for q in (4, 5, 6)]),
  )

  def assess(r):
    score = rank(a, r, duct)
    if n != r[0]:
      return score
    if bank or voiced:
      speed = 20 * np.log10(r[5] / 6500)
      boosted = r[4] in ('single', 'parallel', 'sequential', 'assisted')
      rapid = max(0, min(1, (np.median(hz) * 120 / n - 1900) / 1200))
      if n == 6:
        score += ((a['third'] - (-14 if r[6] == 'separate' else -21)) / 7) ** 2
      if bank:
        # Quiescent turbines do not whistle. The common chamber damps
        # half orders. Opening pressure and crank ripple remain audible.
        score -= ((a['whistle'] - (17 if boosted else 10)) / 6) ** 2
        score += ((a['whistle'] - (9 + rapid * 9 if boosted else 10)) / 6) ** 2
        if n == 4:
          score += ((a['third'] - (-17 + speed - 20 * np.log10(r[1] / 2000))) / 5) ** 2
      else:
        score += ((a['third'] - (-16 + speed - 3 * boosted)) / 5) ** 2
        score += ((a['upper'] - (-20 + speed * 3 - 3 * boosted)) / 6) ** 2
    if orbit and n == 4:
      # Upper exhaust harmonics carry the pressure rise time. Allow for
      # less coherent intake hiss as the compressor spools up.
      score += ((a['upper'] - (-19 + speed * 3 - 3 * boosted)) / 6) ** 2
      score -= ((a['whistle'] - (9 + rapid * 9 if boosted else 10)) / 6) ** 2
      score += ((a['whistle'] - (9 + rapid * 9 if boosted else 10)) / 4) ** 2
    if relief and n == 4:
      score += ((a['second'] - (-10 + speed * 2 if boosted else -8)) / 5) ** 2
      score += ((a['air'] - (-20 + speed - (3 if boosted else 0))) / 7) ** 2
    if spatial:
      # At low flow, turbo shaft evidence may disappear. Keep pressure
      # harmonics and outlet uniformity, lower the weight of hiss.
      active = min(1, max(0, (np.median(hz) * 120 / n - 1350) / 1500))
      turbo = r[4] in ('single', 'parallel', 'sequential', 'assisted')
      score -= ((a['whistle'] - (17 if turbo else 10)) / 6) ** 2
      score += ((a['whistle'] - (10 + active * 7 if turbo else 10)) / 5) ** 2
      if n == 4:
        gain = 20 * np.log10(r[5] / 6500)
        score += ((a['third'] - (-17 + gain - (1 if turbo else 0))) / 6) ** 2
      if n == 6:
        score += ((a['third'] - (-15 if r[6] == 'separate' else -21)) / 7) ** 2
    if '--plenum' in sys.argv:
      # Alternative estimate from gas flow per cycle and headroom.
      size = 20 * np.log10(r[1] / (450 * n))
      top = 20 * np.log10(r[5] / 6500)
      score += ((a['air'] - (-21 - size + top)) / 6) ** 2
      score += ((a['third'] - (-17 - size + top)) / 6) ** 2
    return score

  choices = sorted((round(float(assess(r)), 5), i) for i, r in enumerate(refs))
  low, i = choices[0]
  return [
    i if low < 12 and choices[1][0] - low >= 0.04 else None,
    choices[:3],
    {k: round(float(v), 3) for k, v in a.items()},
  ]


if __name__ == '__main__':
  samples, fixtures, refs = json.load(sys.stdin)
  print(json.dumps([measure(r, fixtures, refs, '--duct' in sys.argv) for r in samples], allow_nan=False))
