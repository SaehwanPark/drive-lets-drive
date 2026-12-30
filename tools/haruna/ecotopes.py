# /// script
# dependencies = ["numpy", "scipy", "pillow"]
# ///
"""Derive placement cues from the GSI DEM. Run from the repository root."""

import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from runoff import runoff
from scipy import ndimage
from scipy.spatial import cKDTree

HERE = Path('docs/data/av/haruna-ecotopes')
X0, Y0 = 29025, 12810
STEP = 8


def read_dem():
  dem = np.full((1280, 1024), -(2**23), dtype=np.int32)
  loaded = set()
  with (HERE / 'sources.csv').open() as f:
    for item in csv.DictReader(f):
      if item['kind'] != 'dem5a_png/15':
        continue
      a, b = item['url'].removesuffix('.png').split('/')[-2:]
      i, j = int(b) - Y0, int(a) - X0
      if not (0 <= i < 5 and 0 <= j < 4):
        continue
      file = Path(item['file'])
      if len(sys.argv) > 1:
        file = Path(sys.argv[1]) / file.name
      assert hashlib.sha256(file.read_bytes()).hexdigest() == item['sha256'], file
      with Image.open(file) as raster:
        rgb = np.asarray(raster.convert('RGB'), dtype=np.int32)
        cm = rgb @ [65536, 256, 1]
        cm[cm >= 2**23] -= 2**24
        dem[i * 256 : (i + 1) * 256, j * 256 : (j + 1) * 256] = cm
      loaded.add((i, j))
  assert len(loaded) == 20
  u = (np.arange(1024) + X0 * 256 + 0.5) / 8388608
  v = (np.arange(1280) + Y0 * 256 + 0.5) / 8388608
  x = (u * 360 - 180 - 138.9) * 89603
  z = (36.49 - np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * v))))) * 110968
  return x, z, dem


def fields(cm, road, dx, dz):
  fill, to, area = runoff(cm, road, dx, dz)
  valid = cm != -(2**23)
  if not valid.all():
    # Void shorelines stop the flow. Borrow a dry-land height for the
    # gradient kernel only, never for the drainage graph or exported knots.
    nn = ndimage.distance_transform_edt(~valid, return_distances=False, return_indices=True)
    cm = cm[tuple(nn)]
  h = cm * 0.01
  width = (5 / dz, 5 / dx)
  local = ndimage.gaussian_filter(h, width)
  south, east = np.gradient(local, dz, dx)
  slope = np.degrees(np.arctan(np.hypot(south, east)))
  north = south / np.hypot(0.15, np.hypot(south, east))
  horizon = ndimage.gaussian_filter(h, (32 / dz, 32 / dx))
  relief = np.tanh((local - horizon) / 4.8)
  # Catchment, not observed discharge. Downweight deep artificial fills.
  stream = np.clip(np.log2(np.maximum(area, 1) / 65) / 7.3, 0, 1) / (1 + fill / 145)
  stream[road] = 0
  # Dilate by just one pixel on the same side. Neither the stream itself
  # nor the interpolation grid is ever used to draw a road crossing.
  water = 0.32 * stream + 0.68 * ndimage.maximum_filter(stream, size=3)
  water[road] = 0
  print(
    'DEM spacing',
    dx,
    dz,
    'void',
    (~valid).sum(),
    'outlets',
    (to < 0).sum(),
    'road cells',
    road.sum(),
    'filled',
    (fill > 0).sum(),
    'over 1m',
    (fill > 100).sum(),
  )
  return (h, slope, north, relief, water), (fill, to, area)


def quantize(channels):
  h, slope, north, relief, water = channels

  def q(v, n):
    return np.rint(np.clip(v, 0, n)).astype(np.uint32)

  return (
    q((h - 600) / 4, 255)
    | (q(slope * 0.5, 31) << 8)
    | (q(15 + north * 15, 30) << 13)
    | (q(63 + relief * 63, 126) << 18)
    | (q(water * 127, 127) << 25)
  )


