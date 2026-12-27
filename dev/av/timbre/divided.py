"""One rotation versus two with a four-cylinder, divided entry turbine.
Only numeric sweeps, anonymised waveforms and shuffled specifications."""

from pathlib import Path
import json, sys
import numpy as np
from scipy.signal import butter, sosfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from manifold import pressure, sidebands
from search import extract, distance, db, RATE, T, EPS


def spectrum(x, f, peaks):
  return float(np.median(db(peaks(f * 0.5) / np.maximum(peaks(f), EPS))))


def interval(x, f, peaks):
  low = sosfilt(butter(4, 350, fs=RATE, output='sos'), x)
  values = []
  for t, hz in zip(T, f, strict=True):
    # Realign consecutive outlet pulses at an integer sample offset.
    n = round(t * RATE)
    pulse = round(RATE / hz)
    data = low[n - 3600 : n + 3600]
    centre = data[pulse:-pulse]
    single = np.mean((data[: -2 * pulse] - centre) ** 2)
    both = np.mean((data[: -2 * pulse] - data[2 * pulse :]) ** 2)
    values.append(db(max(EPS, single - 0.5 * both) / max(EPS, 4 * np.mean(centre**2))))
  return float(np.median(values))


def loss(a, s):
  cylinders, _, layout, _, induction, _, collector = s
  score = distance(a, s[:6])
  if cylinders != 4 or a['cylinders'] != 4:
    return score
  # Same underlying prior for a common single entry. Replace only the
  # half-order model for a divided feed. Use the same isolated-group
  # range as a second turbine and retain the broad order tolerances.
  fraction = {'line': 0.065, 'flat': 0.29, 'vee': 0.55}[layout]
  if induction == 'assisted':
    fraction = 0.32
  expected = 0.20 if collector == 'divided' else fraction
  old = 20 * np.log10(fraction)
  score -= ((a['half'] - old) / 5) ** 2
  score += ((a['rotation'] - 20 * np.log10(expected)) / 5) ** 2
  leak = {'unequal': 0.20, 'divided': 0.059, 'separate': 0.074, 'common': 0.044, 'equal': 0.044}[collector]
  return score + ((a['pair'] - 20 * np.log10(leak)) / 6) ** 2


def classify(raw, fixtures, refs, observe):
  a = extract(raw, fixtures)
  if a is None:
    return [None, [], {}]
  if a['cylinders'] == 4:
    data = pressure(raw, fixtures, 4)
    a['pair'] = sidebands(*data)
    a['rotation'] = observe(*data)
  ranking = sorted((round(float(loss(a, s)), 5), i) for i, s in enumerate(refs))
  low, index = ranking[0]
  if low >= 12 or ranking[1][0] - low < 0.04:
    index = None
  return [index, ranking[:3], {k: round(float(v), 3) for k, v in a.items()}]


if __name__ == '__main__':
  samples, fixtures, refs = json.load(sys.stdin)
  observe = interval if '--lag' in sys.argv else spectrum
  print(json.dumps([classify(v, fixtures, refs, observe) for v in samples], allow_nan=False))
