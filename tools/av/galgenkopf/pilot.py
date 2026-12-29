"""Reclined harnessed driver for the centre-left moulded seat.

The Pilot origin is on the road underneath the driver's seat centreline.
The head turns about the base of the helmet. Hip and its children are
concealed in the cabin view, leaving the moving arms and gloves in place.
"""

from math import cos, pi, sin, tau

from flugplatz.form import billet, pair, path, print_on
from kit import material, mount
from meuspath.form import curve, molded, run, seam, skin, xyz

from .drive import can


def body(hip, m):
  # Follow the fixed backrest with room for the shoulder yoke and neck.
  levels = [
    (188, 87, 59, -27),
    (207, 139, 84, -34),
    (267, 169, 108, -36),
    (354, 143, 119, -44),
    (431, 136, 115, -27),
    (514, 146, 120, -9),
    (580, 158, 131, 24),
    (652, 173, 124, 51),
    (695, 182, 113, 72),
    (724, 165, 93, 86),
    (752, 103, 71, 101),
    (777, 68, 68, 106),
    (829, 58, 56, 104),
  ]

  def chest(a, y, d=0):
    x, b, z = curve(levels, y)
    return (x + d) * sin(a), y, z - (b + d) * cos(a)

  molded(
    'RacingSuit',
    [[chest(a, y) for a in run(-pi, pi, 40)[:-1]] for y in run(188, 829, 52)],
    m['nomex'],
    hip,
  )
  for s, k in pair():
    skin(
      'Flex' + k,
      [[chest(s * t, y, 1.48) for t in run(0.899, 1.74, 17)] for y in run(292, 677, 37)],
      m['cloth'],
      hip,
      both=True,
    )
    for i, t in enumerate((0.899, 1.73)):
      seam(
        'RacePiping' + k + str(i),
        [chest(s * t, y, 1.87) for y in run(287, 674, 41)],
        2.33,
        m['stripe'],
        hip,
      )
    for i, y in enumerate((668, 690, 712)):
      skin(
        'SuitSlash' + k + str(i),
        [
          [chest(s * t, y + v + 0.13 * (t - 0.65) * y, 2.35) for t in run(0.43, 1.018, 18)]
          for v in (0, 6.77)
        ],
        m['stripe'],
        hip,
        both=True,
      )
    for i, y in enumerate((495, 517)):
      seam(
        'PocketLip' + k + str(i),
        [chest(s * t, y + 61 * t, 2.8) for t in run(0.21, 0.794, 21)],
        2.31,
        m['cord'],
        hip,
      )
  seam('Zip', [chest(0, y, 1.85) for y in run(334, 777, 49)], 4, m['wax'], hip)
  seam('Collar', [chest(a, 761, 3.68) for a in run(-pi, pi, 45)], 8, m['cloth'], hip)
  for s, k in pair():
    label = 'ONE' if s < 0 else 'APEX'
    print_on(
      'SuitPatch' + k,
      label,
      lambda u, v, s=s: chest(s * 0.263 - u / 162, 625 + v, 4.5),
      12,
      m['paper'],
      hip,
      0.14,
    )


