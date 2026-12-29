"""Pressed flank, arch hems and framings of the two long doors."""

from math import cos, hypot, pi, sin

from kit import block, mount, rail, sheet

from .forms import bead, ellipse, grid, mix, patch, profile, span

SIDES = [(-1, 'L'), (1, 'R')]
NOSE, TAIL = -1.855, 1.692
A, B = -0.865, 0.529
COWL = -0.975
FRONT, REAR = -1.320, 1.240
SILL, BELLY = 0.181, 0.218
ARCH = 0.374
AXIS = 0.331

belt = profile(
  (NOSE, 0.672),
  (-1.675, 0.748),
  (FRONT, 0.805),
  (COWL, 0.846),
  (-0.66, 0.865),
  (0.16, 0.883),
  (0.75, 0.903),
  (1.32, 0.925),
  (1.60, 0.924),
  (TAIL, 0.920),
)
beam = profile(
  (NOSE, 0.830),
  (-1.665, 0.869),
  (FRONT, 0.884),
  (-0.920, 0.865),
  (-0.480, 0.867),
  (0.310, 0.871),
  (0.840, 0.870),
  (REAR, 0.884),
  (1.555, 0.876),
  (TAIL, 0.861),
)
roll = profile(
  (0, -0.058),
  (0.055, -0.039),
  (0.140, -0.023),
  (0.340, -0.011),
  (0.455, -0.007),
  (0.498, -0.005),
  (0.735, 0),
  (0.865, -0.004),
  (0.939, -0.015),
  (0.981, -0.032),
  (1.0, -0.050),
)


def edge(z, y):
  r = min(hypot(z - hub, y - AXIS) for hub in (FRONT, REAR))
  flare = 0.0057 * max(0, 1 - ((r - 0.378) / 0.134) ** 2) ** 2
  return beam(z) + roll((y - SILL) / (belt(z) - SILL)) + flare


def upper(z):
  return edge(z, belt(z))


def wing(h, z, y, d=0):
  return (h * (edge(z, y) + d), y, z)


def flank(name, h, stations, m, parent):
  rows = []
  for z, start in stations:
    # Match the arch springing line at both joins. Equal boundary samples
    # keep the light from leaking through the pressings under a gloss coat.
    split = start == SILL
    ys = span(SILL, AXIS, 8)[:-1] if split else []
    ys += span(AXIS if split else start, belt(z), 28)
    rows.append([wing(h, z, y) for y in ys])
  patch(name, rows, m['coat'], parent, (h, 0, 0))


def well(h, tag, z, m, parent):
  # Full-depth return. Work around the tyre instead of painting a black disc
  # on the wing. Low extensions leave an open mouth at road level.
  arch = [(z + ARCH * sin(a), AXIS + ARCH * cos(a)) for a in span(-pi / 2, pi / 2, 68)]
  flank('Brow' + tag, h, arch, m, parent)
  curve = [(z - ARCH, SILL), (z - ARCH, 0.247)] + arch + [(z + ARCH, 0.247), (z + ARCH, SILL)]
  lip, tub = [], []
  for station, y in curve:
    dx, dy = (station - z) / ARCH, max(0, (y - AXIS) / ARCH)
    x = edge(station, y)
    lip.append(
      [
        (h * (x + out), y - inset * dy, station - inset * dx)
        for inset, out in [
          (0.012, -0.013),
          (0.011, 0.001),
          (0.009, 0.004),
          (0.004, 0.005),
          (-0.004, 0.003),
          (-0.011, -0.001),
        ]
      ]
    )
    tub.append(
      [
        (h * width, y + clearance * dy, station + clearance * dx)
        for width, clearance in [
          (x - 0.008, -0.011),
          (x - 0.025, 0.002),
          (0.763, 0.021),
          (0.612, 0.028),
          (0.489, 0.013),
        ]
      ]
    )
  patch('Fold' + tag, lip, m['coat'], parent, (h, -0.2, 0))
  patch('Vault' + tag, tub, m['liner'], parent, (0, -1, 0))
  arc = [(a, b) for a, b in arch]
  grid(
    'Tub' + tag,
    lambda coord, t: (h * 0.488, mix(SILL, coord[1] + 0.018, t), coord[0]),
    arc,
    [0, 1],
    m['liner'],
    parent,
    (h, 0, 0),
  )


def jamb(h, tag, start, end, m, parent):
  contour = (
    [(start, SILL), (end, SILL)]
    + [(end, y) for y in span(SILL, belt(end), 24)[1:]]
    + [(z, belt(z)) for z in span(end, start, 40)[1:]]
    + [(start, y) for y in span(belt(start), SILL, 24)[1:]]
  )
  sheet(
    'DoorHem' + tag,
    [[wing(h, z, y, d) for d in (0, -0.004, -0.025, -0.083)] for z, y in contour],
    m['seal'],
    parent,
  )
  rail(
    'DoorSeal' + tag,
    [wing(h, z, y, -0.003) for z, y in contour],
    0.004,
    m['gasket'],
    parent,
    steps=8,
  )


