"""Carbon foot boxes, high sills and butterfly-door linings.

The barrier behind the passengers is opaque. The upper opening between the
two headrests is not a sightline through to the engine or rear wing.
"""

from math import cos, pi, sin

from flugplatz.form import billet, pair, path, ribs
from kit import mount
from meuspath.form import boxpath, curve, ease, molded, run, seam, skin

from .canopy import bow, margin, position, windshield
from .drive import can
from .section import crown


def liner(s, k, p, m):
  # The shallow part of the roof is lined inside the external mould. Stop
  # short of the glass, then fold over the inner face of the cant rail.
  for n, (a, b) in enumerate(((-326, 373), (373, 620))):
    rows = []
    for z in run(a, b, 34):
      edge = margin(z)[1]
      row = [(x, y - 10, z) for x, y, z in (crown(s, z, t) for t in run(0, 0.94, 26))]
      row.extend(
        (x, y - d, z)
        for t, d, h in [(1, 15, 18), (0.95, 18, 31), (0.9, 24, 27), (edge, 7, 21), (edge, 2, 8)]
        for x, y, _ in [bow(s, z, t, h)]
      )
      rows.append(row)
    skin('Headliner' + k + str(n), rows, m['velour'], p, both=True)
  seam(
    'TrimJoint' + k,
    [(x, y - 10, z) for x, y, z in (crown(s, 373, t) for t in run(0.21, 0.95, 42))],
    2.7,
    m['cord'],
    p,
  )
  seam(
    'InnerDrip' + k,
    [(x, y - 5, z) for x, y, z in (position(s, z, 1, 18) for z in run(-696, 507, 67))],
    4,
    m['wax'],
    p,
  )
  for n, (a, b) in enumerate(((-869, -326), (620, 814))):
    rows = []
    for z in run(a, b, 26):
      d = margin(z)[1]
      rows.append(
        [
          (x, y - h, z)
          for t, h, i in [(1, 14, 12), (0.963, 27, 19), (d + 0.017, 13, 25), (d, 2, 9)]
          for x, y, _ in [bow(s, z, t, i)]
        ]
      )
    skin('QuarterLining' + k + str(n), rows, m['velour'], p, both=True)
  # At the junction the side glass ends several centimetres below the
  # top of the post. Join the two linings along the same turned edge.
  fold = []
  for z in run(-872, -233, 64):
    edge = margin(z)[1]
    merge = ease(-416, -246, z)
    line = [
      (x, y - h * (1 - 0.9 * merge), z)
      for t, h in [(0.918, 18), (0.931, 45), (0.96, 54), (0.987, 46)]
      for x, y, _ in [windshield(s, t, z)]
    ]
    line.extend(
      (x, y - h * (1 - 0.87 * merge), z)
      for t, h, d in [(1, 31, 18), (0.933, 26, 21), (edge + 0.036, 16, 24), (edge, 3, 10)]
      for x, y, _ in [bow(s, z, t, d * (1 - 0.81 * merge))]
    )
    fold.append(line)
  skin('PostReturn' + k, fold, m['velour'], p, both=True)
  skin(
    'OpenCorner' + k,
    [[bow(s, z, t, 13) for t in run(0, 0.395, 6)] for z in run(-864, -788, 7)],
    m['under'],
    p,
    both=True,
  )
  # A contoured shoulder bulkhead closes the cabin behind the fixed seats.
  wall = []
  for v in run(0, 1, 22):
    z = 588 - 102 * v**2
    _, h, _ = crown(s, z, 1)
    edge = bow(s, z, v, 8)
    row = []
    for t in run(0, 1, 32):
      _, y, _ = crown(s, z, t)
      row.append((edge[0] * t, edge[1] + (y - h - 6) * v, z))
    wall.append(row)
  skin('FireLining' + k, wall, m['tray'], p, both=True)
  for n in range(4):
    seam('CarpetFold' + k + str(n), [wall[3 + 4 * n][i] for i in range(4, 29)], 4, m['under'], p)
  skin(
    'RearPad' + k,
    [
      [(s * u * x, y, z) for u in run(0, 1, 9)]
      for x, y, z in [
        (587, 111, 471),
        (612, 326, 451),
        (638, 619, 422),
        (697, 697, 459),
        (727, 705, 594),
      ]
    ],
    m['velour'],
    p,
    both=True,
  )
  # High outer belt anchorage, just behind the B post.
  seam(
    'BeltSupport' + k,
    [
      (s * 557, 874, 201),
      (s * 574, 902, 264),
      (s * 580, 893, 307),
      (s * 602, 823, 325),
      (s * 599, 476, 364),
    ],
    26,
    m['velour'],
    p,
  )
  billet(
    'BeltGuide' + k, (s * 557, 870, 210), (64, 24, 46), m['wax'], p, 10, (-0.28, -s * 0.3, s * 0.3)
  )


