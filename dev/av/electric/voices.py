"""Listen to independent electromechanical and aerodynamic sketches on the reference run."""

from pathlib import Path
import json, gzip, sys, secrets
import numpy as np
from scipy.signal import butter, sosfilt
from hashlib import sha256

sys.path.insert(0, 'dev/av/blind')
from protocol import normalize


def sketch(trace, kind):
  t = np.arange(48000 * 16) / 48000

  def field(column):
    return np.interp(t * 120, np.arange(1920), trace[:, column])

  def smear(x, hz=16):
    return sosfilt(butter(2, hz, fs=48000, output='sos'), x)

  def stream(f1, f2, rng):
    return sosfilt(butter(2, (f1, f2), 'bandpass', fs=48000, output='sos'), rng.normal(size=t.size))

  speed = field(3) / 3.6
  theta = np.cumsum(field(8) * 2 * np.pi / (60 * 48000))
  load = smear(field(9) / 500)
  stop = smear(field(10) / 320)
  spin = smear(np.clip((speed - 0.4) / 4, 0, 1))
  flow = (speed / 75) ** 1.9 * (1 - 0.16 * field(11))

  def channel(seed):
    rand = np.random.default_rng(seed)
    if kind == 'field':
      drive = (0.018 + 0.093 * load) * (np.sin(4 * theta + 0.4 * np.sin(theta)) + 0.36 * np.sin(8 * theta))
      switch = (0.004 + 0.013 * load) * np.sin(2 * np.pi * 3900 * t + 0.76 * np.sin(4 * theta))
      brake = stop * (0.109 * np.sin(6 * theta) + 0.047 * np.sin(12 * theta))
      return spin * (drive + switch + brake) + 0.025 * flow * stream(470, 1890, rand)
    rubber = stream(64, 644, rand)
    wake = stream(340, 4860, rand)
    whistle = stop * (0.105 * np.sin(6 * theta) + 0.025 * np.cos(5 * theta) + 0.055 * wake)
    pump = (0.006 + 0.042 * load) * np.sin(4 * theta + 0.09 * np.sin(theta * 8))
    return spin * (whistle + pump + 0.166 * rubber * np.sqrt(speed / 70)) + flow * 0.112 * wake

  return np.stack([channel(415), channel(599)], axis=1)


def compare(folder, pair, starts=(2.65, 8.05)):
  folder.mkdir(parents=True, exist_ok=True)
  levels = {}
  for label, signal in pair.items():
    items = []
    for sample, a in enumerate(starts):
      base = int(a * 48000)
      audio, data = normalize(signal[base : base + 144000])
      (folder / (label + str(sample) + '.wav')).write_bytes(audio)
      items.append(dict(start=a, hash=sha256(audio).hexdigest(), **data))
    levels[label] = items
  first = secrets.randbelow(2)
  order = [list(pair)[i] for i in [first, 1 - first]]
  (folder / 'levels.json').write_text(json.dumps(dict(xy=order, yx=order[::-1], levels=levels)))


if __name__ == '__main__':
  root = Path(sys.argv[1])
  trace = np.array(json.loads(gzip.decompress((root / 'chrome.json.gz').read_bytes())))
  if len(sys.argv) == 2:
    compare(root / 'principle', {k: sketch(trace, k) for k in ['field', 'wake']})
  else:
    compare(
      root / sys.argv[2],
      {
        k: np.fromfile(root / sys.argv[2] / (k + '.pcm'), '<f4').reshape(-1, 2).astype(float)
        for k in sys.argv[3:]
      },
    )