def legs(hip, m):
  for s, k in pair():
    # A small inboard offset on the left aligns the leg with the brake.
    foot = -17 if s < 0 else 101
    knee = 0.64 * foot + s * 32
    # Sweep one continuous trouser section through the raised knee.
    levels = [
      (0, s * 86, 275, -49, 83, -0.33),
      (1, s * 86, 323, -173, 77, -0.29),
      (2, knee + s * 18, 359, -297, 69, -0.18),
      (3, knee + s * 7, 371, -346, 64, 0.08),
      (4, knee, 363, -390, 60, 0.54),
      (5, knee, 331, -424, 58, 1.065),
      (6, 0.4 * knee + 0.6 * foot, 276, -462, 59, 1.154),
      (7, foot, 211, -514, 44, 1.171),
      (8, foot, 176, -519, 33, 1.358),
    ]
    leg = []
    for t in run(0, 8, 47):
      u, y, z, r, a = curve(levels, t)
      leg.append(
        [
          (u + r * cos(q), y + r * cos(a) * sin(q), z - r * sin(a) * sin(q))
          for q in run(0, tau, 24)[:-1]
        ]
      )
    molded('Trouser' + k, leg, m['nomex'], hip)
    seam('SideLeg' + k, [row[0 if s == 1 else 12] for row in leg], 4, m['paper'], hip)
    shoe = mount('RaceShoe' + k, xyz((foot, 192, -519)), hip)
    upper = []
    for z, w, h, j in [
      (-130, 28, 23, 43),
      (-124, 41, 41, 41),
      (-103, 47, 43, 24),
      (-68, 48, 47, 4),
      (-31, 46, 53, -5),
      (-13, 41, 56, -1),
      (27, 37, 53, -2),
      (48, 29, 42, -6),
    ]:
      upper.append([(w * cos(a), j + h * sin(a), z) for a in run(0, tau, 18)[:-1]])
    molded('RaceBoot' + k, upper, m['hide'], shoe)
    seam('HeelEdge' + k, [row[0 if s == 1 else 9] for row in upper], 4, m['stripe'], shoe)
    for j in range(4):
      seam(
        'LaceBoot' + k + str(j),
        [(-22, 56, -87 + 11 * j), (0, 64, -91 + 11 * j), (22, 56, -87 + 11 * j)],
        2.1,
        m['wax'],
        shoe,
      )


def straps(hip, m):
  # Both straps enter the seat through the two real pass-throughs.
  route = path(
    [
      (61, 751, 321),
      (62, 751, 214),
      (88, 758, 144),
      (99, 768, 84),
      (104, 724, -4),
      (102, 679, -59),
      (98, 614, -98),
      (86, 536, -132),
      (66, 462, -154),
      (51, 401, -172),
      (24, 358, -186),
    ]
  )
  for s, k in pair():
    skin(
      'Harness' + k,
      [
        [
          (s * (x + u), y, z + 0.003 * u * u + 0.29 * u * max(0, min(1, (748 - y) / 66)))
          for u in run(-24, 24, 8)
        ]
        for x, y, z in route
      ],
      m['strap'],
      hip,
      both=True,
    )
    for j, u in enumerate((-21, 21)):
      seam(
        'TapeHem' + k + str(j),
        [(s * (x + u), y, z + 0.29 * u * max(0, min(1, (748 - y) / 66))) for x, y, z in route],
        1.31,
        m['web'],
        hip,
      )
    for i, y in enumerate((531, 577)):
      billet(
        'LengthBar' + k + str(i),
        (s * (85 + i * 7), y, -138 + 18 * i),
        (58, 9, 16),
        m['mach'],
        hip,
        3,
        (0.382, 0, s * -0.125),
      )
    billet(
      'BrakeLock' + k, (s * 88, 554, -127), (54, 45, 11), m['mg'], hip, 3, (0.38, 0, s * -0.127)
    )
    seam(
      'LapWeb' + k,
      path([(s * 151, 244, -13), (s * 156, 311, -67), (s * 112, 346, -151), (s * 32, 355, -184)]),
      21,
      m['strap'],
      hip,
    )
  can(
    'HarnessLock',
    (0, 357, -184),
    [(-23, 0.2), (-23, 27), (-18, 32), (11, 32), (13, 0.2)],
    m['mg'],
    hip,
  )
  billet('RedLatch', (0, 357, -208), (16, 48, 8), m['accent'], hip, 3, (0, 0, -0.365))


