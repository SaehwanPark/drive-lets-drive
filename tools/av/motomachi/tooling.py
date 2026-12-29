"""One continuous bumper skin around each of the five front and three rear dies."""

import itertools
from math import sqrt

from kit import mesh
from profiles import blend, mix, samples, smooth, stations

from .shoulders import FORE, TAIL, point

# Face section: ordinate on the fender, height at centre, longitudinal projection.
bow = stations(
  [
    (0.19, 0.233, -2.253),
    (0.215, 0.247, -2.285),
    (0.245, 0.273, -2.301),
    (0.38, 0.384, -2.32),
    (0.445, 0.446, -2.334),
    (0.489, 0.486, -2.34),
    (0.521, 0.515, -2.335),
    (0.584, 0.565, -2.322),
    (0.663, 0.619, -2.29),
    (0.759, 0.668, -2.239),
    (0.829, 0.687, -2.205),
    (0.9, 0.706, -2.167),
  ]
)
stern = stations(
  [
    (0.19, 0.232, 2.237),
    (0.216, 0.251, 2.278),
    (0.238, 0.274, 2.293),
    (0.284, 0.312, 2.29),
    (0.422, 0.448, 2.328),
    (0.488, 0.508, 2.339),
    (0.526, 0.54, 2.34),
    (0.568, 0.578, 2.311),
    (0.586, 0.592, 2.28),
    (0.659, 0.655, 2.272),
    (0.748, 0.729, 2.26),
    (0.813, 0.796, 2.246),
    (0.9, 0.88, 2.206),
  ]
)
# A vertical band for each die, from outside of the panel towards the radiator.
DIES = {
  'Mouth': (0, 0.347, 0.538, 0.084, 7),
  'Brow': (0.663, 0.653, 0.245, 0.113, 4.95),
  'Cooler': (0.787, 0.383, 0.100, 0.097, 3.75),
  'Jewel': (0.598, 0.685, 0.341, 0.089, 4.15),
  'Tablet': (0, 0.39, 0.571, 0.111, 8),
}


def face(front, u, v, inset=0):
  end = FORE if front else TAIL
  x, y, z = point(1, end, v, not front)
  mid, nose = (bow if front else stern)(v)
  # Round the intersection with the front/rear wings without pinching
  # the centre of the panel. The final 4% approaches a tangent at the side.
  a = min(1, abs(u))
  ease = 1 - sqrt(1 - a**4)
  weight = 0.39 * a * a + 0.61 * ease
  dy = mix(mid, y, a * a * (1 - 0.29 * ease) + 0.29 * ease)
  if not front:
    # The apron kicks up over the single left-hand finisher.
    dy += 0.038 * smooth((0.12 - abs(u * x + 0.701)) / 0.069) * smooth((0.31 - v) / 0.12)
  z = mix(nose, end, weight)
  return (u * x, dy, z + (inset if front else -inset))


def brink(name, side, a, b, k=1):
  cx, cy, w, h, _ = DIES[name]
  if name == 'Brow':
    u = cx + w * k * a * (1 - 0.047 * b) + 0.008 * b
    v = cy + h * k * b - 0.016 * a * a - 0.006 * a - 0.008 * a * b
  elif name == 'Cooler':
    u = cx + w * k * a * (1 + 0.107 * b) + 0.009 * b
    v = cy + h * k * b + 0.011 * a
  elif name == 'Mouth':
    u = w * k * a * (1 + 0.055 * b)
    v = cy + h * k * b - 0.01 * a * a
  elif name == 'Tablet':
    u = w * k * a * (1 + 0.046 * b)
    v = cy + h * k * b + 0.005 * a * a
  else:
    u = cx + w * k * a * (1 - 0.052 * b)
    v = cy + h * k * b + 0.017 * a - 0.008 * a * a - 0.004 * a * b
  return side * u, v


def line(name, s, u, v):
  cx, cy, w, h, power = DIES[name]
  a = (u * s - cx) / w
  b = (v - cy) / h
  r = (abs(a) ** power + abs(b) ** power) ** (1 / power)
  return a / r, b / r


def form(front, frame, m):
  points = []
  indices = {}
  faces = []
  rings = {}

  def at(uv, depth=0):
    key = tuple(round(c, 7) for c in (*uv, depth))
    if key not in indices:
      indices[key] = len(points)
      points.append(face(front, *uv, depth))
    return indices[key]

  def panel(a, b, c, d):
    faces.append((a, d, c, b) if front else (a, b, c, d))

  def patch(l, r, lo, hi, name='', s=1):
    us = [u for u in columns if l - 1e-7 <= u <= r + 1e-7]
    vs = [v for v in rows if lo - 1e-7 <= v <= hi + 1e-7]
    if not name:
      for x, y in itertools.pairwise(us):
        for a, b in itertools.pairwise(vs):
          panel(at((x, a)), at((y, a)), at((y, b)), at((x, b)))
      return
    rim = (
      [(u, lo) for u in us[:-1]]
      + [(r, v) for v in vs[:-1]]
      + [(u, hi) for u in us[:0:-1]]
      + [(l, v) for v in vs[:0:-1]]
    )
    d = [line(name, s, *p) for p in rim]
    rings[name, s] = d
    prev = [at(p) for p in rim]

    def strip(cur):
      nonlocal prev
      for i in range(len(cur)):
        panel(prev[i - 1], prev[i], cur[i], cur[i - 1])
      prev = cur

    vent = name in ('Mouth', 'Cooler', 'Tablet')
    for t in (0.18, 0.36, 0.56, 0.735, 0.861, 0.936, 1):
      strip([at(blend(p, brink(name, s, a, b), t)) for p, (a, b) in zip(rim, d, strict=True)])
    roll = (
      [(0.963, 0.004), (0.903, 0.015), (0.853, 0.036), (0.826, 0.074)]
      if vent
      else [(0.994, 0.001), (0.988, 0.005), (0.978, 0.021)]
    )
    for k, depth in roll:
      strip([at(brink(name, s, a, b, k), depth) for a, b in d])

  split = 0.614 if front else 0.658
  columns = sorted(
    set(
      samples(-split, split, 44)
      + samples(split, 1, 24)[1:]
      + samples(-1, -split, 24)[:-1]
      + [-0.996, -0.999, 0.996, 0.999]
    )
  )
  low, hi, band = (0.221, 0.511, 0.792) if front else (0.244, 0.542, 0.829)
  rows = (
    samples(0.19, low, 4)
    + samples(low, hi, 29)[1:]
    + samples(hi, band, 33)[1:]
    + samples(band, 0.90, 12)[1:]
  )
  patch(-1, 1, 0.19, low)
  patch(-split, split, low, hi, 'Mouth' if front else 'Tablet')
  for s in (-1, 1):
    patch(*sorted([s * split, s]), low, hi, 'Cooler' if front else '', s)
    patch(*sorted([0, s]), hi, band, 'Brow' if front else 'Jewel', s)
  patch(-1, 1, band, 0.90)
  mesh('FrontApron' if front else 'BackApron', points, faces, m['coat'], frame, smooth=True)
  return rings


def build(frame, m):
  return {**form(True, frame, m), **form(False, frame, m)}
