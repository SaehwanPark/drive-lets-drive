"""Give the reviewer only the shuffled stereo excerpts, with one common loudness."""

from pathlib import Path
from io import BytesIO
import gzip, sys, json, wave
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'blind'))
from protocol import canonical, digest, normalize

first = [('r32-1', i) for i in [1966, 1978, 1981, 1990]]
second = [
  ('nsx-1', 1926),
  ('nsx-1', 1974),
  ('r32-0', 1966),
  ('nsx-0', 1981),
  ('nsx-1', 1985),
  ('r32-0', 2040),
]


def window(source, k):
  frames = json.loads(gzip.decompress((source / 'frames.json.gz').read_bytes()))
  i = next(j for j, f in enumerate(frames) if f[1] == k)
  buf = (source / 'ride.pcm').read_bytes()
  wavefile, stats = normalize(
    np.frombuffer(buf, '<f4').astype(float).reshape(-1, 2)[i * 800 - 72000 : i * 800 + 72000]
  )
  return wavefile, dict(**stats, at=frames[i][0], sha=digest(wavefile), raw=digest(buf))


def compare(root, label, plans, clips):
  order = json.loads((root / (label + '.json')).read_bytes())
  probes = []
  sounds = []
  for row, (role, key) in zip(order, clips, strict=True):
    pair = []
    meta = []
    for plan in plans:
      d = root / plan / role
      audio, receipt = window(d, key)
      (d / (str(key) + '.wav')).write_bytes(audio)
      with wave.open(BytesIO(audio), 'rb') as f:
        pcm = np.frombuffer(f.readframes(144000), '<i2').reshape(-1, 2)
      pair.append(pcm[44400:99600].copy())
      meta.append(receipt)
    assert meta[0]['at'] == meta[1]['at']
    sounds.append(pair)
    probes.append(meta)
  for name in ['xy', 'yx']:
    seq = []
    for row, pair in zip(order, sounds, strict=True):
      for j in row[name]:
        seq.extend([pair[j], np.zeros((7200, 2), dtype='<i2')])
      seq.append(np.zeros((12000, 2), dtype='<i2'))
    with wave.open(str(root / (label + '-' + name + '.wav')), 'wb') as f:
      f.setparams((2, 2, 48000, 0, 'NONE', 'PCM'))
      f.writeframes(np.concatenate(seq).astype('<i2').tobytes())
  (root / (label + '-audio.json')).write_bytes(canonical(probes))


if __name__ == '__main__':
  _, d, *plans = sys.argv
  for tag, shots in [('comparison', first), ('counter', second)]:
    compare(Path(d), tag, plans, shots)
