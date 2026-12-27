"""Induction onset or exhaust pulse shape, read independently of gear and identity."""

from pathlib import Path
import sys, json
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from flow import whistle
from road import identify
from search import extract, db, EPS
from manifold import pressure, sidebands
from divided import spectrum, loss
from induction import envelope


def price(a, s, ports):
  n, cc, layout, _, feed, rev, collector, cam, _ = s
  if n != 4:
    return loss(a, s[:7])
  # Treat compressor noise and the relief pulse as one correlated
  # indicator of load. A third vote from the same hiss is misleading.
  score = loss(dict(a, air=-21, crest=-17, lift=False), s[:7])
  boosted = feed != 'air'
  ratio = 20 * np.log10(rev / 6500)
  if ports:
    # Stronger low-speed torque and wider flow at the outlet can
    # broaden the firing pulse. Compare the energy in the first low
    # order with the upper half-orders, independently of overall gain.
    score += ((a['shoulder'] - (-32 if not boosted else -28 - 5 * ratio)) / 7) ** 2
    score += ((a['edge'] - (-9 + ratio if not boosted else -12 - 2 * ratio)) / 6) ** 2
    score += ((a['whistle'] - (16 if boosted else 9)) / 6) ** 2
  else:
    # At the same crank speed, an earlier power peak means a higher
    # fraction of rated gas flow. A fast-spooling turbine stands out
    # above the broadband background. Do not expect boost at idle.
    fraction = np.clip((a['rate'] - 1300) / 2100, 0, 1)
    wind = 9 + fraction * (7 - 4 * ratio) if boosted else 10
    score += ((a['whistle'] - wind) / 5) ** 2
    score += (
      (a['air'] - (-23 + fraction * (3 - 2 * ratio) if boosted else -20 - 10 * np.log10(cc / 1750))) / 8
    ) ** 2
    score += ((a['edge'] - (-9 if not boosted else -11 - 1.6 * ratio)) / 7) ** 2
  depth = {'fixed': 0.51, 'lift': 0.33, 'phase': 0.25}.get(cam, 0.16)
  score += ((a['modulation'] - 20 * np.log10(depth)) / 7) ** 2
  return score


def estimate(raw, fixtures, refs, ports):
  a = extract(raw, fixtures)
  if not a or a['cylinders'] != 4:
    return identify(raw, fixtures, refs, False)
  x, hz, peaks = pressure(raw, fixtures, 4)
  ref = np.maximum(peaks(hz), EPS)
  a.update(
    rotation=spectrum(x, hz, peaks),
    pair=sidebands(x, hz, peaks),
    modulation=envelope(x, hz),
    whistle=whistle(x, hz),
    rate=np.median(hz) * 30,
    edge=np.median(db(peaks(hz * 2) / ref)),
    shoulder=np.median([db(peaks(hz * k) / ref) for k in (1.5, 2.5, 3.5)]),
  )
  ranks = sorted((round(float(price(a, s, ports)), 5), i) for i, s in enumerate(refs))
  best, i = ranks[0]
  return [
    i if best < 12 and ranks[1][0] - best >= 0.04 else None,
    ranks[:3],
    {k: round(float(v), 3) for k, v in a.items()},
  ]


if __name__ == '__main__':
  samples, fixtures, refs = json.load(sys.stdin)
  print(json.dumps([estimate(x, fixtures, refs, '--ports' in sys.argv) for x in samples], allow_nan=False))
