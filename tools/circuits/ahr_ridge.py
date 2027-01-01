# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy==2.6.0", "tifffile==2026.12.12", "imagecodecs==2026.11.11"]
# ///
"""Rebuild the outer Eifel ground from sparse DGM1 strips and the existing Ahr grid.

uv run tools/circuits/ahr_ridge.py <scratch directory>
©GeoBasis-DE / LVermGeoRP 2026, dl-de/by-2-0, www.lvermgeo.rlp.de [Daten bearbeitet]
"""

import csv
import hashlib
import io
import math
import struct
import subprocess
import sys
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from xml.etree import ElementTree

import numpy as np
import tifffile

VENUE = Path('public/av/venues')
SOURCES = Path('docs/data/av/ahr-ridge/tiles.csv')
BASE = 'https://geobasis-rlp.de/data/dgm1/current/'
HEADER = 6000
CENTRES = np.arange(20, 1000, 40)


def download(url, *args):
  return subprocess.check_output(['curl', '-fsS', '--max-time', '45', '--retry', '2', *args, url])


def select(folder):
  # Bearings about the midpoint of the two camera poses, including the turn
  # and a buffer for movement, the tile diagonal and the last mesh cell.
  available = {}
  for county in ('07131', '07233'):
    meta = f'dgm1_tif_{county}.meta4'
    if not (folder / meta).exists():
      (folder / meta).write_bytes(download(BASE + 'meta4/' + meta))
    for item in ElementTree.parse(folder / meta).findall('{*}file'):
      name = item.attrib['name']
      if not name.endswith('.tif'):
        continue
      e, n = map(int, name.split('_')[2:4])
      assert item.findtext('{*}url') == BASE + 'tif/' + name
      available[e, n] = county, name, int(item.findtext('{*}size')), item.findtext('{*}hash')
  for e in range(341, 364):
    for n in range(5569, 5591):
      x, y = e * 1000 + 500 - 352400, n * 1000 + 500 - 5580000
      if math.hypot(x, y) < 10950 and min(y - 0.32 * x, y - 0.84 * x) > -1700:
        yield (e, n), available[e, n]


def strips(page):
  # Each LZW strip contains two full rows. Read four rows centred on each
  # sample, skipping the intervening 36 m. A strip's predictor resets by row.
  for centre in CENTRES:
    i = int(centre // 2 - 1)
    yield page.dataoffsets[i], page.dataoffsets[i + 1] + page.databytecounts[i + 1], i


def sparse_tile(folder, info, e, n):
  _, name, size, _ = info
  url = BASE + 'tif/' + name
  cache = folder / (name + '.strips')
  saved = cache.read_bytes() if cache.exists() else b''
  header = saved[:HEADER] or download(url, '--max-filesize', str(HEADER), '-r', f'0-{HEADER - 1}')
  assert len(header) == HEADER
  with tifffile.TiffFile(io.BytesIO(header)) as tif:
    page = tif.pages[0]
    geo = page.geotiff_tags
    assert page.shape == (1000, 1000) and page.rowsperstrip == 2
    assert (geo['ProjectedCSTypeGeoKey'], geo['VerticalCSTypeGeoKey']) == (25832, 7837)
    assert geo['GTRasterTypeGeoKey'] == 1 and geo['ModelPixelScale'][:2] == [1, 1]
    assert geo['ModelTiepoint'][3:5] == [1000 * e, 1000 * (n + 1)]
    if not saved:
      ranges = ','.join(f'{a}-{b - 1}' for a, b, _ in strips(page))
      body = download(url, '--max-filesize', '524288', '-r', ranges)
      boundary = body.lstrip(b'\r\n').split(b'\r\n', 1)[0]
      chunks = [header]
      for part, (a, b, _) in zip(body.split(boundary)[1:-1], strips(page), strict=True):
        fields, payload = part.split(b'\r\n\r\n', 1)
        assert f'bytes {a}-{b - 1}/{size}'.encode() in fields
        assert len(payload) == b - a + 2 and payload.endswith(b'\r\n')
        chunks.append(payload[:-2])
      saved = b''.join(chunks)
    pos = HEADER
    rows = []
    for _, _, i in strips(page):
      for j in (i, i + 1):
        stop = pos + page.databytecounts[j]
        rows.append(page.decode(saved[pos:stop], j)[0].reshape(2, 1000))
        pos = stop
    assert pos == len(saved)
    block = np.array(rows).reshape(25, 4, 25, 40)[:, :, :, 16:24]
    assert np.all((block > 0) & (block < 1100))
    if not cache.exists():
      cache.write_bytes(saved)
    return np.rint(np.median(block, axis=(1, 3)) * 10), hashlib.sha256(saved).hexdigest()


def compile_ridge(folder):
  folder.mkdir(parents=True, exist_ok=True)
  old = (VENUE / 'ahr-ground.bin').read_bytes()
  assert (
    hashlib.sha256(old).hexdigest()
    == 'afa2d28397d48e6eaf141c6a21144c0072522e1c52b03bbbf845037ddd7f892f'
  )
  _, x0, z0, w, h, scale, datum = struct.unpack('<4shhHHff', old[:20])
  inner = np.ndarray((h, w), '<u2', zlib.decompress(old[20:]), strides=(3 * w, 3))
  selected = dict(select(folder))
  with Path('docs/data/av/courses-416/ahr/tiles.csv').open() as old_tiles:
    existing = {row['url']: row['sha256'] for row in csv.DictReader(old_tiles)}
  left, right = min(e for e, n in selected), max(e for e, n in selected) + 1
  bottom, top = min(n for e, n in selected), max(n for e, n in selected) + 1
  heights = np.zeros(((top - bottom) * 25, (right - left) * 25), dtype='<u2')

  def read(key):
    e, n = key
    county, name, size, published = selected[key]
    x, z = ((e - 354) * 1000 - x0) // 8, ((5577 - n) * 1000 - z0) // 8
    if 0 <= x < w and 0 <= z < h and inner[z, x]:
      assert existing[BASE + 'tif/' + name] == published
      samples = inner[z + 2 : z + 125 : 5, x + 2 : x + 125 : 5]
      assert samples.min() > 0
      tile, digest = np.rint(samples / 5), 'ahr-ground.bin'
    else:
      tile, digest = sparse_tile(folder, selected[key], e, n)
    i, j = (e - left) * 25, (top - 1 - n) * 25
    heights[j : j + 25, i : i + 25] = tile
    return county, BASE + 'tif/' + name, size, published, digest

  table = io.StringIO()
  writer = csv.writer(table, lineterminator='\n')
  writer.writerow(['county', 'url', 'bytes', 'publisher_sha256', 'strips_sha256_or_existing'])
  with ThreadPoolExecutor(max_workers=3) as workers:
    writer.writerows(workers.map(read, selected))
  if SOURCES.exists() and SOURCES.read_text() != table.getvalue():
    raise ValueError('Source revision changed. Do not mix tile editions.')
  SOURCES.write_text(table.getvalue())
  origin = ((left - 354) * 1000 + 20, (5578 - top) * 1000 + 20)
  header = struct.pack('<4shhHHff', b'AHR1', *origin, *heights.shape[::-1], scale, datum)
  output = header + zlib.compress(heights.tobytes(), level=9)
  print(len(selected), origin, heights.shape, len(output), hashlib.sha256(output).hexdigest())
  (VENUE / 'ahr-ridge.bin').write_bytes(output)


if __name__ == '__main__':
  compile_ridge(Path(sys.argv[1]))
