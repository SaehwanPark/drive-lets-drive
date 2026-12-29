"""Splitters, the single central radiator and low brush with the arch."""

from math import pi, sin

from kit import mesh, mount
from meuspath.form import (
  boxpath,
  centre,
  curve,
  ease,
  molded,
  outer,
  run,
  seam,
  skin,
  xyz,
)

from .extractor import grating, lid
from .surface import bevel_rect, edge, panel, sides

BOTTOM, LEVEL = 131, 417


def mouth(t, h):
  u = (h - BOTTOM) / (LEVEL - BOTTOM)
  return (
    t * (797 - 43 * u),
    h - 54 * u**3 * (1 - ease(0.58, 0.88, abs(t))),
    -2227 - 8 * u + (65 + 15 * u) * t * t + 17 * sin(pi * u),
  )


def crest(s, t):
  if t <= 0.56:
    return lid(s, t / 0.56, -2115)
  return panel(s, (1 - t) / 0.44, -2115)


def bridge(s, t):
  a = crest(s, t)
  b = mouth(s * t, LEVEL)
  x, y, z = a
  return [
    a,
    (x + 0.43 * s * t, y - 4, z - 4),
    (x + (751 * t * s - x) * 0.32, y - 26, z - 39 + 23 * t**3),
    (s * t * 759, 440 + 43 * t * t, -2227 + 77 * t * t),
    (s * t * 758, 398 + 57 * t * t, -2245 + 89 * t * t),
    (s * t * 757, 12 + b[1], -2242 + 85 * t * t),
    b,
  ]


def flank(s, w, h):
  # At zero this is the side edge of the radiator surround, at one
  # the straight cut at the wheel arch. The fender seam retreats into it.
  z0 = -2115 + 375 * w
  x, _ = edge(z0)
  x0, _, z = mouth(1, h)
  d = curve([(131, 37), (230, 6), (350, 2), (554, 0)], h)[0]
  bend = ease(0, 0.37, w)
  k = (1 - w) ** 3
  target = x - d
  return s * (target + (x0 - 758 + d) * k + 12 * sin(pi * w) * (1 - bend)), h, z0 + (z + 2115) * k


def wrap(s, j, p, m):
  rows = [bridge(s, t) for t in sorted({*run(0, 0.56, 24), *run(0.56, 1, 24)})]
  seam(
    'CoverLine' + j,
    [r[0] for r in rows[24:]] + [(s * edge(z)[0], edge(z)[1], z) for z in run(-2114, -1643, 26)],
    1.42,
    m['gasket'],
    p,
  )
  contour = bridge(s, 1)
  side = []
  for w in run(0, 1, 46):
    z = -2115 + w * 375
    x, y = edge(z)
    bottom = flank(s, w, LEVEL)
    row = []
    for t, q in enumerate(contour[:-1]):
      a = (527 - q[1]) / (527 - LEVEL)
      h = LEVEL + (y - LEVEL) * (1 - a)
      solid = (s * (x - 2 * a), h, z)
      v = outer(q, solid, 1 - (1 - w) ** 3)
      plane = outer((s * x, y, z), bottom, a)
      row.append(
        (
          plane[0]
          + (q[0] - (758 - 4 * a) * s) * (1 - w) ** 6
          + 1.1 * s * sin(pi * w) * sin(pi * a),
          v[1] + (1 - w) ** 3 * (y - 527) * (1 - a),
          z + (q[2] + 2115) * (1 - w) ** 3,
        )
      )
    side.append([*row, bottom, *[flank(s, w, h) for h in (394, 350, 269, 230, 160, 131)]])
  # One sheet crosses both the lip and its return. Relax just the corner
  # between the hard boundaries to carry highlights around the turn.
  shoulder = [*rows[:-1], *side]
  span = len(rows) - 1
  for _ in range(28):
    changed = []
    for i in range(span - 13, span + 23):
      row = shoulder[i]
      for k in range(1, (6 if i <= span else 9)):
        if i == span + 1 and k > 6:
          continue
        a = shoulder[i - 1][k]
        b = shoulder[i + 1][k]
        along = outer(a, b, 0.5)
        r = row[k]
        t = (r[1] - row[k - 1][1]) / (row[k + 1][1] - row[k - 1][1])
        across = outer(row[k - 1], row[k + 1], t)
        centreline = outer(along, across, 0.228)
        amount = ease(span - 13, span - 9, i) * ease(span + 23, span + 15, i)
        changed.append((i, k, outer(r, centreline, 0.64 * amount)))
    for i, k, r in changed:
      shoulder[i][k] = r
  verts, faces = [], []
  for i, row in enumerate(shoulder):
    offset = len(verts)
    verts.extend(xyz(v) for v in row)
    if not i:
      continue
    count = len(shoulder[i - 1])
    for k in range(count - 1):
      a = offset - count + k
      b = offset + k
      face = (a, a + 1, b + 1, b)
      faces.append(face[::-1] if s > 0 else face)
  mesh('Impact' + j, verts, faces, m['coat'], p, smooth=True)