def surround(s, k, p, m):
  # Rise from the door opening to the inside of the window seal.
  rows = []
  for z in run(-832, 598, 74):
    x, h, _ = position(1, z, 0, 8)
    d = curve([(-832, 104), (-684, 32), (-516, 7), (-314, 0), (257, 0), (592, 13)], z)[0]
    row = [
      (s * (u - d), y, z)
      for u, y in [
        (511, 123),
        (536, 135),
        (549, 171),
        (554, 236),
        (564, 250),
        (595, 277),
        (607, 328),
        (615, 504),
        (615, 545),
        (628, 576),
        (658, 603),
        (670, 664),
      ]
    ]
    row.extend((s * (x - dx), h - dh, z) for dx, dh in [(43, 25), (13, 16), (5, 9), (0, 2)])
    rows.append(row)
  skin('DeepSill' + k, rows, m['tray'], p, both=True)
  seam('DoorWelt' + k, [row[-1] for row in rows], 4.2, m['under'], p)
  # Backward-sloping grab at the leading edge of the recess. Cross section
  # rolls tightly over the door, then thickens again towards the latch.
  cap = []
  for z in run(-707, 421, 56):
    rise, inset = curve(
      [
        (-707, 40, 53),
        (-540, 48, 15),
        (-338, 51, 0),
        (-181, 18, 0),
        (113, 3, 0),
        (205, 9, 0),
        (346, 24, 9),
        (421, 31, 14),
      ],
      z,
    )
    cap.append(
      [
        (s * (x - inset), y + rise, z)
        for x, y in [
          (645, 509),
          (617, 514),
          (602, 519),
          (591, 532),
          (587, 544),
          (584, 580),
          (590, 606),
          (598, 621),
          (617, 632),
          (646, 639),
          (693, 644),
          (717, 643),
          (726, 636),
        ]
      ]
    )
  skin('DoorBeam' + k, cap, m['carbon'], p, both=True)
  seam('DoorHem' + k, [row[7] for row in cap], 1.53, m['cord'], p)
  ribs(
    'Pocket' + k,
    s,
    [(-390, 560), (-268, 279), (110, 279), (218, 498), (204, 527), (-78, 529)],
    [610, 628],
    m['velour'],
    p,
    6,
  )
  seam(
    'ArmRest' + k,
    [
      (s * x, y, z)
      for x, y, z in path(
        [
          (613, 494, 207),
          (594, 521, 167),
          (584, 524, 77),
          (584, 529, -84),
          (587, 544, -222),
          (591, 562, -307),
        ]
      )
    ],
    14,
    m['wax'],
    p,
    12,
  )
  ribs(
    'RearBrace' + k,
    s,
    [(82, 218), (156, 215), (293, 564), (140, 563), (42, 272)],
    [568, 624],
    m['carbon'],
    p,
    14,
  )
  ribs(
    'GrabRoot' + k,
    s,
    [(-660, 267), (-619, 602), (-349, 590), (-181, 274), (-195, 245), (-611, 236)],
    [571, 622],
    m['carbon'],
    p,
    12,
  )
  # A section through the metal edge of the pull leaves an undercut for fingers.
  loops = []
  for t in run(0, 1, 32):
    z = -234 - 151 * t
    x = 542 - 20 * sin(t * pi)
    loops.append(
      [
        (s * (x + u + 36 * cos(t * pi) ** 8), 259 + 328 * t, z + v)
        for u, v in boxpath(0, 0, 23, 35, 9, 12, 4)
      ]
    )
  molded('DoorPull' + k, loops, m['mach'], p)
  for i, (a, b) in enumerate(((0.145, 0.437), (0.482, 0.913))):
    molded(
      'Grip' + k + str(i),
      [
        [
          (
            s * (542 - 20 * sin(t * pi) + 36 * cos(t * pi) ** 8 + u),
            259 + 328 * t,
            -234 - 151 * t + v,
          )
          for u, v in boxpath(-16, 0, 11, 26, 6)
        ]
        for t in run(a, b, 12)
      ],
      m['wax'],
      p,
    )
  for i in range(2):
    t = 0.238 + 0.128 * i
    billet(
      'LiftButton' + k + str(i),
      (s * (514 - 17 * sin(t * pi)), 259 + 328 * t, -234 - 151 * t),
      (9, 31, 28),
      m['mg'],
      p,
      3,
      (-0.45, 0, 0),
    )
  pock = [
    (-599, 291),
    (-580, 456),
    (-495, 487),
    (-431, 482),
    (-284, 301),
    (-306, 283),
    (-559, 281),
    (-599, 291),
  ]
  contour = path(pock)
  ribs('WooferGrille' + k, s, contour[:-1], [565, 572], m['under'], p)
  seam('GrilleRing' + k, [(s * 565, y, z) for z, y in contour], 3, m['mach'], p)
  can(
    'Cone' + k,
    (s * 565, 385, -504),
    [(s * d, r) for d, r in [(-2, 1), (-8, 14), (-5, 24), (-1, 57), (-6, 61), (-6, 65), (2, 68)]],
    m['tray'],
    p,
    0,
  )
  ribs(
    'InnerCatch' + k,
    s,
    [(-410, 591), (-376, 578), (-221, 563), (-267, 625), (-369, 641)],
    [579, 603],
    m['wax'],
    p,
    6,
  )
  seam(
    'Release' + k,
    [
      (s * x, y, z)
      for x, y, z in path([(578, 610, -391), (567, 626, -355), (567, 618, -300), (580, 600, -256)])
    ],
    7,
    m['silver'],
    p,
    12,
  )
  for i in range(2):
    billet(
      'Security' + k + str(i), (s * 575, 589 + i * 17, -271 - i * 9), (11, 14, 25), m['mg'], p, 3
    )


