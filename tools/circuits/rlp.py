# /// script
# dependencies = ["numpy", "pillow", "scipy"]
# ///
"""Rebuild a visual survey from the listed GeoTIFFs. No network or road writes.

Run uv run tools/circuits/rlp.py eifel /path/to/verified/tiles from the repository.
©GeoBasis-DE / LVermGeoRP 2026, dl-de/by-2-0, www.lvermgeo.rlp.de [Daten bearbeitet]
"""

import csv
import hashlib
import json
import struct
import sys
import zlib
from pathlib import Path

import numpy as np
from courses import gp, north, smooth, south
from PIL import Image
from scipy.ndimage import maximum_filter
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'haruna'))
from runoff import runoff

COMPILERS = {'eifel': ('gp', gp), 'ahr': ('north', north), 'hohe': ('south', south)}
STEP = 8
N = 1000 // STEP
VOID = -(2**23)


def sources(name, folder):
  directory = Path('docs/data/av/courses-416') / name
  result = {}
  with (directory / 'tiles.csv').open() as f:
    for row in csv.DictReader(f):
      tile = row['tile']
      kind, zone, e, n, res, state, _year = tile.split('_')
      assert (zone, res, state) == ('32', '1', 'rp')
      key = (int(e), int(n))
      entry = result.setdefault(key, {})
      assert kind in ('dgm1', 'dom1') and kind not in entry
      entry[kind] = (folder / tile, row['sha256'])
  return result


def pixels(source, e, n):
  file, expected = source
  assert hashlib.sha256(file.read_bytes()).hexdigest() == expected, file
  with Image.open(file) as image:
    assert image.mode == 'F' and image.size == (1000, 1000)
    assert 25832 in image.tag_v2[34735]
    assert image.tag_v2[33922][3:5] == (e * 1000, (n + 1) * 1000)
    assert image.tag_v2[33550][:2] == (1, 1)
    data = np.asarray(image, dtype=np.float64)
  assert np.all((data > 0) & (data < 1100)), file
  return data.reshape(N, STEP, N, STEP).transpose(0, 2, 1, 3).reshape(N, N, STEP * STEP)


def lattice(tiles, historical=False):
  left, right = min(e for e, _ in tiles), max(e for e, _ in tiles) + 1
  bottom, top = min(n for _, n in tiles), max(n for _, n in tiles) + 1
  shape = ((top - bottom) * N, (right - left) * N)
  cm = np.full(shape, VOID, dtype=np.int32)
  canopy = None if historical else np.zeros((*shape, 2), dtype=np.uint8)
  for (e, n), items in tiles.items():
    x, z = (e - left) * N, (top - 1 - n) * N
    at = np.s_[z : z + N, x : x + N]
    bare = pixels(items['dgm1'], e, n)
    cm[at] = np.rint(np.median(bare, axis=2) * 100).astype(np.int32)
    if canopy is None:
      # A present-day tree line or paddock would contradict the historic map.
      assert 'dom1' not in items
      continue
    excess = pixels(items['dom1'], e, n) - bare
    # An upper order statistic resists isolated noise, e.g. wires over turf.
    canopy[at][..., 0] = np.clip(np.rint(np.partition(excess, 55, axis=2)[..., 55] * 4), 0, 255)
    canopy[at][..., 1] = (excess > 3).sum(axis=2)
  return (left - 354) * 1000, (5578 - top) * 1000, cm, canopy


def georeference(track, compiler):
  # Invert the existing uniform race-distance normalisation. Recover the
  # vertical datum from the compiler, not from the ground beneath a bridge.
  pack = json.loads(Path(f'public/circuits/{track}.json').read_bytes())
  road = np.array(pack['points'][:-1])
  data = np.loadtxt(Path(__file__).with_name(track + '.csv'), delimiter=',')
  path = np.array(compiler()[0])[:, :3]
  scale = np.sum(road[:, [1, 3]] * path[:, [0, 2]]) / np.sum(path[:, [0, 2]] ** 2)
  # A minority of road stations cross interpolated spans. The others share one offset.
  offsets = smooth(data[:, 1], 3.5) - path[:, 1]
  datum = np.median(offsets)
  assert np.count_nonzero(np.abs(offsets - datum) < 0.001) > len(path) / 2
  assert np.max(np.abs(road[:, 1:4] - path * scale)) < 0.002
  return road, scale, datum


def drainage(cm, x, z, road, scale):
  # Every intercepted road is an outlet. An estimated wet foot is a colour
  # and plant cue only. The pipes and the water table are not in the survey.
  zz, xx = np.indices(cm.shape)
  cells = np.stack((x + STEP * (xx + 0.5), z + STEP * (zz + 0.5)), axis=-1)
  d, k = cKDTree(road[:, [1, 3]]).query(cells * scale)
  apron = np.maximum(road[k, 4], road[k, 5]) + road[k, 7]
  mask = d < apron + 0.71 * STEP * scale
  assert (cm[mask] != VOID).all()
  fill, to, area = runoff(cm, mask, STEP, STEP)
  assert np.all(to[mask] < 0)
  wet = np.clip(np.log2(np.maximum(area, 64) / 192) / 6, 0, 1) / (1 + fill / 80)
  wet[mask | (cm == VOID)] = 0
  proxy = 0.6 * wet + 0.4 * maximum_filter(wet, size=3)
  proxy[mask | (cm == VOID)] = 0
  return np.rint(proxy * 255).astype(np.uint8)


def compile_layers(name, folder):
  road, scale, datum = georeference(*COMPILERS[name])
  x, z, cm, surface = lattice(sources(name, folder), historical=name == 'hohe')
  wet = drainage(cm, x, z, road, scale)
  # Zero elevation marks an empty cell. Little-endian heights in 2 cm steps.
  ground = np.zeros((*cm.shape, 3), dtype=np.uint8)
  quant = np.where(cm == VOID, 0, (cm + 1) // 2)
  ground[:, :, 0] = quant & 255
  ground[:, :, 1] = quant >> 8
  ground[:, :, 2] = wet
  base = Path('public/av/venues')
  print(name, cm.shape, 'occupied', np.sum(cm != VOID), 'scale', scale, 'datum', datum)
  for key, band in [('ground', ground), ('surface', surface)]:
    if band is None:
      continue
    prefix = struct.pack('<4shhHHff', b'RLP1', x, z, cm.shape[1], cm.shape[0], scale, datum)
    output = prefix + zlib.compress(band.tobytes(), level=9)
    file = base / (name + '-' + key + '.bin')
    file.write_bytes(output)
    print(file, len(output), hashlib.sha256(output).hexdigest())


if __name__ == '__main__':
  compile_layers(sys.argv[1], Path(sys.argv[2]))
