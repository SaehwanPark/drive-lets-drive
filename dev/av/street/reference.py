"""Development comparison using only discarded ballots and negative controls."""

import base64, json, sys, subprocess, secrets, wave
from pathlib import Path

home = Path(__file__).resolve().parents[1] / 'timbre'
sys.path.insert(0, str(home))
from lock import physical, fixtures, canonical, RANDOM, digest

raw = {}
examples = {}
target, a, b, *sources = [s for s in sys.argv[1:] if not s.startswith('--')]
for s in sources:
  folder, *cases = s.split(':')
  path = Path(folder)
  table = json.loads((path / 'private/register.json').read_bytes())['register']
  for case in cases:
    name = next(n for n, v in table.items() if not n.startswith('control') and v['case'] == int(case))
    key = secrets.token_hex(6)
    with wave.open(str(path / 'questions' / name)) as w:
      frames = w.readframes(w.getnframes())
    raw[key] = base64.b64encode(frames).decode()
    examples[key] = dict(origin=digest(frames), label=table[name]['spec'], case=int(case))

result = {}
methods = [a, b]
RANDOM.shuffle(methods)
order = list(raw)
labels = list(physical)
RANDOM.shuffle(order)
RANDOM.shuffle(labels)
for option in methods:
  script, *flags = option.split('/')
  estimates = {}
  for flip in [1, -1]:
    keys, names = order[::flip], labels[::flip]
    payload = canonical([[raw[k] for k in keys], fixtures, [physical[n] for n in names]])
    res = json.loads(
      subprocess.check_output(
        [sys.executable, '-I', '-B', str(home / (script + '.py')), *['--' + s for s in flags]],
        input=payload,
      )
    )
    for k, (i, near, metrics) in zip(keys, res, strict=True):
      pick = names[i] if i is not None else '?'
      if flip < 0:
        assert estimates[k]['choice'] == pick
      estimates[k] = dict(choice=pick, metrics=metrics, near=[[score, names[j]] for score, j in near])
  result[option] = estimates
  print(option, [(examples[k]['label'], examples[k]['case'], r['choice']) for k, r in estimates.items()])
Path(target).write_bytes(canonical(dict(xy=methods, yx=methods[::-1], examples=examples, ratings=result)))
