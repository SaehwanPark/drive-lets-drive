"""A rolled bonnet with through openings. No opaque decal across the vents."""

from itertools import pairwise

from kit import block, mesh, mount, rail, sheet

from .roof import windshield
from .section import SIDES, at, belt, mix, smooth, steps


def front(x):
  return -2.062 + 0.111 * (abs(x) / 0.771) ** 2.72


def seam(u, t):
  # A mild transverse crown. Bring the central leading edge over
  # the grille. Run out into a narrow scuttle below the wiper spindles.
  f = abs(u)
  start = front(0.771 * u)
  end = windshield(u, 0)[2]
  z = mix(start, end, t)
  station = mix(-1.951, -0.932, t)
  h, w, _ = belt(station)
  x = w * u
  center = at(
    t,
    [
      (0, 0.715),
      (0.033, 0.731),
      (0.119, 0.758),
      (0.3, 0.795),
      (0.714, 0.862),
      (0.941, 0.904),
      (1, windshield(0, 0)[1]),
    ],
  )[0]
  radius = mix(center, h, f * f)
  relief = (
    0.014 * smooth((f - 0.471) / 0.115)
    - 0.012 * smooth((f - 0.586) / 0.066)
    + 0.006 * smooth((f - 0.737) / 0.147)
  )
  return (x, radius + relief * smooth(t / 0.13) * smooth((1 - t) / 0.114), z)


def hood(u, v):
  # Warped cut coordinates, wider at the aft edge of both central outlets.
  sign = 1 if u > 0 else -1
  g = smooth((v - 0.214) / 0.317)
  delta = -0.051 * (1 - g) * max(0, 1 - abs(abs(u) - 0.493) / 0.205)
  if u < -0.61:
    delta = 0.018 * (g - 0.45)
    delta *= smooth((u + 1) / 0.15) * smooth((-0.61 - u) / 0.119)
  x, y, z = seam(u + sign * delta, v)
  distance = max(0.058 - abs(u), abs(u) - 0.473, 0.222 - v, v - 0.499)
  if u < -0.6:
    distance = max(0.687 + u, -u - 0.827, 0.34 - v, v - 0.692)
  reveal = -0.016 * (1 - smooth(distance / 0.047)) * (1 - smooth((v - 0.24) / 0.349))
  return x, y + reveal, z


def cut(root, m, key, corners):
  path = [hood(u, v) for u, v in corners]
  bottom = [(x, y - 0.041, z - 0.003) for x, y, z in path]
  sheet('DuctWall' + key, [path, bottom], m['dark'], root, wrap=True, flip=True)
  rail('Roll' + key, path + path[:1], 0.0036, m['coat'], root, steps=7)
  mesh('LouvreBack' + key, bottom, [tuple(range(len(bottom) - 1, -1, -1))], m['liner'], root)
  u0 = min(u for u, _ in corners)
  u1 = max(u for u, _ in corners)
  v0 = min(v for _, v in corners)
  v1 = max(v for _, v in corners)
  for axis in (0, 1):
    points = []
    faces = []
    us = steps(u0, u1, 25 if key != 'Inlet' else 9)
    vs = steps(v0, v1, 22 if key != 'Inlet' else 33)
    for a in (us if axis == 0 else vs)[1:-1]:
      row = len(points)
      for b in steps(v0, v1, 8) if axis == 0 else steps(u0, u1, 8):
        for d in (-1, 1):
          u, v = (a + d * 0.0019, b) if axis == 0 else (b, a + d * 0.0014)
          x, y, z = hood(u, v)
          points.append((x, y - 0.019 - 0.003 * axis, z))
      for j in range(row, len(points) - 2, 2):
        face = (j, j + 2, j + 3, j + 1)
        faces.append(face if axis == 0 else face[::-1])
    mesh('Grid' + key + str(axis), points, faces, m['trim'], root)


def knots(data):
  return [x for ((a, n), (b, _)) in pairwise(data) for x in steps(a, b, n)[:-1]] + [data[-1][0]]


def build(waist, m):
  cap = mount('Scoop', parent=waist)
  us = knots(
    [
      (-1, 8),
      (-0.827, 8),
      (-0.687, 5),
      (-0.633, 7),
      (-0.473, 15),
      (-0.058, 7),
      (0.058, 15),
      (0.473, 9),
      (0.633, 14),
      (1, 1),
    ]
  )
  vs = knots([(0, 9), (0.222, 7), (0.34, 7), (0.499, 9), (0.692, 8), (0.932, 4), (1, 1)])
  holes = [
    ('Left', -0.473, -0.058, 0.222, 0.499),
    ('Right', 0.058, 0.473, 0.222, 0.499),
    ('Inlet', -0.827, -0.687, 0.34, 0.692),
  ]
  pts = []
  indices = {}
  faces = []

  def index(i, j):
    if (i, j) not in indices:
      indices[i, j] = len(pts)
      pts.append(hood(us[i], vs[j]))
    return indices[i, j]

  for i in range(len(us) - 1):
    for j in range(len(vs) - 1):
      u, v = mix(us[i], us[i + 1], 0.5), mix(vs[j], vs[j + 1], 0.5)
      if any(a < u < b and c < v < d for _, a, b, c, d in holes):
        continue
      faces.append((index(i, j), index(i, j + 1), index(i + 1, j + 1), index(i + 1, j)))
  mesh('AlloyHood', pts, faces, m['coat'], cap, smooth=True)
  for key, u0, u1, v0, v1 in holes:
    x = [u for u in us if u0 <= u <= u1]
    v = [y for y in vs if v0 <= y <= v1]
    path = (
      [(i, v0) for i in x[:-1]]
      + [(u1, j) for j in v[:-1]]
      + [(i, v1) for i in x[:0:-1]]
      + [(u0, j) for j in v[:0:-1]]
    )
    cut(cap, m, key, path)
  for name, s in SIDES:
    rail('HoodCut' + name, [hood(s * 0.633, v) for v in vs], 0.00235, m['seal'], cap)
    block('WashJet' + name, hood(s * 0.403, 0.812), (0.019, 0.009, 0.019), m['trim'], cap, 0.003)
  sheet(
    'Scuttle',
    [
      [(x, y + 0.001, z) for x, y, z in [hood(u, v) for u in us]]
      for v in (0.933, 0.951, 0.97, 0.992, 1)
    ],
    m['seal'],
    cap,
    flip=True,
  )
  rail('HoodLine', [hood(u, 0.932) for u in us], 0.003, m['seal'], cap)
  lip = [hood(u, 0) for u in us]
  sheet(
    'LeadingEdge',
    [lip, [(x, y - 0.004, z - 0.0016) for x, y, z in lip], [(x, y - 0.014, z) for x, y, z in lip]],
    m['coat'],
    cap,
  )
  rail('LeadingGap', [(x, y - 0.014, z + 0.001) for x, y, z in lip], 0.0026, m['gasket'], cap)
