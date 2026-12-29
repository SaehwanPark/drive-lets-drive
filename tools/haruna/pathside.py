# /// script
# dependencies = ["pillow"]
# ///
"""Extract only the continuous 4 m strip around the established road.

Pass a directory with the nine source height tiles in sources.csv. PNGs
are numeric signed centimetres at pixel centres. No imagery is decoded
into the game. Both shoulders of each station use the same datum.
"""

import csv
import hashlib
import json
import math
import sys
from pathlib import Path

from PIL import Image

root = Path(__file__).resolve().parents[2]
here = root / 'docs/data/av/haruna-415/route'
with (here / 'sources.csv').open() as f:
  tiles = {}
  for row in csv.DictReader(f):
    if row['kind'] != 'dem5a_png/15':
      continue
    path = Path(sys.argv[1]) / Path(row['file']).name
    assert hashlib.sha256(path.read_bytes()).hexdigest() == row['sha256']
    x, y = row['url'].removesuffix('.png').split('/')[-2:]
    with Image.open(path) as raster:
      tiles[int(x), int(y)] = raster.convert('RGB')


def height(x, z):
  u = ((138.9 + x / 89603 + 180) / 360) * 8388608 - 0.5
  v = (1 - math.asinh(math.tan(math.radians(36.49 - z / 110968))) / math.pi) * 4194304 - 0.5
  a, b = math.floor(u), math.floor(v)

  def knot(i, j):
    tile = tiles[i // 256, j // 256]
    n = int.from_bytes(bytes(tile.getpixel((i % 256, j % 256))), 'big', signed=True)
    if n == -(2**23):
      raise ValueError((x, z, i, j))
    return n - 69000

  def row(j):
    return knot(a, j) * (a + 1 - u) + knot(a + 1, j) * (u - a)

  return round(row(b) * (b + 1 - v) + row(b + 1) * (v - b))


points = json.loads((root / 'public/circuits/haruna.json').read_text())['points']


def strip():
  # Exclude sectors outside the 72 m collar. Keep disjoint ranges
  # separate when the road returns on the far side of a ravine.
  spacing = 4
  margin = 72
  cells = {}
  for _, x, _, z, *_ in points[::2]:
    for iz in range(math.ceil((z - margin) / spacing), math.floor((z + margin) / spacing) + 1):
      half = math.sqrt(max(0, margin**2 - (z - iz * spacing) ** 2))
      cells.setdefault(iz, set()).update(
        range(math.ceil((x - half) / spacing), math.floor((x + half) / spacing) + 1)
      )
  rows = []
  for iz, line in sorted(cells.items()):
    last = None
    for ix in sorted(line):
      if last is None or ix != last + 1:
        row = [ix * spacing, iz * spacing]
        rows.append(row)
      row.append(height(ix * spacing, iz * spacing))
      last = ix
  return {'step': spacing, 'rows': rows}


out = root / 'src/data/generated/haruna-shoulders.json'
result = strip()
out.write_text(json.dumps(result, separators=(',', ':')) + '\n')
print(len(result['rows']), sum(len(row) - 2 for row in result['rows']))
