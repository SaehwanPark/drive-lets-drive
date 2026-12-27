"""Fresh, matched, achromatic counterexamples. No answer key in the observer."""

import json, gzip, sys, hashlib
from pathlib import Path
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'identity'))
from judge import decide, encode, method


def audit(root):
  images = {}
  for f in root.glob('*.png'):
    photo = Image.open(f)
    assert photo.size == (1200, 600)
    pixels = np.asarray(photo.convert('RGB'))
    assert (pixels == pixels[:, :, :1]).all()
    images[f.stem] = encode(pixels[:, :, 0])
  assert len(images) == 46 and len(set(images.values())) == 46
  algorithm = 'absence'
  readings = decide(images, True, True, True, algorithm)
  for k, value in readings.items():
    value['hash'] = hashlib.sha256(images[k]).hexdigest()
  payload = dict(reader=method(True, True, True, algorithm), readings=readings)
  dest = root / 'replies.json.gz'
  if dest.exists():
    assert json.loads(gzip.decompress(dest.read_bytes())) == payload
  else:
    dest.write_bytes(gzip.compress(json.dumps(payload, sort_keys=True).encode(), mtime=0))
  labels = json.loads((root / 'key.json').read_bytes())
  assert labels.keys() == readings.keys()
  fixed = ['gc8', 'evo6', 'r32']
  moving = ['nsx', 'ae86']
  expected = {(car, i, 'stock') for car in fixed + moving for i in range(6)}
  expected |= {(car, i, state) for car in moving for state in ('up', 'missing') for i in [0, 1, 4, 5]}
  assert {(x['id'], x['i'], x['state']) for x in labels.values()} == expected
  for i in range(6):
    assert len({tuple(x['angle']) for x in labels.values() if x['i'] == i}) == 1
  correct = 0
  for k, r in labels.items():
    out = readings[k]
    match = out['choice'] == r['id']
    correct += match
    if not match:
      print(r['id'], r['i'], r['state'], out['choice'], [v[:2] for v in out['ranking'][:2]])
  print('Same angles, stock, raised and removed:', correct, len(labels))
  assert correct == len(labels)


if __name__ == '__main__':
  audit(Path(sys.argv[1]))
