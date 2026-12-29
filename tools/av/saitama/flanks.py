"""Long character line, deep undercut at sill, separate moving front door.
Coordinates are metres at the fixed road datum. Half widths omit mirrors."""

from math import cos, hypot, pi, sin, sqrt

from kit import mount, rail, sheet
from profiles import clamp, closed, mix, oval, samples, smooth, stations

FRONT = -2.034
BACK = 2.068
AXLES = (-1.44, 1.38)
SILL = 0.279
# Upper shut line and narrowing at the windscreen, then rising at the deck.
# z, upper y, top edge x, body retreat, bottom
guide = stations(
  [
    (FRONT, 0.762, 0.804, 0.073, 0.219),
    (-1.941, 0.798, 0.807, 0.027, 0.215),
    (-1.695, 0.853, 0.809, 0.008, 0.208),
    (-1.44, 0.888, 0.82, 0.002, 0.209),
    (-1.125, 0.928, 0.837, 0.011, 0.201),
    (-0.974, 0.955, 0.838, 0.013, 0.2),
    (-0.543, 0.977, 0.84, 0.01, 0.201),
    (0.25, 1.008, 0.834, 0.007, 0.203),
    (0.92, 1.038, 0.829, 0.008, 0.206),
    (1.38, 1.053, 0.818, 0, 0.214),
    (1.8, 1.06, 0.809, 0.013, 0.239),
    (1.989, 1.058, 0.799, 0.028, 0.268),
    (BACK, 1.052, 0.788, 0.071, 0.288),
  ]
)
# The high reflection rolls off a sharp crease, then broadens below the latch.
section = stations(
  [
    (0.195, 0.858),
    (0.237, 0.889),
    (0.267, 0.902),
    (0.274, 0.9025),
    (0.279, 0.898),
    (0.284, 0.905),
    (0.319, 0.913),
    (0.444, 0.921),
    (0.677, 0.929),
    (0.776, 0.926),
    (0.897, 0.906),
    (0.949, 0.874),
    (1.062, 0.825),
  ]
)


def mid(z, y):
  top, inner, cut, _ = guide(z)
  dy = top - y
  arch = min(hypot(z - a, max(0, y - 0.342)) for a in AXLES)
  flare = 0.017 * (1 - smooth((arch - 0.379) / 0.093))
  swage = 0.008 * (1 - smooth(abs(dy - 0.129) / (0.021 if dy > 0.129 else 0.065)))
  width = section(y)[0] - cut + flare + swage
  return min(0.9395, mix(inner, width, smooth(dy / 0.128) ** 0.36))


def side(s, z, y, dx=0):
  return s * (mid(z, y) + dx), y, z


def belt(s, z):
  y, x, _, _ = guide(z)
  return s * x, y, z


def seam(which, t):
  if which == 'hinge':
    return -0.971 + 0.022 * (1 - t) ** 4 - 0.021 * sin(t * pi)
  return 0.223 - 0.018 * sin(t * pi) + 0.041 * t**3


def join(z, t):
  return mix(SILL, guide(z)[0], t)


def doorEdge(which, t):
  z = seam(which, t)
  return z, join(z, t)


def across(z, u):
  # z remains constant away from shut lines.
  lo = -1.028
  hi = 0.976
  a = seam('hinge', u)
  b = seam('lock', u)
  if z < lo or z > hi:
    return z
  if z < -0.971:
    return mix(lo, a, (z - lo) / (-0.971 - lo))
  if z < 0.223:
    return mix(a, b, (z + 0.971) / 1.194)
  return mix(b, hi, (z - 0.223) / (hi - 0.223))


def wing(a):
  # Wheelhouse lip. Extend straight down from the shoulders of the well.
  z, left, right = a, a - 0.385, a + 0.385
  points = [(left - 0.01, guide(left - 0.01)[3]), (left - 0.006, 0.241), (left - 0.003, 0.29)]
  points.extend((z - 0.385 * cos(v), 0.342 + 0.39 * sin(v)) for v in samples(0, pi, 74))
  points.extend(
    [(right + 0.003, 0.296), (right + 0.006, 0.253), (right + 0.01, guide(right + 0.01)[3])]
  )
  return points


def opening(idx, s, a, parent, m):
  path = wing(a)
  # Raised eyebrow returns to a horizontal pinch weld. The deep half follows
  # the steered envelope inward before reaching the wheelhouse liner.
  rows = []
  for z, y in path:
    x = mid(z, y)
    t = (z - a) / 0.39
    u = max(0, y - 0.342) / 0.39
    rows.append(
      [
        (s * (x - dx), y + dr * u, z + dr * t)
        for dx, dr in [(0.003, 0.01), (-0.0003, 0.006), (-0.0005, 0.002), (0.002, 0), (0.011, 0)]
      ]
    )
  sheet('RolledArch' + idx, rows, m['coat'], parent, flip=s > 0)
  felt = []
  for z, y in path:
    width = mid(z, y)
    felt.append(
      [(s * x, y, z) for x in (width - 0.003, width - 0.016, 0.72 if a > 0 else 0.65, 0.508)]
    )
  sheet('ArcBacking' + idx, felt, m['well'], parent, flip=s > 0)
  # Vertical wall closes the visible space above the strut and the inner bead.
  sheet(
    'Tub' + idx,
    [[(s * 0.508, y, z), (s * 0.508, guide(z)[3] + 0.006, z)] for z, y in path],
    m['well'],
    parent,
    flip=s > 0,
  )
  return path