def helmet(hip, m):
  head = mount('Helmet', xyz((0, 928, 78)), hip)
  levels = [
    (-135, 94, 112, -38),
    (-128, 112, 142, -32),
    (-98, 123, 154, -25),
    (-62, 127, 155, -24),
    (-21, 128, 143, -15),
    (23, 127, 142, -12),
    (57, 122, 136, -11),
    (84, 110, 121, -10),
    (109, 92, 102, -7),
    (125, 64, 69, -6),
    (133, 35, 40, -5),
    (136, 5, 6, -4),
  ]

  def surface(a, y, d=0):
    w, h, z = curve(levels, y)
    return (w + d) * sin(a), y, z - (h + d) * cos(a)

  def visor(a, u, d):
    b = (a / 1.48) ** 2
    y = -36 + 29 * b + (81 - 45 * b) * u
    return surface(a, y, d)

  molded(
    'Casque',
    [[surface(a, y) for a in run(-pi, pi, 56)[:-1]] for y in run(-135, 136, 57)],
    m['bone'],
    head,
  )
  seam('HelmetGasket', [surface(a, -128, 1) for a in run(-pi, pi, 72)], 6, m['rubber'], head)
  for s, k in pair():
    for i, (y, b, c) in enumerate(
      [
        (-102, 15, 'ink'),
        (-80, 6.4, 'stripe'),
        (-63, 3.83, 'ink'),
        (73, 17, 'stripe'),
        (96, 6.2, 'ink'),
      ]
    ):
      skin(
        'ShellTape' + k + str(i),
        [
          [surface(s * a, y + v + 18 * sin(a + 0.72) - 11, 1.11) for a in run(0, pi, 48)]
          for v in run(0, b, 5)
        ],
        m[c],
        head,
        both=True,
      )
    can(
      'HingeShield' + k,
      (s * 126, 14, -12),
      [(s * d, r) for d, r in [(-3, 0.1), (-3, 17), (6, 17), (7, 13), (7, 0.1)]],
      m['wax'],
      head,
      0,
    )
    can(
      'ScrewVisor' + k,
      (s * 132, 14, -12),
      [(s * d, r) for d, r in [(0, 0.1), (0, 8), (3, 8), (4, 6), (4, 0.2)]],
      m['mg'],
      head,
      0,
    )
    seam(
      'LidRail' + k,
      [surface(s * (0.396 + 0.33 * v), 85 + 41 * v, 1.68) for v in run(0, 1, 19)],
      3.3,
      m['ink'],
      head,
    )
    for j in range(3):
      seam(
        'ChinSlot' + k + str(j),
        [surface(s * a, -97 + j * 12 + 12 * a, 1.43) for a in run(0.14, 0.41, 13)],
        2.69,
        m['wax'],
        head,
      )
    seam(
      'ChinRamp' + k,
      [surface(s * (v * 0.79 + 0.41), -56 - 62 * v, 1.6) for v in run(0, 1, 22)],
      3.7,
      m['core'],
      head,
    )
  skin(
    'SmokedVisor',
    [[visor(a, u, 5.3) for a in run(-1.48, 1.48, 69)] for u in run(0, 1, 13)],
    m['visor'],
    head,
    both=True,
  )
  for i, u in enumerate((0, 1)):
    seam(
      'VisorEdge' + str(i), [visor(a, u, 5.2) for a in run(-1.48, 1.48, 71)], 3.23, m['wax'], head
    )
  skin(
    'VisorBrow',
    [[visor(a, u, 6.7) for a in run(-1.47, 1.47, 63)] for u in (0.702, 0.9, 1)],
    m['ink'],
    head,
    both=True,
  )
  print_on(
    'HelmetBrand',
    'APEX',
    lambda u, v: visor(-u / 139, 0.846 + 0.0119 * v, 8.6),
    14,
    m['paper'],
    head,
    0.18,
  )
  seam('CrownLine', [surface(a, 119, 0.84) for a in run(0, tau, 64)], 2.32, m['core'], head)


def pilot(spec, cabin, m):
  m.update(
    bone=material('IvoryHelmet', 0xC8C2AC, 0.201, 0.29),
    ink=material('ShellInk', 0x172131, 0.249, 0.347),
    visor=material('CopperFilter', 0x462425, 0.139, 0.73),
    nomex=material('FireCloth', 0x1C202B, 0.941),
    cloth=material('TwillSuit', 0x373845, 0.9),
    paper=material('SilverThread', 0xDADBD7, 0.725),
    stripe=material('OrangeBinding', 0xF34E28, 0.754),
    strap=material('Restraint', 0x111317, 0.722),
  )
  eye = spec['cameras']['Eye']
  p = mount('Pilot', (0, -spec['ride'] - eye[1], -eye[2]), cabin)
  hip = mount('Hip', parent=p)
  body(hip, m)
  legs(hip, m)
  straps(hip, m)
  helmet(hip, m)
  return p
