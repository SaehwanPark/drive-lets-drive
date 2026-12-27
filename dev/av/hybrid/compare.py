"""Development cases, prior mistakes and one published alternate as a negative control."""

from pathlib import Path
import gzip, json, sys
from io import BytesIO
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, 'dev/av/identity')
from judge import decide, method, RELIEF

root = Path(sys.argv[1])
target = root / 'contrast'
target.mkdir(exist_ok=True)
pictures = {}
for folder, cases in [
  (root / 'hold1/blind', {'day0', 'day1', 'night1'}),
  (Path('docs/data/av/70a/gt2/blind'), {'day0'}),
]:
  keys = json.loads((folder / 'private/register.json').read_bytes())['register']
  for filename, row in keys.items():
    k = row['case']
    if k not in cases:
      continue
    path = folder / 'private' / Path(filename).name
    pictures['control' if len(cases) == 1 else k] = path.read_bytes()
for test in RELIEF:
  data = decide(pictures, True, True, True, test)
  for k, pic in pictures.items():
    value = data[k]
    f = value['features']
    locations = f.get(test)
    print(test, k, value['choice'], locations, [(name, n) for n, name, _ in value['ranking'][:2]])
    im = Image.open(BytesIO(pic)).convert('RGB')
    y, x = np.where(np.asarray(im)[:, :, 0] < 255)
    l, r, t, b = map(int, (x.min(), x.max() + 1, y.min(), y.max() + 1))
    draw = ImageDraw.Draw(im)
    if test == 'scoop':
      centre = (l + r) // 2
      a, c = locations or [int((r - l) * 0.13)] * 2
      draw.rectangle((centre - a, t - 1, centre + c, t + int((b - t) * 0.1)), outline='#168661', width=2)
    else:
      for i, j in locations or [(0, int(0.336 * (r - l)))]:
        draw.rectangle(
          (l + i, t + int((b - t) * 0.55), l + j, t + int((b - t) * 0.735)), outline='#ab6021', width=2
        )
    im.crop((l - 12, t - 13, r + 12, b + 13)).save(target / (test + '-' + k + '.jpg'), quality=97)
  (target / (test + '.json.gz')).write_bytes(
    gzip.compress(json.dumps([method(True, True, True, test), data]).encode(), mtime=0)
  )
