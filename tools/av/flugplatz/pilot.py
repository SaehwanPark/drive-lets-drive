"""Fitted suit, shoulder restraints and an anonymous full-face helmet."""

from math import cos, pi, sin, tau

from kit import lathe, material, mount
from meuspath.form import curve, molded, run, seam, skin, xyz

from .form import billet, pair, path, print_on


def pilot(cabin, offset, m):
  from .gloves import arms

  m.update(
    suit=material('QuartzSuit', 0xC6C8CA, 0.812),
    panel=material('RaceBlue', 0x1A4774, 0.795),
    accord=material('Stretch', 0x202A35, 0.876),
    braid=material('FireThread', 0x828A95, 0.742),
    tape=material('Seatbelt', 0x141925, 0.831),
    pearl=material('PilotShell', 0xF4F2E7, 0.259, 0.384),
    visor=material('TintedShield', 0x182338, 0.127, 0.666),
    chin=material('MaskWelt', 0x121620, 0.872),
    wrist=material('Kevlar', 0x304565, 0.75),
    palm=material('Palm', 0x283343, 0.837),
    glove=material('Gauntlet', 0xE5E5DD, 0.862),
  )
  rig = mount('Pilot', (0, offset[1], offset[2]), cabin)
  p = mount('Hip', parent=rig)
  suit(p, m)
  harness(p, m)
  casque(p, m)
  arms(rig, cabin, m)


def suit(p, m):
  measurements = [
    (181, 71, 40, -61),
    (201, 126, 88, -48),
    (259, 152, 123, -18),
    (318, 146, 112, 20),
    (364, 127, 103, 39),
    (381, 138, 110, 40),
    (396, 133, 109, 47),
    (425, 139, 114, 63),
    (466, 157, 118, 69),
    (493, 160, 118, 70),
    (571, 178, 117, 86),
    (613, 177, 108, 106),
    (630, 149, 94, 123),
    (647, 125, 78, 130),
    (658, 74, 70, 126),
    (719, 66, 66, 123),
  ]

  def torso(y, t, offset=0):
    w, r, z = curve(measurements, y)
    x = sin(t)
    return (w + offset) * x, y, z - (r + offset) * cos(t)

  rows = [[torso(y, t) for t in run(0, tau, 34)[:-1]] for y in run(181, 719, 61)]
  molded('Nomex', rows, m['suit'], p)
  for s, k in pair():
    skin(
      'YokeInset' + k,
      [
        [torso(y, s * t, 1.6) for t in run(0.78 + 0.112 * sin(y / 75), 1.94, 10)]
        for y in run(328, 639, 37)
      ],
      m['panel'],
      p,
      both=True,
    )
    seam(
      'PipingSuit' + k,
      [torso(y, s * (0.73 + 0.112 * sin(y / 75)), 2.5) for y in run(328, 629, 39)],
      2.15,
      m['braid'],
      p,
    )
    leg(s, k, p, m)
  seam('SuitZipper', [torso(y, 0, 1.5) for y in run(307, 645, 44)], 3, m['accord'], p, 9)
  for j, (a, b) in enumerate([(320, 349), (634, 659)]):
    skin(
      'SuitSeal' + str(j),
      [[torso(y, t, 3.4) for t in run(0, tau, 32)[:-1]] for y in run(a, b, 8)],
      m['accord'],
      p,
      both=True,
      wrap=True,
    )
  print_on('Chest', 'VX', lambda x, y: (x + 26, 544 + y, -41), 19, m['panel'], p, 0.13, 0.213)


