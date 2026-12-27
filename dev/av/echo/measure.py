"""Haruna pressure, stereo distribution and anonymous review windows."""

from pathlib import Path
import json, sys, subprocess, wave
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'blind'))
from protocol import normalize, digest, canonical

rate = 48000
examples = ['r32-down-chase-1909', 'nsx-up-cockpit-2040', 'r32-up-hood-1909', 'nsx-down-chase-1940']


def db(power):
  return 10 * np.log10(np.maximum(1e-15, power))


def scan(x):
  mono = x.mean(axis=1)
  energy = np.mean(x**2, axis=0)
  field = db(np.mean((x[:, 0] - x[:, 1]) ** 2) * 0.25 / np.mean(mono**2))
  s = np.abs(np.fft.rfft(np.hanning(len(mono)) * mono)) ** 2
  f = np.fft.rfftfreq(len(mono), 1 / rate)
  edges = [40, 150, 240, 380, 510, 760, 1100, 1700, 2800, 4300, 6800, 12500]
  bands = [db(np.sum(s[(f >= a) & (f < b)]) / s.sum()) for a, b in zip(edges, edges[1:])]
  rms = np.mean(x**2)
  return dict(
    balance=round(float(db(energy[1] / energy[0])), 4),
    width=round(float(field), 3),
    peak=float(abs(x).max()),
    rms=round(float(db(rms)), 3),
    center=round(float(f @ s / s.sum()), 2),
    bands=np.round(bands, 3).tolist(),
    fundamental=float(f[np.argmax(s)]),
    slope=float(abs(np.diff(x, axis=0)).max()),
  )


def render(folder):
  data = {}
  for src in sorted(folder.glob('*.pcm')):
    key = src.stem
    x = np.fromfile(src, '<f4').astype(float).reshape(-1, 2)
    assert np.isfinite(x).all() and abs(x).max() < 1, (src, abs(x).max())
    sound, levels = normalize(x)
    src.with_suffix('.wav').write_bytes(sound)
    pic = src.with_suffix('.jpg')
    meta = src.with_suffix('.json')
    data[key] = dict(
      picture=digest(pic.read_bytes()),
      render=digest(src.read_bytes()),
      audio=digest(sound),
      **scan(x),
      **levels,
      scene=json.loads(meta.read_text()),
    )
    if key in examples:
      meter = ''
      if folder.parent.name in ('folds', 'adjust'):
        # Show isolated rival RMS from -120 dBFS to 0, below the stereo mix.
        meter = ',pad=iw:ih+40:0:0:black'
        for i, (channel, color) in enumerate(zip(data[key]['scene']['levels'], ['0x72cbf8', '0xf3ab62'])):
          width = round(max(0, 120 + float(db(channel[1] ** 2))) * 12)
          if width:
            meter += f',drawbox=x=0:y={1042 + i * 20}:w={width}:h=16:color={color}:t=fill'
      # Measurement strip below the game. Both channels use the same scale.
      subprocess.run(
        [
          'ffmpeg',
          '-loglevel',
          'error',
          '-y',
          '-i',
          str(pic),
          '-i',
          str(src.with_suffix('.wav')),
          '-filter_complex',
          '[1:a]showwavespic=s=1440x140:split_channels=1:colors=0x72cbf8|0xf3ab62:scale=lin,format=rgb24[wave];[0:v][wave]vstack'
          + meter
          + ',format=yuvj444p',
          '-frames:v',
          '1',
          '-q:v',
          '1',
          str(folder / (key + '-review.jpg')),
        ],
        check=True,
      )
  assert data
  (folder / 'measure.json').write_bytes(canonical(data))
  print(folder, len(data))


def listen(src, names):
  order = json.loads((src / 'comparison.json').read_text())
  for side in ['xy', 'yx']:
    packet = []
    for pair, example in zip(order, examples, strict=True):
      for k in pair[side]:
        file = src / names[k] / (example + '.wav')
        with wave.open(str(file), 'rb') as f:
          assert f.getnchannels() == 2 and f.getframerate() == 48000
          sample = np.frombuffer(f.readframes(f.getnframes()), '<i2').reshape(-1, 2)
        packet.extend([sample[24000:81600].copy(), np.zeros((9600, 2), dtype='<i2')])
      packet.append(np.zeros((16800, 2), dtype='<i2'))
    with wave.open(str(src / (side + '.wav')), 'wb') as f:
      f.setparams((2, 2, 48000, 0, 'NONE', 'PCM'))
      f.writeframes(np.concatenate(packet).astype('<i2').tobytes())


if __name__ == '__main__':
  _, action, path, *plans = sys.argv
  root = Path(path)
  if root.name == 'folds':
    examples = ['down-turn', 'up-exit', 'down-long', 'up-long']
  if root.name == 'adjust':
    examples = ['down-near', 'up-near', 'down-left', 'up-right', 'down-rear', 'up-rear']
  if root.name == 'woods':
    from changes import woods

    examples = woods
  if root.name == 'drive':
    from changes import reviews

    examples = reviews
  if action == 'render':
    for name in plans:
      render(root / name)
  elif action == 'listen':
    listen(root, plans)