def core(p, m):
  bounds = []
  entry = []
  for u, v, x, y in bevel_rect(0.264, 0.39, step=24):
    bounds.append(mouth(u, 274 + 143 * v))
    entry.append(((546 - 20 * y) * x, 252 + 84 * y, -2229 + 35 * x * x - 6 * y))
  rows = []
  for w in (0, 0.024, 0.096, 0.23, 0.49, 0.73, 0.88, 0.962, 1):
    section = []
    for a, b in zip(bounds, entry):
      x, y, z = outer(a, b, w)
      setback = sin(pi * w) ** 0.58
      rim = 7 * sin(pi * w * 2)
      section.append((x, y, z + (14 + 25 * ease(395, 688, abs(x))) * setback + rim))
    rows.append(section)
  skin('InletRadius', rows, m['lip'], p, flip=True, wrap=True)

  def shell(f, d):
    return [(x * f, 253 + f * (y - 253), z + d) for x, y, z in entry]

  skin(
    'IntakeDepth',
    [entry, shell(0.993, 4), shell(0.971, 18), shell(0.913, 66), shell(0.891, 115)],
    m['floor'],
    p,
    wrap=True,
    flip=True,
  )
  far = shell(0.94, 129)
  molded('MainCooler', [far, [(x, y, z + 128) for x, y, z in far]], m['deep'], p)

  def frame(t, u, d):
    x = (t - 0.5) * 953
    return x, 170 + u * 169, -2124 + 22 * (x / 477) ** 2 + d

  grating('RadiatorGuard', frame, 128, 22, m['bell'], p, True)
  for index in range(13):
    seam(
      'FinsCore' + str(index),
      [frame(t, 0.059 + 0.073 * index, 7) for t in run(0, 1, 20)],
      1.84,
      m['gun'],
      p,
    )
  for s, j in sides():
    seam(
      'RightAngle' + j,
      [(s * 168, 118, -2272), (s * 168, 134, -2273), (s * 165, 321, -2229), (s * 164, 357, -2216)],
      3.8,
      m['cnc'],
      p,
    )
    seam(
      'Yoke' + j,
      [
        (s * 145, 351, -2225),
        (s * 146, 323, -2228),
        (s * 156, 309, -2226),
        (s * 175, 309, -2226),
        (s * 185, 321, -2227),
        (s * 187, 360, -2223),
      ],
      3.1,
      m['alloy'],
      p,
    )
  for i in range(-2, 3):
    seam('UprightCore' + str(i), [frame(0.5 + i * 0.151, t, 5) for t in (0, 1)], 3.1, m['alloy'], p)


