"""Normalize only after picking identical windows. Label each envelope with
the corresponding frame of the original road input."""

from pathlib import Path
import os
import json, sys, wave
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'blind'))
from protocol import digest, normalize, require, canonical, same_source

rate = 48000


def rms(x):
  return float(np.sqrt(np.mean(x * x)))


def db(x):
  return round(float(20 * np.log10(max(1e-9, x))), 3)


def spectrum(x):
  a = np.abs(np.fft.rfft(np.hanning(len(x)) * x))
  f = np.fft.rfftfreq(len(x), 1 / rate)
  return [
    round(float(f[np.argmax(a)]), 3),
    round(float(f @ a / a.sum()), 2),
    db(np.linalg.norm(a[f >= 1500]) / np.linalg.norm(a)),
  ]


def fixed(path):
  x = np.fromfile(path, '<f4').astype(float)
  require(len(x) == 8 * rate and np.isfinite(x).all(), 'fixed input')
  a = x[rate : 4 * rate]
  # A 0.75 second loop at 4k rpm is 25 complete cycles.
  jump = np.diff(a)
  wrap = jump[np.arange(3 * rate // 4 - 1, len(jump), 3 * rate // 4)]
  coast = x[5 * rate : 6 * rate]
  return dict(
    sha=digest(path.read_bytes()),
    drive=spectrum(a),
    coast=spectrum(coast),
    level=[db(rms(v)) for v in [a, coast]],
    step=round(float(abs(wrap).max()), 6),
    largest=round(float(abs(jump).max()), 6),
    cycle=round(float(np.max(abs(a[36000:] - a[:-36000]))), 6),
  )


def process(root, stage, variant):
  folder = root / stage / variant
  stats = {}
  for car in [os.environ['DRIVE_AUDIO_CAR']] if 'DRIVE_AUDIO_CAR' in os.environ else ['r32','nsx']:
    info = json.loads((root / 'base' / f'{car}.json').read_text())
    first = info['shifts'][0]
    start = first * 400 - rate
    src = folder / f'{car}.pcm'
    data = np.fromfile(src, '<f4').astype(float).reshape(-1, 2)
    require(len(data) == rate * 8 and np.isfinite(data).all() and abs(data).max() < 1, 'corrupt or clipped')
    marks = []
    for t in info['at']:
      x = data[t * 400 - 2400 : t * 400].mean(axis=1)
      marks.append([t, db(rms(x)), db(abs(x).max()), *spectrum(x)])
    clips = {}
    for label, offset in [('shift', start), ('pedal', 5 * rate)]:
      path = folder / f'{car}-{label}.wav'
      wav, summary = normalize(data[offset : offset + rate * 3])
      path.write_bytes(wav)
      clips[label] = dict(start=offset, sha=digest(wav), **summary)
    stats[car] = dict(raw=digest(src.read_bytes()), marks=marks, clips=clips)
  if (folder / 'fixed.pcm').exists():
    stats['held'] = fixed(folder / 'fixed.pcm')
  (folder / 'measure.json').write_bytes(canonical(stats))


def listen(folder, names):
  order = json.loads((folder / 'comparison.json').read_text())
  table = []
  focus=os.getenv('DRIVE_AUDIO_CAR')
  pair=focus or ('r32' if os.getenv('DRIVE_SAME_CAR') else 'nsx')
  for idx,(car,case) in enumerate([(focus or 'r32','shift'),(pair,'pedal')]):
    for side in ['xy', 'yx']:
      parts = []
      for i in order[idx][side]:
        p = folder / names[i]
        info = json.loads((p / 'measure.json').read_text())
        with wave.open(str(p / f'{car}-{case}.wav')) as src:
          parts.append(np.frombuffer(src.readframes(3 * rate), '<i2'))
        if side == 'xy':
          m = info[car]['clips'][case]
          table.append(
            [idx, 'XY'[len(parts) - 1], m['luFS'], m['peak4x'], m['rmsPeak50ms'][19:23], info.get('held')]
          )
      require(not same_source(*[x.astype(float) / 32768 for x in parts]), 'identical proposals')
      with wave.open(str(folder / f'{idx}{side}.wav'), 'wb') as out:
        out.setparams((2, 2, rate, 0, 'NONE', 'PCM'))
        out.writeframes(np.concatenate([parts[0], np.zeros(rate // 2, dtype='<i2'), parts[1]]).tobytes())
  print(json.dumps(table[:2]))


if __name__ == '__main__':
  d, stage, *variants = sys.argv[1:]
  if stage == 'listen':
    listen(Path(d), variants)
  else:
    for name in variants:
      process(Path(d), stage, name)
