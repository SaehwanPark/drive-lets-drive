from base64 import b64encode
import hashlib, json, sys, subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from secrets import SystemRandom
from PIL import Image
import numpy as np

here = Path(__file__).resolve().parent
program = here / 'axles.py'
root = Path(sys.argv[1])
size = json.loads((here.parent / 'blind/standards.json').read_text())
shape = json.loads((here.parent / 'identity/shapes.json').read_text())
standards = {s: [shape[s][1], shape[s][2], size[s][1]] for s in ('r32', 'nsx')}
# Original 1.84.1 design, with no claim about an S15's physical dimensions.
standards['fr_coupe'] = [2700, 1620, None]
if '--sedans' in sys.argv:
  # Compare the still-shipping Fairmount rig with the two JDM four-door
  # benchmarks. Its 1.84.1 wheelbase is 1340 + 1300, half-track is 820 mm.
  standards = {s: [shape[s][1], shape[s][2], size[s][1]] for s in ('gc8', 'evo6')}
  standards['awd_rally'] = [2640, 1640, None]
mode = next((m for m in ('angle', 'norm') if '--' + m in sys.argv), None)
if mode:
  program = here / 'orthogonal.py'
ids, sources = list(standards), list(root.glob('*.png'))
assert len(sources) == 18
rng = SystemRandom()
rng.shuffle(ids)
rng.shuffle(sources)


def ballot(ids, sources):
  payload = [[standards[i] for i in ids], [b64encode(f.read_bytes()).decode('ascii') for f in sources]]
  with TemporaryDirectory() as empty:
    raw = subprocess.check_output(
      [sys.executable, '-I', '-B', str(program)] + ([mode] if mode else []),
      input=json.dumps(payload).encode(),
      cwd=empty,
    )
  predictions = {}
  for file, (index, measure, rank) in zip(sources, json.loads(raw), strict=True):
    im = Image.open(file)
    assert im.size == (1200, 600) and not im.info
    a = np.array(im)
    assert (
      np.all(a[:, :, 0] == a[:, :, 1]) and np.all(a[:, :, 1] == a[:, :, 2]) and np.all(a[:, :, 3] == 255)
    )
    predictions[file.stem] = dict(
      answer=ids[index] if index is not None else '?',
      measure=measure,
      distances={ids[n]: d for d, n in rank},
      image=hashlib.sha256(file.read_bytes()).hexdigest(),
    )
  return predictions


responses = ballot(ids, sources)
assert responses == ballot(ids[::-1], sources[::-1])
ledger = root / ((mode or 'answers') + '.json')
locked = dict(
  replies=responses, detector=hashlib.sha256(program.read_bytes()).hexdigest(), reference=standards
)
if mode:
  locked.update(mode=mode, feet=hashlib.sha256((here / 'axles.py').read_bytes()).hexdigest())
if ledger.exists():
  assert json.loads(ledger.read_text()) == locked
else:
  ledger.write_text(json.dumps(locked, sort_keys=True, indent=2) + '\n')
labels = json.loads((root / 'key.json').read_text())
assert len({r['image'] for r in responses.values()}) == len(labels) == 18
assert {(r['id'], r['i']) for r in labels.values()} == {(i, n) for i in ids for n in range(6)}
correct = 0
for t, a in responses.items():
  k = labels[t]
  match = k['id'] == a['answer']
  if not match:
    print(k, a)
  correct += match
print('three ways', correct, '/18')
assert correct == 18
