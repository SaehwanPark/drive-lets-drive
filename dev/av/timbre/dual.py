"""Distinguish a turbocharged V with a second driven axle from an unassisted V.
Use common roller speeds and order predictions, never vehicle identifiers.
"""

from pathlib import Path
import sys, json
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from search import extract, distance, T, EPS, schedule, db
from manifold import pressure


def roller(raw, fixtures, cycles, physical):
  _, f, peaks = pressure(raw, fixtures, cycles)
  chosen = min(fixtures, key=lambda row: np.linalg.norm(schedule(row) * cycles / 120 - f))
  rpm = schedule(chosen)
  if chosen[0] == 'shift':
    _, a, b, _, _ = chosen
    rpm = np.where(T < 1.45, a + (b - a) * T / 1.45, b + 540 * (T - 1.45))
  wheel = rpm * 0.0039
  result = {}
  for shape in physical:
    n, cc, layout, pos, boost, power, _, reduction, radius, order = shape
    if not order:
      continue
    shaft = wheel * reduction * order / (2 * np.pi * radius)
    tone = peaks(shaft)
    # A second angular velocity has to be both locally prominent and loud
    # enough relative to the pressure pulses. Reject leakage from the crank.
    left = peaks(shaft * 0.905)
    right = peaks(shaft * 1.095)
    base = peaks(f)
    strength = db(tone / np.maximum(EPS, base))
    relief = db(tone / np.maximum(EPS, (left + right) / 2))
    presence = np.median(np.minimum(strength + 24, relief - 4))
    result[n] = (presence, np.median(strength), np.median(relief))
  return result


def identify(raw, fixtures, physical):
  a = extract(raw, fixtures)
  if a is None:
    return [None, [], {}]
  axle = roller(raw, fixtures, a['cylinders'], physical)
  merit, level, contrast = axle[a['cylinders']]

  def compare(p):
    cost = distance(a, p[:6])
    if p[0] != a['cylinders']:
      return cost
    # Two separated sources weaken the position and overtone assumptions
    # of a single tailpipe. Use independent shaft support to resolve them.
    if p[-1]:
      return 0.24 * cost + 1.3 + np.clip(-merit, 0, 9)
    return cost + np.clip(merit, 0, 8)

  ranked = sorted((round(float(compare(p)), 5), i) for i, p in enumerate(physical))
  low, n = ranked[0]
  if low >= 12 or ranked[1][0] - low < 0.04:
    n = None
  a.update(frontDb=level, contrast=contrast, merit=merit)
  return [n, ranked[:3], {k: round(float(v), 3) for k, v in a.items()}]


if __name__ == '__main__':
  sounds, fixtures, physical = json.load(sys.stdin)
  print(json.dumps([identify(x, fixtures, physical) for x in sounds], allow_nan=False))
