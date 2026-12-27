"""Compare one failed daytime and night crop with two separate published counterexamples."""

from pathlib import Path
import gzip, json, sys
from io import BytesIO
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, 'dev/av/identity')
from judge import decide, method, FENCES

root = Path(sys.argv[1])
out = root / 'contrast'
out.mkdir(exist_ok=True)
images = {}
for folder, tag, wanted in [
  (root / 'hold1', '', ('night1', 'day1')),
  (Path('docs/data/av/70b'), 'electric', ('day0',)),
  (Path('docs/data/av/70c'), 'six', ('day1',)),
]:
  p = folder / 'blind/private'
  for f, r in json.loads((p / 'register.json').read_bytes())['register'].items():
    if r['case'] in wanted:
      images[tag or r['case']] = (p / Path(f).name).read_bytes()
for test in FENCES:
  values = decide(images, True, True, True, test)
  for tag, pic in images.items():
    img = Image.open(BytesIO(pic)).convert('RGB')
    y, x = np.where(np.asarray(img)[:, :, 0] < 255)
    x0, x1, y0, y1 = x.min(), x.max() + 1, y.min(), y.max() + 1
    draw = ImageDraw.Draw(img)
    w = x1 - x0
    h = y1 - y0
    for i, sign in enumerate([1, -1]):
      start = [x0, x1][i]
      x, y, z = [(int(w * 0.066), 0, int(0.461 * h)), (int(0.245 * w), int(0.35 * w), int(0.052 * h))][
        test == 'crowns'
      ]
      left, right = sorted([start + x * sign, start + y * sign])
      draw.rectangle((left, y0, right, y0 + z), outline='#169372', width=2)
    img.crop((x0 - 12, y0 - 12, x1 + 12, y1 + 12)).save(out / (test + '-' + tag + '.jpg'), quality=97)
  (out / (test + '.json.gz')).write_bytes(
    gzip.compress(json.dumps([method(True, True, True, test), values]).encode(), mtime=0)
  )
