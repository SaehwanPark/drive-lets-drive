"""Quilted inset, raised diagonal pull and fabric release in B140–148."""

from math import cos, pi, sin

from kit import block, lathe, mount

from .form import boxpath, curve, ease, molded, run, seam, skin, xyz
from .quarters import front, rear, shape


def xside(y, z):
  return 687 - 8 * ease(785, 603, y) + 9 * (z / 580) ** 2


def card(panel, m, s, k):
  group = mount('DoorCard' + k, parent=panel)

  # End caps return under the waist seal. Keep all ornaments attached to
  # the same bearing as the exterior handle and the silvered surface.
  def p(y, z, relief=0):
    return s * (xside(y, z) - relief), y, z

  rows = []
  for t in run(0, 1, 31):
    a = front(t)
    b = rear(t)
    rows.append(
      [
        p(205 + t * (shape(z)[3] - 208), z, -x)
        for x, z in boxpath(49, (a + b) / 2, 49, (b - a) / 2, 26, 48, 5)
      ]
    )
  molded('Backing' + k, rows, m['trim'], group)
  for key, top, high, relief, mat in (
    ('Roll', 770, 37, 18, 'seat'),
    ('Braid', 714, 17, 14, 'weave'),
  ):
    rows = []
    for z in run(-588, 472, 46):
      h = top + (shape(z)[3] - 821) * 0.82
      rows.append([p(y, z, g) for y, g in boxpath(h, relief - 9, high, 11, 7)])
    molded(key + k, rows, m[mat], group)
  for i in (0, 1):
    seam(
      'Cord' + k + str(i),
      [p(791 + i * 5 + (shape(z)[3] - 821) * 0.82, z, 20.3) for z in run(-573, 467, 46)],
      0.91,
      m['yarn'],
      group,
      6,
    )
  rows = []
  for z in run(-535, 419, 153):
    h = 96 - 43 * ease(289, 419, z)
    mid = 588 + 18 * ease(281, 415, z)
    rows.append(
      [
        p(y, z, (6 + 6 * cos(0.061 * z + 0.0036 * y)) * (1 - ((y - mid) / h) ** 4) + 8)
        for y in run(mid - h, mid + h, 15)
      ]
    )
  skin('Ribs' + k, rows, m['basket'], group, s > 0)
  seam('Welt' + k, [r[-1] for r in rows], 1.4, m['yarn'], group)
  # The loop bows away from its pocket and tucks back beneath both ends.
  molded(
    'Cove' + k,
    [[p(y, z, g) for y, z in boxpath(643, -311, 39, 126, 21, 42)] for g in (11, 23)],
    m['gloss'],
    group,
  )
  rows = []
  for t in run(0, 1, 29):
    y = 651 - 15 * sin(t * pi) + 7 * t
    z = -399 + t * 170
    rows.append([p(y + v, z, 23 + 43 * sin(t * pi) + u) for u, v in boxpath(0, 0, 2, 13, 1.43, 2)])
  molded('Release' + k, rows, m['pull'], group)
  seam('LoopEdge' + k, [row[2] for row in rows], 1, m['pull'], group)
  # Speaker, door pocket and side marker.
  speaker(group, m, s, k, p)
  molded(
    'Pouch' + k,
    [[p(y, z, reach) for y, z in boxpath(347, 44, 81, 266, 34, 66)] for reach in (1, 16)],
    m['scuff'],
    group,
  )
  seam(
    'PocketRim' + k,
    [p(y, z, 19) for y, z in boxpath(347, 44, 78, 262, 34, 66)],
    2,
    m['gasket'],
    group,
  )
  molded(
    'Courtesy' + k,
    [[p(y, z, g) for y, z in boxpath(263, 267, 9, 48, 6)] for g in (5, 14)],
    m['lacquer'],
    group,
  )
  grab(group, m, s, k, p)


def speaker(parent, m, s, k, p):
  centre = xyz(p(433, -438, 27))
  lathe(
    'GrillRing' + k,
    [
      (s * x / 1000, r / 1000)
      for x, r in ((7, 105), (5, 126), (-5, 130), (-11, 123), (-9, 111), (-4, 104))
    ],
    m['seal'],
    parent,
    0,
    centre,
    steps=64,
  )
  lathe(
    'Woofer' + k,
    [(s * x / 1000, r / 1000) for x, r in ((12, 1), (11, 114), (-6, 112), (-7, 73), (-7, 1))],
    m['throat'],
    parent,
    0,
    centre,
    steps=64,
  )
  rows = []
  for a in run(0, 2 * pi, 67):
    rows.append(
      [p(433 + d * cos(a), -438 + d * sin(a), 36 + cos(d * 0.58) * 0.7) for d in run(1, 112, 44)]
    )
  skin('Cone' + k, rows, m['blanket'], parent, s > 0)


