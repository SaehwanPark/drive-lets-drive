"""Compare two readings of failed examples and a confusable negative.
Exclude every ballot from which an example was taken from future judgements.
"""

from pathlib import Path
import json, sys, secrets, gzip
from judge import decide, canonical, digest

dest, a, b, *pairs = sys.argv[1:]
out = Path(dest)
out.mkdir(parents=True, exist_ok=False)
photos = {}
sources = {}
for pair in pairs:
  base, *labels = pair.split(':')
  path = Path(base)
  table = json.loads((path / 'private/register.json').read_bytes())['register']
  for tag in labels:
    channel, which = tag.split('/') if '/' in tag else ('visual', tag)
    name = next(
      file for file, row in table.items() if row['case'] == which and file.startswith(channel + '/')
    )
    masked = path / 'private' / Path(name).name
    photo = (masked if masked.exists() else path / 'questions' / name).read_bytes()
    key = secrets.token_hex(8)
    photos[key] = photo
    sources[key] = dict(sha=digest(photo), role=tag, answer=table[name]['spec'])
methods = [a, b]
secrets.SystemRandom().shuffle(methods)
brief = {}
for method in methods:
  data = decide(photos, True, True, True, method)
  (out / (method + '.json.gz')).write_bytes(gzip.compress(canonical(data), mtime=0))
  brief[method] = {k: v['choice'] for k, v in data.items()}
  print(
    method,
    [(sources[k]['role'], sources[k]['answer'], v['choice'], v['ranking'][0][0]) for k, v in data.items()],
  )
(out / 'pair.json').write_bytes(
  canonical(dict(xy=methods, yx=methods[::-1], answers=brief, examples=sources))
)