def handles(idx, s, z, body, m):
  # Recess catches light below the blade. Both pulls have a fixed end.
  y = guide(z)[0] - 0.099
  tag = idx[-1]
  rim = []
  for r, dx in [(1, 0.002), (0.948, 0.0027), (0.81, 0.0034), (0.36, 0.004), (0.042, 0.0044)]:
    rim.append([side(s, z + 0.082 * b * r, y + 0.042 * a * r, dx) for a, b in oval(46, 0.88)])
  sheet('HandleWell' + idx, rim, m['black'], body, flip=s < 0, wrap=True)
  for title, start, end, depth in [('Blade', -0.137, 0.085, 0.027), ('Cap', 0.088, 0.13, 0.015)]:
    section = []
    for dz in samples(start, end, 21):
      endcap = clamp((dz + 0.137) / 0.043) * clamp((0.13 - dz) / 0.029)
      open = smooth((dz + 0.132) / 0.051) * smooth((0.131 - dz) / 0.052)
      x = mid(z + dz, y) + 0.004 + depth * 0.57 * open
      h = 0.006 + 0.0095 * sqrt(endcap)
      section.append(
        [(s * (x + 0.01 * a), y + 0.04 * dz + h * b, z + dz) for a, b in oval(20, 0.55)]
      )
    closed(title + idx, section, m['lip'], body)
  if idx[0] == 'F':
    mount('PullPoint' + tag, side(s, z, y, 0.026), body)


def build(waist, leaves, m):
  for idx, s in [('L', -1), ('R', 1)]:
    fixed = mount('Quarter' + idx, parent=waist)
    leaf = leaves[idx]
    front, rear = [opening(k + idx, s, a, fixed, m) for k, a in zip('FR', AXLES, strict=True)]

    def lower(name, curve, *, s=s, idx=idx, fixed=fixed):
      rows = []
      for z, bottom in curve:
        ymax = guide(z)[0]
        # Keep the same row width even at the high point of each arch.
        edge = max(ymax - 0.143, mix(bottom, ymax, 0.1))
        ys = [mix(bottom, edge, q) for q in samples(0, 1, 17)]
        ys.extend(
          mix(edge, ymax, q)
          for q in [
            0.062,
            0.097,
            0.122,
            0.16,
            0.23,
            0.31,
            0.43,
            0.54,
            0.66,
            0.75,
            0.84,
            0.91,
            0.96,
            0.984,
            0.996,
            1,
          ]
        )
        rows.append([side(s, z, y) for y in ys])
      sheet(name + idx, rows, m['coat'], fixed, flip=s < 0)

    def stretch(name, a, b, n):
      path = [(z, guide(z)[3]) for z in samples(a, b, n)]
      lower(name, path)

    stretch('Cheek', FRONT, front[0][0], 16)
    lower('ForeWing', front)
    stretch('Foot', front[-1][0], -1.028, 4)
    for name, z0, z1, n, parent in [
      ('HingePost', -1.028, -0.971, 6, fixed),
      ('FrontDoor', -0.971, 0.223, 30, leaf),
      ('RearDoor', 0.223, 0.976, 20, fixed),
    ]:
      rows = []
      for at in samples(z0, z1, n):
        rows.append(
          [
            side(s, z, join(z, t))
            for t in [
              *samples(0, 0.78, 24),
              0.796,
              0.808,
              0.813,
              0.819,
              0.825,
              0.836,
              0.854,
              0.883,
              0.914,
              0.941,
              0.969,
              0.986,
              0.994,
              0.999,
              1,
            ]
            for z in [across(at, t)]
          ]
        )
      sheet(name + idx, rows, m['coat'], parent, flip=s < 0)
    sill = []
    for z in samples(-1.028, 0.976, 40):
      sill.append(
        [
          side(s, z, u)
          for u in (guide(z)[3], 0.221, 0.238, 0.26, 0.267, 0.273, 0.276, 0.279, 0.281)
        ]
      )
    sheet('Rocker' + idx, sill, m['coat'], fixed, flip=s < 0)
    rail(
      'SillEdge' + idx,
      [side(s, z, 0.281, -0.002) for z in samples(-1.027, 0.957, 35)],
      0.003,
      m['gasket'],
      fixed,
    )
    stretch('Hip', 0.976, rear[0][0], 6)
    lower('RearArch', rear)
    stretch('CheekRear', rear[-1][0], BACK, 24)
    for which in ('hinge', 'lock'):
      path = [doorEdge(which, t) for t in samples(0, 1, 50)]
      edges = [[side(s, z, y, k) for k in (0, -0.005, -0.022, -0.061, -0.091)] for z, y in path]
      sheet(which + 'Edge' + idx, edges, m['coat'], leaf, flip=(s > 0) == (which == 'hinge'))
      rail(which + 'Line' + idx, [side(s, z, y, 0.001) for z, y in path], 0.0035, m['gasket'], leaf)
    closure = stations(
      [
        (0.279, 0.757),
        (0.334, 0.819),
        (0.656, 1.041),
        (0.855, 1.249),
        (0.991, 1.328),
        (1.06, 1.342),
      ]
    )
    rail(
      'RearSeam' + idx,
      [side(s, closure(y)[0], y, 0.0006) for y in samples(0.279, guide(1.342)[0], 72)],
      0.0033,
      m['gasket'],
      fixed,
    )
    handles('F' + idx, s, 0.105, leaf, m)
    handles('R' + idx, s, 1.098, fixed, m)
    if s < 0:
      rail(
        'FuelCover',
        [
          side(s, 1.667 + 0.097 * u, 0.899 + 0.076 * v, 0.001) for u, v in oval(60, 0.32) + [(1, 0)]
        ],
        0.0027,
        m['gasket'],
        fixed,
      )
    sheet(
      'DoorSole' + idx,
      [[side(s, z, 0.279, d) for d in (0, -0.105)] for z in samples(-0.949, 0.223, 27)],
      m['coat'],
      leaf,
      flip=s < 0,
    )
