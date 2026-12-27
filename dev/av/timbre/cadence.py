"""A constant RPM alone cannot tell steady throttle from a lift.
Choose the matching sweep from the sound of the return to load.
"""

from pathlib import Path
import sys, json, base64
import numpy as np
from scipy.signal import butter, sosfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from search import RATE, T, db, windows
from throats import classify


def observe(raw, fixtures, refs, top):
  x = np.frombuffer(base64.b64decode(raw), '<i2').reshape(-1, 2).astype(float) / 32768
  # Compare the mid-section to both shoulders. An isolated transient or
  # a steady crescendo alone is insufficient. Integrate both ears so
  # looking around is less likely to mimic a lift.
  band = [1400, 7300] if top else [42, 1380]
  frames = windows(sosfilt(butter(3, band, btype='bandpass', fs=RATE, output='sos'), x, axis=0))
  power = db(np.mean(frames**2, axis=(1, 2)))
  shoulders = min(np.median(power[T < 0.8]), np.median(power[T > 2.1]))
  notch = float(shoulders - np.median(power[(T > 1.2) & (T < 1.68)]))
  choices = [s for s in fixtures if s[1] != s[2] or (s[0] == 'lift') == (notch > 3)]
  result = classify(raw, choices, refs, False)
  result[2]['notch'] = round(notch, 3)
  return result


if __name__ == '__main__':
  samples, fixtures, refs = json.load(sys.stdin)
  print(json.dumps([observe(v, fixtures, refs, '--lag' in sys.argv) for v in samples], allow_nan=False))
