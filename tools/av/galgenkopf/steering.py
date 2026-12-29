"""Flattened wheel on the fixed steering rake.

The physical upper bar has twelve lenses. Position switches on asymmetric
spokes, with a protected DRS and neutral, and a thumb wheel on each side.
"""

from math import atan2, cos, hypot, pi, sin, tau

from flugplatz.form import billet, pair, print_on
from kit import lathe, material, mount
from meuspath.form import curve, molded, run, seam, xyz

from .drive import can

RAKE = -0.285
GRIP = 146.3
# Station, X, Y, Z, radius in the plane, cross-section depth.
EDGE = [
  (0, 71, 97.5, 0, 13.24, 14.2),
  (1, 102, 99, 1, 15.2, 17),
  (2, 123.5, 94, 2, 17.1, 18),
  (3, 138.7, 79, 2, 18.7, 19.8),
  (4, 145, 55, 1, 18.6, 22),
  (5, GRIP, 24, 0, 18.3, 21.7),
  (6, GRIP, -17, 0, 18.7, 21.3),
  (7, 144, -55, 0, 18.8, 21),
  (8, 137, -78, 0, 18, 19),
  (9, 122, -92, 0, 16, 18),
  (10, 102, -96, 0, 15, 16),
  (11, 73, -96, 0, 13.8, 15),
]


def grip(s, t, a, lift=0):
  x, y, z, r, d = curve(EDGE, t)
  a1, b1, *_ = curve(EDGE, t - 0.02)
  a2, b2, *_ = curve(EDGE, t + 0.02)
  dx = b1 - b2
  dy = a2 - a1
  u = (r + lift) * cos(a) / hypot(dx, dy)
  return s * (x + u * dx), y + u * dy, z + (d + lift) * sin(a)


def wrap(s, k, w, m):
  molded(
    'Suede' + k,
    [[grip(s, t, a) for a in run(0, tau, 24)[:-1]] for t in run(0, 11, 92)],
    m['grasp'],
    w,
  )
  # Cross-stitch at the inner edge of the handhold.
  for i in range(2):
    pts = [
      grip(s, t, pi - 0.22 + 0.19 * (1 if (j + i) % 2 else -1), 0.83)
      for j, t in enumerate(run(0.25, 10.72, 75))
    ]
    seam('Lace' + k + str(i), pts, 0.79, m['thread'], w, 6)
  for i, t in enumerate((0.058, 10.95)):
    seam('GripSeam' + k + str(i), [grip(s, t, a, 0.45) for a in run(0, tau, 39)], 1, m['wax'], w)


