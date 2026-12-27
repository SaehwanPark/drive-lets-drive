"""Use the same held partial-throttle take in each pair. No new sound generation."""

import hashlib, json, sys, wave, secrets
from pathlib import Path

root = Path(sys.argv[1])
board = Path(sys.argv[2])
board.mkdir(parents=True, exist_ok=True)


def take(folder, id):
  r = json.loads((folder / 'private/register.json').read_bytes())['register']
  f, entry = next(
    (f, v) for f, v in r.items() if f.startswith('sound/') and v['case'] == 3 and v['spec'] == id
  )
  source = folder / 'questions' / f
  sha = hashlib.sha256(source.read_bytes()).hexdigest()
  assert entry['sha256'] == sha
  with wave.open(str(source)) as w:
    assert (w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()) == (2, 2, 48000, 144000)
    return sha, w.readframes(144000)


table = []
for i, new in enumerate(('fr_coupe', 'fr_grand')):
  base = root / 'audio' / new
  dest = base / 'ear'
  result = json.loads((dest / 'results.json').read_bytes())
  if 'primary' in result['matrix']:
    dest = base / result['matrix']['primary']['path']
  current = take(dest, new)
  for j, prior in enumerate(('r32', 'nsx')):
    old = take(Path('docs/data/av/67b/take2'), prior)
    a = secrets.randbelow(2)
    pair = [current, old]
    order = [a, 1 - a, 1 - a, a]
    with wave.open(str(board / (str(2 * i + j) + '.wav')), 'wb') as f:
      f.setparams((2, 2, 48000, 0, 'NONE', 'PCM'))
      f.writeframes(b''.join(pair[k][1] + bytes(24000) for k in order))
    table.append(dict(case=3, pair=[new, prior], hashes=[p[0] for p in pair], xy=order[:2], yx=order[2:]))
(root / 'quartet.json').write_text(json.dumps(table, indent=2) + '\n')
