"""Development comparison on rejected samples, with an unlabelled 919 as a negative control."""

import json, sys, gzip
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from io import BytesIO

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'identity'))
from judge import decide, encode, method, PROJECTION

root = Path(sys.argv[1])
foil = root / 'contrast'
prior = root / 'hold1/blind'
keys = json.loads((prior / 'private/register.json').read_bytes())['register']
grey = np.asarray(Image.open(foil / 'foil-image.png').convert('L'))
mask = np.asarray(Image.open(foil / 'foil-mask.png').convert('RGB'))[:, :, 2] > 128
images = {'control': encode(np.where(mask, np.minimum(grey, 254), 255).astype('uint8'))}
for name, row in keys.items():
  if not name.startswith('visual/') or row['case'].startswith('side'):
    continue
  file = prior / 'private' / Path(name).name
  images[row['case']] = (file if file.exists() else prior / 'questions' / name).read_bytes()
for test in PROJECTION:
  records = decide(images, True, True, True, test)
  for k, p in images.items():
    rating = records[k]
    print(test, k, rating['choice'], [round(n, 2) for n, i, m in rating['ranking'][:2]])
    if k not in ('front1', 'day0', 'night1', 'control'):
      continue
    pic = Image.open(BytesIO(p)).convert('RGB')
    a = np.asarray(pic)[:, :, 0] < 255
    y, x = np.where(a)
    l, r, t, b = map(int, (x.min(), x.max() + 1, y.min(), y.max() + 1))
    draw = ImageDraw.Draw(pic)
    f = rating['features']
    if test == 'foreshorten':
      draw.rectangle((l, t, r, b), outline='#4671d9', width=3)
      if 'feet' in f:
        for v in f['feet']:
          draw.line((l + v, b, l + v, t), fill='#3198ea', width=2)
    else:
      if 'wingBelow' in f:
        draw.rectangle((l, b - f['wingBelow'] * (r - l), r, b), outline='#ad6407', width=3)
      elif 'feet' in f:
        a, b1, c, d = f['feet']
        for g, h, z in [(a, c, 12), (b1, d, 31)]:
          draw.line((l + g, b - z, l + h, b - z), fill='#be7909', width=4)
    pad = round((r - l) * 0.063)
    pic.crop((l - pad, t - pad, r + pad, b + pad)).save(foil / (test + '-' + k + '.jpg'), quality=97)
  (foil / (test + '.json.gz')).write_bytes(
    gzip.compress(json.dumps([method(True, True, True, test), records]).encode(), mtime=0)
  )
