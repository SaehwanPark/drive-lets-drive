"""Blind development controls from the rejected sketches, current trace and existing 919 run."""

from pathlib import Path
import json, sys, subprocess, wave, base64, secrets
from io import BytesIO
import numpy as np

sys.path.insert(0, 'dev/av/blind')
from protocol import normalize, digest

r = Path(sys.argv[1])
p = Path('dev/av/timbre')
refs = json.loads((p / 'standards.json').read_text())
flows = json.loads(Path('dev/av/electric/sweeps.json').read_text())
data = {}
for car, attempt in [('evo', 'docs/data/legends/evo/drive.ogg'), ('idr', 'fitted/drive.pcm')]:
  if attempt.endswith('.ogg'):
    samples = subprocess.check_output(
      ['ffmpeg', '-v', 'error', '-i', attempt, '-f', 'f32le', '-ar', '48000', '-ac', '2', '-']
    )
  else:
    samples = (r / attempt).read_bytes()
  audio = np.frombuffer(samples, '<f4').reshape(-1, 2).astype(float)
  for i, start in enumerate([3, 8]):
    wav, level = normalize(audio[48000 * start : 48000 * (start + 3)])
    tag = car + str(i)
    (r / 'contrast' / (tag + '.wav')).write_bytes(wav)
    with wave.open(BytesIO(wav)) as file:
      data[tag] = base64.b64encode(file.readframes(144000)).decode()
order = list(data)
keys = list(refs)
secrets.SystemRandom().shuffle(order)
secrets.SystemRandom().shuffle(keys)
for method in ['floor', 'ridge'] if '--recovery' in sys.argv else ['orders', 'carrier']:
  prior = {}
  for rev in [False, True]:
    tests = order[::-1] if rev else order
    ids = keys[::-1] if rev else keys
    cmd = [sys.executable, '-I', '-B', str(p / 'armature.py'), '--' + method]
    answers = json.loads(
      subprocess.check_output(
        cmd, input=json.dumps([[data[k] for k in tests], flows, [refs[k] for k in ids]]).encode()
      )
    )
    for name, (choice, top, score) in zip(tests, answers, strict=True):
      result = '?' if choice is None else ids[choice]
      if rev:
        assert prior[name]['choice'] == result
      else:
        prior[name] = dict(
          choice=result, metrics=score, hash=digest((r / 'contrast' / (name + '.wav')).read_bytes())
        )
        print(method, name, result, list(score.values())[-3:])
  (r / 'contrast' / (method + '.json')).write_text(json.dumps(prior))