def leg(s, k, p, m):
  # The short travel pedals put the heels just behind the ribbed plate.
  sections = [
    (-789, 94, 191, 47, 48),
    (-716, 95, 202, 46, 49),
    (-604, 99, 218, 58, 64),
    (-493, 103, 238, 63, 63),
    (-454, 104, 243, 62, 60),
    (-437, 104, 243, 69, 66),
    (-408, 102, 246, 68, 65),
    (-338, 102, 249, 75, 75),
    (-195, 91, 255, 84, 84),
    (-62, 79, 267, 83, 89),
    (1, 66, 256, 52, 61),
  ]

  def cut(z, t, offset=0):
    x, y, w, r = curve(sections, z)
    return s * (x + (w + offset) * cos(t)), y + (r + offset) * sin(t), z

  molded(
    'Leg' + k, [[cut(z, t) for t in run(0, tau, 27)[:-1]] for z in run(-789, 1, 51)], m['suit'], p
  )
  seam('StripeSuit' + k, [cut(z, 0.389, 1.9) for z in run(-747, -46, 44)], 4.5, m['panel'], p, 9)
  skin(
    'BootBand' + k,
    [[cut(z, t, 1.8) for t in run(0, tau, 26)[:-1]] for z in run(-789, -686, 11)],
    m['panel'],
    p,
    both=True,
    wrap=True,
  )
  skin(
    'Knee' + k,
    [[cut(z + 31 * t, 0.78 + t * 1.52, 2.1) for t in run(0, 1, 15)] for z in run(-536, -407, 16)],
    m['braid'],
    p,
    both=True,
  )
  for j, z in enumerate([-517, -433]):
    seam(
      'KneeSeam' + k + str(j),
      [cut(z + 31 * t, 0.78 + t * 1.52, 3.4) for t in run(0, 1, 15)],
      1.89,
      m['panel'],
      p,
    )
  shoe = mount('Shoe' + k, xyz((s * 95, 153, -763)), p)
  shoe.rotation_euler.x = -0.052
  molded(
    'Boot' + k,
    [
      [(u * w, h, (v * r + z)) for t in run(0, tau, 20)[:-1] for u, v in [(cos(t), sin(t))]]
      for h, w, r, z in [
        (-21, 28, 31, -5),
        (-9, 42, 41, -3),
        (14, 43, 68, 4),
        (62, 44, 70, 1),
        (87, 48, 58, -12),
        (131, 53, 41, -29),
        (151, 42, 30, -45),
        (157, 29, 22, -49),
      ]
    ],
    m['accord'],
    shoe,
  )
  seam(
    'SoleEdge' + k,
    [
      (s * 29, -16, -29),
      (s * 39, 4, -50),
      (s * 43, 78, -53),
      (s * 44, 109, -55),
      (s * 30, 146, -62),
    ],
    4,
    m['panel'],
    shoe,
  )
  for j in range(4):
    billet(
      'Laces' + k + str(j),
      (0, 88 + 15 * j, 47 - 14 * j),
      (65, 7, 7),
      m['glove'],
      shoe,
      2,
      (0.136, 0.062, s * 0.058),
    )


def harness(p, m):
  for s, k in pair():
    back = [
      (93, 591, 299),
      (101, 642, 216),
      (112, 663, 148),
      (112, 653, 83),
      (109, 605, 15),
      (88, 546, -26),
      (72, 490, -42),
      (62, 433, -54),
      (51, 382, -82),
      (29, 336, -101),
      (15, 307, -125),
    ]
    strap = path(back, 6)
    skin(
      'ShoulderBelt' + k,
      [[(s * (x + u), y, z + 0.66 * (u / 29) ** 2) for u in run(-28, 28, 7)] for x, y, z in strap],
      m['tape'],
      p,
      both=True,
    )
    for j, u in enumerate([-19, 19]):
      seam(
        'Selvage' + k + str(j),
        [(s * (x + u), y, z - 1.6) for x, y, z in strap],
        2.36,
        m['braid'],
        p,
      )
    for j, (y, z) in enumerate([(548, -34), (499, -51)]):
      billet(
        'Clip' + k + str(j),
        (s * (82 - 11 * j), y, z),
        (68, 11, 13),
        m['mg'],
        p,
        3,
        (0.329, 0, -s * 0.203),
      )
    billet('BuckleEye' + k, (s * 76, 524, -43), (64, 53, 9), m['hub'], p, 4, (0.316, 0, -s * 0.212))
    seam(
      'WaistBelt' + k,
      path([(s * 144, 205, 16), (s * 158, 303, -30), (s * 81, 325, -110), (s * 21, 303, -125)]),
      20,
      m['tape'],
      p,
      12,
    )
    billet('ReleaseHook' + k, (s * 32, 315, -136), (52, 45, 22), m['mg'], p, 5)
  lathe(
    'Latch',
    [(-0.165, 0.002), (-0.165, 0.03), (-0.143, 0.039), (-0.119, 0.033), (-0.119, 0.002)],
    m['hub'],
    p,
    2,
    (0, 0.313, 0),
    steps=16,
  )
  billet('RedTag', (0, 311, -170), (48, 16, 14), m['hot'], p, 6, (0, 0.21, -0.45))


