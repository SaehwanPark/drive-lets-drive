"""Use a single development pull after the dropout and an archived combustion-only counterpart."""

from pathlib import Path
import json, sys, base64, secrets, wave
import numpy as np

sys.path.insert(0, 'dev/av/timbre')
import lock
from protocol import normalize, canonical, digest

root = Path(sys.argv[1]) / 'diagnose'
case = lock.selected[0]
other = 'nsx' if case == 'one' else 'evo6'
source = Path('docs/data/av/67b/take2' if case == 'one' else 'docs/data/av/69b/audio/ear')
archive = json.loads((source / 'private/register.json').read_bytes())['register']
negative = next(
  path
  for path, item in archive.items()
  if path.startswith('sound/') and item['case'] == 3 and item['spec'] == other
)
normal, meter = normalize(np.fromfile(root / 'signal.pcm', '<f4').reshape(-1, 2)[-144000:].astype(float))
(root / 'development.wav').write_bytes(normal)
samples = [root / 'development.wav', source / 'questions' / negative]
sampleorder = [0, 1]
if secrets.randbits(1):
  sampleorder.reverse()
names = list(lock.key)
secrets.SystemRandom().shuffle(names)
from dual import identify
from manifold import classify, sidebands

tests = [('bank', lambda b, f, s: classify(b, f, [p[:7] for p in s], sidebands)), ('roller', identify)]
if '--isolate' in sys.argv:
  from drive import identify as isolate

  tests = [('isolate', isolate), ('octave', lambda b, f, s: isolate(b, f, s, True))]
if secrets.randbits(1):
  tests.reverse()
report = []
for ordered in (tests, tests[::-1]):
  summary = []
  for label, fn in ordered:
    data = []
    for k in sampleorder:
      with wave.open(str(samples[k])) as w:
        pcm = base64.b64encode(w.readframes(144000)).decode()
      n, rivals, info = fn(pcm, lock.fixtures, [lock.physical[name] for name in names])
      data.append(
        dict(
          digest=digest(samples[k].read_bytes()), choice=names[n] if n is not None else '?', metrics=info
        )
      )
    summary.append((label, data))
  report.append(summary)
  names.reverse()
assert report[0] == report[1][::-1]
path = root / ('orders.json' if '--isolate' in sys.argv else 'comparison.json')
path.write_bytes(
  canonical(dict(trials=report, actual=[[case, other][k] for k in sampleorder], levels=meter))
)
print([[(v['choice'], v['metrics'].get('merit')) for v in s] for l, s in report[0]])