def grab(parent, m, s, k, p):
  support = (
    (-582, 420, 47),
    (-491, 492, 69),
    (-398, 556, 93),
    (-361, 566, 101),
    (-284, 552, 108),
    (-139, 508, 118),
    (-95, 485, 123),
    (-71, 457, 126),
  )
  rows = []
  for z in run(-582, -71, 46):
    h, d = curve(support, z)
    rows.append([p(y, z, g) for y, g in boxpath(h, d * 0.76, 24, d * 0.25, 8)])
  molded('Diagonal' + k, rows, m['seat'], parent)
  seam('PullStitch' + k, [r[3] for r in rows], 1.26, m['yarn'], parent)
  rows = []
  for z in run(-126, 351, 27):
    taper = 1 - 0.651 * ease(233, 351, z)
    rows.append([p(y, z, g) for y, g in boxpath(450, 59 * taper, 33, 68 * taper, 23)])
  molded('ElbowPad' + k, rows, m['seat'], parent)
  seam('PadEdge' + k, [r[1] for r in rows], 1.21, m['basket'], parent)
  controls = mount('SwitchPad' + k, xyz(p(557, -271, 67)), parent)
  controls.rotation_euler.x = 0.265
  block('SwitchTray' + k, (0, 0, 0), (0.071, 0.022, 0.216), m['seal'], controls, 0.010)
  for j in range(2):
    block(
      'WindowKey' + k + str(j),
      (s * (j - 0.5) * 0.028, 0.013, 0.04),
      (0.024, 0.013, 0.061),
      m['trim'],
      controls,
      0.004,
    )
    seam(
      'AutoMark' + k + str(j),
      [
        (s * (28 * (j - 0.5) + x), 20, 41 + z)
        for x, z in ((-5, 4), (5, 4), (5, -4), (-5, -4), (-5, 4))
      ],
      0.82,
      m['yarn'],
      controls,
      5,
    )
  if s < 0:
    lathe(
      'MirrorKnob' + k,
      [(-0.007, 0.001), (-0.007, 0.026), (0.012, 0.024), (0.012, 0.001)],
      m['rim'],
      controls,
      1,
      (0, 0.012, -0.048),
      steps=32,
    )
    for j in range(4):
      a = pi * j / 2
      block(
        'Direction' + k + str(j),
        (0.015 * cos(a), 0.025, -0.048 + 0.015 * sin(a)),
        (0.004, 0.002, 0.004),
        m['yarn'],
        controls,
        0.0007,
      )


def jamb(trim, m, s, k):
  # Join the rear step and the forward kick panel to the swept corners
  # of the shut line. Both sides remain sealed in the low, across-car view.
  for nose, line in (('Latch', rear), ('Kick', front)):
    sections = []
    forward = nose == 'Kick'
    for t in run(0, 1, 44):
      outer = line(t)
      width = 52 + 12 * ease(0.74, 0.35, t)
      lower = 173 + t * (shape(outer)[3] - 168)
      if forward:
        a = -718
        b = max(-646, outer + 51)
      else:
        a = outer - 16
        b = max(595, outer + 66)
      x = 697 if forward else 704
      sections.append(
        [(s * u, lower, z) for u, z in boxpath(x, (a + b) / 2, width, (b - a) / 2, 16, 18, 4)]
      )
    molded(nose + 'Post' + k, sections, m['scuff'], trim)
    seam(
      nose + 'Seal' + k,
      [
        (s * 664, 184 + t * (shape(line(t))[3] - 181), line(t) + (44 if forward else 1))
        for t in run(0, 1, 45)
      ],
      7,
      m['seal'],
      trim,
    )
  block('FloorCorner' + k, xyz((s * 621, 181, 431)), (0.184, 0.074, 0.332), m['scuff'], trim, 0.018)
  block('ReturnStop' + k, xyz((s * 503, 357, -673)), (0.143, 0.366, 0.092), m['liner'], trim, 0.035)
