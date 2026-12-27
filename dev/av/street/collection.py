"""Roll up the eight accepted studies. Do not play or re-rate earlier takes."""

from pathlib import Path
from hashlib import sha256
from PIL import Image
import json, sys


def read(p):
  return json.loads(p.read_bytes())


root = Path(sys.argv[1])
cars = read(root / 'audio/garage.json')['cars']
assert len(cars) == 8
path = Path('public/circuits/cars.webp')
image = Image.open(path).convert('RGBA')
assert image.size == (720, 320 * len(cars))
rows = []
for i, car in enumerate(cars):
  id = car['id']
  (stage,) = root.parent.glob('71?/' + id + '/model.json')
  folder = stage.parent
  assert read(stage)['packed']['sha256'] == car['model']
  v = read(folder / 'blind/verdict.json')
  assert not v['development']
  answers = [x for x in v['result']['trials'] if x[0] == 'visual' and x[2] == id]
  n = sum(x[3] == id for x in answers)
  assert len(answers) == 10 and n >= 8
  sound = read(folder.parent / 'audio' / id / 'ear/results.json')['counts']
  a, b = [sound[id + '-' + s] for s in ('sound', 'close')]
  assert a['passGate'] and b['passGate']
  tile = image.crop((0, i * 320, 720, (i + 1) * 320))
  assert tile.getbbox() and tile.getchannel('A').getextrema() == (0, 255)
  rows.append(
    dict(
      car=id,
      phase=folder.parent.name,
      V=n,
      S=a['correct'],
      close=b['correct'],
      tile=sha256(tile.tobytes()).hexdigest(),
    )
  )
assert len(set(r['tile'] for r in rows)) == 8
(root / 'collection.json').write_text(
  json.dumps(dict(preview=sha256(path.read_bytes()).hexdigest(), cars=rows), indent=2) + '\n'
)
print([(r['car'], r['V'], r['S'], r['close']) for r in rows])