def canards(s, j, p, m):
  for tier in (0, 1):
    rings = []
    for t in run(0, 1, 23):
      w = 0.014 + 1.134 * t
      h = 176 + tier * 95 + (55 + tier * 36) * t**2.05
      x, y, z = flank(s, w, h)
      rows = []
      width = min(945 - abs(x), (14 + 21 * t + 24 * sin(pi * t) ** 0.81) * (1 - 0.143 * tier))
      for u, d in (
        (-13, -11),
        (-12, 9),
        (3, 8),
        (0.29 * width, 4),
        (width + 2, -5),
        (width + 3, -8),
        (width, -10),
        (6, -4),
      ):
        rows.append((x + s * u, y + d, z - u * (1.16 - 1.07 * t)))
      rings.append(rows)
    molded('DivePlane' + j + str(tier), rings, m['lip'], p)
  guard = []
  for h in run(105, 462, 18):
    v = (h - 105) / 357
    z = -1642 - v**6 * 6
    guard.append(
      [
        (s * x, h, d)
        for x, d in (
          (902, z),
          (939, z),
          (945, z - 6),
          (944, z - 19),
          (937, z - 60 + 26 * v),
          (914, z - 84 + 50 * v),
          (895, z - 81 + 53 * v),
        )
      ]
    )
  molded('TireScreen' + j, guard, m['lip'], p)


def splitter(s, j, p, m):
  points = [
    (0, 0, -2286, 0, -1781, 0),
    (0.34, 429, -2274, 382, -1755, 0),
    (0.61, 782, -2224, 633, -1760, 0),
    (0.69, 837, -2197, 687, -1748, 1),
    (0.78, 888, -2133, 739, -1741, 3),
    (0.885, 936, -1975, 824, -1731, 15),
    (0.98, 949, -1730, 914, -1697, 52),
    (1, 949, -1643, 923, -1643, 71),
  ]
  rings = []
  for t in run(0, 1, 56):
    x, z, xi, zi, r = curve(points, t)
    rings.append(
      [
        (s * (x + (xi - x) * w - d * t), h + r * a, z + (zi - z) * w + d * (1 - t))
        for w, h, a, d in (
          (0, 105, 0.07, 6),
          (0, 108, 0.1, 1),
          (0, 112, 0.2, 0),
          (0, 118, 0.78, 0),
          (0, 120, 1, 3),
          (0.041, 123, 0.8, 2),
          (0.135, 126, 0.37, 0),
          (0.164, 136, 0.13, 0),
          (1, 136, 0, 0),
          (1, 105, 0, 0),
          (0.141, 105, 0, 0),
        )
      ]
    )
  molded('Splitter' + j, rings, m['cf'], p)


def lightpipe(s, j, p, m):
  def line(t, y, d):
    x = 621 + 121 * t
    return x * s, 396 + 11 * t + 3 * (1 - t * t) + y, -2243 + 83 * (x / 750) ** 2 + d

  molded(
    'Slit' + j,
    [
      [line(u, v * (6 + 11 * (1 - u**8)), d) for d, v in boxpath(2, 0, 13, 1, 3, 0.42, 3)]
      for u in run(-1, 1, 23)
    ],
    m['deep'],
    p,
  )
  centre(
    molded(
      'Signal_F' + j,
      [
        [line(u, v * (2 + 3 * (1 - u**8)), -9 + d) for d, v in boxpath(0, -1.12, 4, 1, 2, 0.48, 3)]
        for u in run(-0.776, 0.88, 20)
      ],
      m['signal'],
      p,
    )
  )
  seam('DRL' + j, [line(u, 2, -14) for u in run(-0.764, 0.902, 22)], 4.75, m['head'], p, 10)
  seam('LightTrace' + j, [line(u, 8, -13) for u in run(-0.78, 0.866, 22)], 1.3, m['reflector'], p)


def nose(parent, m):
  p = mount('FrontModule', parent=parent)
  core(p, m)
  for s, j in sides():
    wrap(s, j, p, m)
    canards(s, j, p, m)
    splitter(s, j, p, m)
    lightpipe(s, j, p, m)
