"""Use the fixed listening positions as templates and score separate approaches."""

import itertools, json, subprocess, sys, random, wave
from pathlib import Path
from measure import digest, canonical


def data(p):
  with wave.open(str(p), 'rb') as src:
    assert src.getparams()[:4] == (2, 2, 48000, 144000)
    return src.readframes(144000)


def cases(folder, hold):
  values = []
  for car, direction, view in itertools.product(
    ['r32', 'nsx'], ['down', 'up'], ['hood', 'cockpit', 'chase']
  ):
    for k in ([1917, 1977] if direction == 'down' else [2034, 1985]) if hold else [1909, 1981, 2040]:
      file = folder / f'{car}-{direction}-{view}-{k}.wav'
      target = view + '-' + ('open' if 1964 <= k < 1998 else 'stone')
      values.append((file.stem, target, data(file)))
  return values


def score(calibration, folder):
  rng = random.SystemRandom()
  pool = cases(calibration, False)
  probes = cases(folder, True)
  rng.shuffle(pool)
  rng.shuffle(probes)
  command = [sys.executable, '-B', str(Path(__file__).with_name('identify.py'))]

  def run(items):
    labels = json.dumps([target for _, target, _ in pool]).encode() + b'\n'
    raw = labels + b''.join(x for _, _, x in pool + items)
    result = subprocess.check_output(command, input=raw)
    return list(map(json.loads, result.splitlines()))

  locked = run(probes)
  assert run(probes[::-1])[::-1] == locked
  report = {
    key: dict(expected=want, sha=digest(x), **v) for (key, want, x), v in zip(probes, locked, strict=True)
  }
  return report


if __name__ == '__main__':
  root = Path(sys.argv[1])
  for plan, stage in [('dry', 'design'), ('scatter', 'build')]:
    output = root / 'reserved' / plan
    rows = score(root / stage / plan, output)
    (output / 'responses.json').write_bytes(canonical(rows))
    failed = {k: v for k, v in rows.items() if v['answer'] != v['expected']}
    print(plan, len(rows) - len(failed), '/', len(rows), list(failed.items())[:2])