def footboxes(s, k, p, m):
  floor = []
  for z in run(-870, 503, 34):
    d = curve([(-870, 109), (-664, 41), (-516, 6), (-277, 0), (474, 0)], z)[0]
    floor.append(
      [
        (s * (x - d * u), y, z)
        for x, y, u in [(0, 134, 0), (131, 134, 0), (399, 134, 0.6), (518, 131, 1), (533, 152, 1)]
      ]
    )
  skin('Carpet' + k, floor, m['rib'], p, both=True)
  billet('ToeBoard' + k, (s * 233, 358, -815), (476, 488, 67), m['tray'], p, 26, (-0.171, 0, 0))
  skin(
    'Bulkhead' + k,
    [
      [(s * t * u, y, z) for t in run(0, 1, 11)]
      for y, z, u in [
        (119, -836, 489),
        (211, -846, 498),
        (374, -861, 499),
        (518, -879, 551),
        (719, -906, 604),
      ]
    ],
    m['under'],
    p,
    both=True,
  )
  skin(
    'ToeReturn' + k,
    [
      [(s * x, y, z) for z, x in [(-877, 449), (-836, 492), (-802, 546), (-709, 609), (-651, 632)]]
      for y in (112, 247, 394, 538, 672)
    ],
    m['tray'],
    p,
    both=True,
  )
  if s > 0:
    billet('FootRest', (309, 309, -729), (262, 252, 56), m['carbon'], p, 19, (-0.22, 0, 0))
    billet('Inset', (309, 303, -705), (221, 225, 39), m['rib'], p, 17, (-0.22, 0, 0))
    for i in range(7):
      x = 243 + i * 22
      seam('FootGrip' + str(i), [(x, 231, -668), (x, 378, -701)], 4, m['tray'], p)
    return
  for label, x, h, w in [('Brake', -325, 129, 86), ('Power', -207, 171, 65)]:
    pin = mount('PedalPivot' + label, (x * 0.001, 0.521, -0.749), p)
    lever = mount('Lever' + label, (-x * 0.001, -0.521, 0.749), pin)
    seam(
      'Hanger' + label,
      [(x, 521, -749), (x, 458, -733), (x, 343, -725), (x, 237, -667)],
      14,
      m['mg'],
      lever,
    )
    billet('Pedal' + label, (x, 231, -663), (w, h, 16), m['mach'], lever, 6, (-0.233, 0, 0))
    for i in range(3):
      for j in range(5):
        dy = h * 0.16 * (j - 2)
        billet(
          'GripStud' + label + str(i) + str(j),
          (x + (i - 1) * w * 0.256, 233 + dy, -653 - 0.239 * dy),
          (w * 0.13, 12, 6),
          m['rubber'],
          lever,
          2,
          (-0.233, 0, 0),
        )


def cockpit(trim, m):
  p = mount('SurvivalCell', parent=trim)
  for s, k in pair():
    liner(s, k, p, m)
    surround(s, k, p, m)
    footboxes(s, k, p, m)
