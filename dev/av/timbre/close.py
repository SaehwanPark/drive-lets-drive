"""Re-estimate a same-engine ballot. The evaluator sees all matched sweeps,
without an indication of which is playing. Never infer the model from position."""

from pathlib import Path
import json, sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from search import extract, EPS, db, distance
from manifold import pressure
from flow import whistle
from divided import spectrum
from road import identify


def answer(raw, fixtures, refs, groups):
  close = [x for x in fixtures if x[0] in ('same', 'shift')]
  a = extract(raw, close)
  if not a or a['cylinders'] != 6:
    return identify(raw, close, refs, False)
  x, hz, peaks = pressure(raw, close, 6)
  ref = np.maximum(peaks(hz), EPS)

  def at(order):
    return float(np.median(db(peaks(hz * order) / ref)))

  # Subharmonics either side of the firing peak can be smeared by
  # speed variation. Use a longer window at the half-firing order.
  a.update(half=spectrum(x, hz, peaks), shaft=at(1 / 3), tone=whistle(x, hz), third=at(3), fifth=at(5))

  def cost(r):
    n, cc, layout, _, boost, peak, pipe, *_ = r
    total = distance(a, r[:6])
    if n != 6:
      return total
    split = pipe == 'separate'
    if groups:
      # Bank isolation and a wide (substantial load variation and position)
      # range for pressure due to a single crank revolution.
      total += ((a['shaft'] - (-30 if split else -20)) / 8) ** 2
      total += ((a['tone'] - (16 if boost in ('parallel', 'sequential', 'assisted') else 10)) / 7) ** 2
    else:
      # Different muffler volumes and flow. Estimate the high-order cutoff
      # from displacement and peak-power speed, not the measured pitch.
      shift = 20 * np.log10(peak / 6500) - 10 * np.log10(cc / 3000)
      total += ((a['third'] - (-16 + shift)) / 6) ** 2 + ((a['fifth'] - (-23 + 2 * shift)) / 7) ** 2
    return total

  ranks = sorted((round(float(cost(v)), 5), i) for i, v in enumerate(refs))
  low, i = ranks[0]
  return [
    i if low < 12 and ranks[1][0] - low >= 0.04 else None,
    ranks[:3],
    {k: round(float(v), 3) for k, v in a.items()},
  ]


if __name__ == '__main__':
  samples, fixtures, refs = json.load(sys.stdin)
  print(json.dumps([answer(x, fixtures, refs, '--groups' in sys.argv) for x in samples], allow_nan=False))