def rim(w, m):
  for s, k in pair():
    wrap(s, k, w, m)
  for j, (y, a, b) in enumerate([(97.5, 13.4, 14.1), (-96, 13.8, 15)]):
    rows = []
    for x in run(-74, 74, 24):
      rows.append(
        [(x, y + (a + 0.36 * (x / 74) ** 2) * cos(t), b * sin(t)) for t in run(0, tau, 32)[:-1]]
      )
    molded('BridgeRim' + str(j), rows, m['carbon'], w)
  billet('ShiftTrack', (0, 97.5, 12), (107, 12, 7), m['under'], w, 3)
  for i in range(12):
    x = (i - 5.5) * 8.7
    p = mount('ShiftSocket' + str(i), xyz((x, 97.5, 15)), w)
    can(
      'LensBand' + str(i),
      (0, 0, 0),
      [(-3, 0.3), (-3, 4), (0.42, 4), (0.9, 3.57), (0.9, 3.1), (0.05, 2.9), (0.05, 0.3)],
      m['mg'],
      p,
    )
    for name, color in [
      ('ShiftCell', ('leftBank', 'amberBank', 'rightBank')[i // 4]),
      ('ShiftPulse', 'upNow'),
    ]:
      lamp = lathe(
        name + str(i),
        [
          (0.00025, 0.00016),
          (0.00025, 0.00307),
          (0.00096, 0.00316),
          (0.00179, 0.00224),
          (0.00204, 0.00016),
        ],
        m[color],
        p,
        2,
        steps=18,
      )
      lamp.hide_render = True


def spokes(w, m):
  half = [
    (0, 74),
    (42, 73),
    (65, 70),
    (78, 65),
    (106, 44),
    (134, 22),
    (142, 11),
    (143, -13),
    (133, -25),
    (99, -32),
    (96, -48),
    (106, -94),
    (73, -97),
    (51, -68),
    (35, -65),
    (0, -68),
  ]
  contour = [*half, *[(-x, y) for x, y in reversed(half[1:-1])]]
  molded('VSpokes', [[(x, y, z) for x, y in contour] for z in (-30, 7)], m['carbon'], w, 5.5, False)
  can(
    'WheelPad',
    (0, 0, 0),
    [
      (-17, 0.5),
      (-17, 59),
      (1, 67),
      (12, 67),
      (24, 64),
      (32, 60),
      (37, 54),
      (40, 46),
      (42, 34),
      (42, 32),
      (39, 31),
      (38, 0.5),
    ],
    m['bag'],
    w,
  )
  can(
    'WheelMedallion',
    (0, 0, 39),
    [(0, 0.3), (0, 32), (1, 32), (3, 30), (4, 27), (4, 0.3)],
    m['wax'],
    w,
  )
  can(
    'WheelInlay', (0, 0, 39), [(0.5, 28), (2, 30), (4, 29), (5, 28), (5, 26), (3, 26)], m['mach'], w
  )
  # Original broken chevron with two facets, repeated on the crew's suit.
  seam('DriverMark', [(-16, -9, 44), (0, 16, 44), (15, -9, 44)], 2.2, m['frost'], w)
  seam('DriverTag', [(-6, -4, 44), (3, -4, 44), (9, -13, 44)], 1.68, m['thread'], w)
  print_on('SafetyPad', 'AIRBAG', lambda u, v: (u, -49 + v, 39.6 + 0.299 * v), 4.7, m['mg'], w)
  for s, k in pair():
    seam(
      'Horn' + k,
      [
        (s * (49 + x), y, 39.5 - 0.41 * x)
        for x, y in [(-3, 1), (-1, 1), (2, 3), (2, -3), (-1, -1), (-3, -1), (-3, 1)]
      ],
      0.48,
      m['tray'],
      w,
    )
    can(
      'Rotary' + k,
      (s * 80, -71, 8),
      [(-3, 0.1), (-3, 18), (6, 19), (11, 18), (11, 14), (7, 13), (7, 0.1)],
      m['mg'],
      w,
    )
    can(
      'BlackDial' + k,
      (s * 80, -71, 8),
      [(6, 0.1), (6, 14), (11.5, 14), (12.3, 13), (12.3, 0.1)],
      m['wax'],
      w,
    )
    if s < 0:
      seam(
        'SelectorDot',
        [(s * 80 + u, -71 + v, 20.5) for u, v in [(-2, 9), (1, -8)]],
        1.31,
        m['silver'],
        w,
      )
    else:
      print_on('RefIndex', 'R+', lambda u, v: (80 + u, -71 + v, 20.48), 7, m['frost'], w)


def keys(s, k, w, m):
  # Inside controls are recessed and protected by raised rims.
  for i, (x, y, r) in enumerate([(65, 54, 12.6), (88, 40.7, 11.5)]):
    tag = k + str(i)
    color = (('clamp', 'buttonBlue') if s < 0 else ('buttonGreen', 'accent'))[i]
    p = mount('SwitchSeat' + tag, xyz((s * x, y, 8)), w)
    if i == 0:
      can(
        'Guard' + tag,
        (0, 0, 0),
        [(-1, 12), (-1, 14), (10, 14), (13, 13), (13, 12), (10, 11.4)],
        m['wax'],
        p,
      )
    can(
      'SelectorFace' + tag,
      (0, 0, 0),
      [(-1, 0.1), (-1, r), (4, r), (7, r - 0.5), (8, r - 1), (8, 4.2), (6, 0.1)],
      m[color],
      p,
    )
    can(
      'SelectorTip' + tag,
      (0, 0, 0),
      [(6, 0.1), (6, 4.7), (8, 4.4), (10, 3.6), (10.8, 2.3), (11, 0.16)],
      m['wax'],
      p,
    )
    if i == 1 and s < 0:
      seam(
        'Beam',
        [
          (-0.7, 4.6, 8.4),
          (-0.7, 9.2, 8.4),
          (2, 9.2, 8.4),
          (3.5, 7.9, 8.4),
          (3.5, 6.1, 8.4),
          (2, 4.6, 8.4),
          (-0.7, 4.6, 8.4),
        ],
        0.34,
        m['frost'],
        p,
      )
      for j in range(3):
        seam(
          'BeamRay' + str(j),
          [(-1.6 - u, 5.6 + j * 1.49, 8.4) for u in (0, 2.56)],
          0.33,
          m['frost'],
          p,
        )
    else:
      label = 'DRS' if s < 0 else 'N' if i == 0 else 'PASS'
      print_on(
        'ButtonLabel' + tag,
        label,
        lambda a, b: (a, 7.76 + b - 0.071 * a * a, 8.42),
        3.55,
        m['frost'],
        p,
      )
  shape = [
    (64, 8),
    (67, 21),
    (77, 24),
    (91, 24),
    (101, 21),
    (120, 11),
    (126, 1),
    (123, -14),
    (115, -19),
    (82, -23),
    (71, -19),
  ]
  molded(
    'ThumbPad' + k, [[(s * x, y, z) for x, y in shape] for z in (5, 13)], m['wax'], w, 2.33, False
  )
  billet('MenuFrame' + k, (s * 93, 10, 13), (12, 12, 5), m['mach'], w, 2)
  billet('MenuThumb' + k, (s * 93, 10, 15), (9.5, 9.5, 4), m['under'], w, 1.79)
  for i, x in enumerate((78, 108)):
    billet('MenuRocker' + k + str(i), (s * x, 4, 15), (10, 3.7, 4), m['silver'], w, 1)
    billet('ThumbRocker' + k + str(i), (s * x, -13.6, 15), (11, 3.7, 4), m['mach'], w, 1)
  for j, (x, y, label) in enumerate(
    [
      (78, 12, 'PIT' if s < 0 else 'H'),
      (93, -4, 'ROL' if s < 0 else 'VOL'),
      (77, -6, 'PIT+' if s < 0 else '-'),
      (109, -6, 'PIT-' if s < 0 else '+'),
    ]
  ):
    print_on(
      'ThumbLabel' + k + str(j),
      label,
      lambda a, b, x=x, y=y: (s * x + a, y + b, 13.51),
      3.22,
      m['frost'],
      w,
    )
  seam(
    'ReturnArrow' + k,
    [(s * 108 + x, y, 13.65) for x, y in [(-1, 9), (1, 9), (3, 10), (2, 12), (-3, 12), (-1, 14)]],
    0.61,
    m['frost'],
    w,
  )
  can('Knurl' + k, (s * 93, -13.6, 15), [(-7, 0.1), (-7, 4), (7, 4), (7, 0.1)], m['silver'], w, 0)
  for i in range(9):
    can(
      'RollRidge' + k + str(i),
      (s * 93 + 1.5 * (i - 4), -13.6, 15),
      [(-0.23, 3.7), (-0.23, 4.31), (0.23, 4.31), (0.23, 3.7)],
      m['mach'],
      w,
      0,
    )
  # The pull is behind the handhold, with the broad arc outside the hub.
  pin = mount('Paddle' + k, xyz((s * 61, 0, -48)), w)
  blade = [
    (-10, -21),
    (-11, 22),
    (19, 32),
    (42, 66),
    (51, 66),
    (59, 45),
    (59, -33),
    (53, -56),
    (40, -52),
    (31, -38),
  ]
  molded(
    'GearPull' + k,
    [[(s * x, y, z + 0.13 * x) for x, y in blade] for z in (-7, 2)],
    m['mg'],
    pin,
    2.8,
    False,
  )
  print_on(
    'PullMark' + k,
    '+' if s > 0 else '-',
    lambda u, v: (s * 44 + u, 49 + v, 8.7 + s * 0.13 * u),
    9,
    m['frost'],
    pin,
  )


def handoff(sign):
  """Contact centres and outward normals from each shoulder to the grip.

  Store the actual curve with the wheel so the driver can slide back down
  the side while the other hand crosses. Mirrored for the other direction.
  """
  samples = []
  for t in run(0.93 if sign > 0 else 10.08, 5.592, 18):
    x, y, z, *_ = curve(EDGE, t)
    a, b, *_ = curve(EDGE, t - 0.01)
    u, v, *_ = curve(EDGE, t + 0.01)
    samples.extend((0.001 * x, sign * 0.001 * y, 0.001 * z, sign * atan2(u - a, b - v)))
  samples[-4:] = [0.001 * GRIP, 0, 0, 0]
  return samples


def steering(cabin, m):
  m.update(
    grasp=material('Microfibre', 0x303237, 0.951),
    bag=material('GrainedLeather', 0x2E3135, 0.712),
    buttonBlue=material('HighBeamBlue', 0x1389B5, 0.257, 0.593),
    buttonGreen=material('NeutralGreen', 0x284B36, 0.276, 0.471),
    leftBank=material('LowLights', 0x22AC77, 0.293, 0.284, 0x03E097),
    amberBank=material('TrackAmber', 0xF4B229, 0.218, 0.398, 0xF1961C),
    rightBank=material('HighLights', 0xF93119, 0.262, 0.341, 0xFA190E),
    upNow=material('ShiftRequest', 0x85BDFF, 0.153, 0.166, 0x2889FF),
  )
  column = mount('Column', (0, -0.333, -0.405), cabin)
  column.rotation_euler.x = RAKE
  can(
    'ColumnCowl',
    (0, 0, 0),
    [
      (-257, 51),
      (-251, 87),
      (-202, 89),
      (-142, 86),
      (-109, 78),
      (-84, 71),
      (-81, 50),
      (-82, 32),
      (-194, 26),
    ],
    m['carbon'],
    column,
  )
  can(
    'ColumnSeal',
    (0, 0, 0),
    [(-87, 21), (-87, 51), (-81, 55), (-76, 52), (-76, 24)],
    m['under'],
    column,
  )
  w = mount('Handwheel', parent=column)
  w['gripPath'] = handoff(1)
  w['returnPath'] = handoff(-1)
  can(
    'SteeringBoss',
    (0, 0, 0),
    [
      (-119, 4),
      (-119, 29),
      (-74, 32),
      (-65, 41),
      (-56, 44),
      (-46, 55),
      (-29, 61),
      (-15, 59),
      (-15, 1),
    ],
    m['wax'],
    w,
  )
  for s, k in pair():
    seam(
      'PaddleSpindle' + k, [(s * 29, 0, -59), (s * 55, 0, -51), (s * 61, 0, -49)], 11, m['wax'], w
    )
    keys(s, k, w, m)
  seam('LampStem', [(-34, 2, -114), (-77, 3, -106), (-125, 8, -104)], 9, m['under'], column)
  can(
    'LampStalk',
    (-129, 8, -104),
    [(-17, 1), (-17, 11), (-13, 14), (13, 14), (23, 11), (23, 1)],
    m['wax'],
    column,
    0,
  )
  rim(w, m)
  spokes(w, m)