def pressings(h, tag, m, parent):
  fixed = mount('Fenders' + tag, parent=parent)
  for end, hub in [('F', FRONT), ('R', REAR)]:
    well(h, end + tag, hub, m, fixed)
  doors = mount('DoorHinge' + tag, (h * 0.835, 0.595, A), parent)
  door = mount('Leaf' + tag, (-h * 0.835, -0.595, -A), doors)
  for i, (a, b, count, part) in enumerate(
    [
      (NOSE, FRONT - ARCH, 16, fixed),
      (FRONT + ARCH, A - 0.003, 8, fixed),
      (A + 0.003, B - 0.003, 50, door),
      (B + 0.003, REAR - ARCH, 15, fixed),
      (REAR + ARCH, TAIL, 17, fixed),
    ]
  ):
    flank('Cheek' + str(i) + tag, h, [(z, SILL) for z in span(a, b, count)], m, part)
  jamb(h, tag, A + 0.003, B - 0.003, m, door)
  for suffix, z in [('A', A), ('B', B)]:
    grid(
      'Rabbet' + suffix + tag,
      lambda offset, t, z=z: wing(h, z, mix(SILL, belt(z), t), offset),
      [-0.115, -0.008],
      span(0, 1, 24),
      m['coat'],
      fixed,
      (0, 0, 1 if z == A else -1),
    )
    rail(
      'Piping' + suffix + tag,
      [wing(h, z, y, -0.009) for y in span(SILL, belt(z), 24)],
      0.006,
      m['gasket'],
      fixed,
    )
  # A shallow rocker panel turns under the floor. Leave daylight below.
  path = span(FRONT + ARCH, REAR - ARCH, 46)
  grid(
    'Rocker' + tag,
    lambda p, z: (h * (beam(z) + p[0]), p[1], z),
    [
      (-0.167, 0.158),
      (-0.058, 0.157),
      (-0.024, 0.164),
      (-0.014, 0.177),
      (-0.018, 0.195),
      (-0.023, 0.204),
      (-0.049, 0.213),
      (-0.063, 0.220),
    ],
    path,
    m['seal'],
    fixed,
    (h, -1, 0),
  )
  for i, (left, right, part) in enumerate(
    [
      (FRONT + ARCH + 0.012, A - 0.009, fixed),
      (A + 0.009, B - 0.009, door),
      (B + 0.009, REAR - ARCH - 0.009, fixed),
    ]
  ):
    grid(
      'Moulding' + tag + str(i),
      lambda p, z: wing(h, z, p[0] + 0.021 * z, p[1]),
      [
        (0.451, -0.005),
        (0.454, 0.007),
        (0.463, 0.012),
        (0.489, 0.012),
        (0.495, 0.009),
        (0.499, 0.001),
        (0.500, -0.002),
      ],
      span(left, right, 20),
      m['seal'],
      part,
      (h, 0, 0),
    )
    rail(
      'MouldingCrown' + tag + str(i),
      [wing(h, z, 0.493 + 0.021 * z, 0.009) for z in span(left, right, 16)],
      0.0014,
      m['trim'],
      part,
      steps=6,
    )
  # Finger pocket and the external grip ride on the actual passenger hinge.
  x, y, z = 0.876, 0.785, B - 0.140
  mount('PullPoint' + tag, (h * (x - 0.835), y - 0.595, z - A), doors)
  ellipse(
    'FingerWell' + tag,
    (h * (edge(z, y) - 0.005), y - 0.008, z),
    (0.011, 0.029, 0.087),
    m['gasket'],
    door,
  )
  block(
    'Pull' + tag,
    (h * (edge(z, y) + 0.006), y + 0.002, z),
    (0.023, 0.027, 0.139),
    m['coat'],
    door,
    0.011,
  )
  ellipse(
    'DoorKey' + tag,
    wing(h, z + 0.089, y, 0.002),
    (0.004, 0.010, 0.010),
    m['foil'],
    door,
    steps=16,
    rings=8,
  )
  ellipse(
    'Repeater' + tag,
    wing(h, -0.918, 0.565, 0.001),
    (0.006, 0.013, 0.029),
    m['signal'],
    fixed,
    steps=20,
    rings=8,
  )
  if h < 0:
    bead(
      'FillerGap',
      lambda z, y, d: wing(h, z, y, d),
      (1.288, 1.458, 0.728, 0.865),
      5,
      0.0001,
      0.0025,
      m['gasket'],
      fixed,
    )
  return door
