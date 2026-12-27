"""Search order balance or upper-band roll-off on an anonymous recording."""

import sys, json
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from flow import whistle
from road import identify
from search import extract, db, EPS
from manifold import pressure, sidebands
from divided import spectrum, loss
from induction import envelope


def rate(a, s, energy):
  n, cc, layout, _, feed, rev, collector, cam, _ = s
  base = loss(a, s[:7])
  if n != 4:
    return base
  # In a long common manifold large chambers and continuous timing
  # changes can obscure individual impacts. A low-rev turbo darkens
  # the top end, but leaves shaft noise between engine orders.
  boosted = feed != 'air'
  size = 20 * np.log10(cc / 1600)
  speed = 20 * np.log10(rev / 6500)
  if energy:
    # Compare overall spectral falloff after the first two orders.
    third = -15 - size + speed - (2 if boosted else 0)
    base += ((a['third'] - third) / 5) ** 2
    base += ((a['air'] - (-20 - 1.6 * size + speed)) / 6) ** 2
    base += ((a['whistle'] - (18 if boosted else 10)) / 5) ** 2
  else:
    if layout == 'line' and collector == 'common':
      base -= ((a['rotation'] - 20 * np.log10(0.065)) / 5) ** 2
      low = 20 * np.log10(0.065) - size if not boosted else 20 * np.log10(0.065)
      base += ((a['rotation'] - low) / 5) ** 2
    base += ((a['whistle'] - (18 if boosted else 10)) / 4) ** 2
    base += ((a['third'] - (-14 + speed - 1.75 * size)) / 7) ** 2
    base += ((a['air'] - (-20 + speed - 1.4 * size)) / 7) ** 2
  depth = {'fixed': 0.51, 'phase': 0.25, 'lift': 1 / 3}.get(cam, 0.16)
  base += ((a['modulation'] - 20 * np.log10(depth)) / 6) ** 2
  if boosted:
    # Low-speed rated engines can build charge sooner. Allow weak
    # turbine evidence during light load.
    base += ((a['top'] - (-23 + 3 * speed)) / 6) ** 2
  return base


def listen(raw, fixtures, refs, energy):
  a = extract(raw, fixtures)
  if not a or a['cylinders'] != 4:
    return identify(raw, fixtures, refs, False)
  x, f, peaks = pressure(raw, fixtures, 4)
  ref = np.maximum(peaks(f), EPS)
  a.update(
    rotation=spectrum(x, f, peaks),
    pair=sidebands(x, f, peaks),
    modulation=envelope(x, f),
    whistle=whistle(x, f),
    third=np.median(db(peaks(3 * f) / ref)),
    top=np.median([db(peaks(k * f) / ref) for k in (4, 5, 6)]),
  )
  scores = sorted((round(float(rate(a, s, energy)), 5), i) for i, s in enumerate(refs))
  low, index = scores[0]
  return [
    index if low < 12 and scores[1][0] - low >= 0.04 else None,
    scores[:3],
    {k: round(float(v), 3) for k, v in a.items()},
  ]


if __name__ == '__main__':
  samples, fixtures, refs = json.load(sys.stdin)
  print(json.dumps([listen(r, fixtures, refs, '--energy' in sys.argv) for r in samples], allow_nan=False))