def knots(x, z, stations, channels, valid):
  # Group successive x samples per scanline for sparse, world-fixed
  # addresses. Two overlapping hairpins must see the very same slope.
  X, Z = np.meshgrid(np.arange(-1600, 1784, STEP), np.arange(-1552, 2152, STEP))
  p = np.stack([X, Z], axis=-1)
  distance, _ = stations.query(p, distance_upper_bound=176)
  near = np.isfinite(distance)
  u = np.interp(X[near], x, np.arange(len(x)), left=-1, right=-1)
  v = np.interp(Z[near], z, np.arange(len(z)), left=-1, right=-1)
  assert min(u.min(), v.min()) >= 0

  def sample(a):
    return ndimage.map_coordinates(a, (v, u), order=1)

  samples = [sample(ch) for ch in channels]
  values = np.zeros_like(X, dtype=np.uint32)
  values[near] = quantize(samples)
  near[near] = sample(valid.astype(float)) > 0.999
  rows = []
  for j, line in enumerate(near):
    ends = np.flatnonzero(np.diff(np.r_[False, line, False]))
    for start, end in ends.reshape(-1, 2):
      rows.append([int(X[j, start]), int(Z[j, start]), *values[j, start:end].tolist()])
  print(
    'knots',
    near.sum(),
    'minimum / maximum',
    [(round(float(s.min()), 2), round(float(s.max()), 2)) for s in samples],
  )
  return {'step': STEP, 'rows': rows}


def describe(x, z, path, channels, drainage):
  fill, to, area = drainage
  right = np.gradient(path, axis=0)[:, ::-1] * [-1, 1]
  right /= np.linalg.norm(right, axis=1)[:, None]
  with (HERE / 'profiles.csv').open('w') as f:
    table = csv.writer(f, lineterminator='\n')
    table.writerow(
      [
        'station',
        'side_m',
        'x',
        'z',
        'altitude',
        'slope_deg',
        'north',
        'relief',
        'wetness',
        'fill_m',
        'd8_dx',
        'd8_dz',
        'area_m2',
      ]
    )
    with (HERE / '../haruna-415/route/heights.csv').open() as src:
      stations = [int(row['station']) for row in csv.DictReader(src)]
    for k in stations:
      for r in (-42, -16, -8, 8, 16, 42):
        a, b = path[k] + r * right[k]
        j, i = np.argmin(abs(x - a)), np.argmin(abs(z - b))
        v, u = divmod(int(to[i, j]), len(x)) if to[i, j] >= 0 else (i, j)
        table.writerow(
          [
            k,
            r,
            round(x[j], 1),
            round(z[i], 1),
            *(round(ch[i, j], 3) for ch in channels),
            round(fill[i, j] * 0.01, 2),
            u - j,
            v - i,
            round(area[i, j]),
          ]
        )


def ravine(x, z, cm):
  """Retain the opposite slopes beyond the former 43 m road survey."""
  west, north, step = -1184, -1856, 16
  cols = np.arange(west, 1920 + 1, step)
  rows = np.arange(north, 1184 + 1, step)
  u = np.interp(cols, x, np.arange(len(x)))
  v = np.interp(rows, z, np.arange(len(z)))
  points = np.meshgrid(v, u, indexing='ij')
  heights = ndimage.map_coordinates(cm, points, order=1) - 69000
  assert heights.min() > -25000 and heights.max() < 100000
  return {'west': west, 'north': north, 'step': step, 'centimetres': heights.tolist()}


def main():
  x, z, cm = read_dem()
  points = np.array(json.loads(Path('public/circuits/haruna.json').read_text())['points'])
  assert np.all(points[:, [4, 5]] + points[:, 7:8] == 4)
  path = points[:, [1, 3]]
  stations = cKDTree(path)
  distance, _ = stations.query(np.stack(np.meshgrid(x, z), axis=-1), distance_upper_bound=4.4)
  road = np.isfinite(distance)
  channels, drainage = fields(cm, road, np.diff(x).mean(), np.diff(z).mean())
  data = knots(x, z, stations, channels, cm != -(2**23))
  data['flank'] = ravine(x, z, cm)
  describe(x, z, path, channels, drainage)
  dest = Path('src/data/generated/haruna-ecotopes.json')
  dest.write_text(json.dumps(data, separators=(',', ':')) + '\n')


if __name__ == '__main__':
  main()