def casque(p, m):
  head = mount('Helmet', xyz((0, 792, 121)), p)
  layers = [
    (-121, 76, 134, -29),
    (-114, 94, 152, -28),
    (-104, 103, 157, -25),
    (-79, 119, 158, -17),
    (-55, 127, 157, -10),
    (-26, 133, 156, -6),
    (-9, 134, 153, -5),
    (23, 135, 150, -3),
    (53, 129, 143, 0),
    (91, 106, 122, 4),
    (119, 73, 87, 6),
    (132, 46, 58, 6),
    (138, 17, 26, 8),
    (139, 5, 6, 9),
  ]

  def cap(h, t, d=0):
    w, r, z = curve(layers, h)
    return (w + d) * sin(t), h, z - (r + d) * cos(t)

  molded(
    'Scrutineer',
    [[cap(h, t) for t in run(-pi, pi, 56)[:-1]] for h in run(-121, 139, 45)],
    m['pearl'],
    head,
  )
  for j, (a, b, mat) in enumerate([(-117, -107, 'chin'), (63, 76, 'ink'), (78, 82, 'coat')]):
    skin(
      'CrownBand' + str(j),
      [[cap(y, t, 2.4) for t in run(0, tau, 68)[:-1]] for y in run(a, b, 6)],
      m[mat],
      head,
      flip=True,
      wrap=True,
      both=True,
    )

  def wrap(t, a, q=0):
    w = abs(t / 1.44) ** 3.5
    return cap(-28 + w * 22 + a * (84 - w * 41), t, 5 + 6 * (1 - w) + q)

  visor = [[wrap(t, u) for u in run(0, 1, 18)] for t in run(-1.44, 1.44, 58)]
  skin('Smoke', visor, m['visor'], head, both=True)
  for j in [0, -1]:
    seam('EdgeShield' + str(j), [r[j] for r in visor], 3.72, m['chin'], head, 9)
  skin(
    'EyeStrip',
    [[wrap(t, u, 1.8) for u in run(0.82, 1, 5)] for t in run(-1.4, 1.4, 61)],
    m['graphite'],
    head,
    both=True,
  )
  for s, k in pair():
    lathe(
      'PinLock' + k,
      [
        (s * x, r)
        for x, r in [(0.124, 0.006), (0.132, 0.022), (0.144, 0.018), (0.147, 0.012), (0.147, 0.003)]
      ],
      m['gloss'],
      head,
      0,
      (0, 0.016, -0.023),
      steps=23,
    )
    lathe(
      'Adjuster' + k,
      [(s * x, r) for x, r in [(0.144, 0.003), (0.148, 0.011), (0.15, 0.01), (0.15, 0.004)]],
      m['mg'],
      head,
      0,
      (0, 0.016, -0.023),
      steps=7,
    )
    for j in range(3):
      seam(
        'AirSlot' + k + str(j),
        [cap(-58 - j * 12, s * t, 1.05) for t in run(0.12, 0.39, 8)],
        3.45,
        m['chin'],
        head,
        8,
      )
    skin(
      'SidePaint' + k,
      [
        [cap(h, s * (1.58 + u - 0.214 * sin(h * 0.019)), 2.5) for u in (0.0, 0.045, 0.185, 0.225)]
        for h in run(-93, 119, 44)
      ],
      m['ink'],
      head,
      both=True,
    )
    seam(
      'Tether' + k,
      path([(s * 119, -71, 38), (s * 132, -90, 44), (s * 113, -139, 74), (s * 91, -161, 69)]),
      6.2,
      m['tape'],
      head,
    )
  seam(
    'Drink',
    path(
      [
        (39, -84, -163),
        (51, -92, -182),
        (71, -153, -180),
        (114, -166, -159),
        (154, -139, -23),
        (167, -197, 65),
      ]
    ),
    6,
    m['gloss'],
    head,
  )
