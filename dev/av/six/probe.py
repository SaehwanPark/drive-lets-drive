from pathlib import Path
import sys, json
import numpy as np
from scipy.signal import butter, sosfilt


def signal(x, at, end):
  return x[round(at * 48000) : round(end * 48000)]


def balance(x):
  energy = np.sum(x**2, axis=0)
  return round(float(10 * np.log10(energy[1] / energy[0])), 3)


def tone(x):
  frames = x.mean(axis=1)
  amplitude = np.abs(np.fft.rfft(frames * np.hanning(len(frames)), 48000))
  return int(170 + np.argmax(amplitude[170:230]))


def read(folder):
  stats = {}
  for car in ['r32', 'nsx']:
    key = lambda t: folder / f'{car}-{t}'
    stereo = lambda t: np.fromfile(key(t).with_suffix('.pcm'), '<f4').astype(float).reshape(-1, 2)
    turn = stereo('turn')
    high = sosfilt(butter(4, 900, btype='highpass', fs=48000, output='sos'), turn, axis=0)
    left = balance(signal(turn, 1.3, 2.9))
    right = balance(signal(turn, 3.3, 4.9))
    around = [tone(signal(turn, t / 10, (t + 1) / 10)) for t in range(55, 76)]
    a = stereo('pass')
    b = stereo('return')
    points = json.loads(key('turn').with_suffix('.json').read_text())
    stats[car] = dict(
      anchors=points[0],
      turn=[left, right],
      high=[balance(signal(high, t, t + 1.6)) for t in (1.3, 3.3)],
      passBy=[balance(signal(x, 3.7, 4.2)) for x in [a, b]],
      pitch=around,
      peak=round(float(abs(turn).max()), 4),
      minRms=round(float(np.sqrt(np.mean(turn[4800:].reshape(-1, 960) ** 2, axis=1)).min()), 5),
    )
  return stats


if __name__ == '__main__':
  root = Path(sys.argv[1])
  for name in sys.argv[2:]:
    results = read(root / name)
    (root / name / 'listen.json').write_text(json.dumps(results, indent=2))
    print(results)
