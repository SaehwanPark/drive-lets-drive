"""Low, nearly supine driving position, restraint and two-pedal footwell.

Dimensions follow the fixed in-game eye and steering axes. Original suit
and helmet graphics, no portrait or reproduction of a driver's markings.
"""

from math import cos, sin, tau

from flugplatz.form import billet, pair, path, print_on
from galgenkopf.drive import can
from kit import material, mount
from meuspath.form import boxpath, curve, molded, run, seam, skin, xyz


def suit(p, m):
  # Height, centre distance behind the wheel, width and depth radii.
  sections = [
    (199, -22, 89, 61),
    (223, -8, 142, 109),
    (273, 14, 159, 124),
    (314, 40, 147, 112),
    (371, 72, 132, 98),
    (422, 84, 140, 101),
    (501, 95, 162, 114),
    (575, 92, 183, 105),
    (606, 103, 178, 93),
    (645, 105, 126, 72),
    (664, 97, 80, 64),
    (697, 99, 69, 60),
    (725, 99, 62, 56),
  ]

  def post(y, a, h=0):
    z, w, d = curve(sections, y)
    fold = (0.58 + 0.42 * cos(a * 4 + y * 0.015)) * sin(y * 0.25 + a * 0.912) * 2.45
    return ((w + h + fold) * sin(a), y, z - (d + h + fold) * cos(a))

  molded(
    'Overall', [[post(y, a) for a in run(0, tau, 36)[:-1]] for y in run(199, 725, 53)], m['suit'], p
  )
  seam('Zip', [post(y, 0, 1) for y in run(311, 657, 33)], 4.41, m['under'], p)
  seam('ZipEdge', [post(y, 0.038, 1.6) for y in run(313, 658, 33)], 1.18, m['silver'], p)
  for s, k in pair():
    skin(
      'SuitSides' + k,
      [[post(y, s * a, 1.7) for a in run(0.92, 2.26, 15)] for y in run(264, 613, 42)],
      m['under'],
      p,
      both=True,
    )
    seam(
      'SuitPiping' + k, [post(y, s * 0.872, 2.9) for y in run(294, 614, 35)], 3.77, m['binding'], p
    )
    seam(
      'HarnessStay' + k,
      path(
        [
          (s * 156, 493, 112),
          (s * 160, 611, 136),
          (s * 119, 656, 113),
          (s * 92, 669, 103),
          (s * 74, 641, 58),
          (s * 80, 593, 17),
        ]
      ),
      23,
      m['tray'],
      p,
      14,
    )
    seam(
      'HelmetTether' + k,
      path([(s * 125, 642, 148), (s * 139, 657, 155), (s * 125, 724, 145)]),
      7,
      m['under'],
      p,
    )
  seam('Collar', [post(662, a, 5) for a in run(0, tau, 33)], 14, m['under'], p, 12)


def belts(p, m):
  # Each web conforms to the top of the shoulder then twists flat across
  # the chest. The small centre junction releases all straps together.
  can(
    'FastRelease', (0, 335, -101), [(-14, 0.1), (-14, 38), (0, 39), (7, 30), (9, 0.5)], m['nut'], p
  )
  can('TwistHandle', (0, 335, -99), [(6, 0.1), (6, 26), (11, 26), (11, 0.1)], m['web'], p)
  billet('LockPawl', (0, 331, -82), (15, 58, 9), m['nut'], p, 4, (0, 0, -0.43))
  for s, k in pair():
    points = [
      (96, 617, 196, 0),
      (98, 662, 152, 0.23),
      (87, 676, 100, 0.05),
      (81, 666, 43, -0.142),
      (84, 624, -3, -0.343),
      (92, 538, -25, -0.514),
      (78, 456, -33, -0.469),
      (44, 383, -73, -0.35),
      (24, 353, -99, -0.42),
    ]

    def strip(t, u, lift=0, side=s, line=points):
      x, y, z, a = curve([(i, *v) for i, v in enumerate(line)], t)
      return (side * (x + u * cos(a)), y + u * sin(a), z - lift)

    skin(
      'ShoulderStrap' + k,
      [[strip(t, u) for u in (-28, 28)] for t in run(0, 8, 48)],
      m['belt'],
      p,
      both=True,
    )
    for j, u in enumerate((-26, 26)):
      seam('BeltEdge' + k + str(j), [strip(t, u, 1) for t in run(0, 8, 48)], 1.27, m['binding'], p)
    billet('BeltBail' + k, (s * 88, 516, -32), (71, 46, 19), m['nut'], p, 6, (0.1, 0, -s * 0.34))
    billet('BeltTongue' + k, (s * 88, 516, -39), (53, 31, 13), m['belt'], p, 4, (0.1, 0, -s * 0.34))
    lap = path([(s * 24, 325, -96), (s * 83, 299, -99), (s * 150, 287, -48), (s * 171, 233, 68)])
    skin(
      'Lap' + k, [[(x, y + u, z) for u in (-28, 28)] for x, y, z in lap], m['belt'], p, both=True
    )
    seam('BeltSeam' + k, [(x, y + 22, z) for x, y, z in lap], 2, m['binding'], p)


def legs(p, par, m):
  # Thigh and shin are a single changing section. The raised knee sits
  # just below the bottom grip. Foot rotation and pedal share a heel axis.
  for s, k in pair():
    rows = [
      (-827, 82, 199, 41, 36),
      (-743, 83, 221, 54, 59),
      (-622, 84, 229, 59, 58),
      (-492, 104, 250, 54, 52),
      (-417, 112, 271, 58, 57),
      (-355, 106, 301, 64, 61),
      (-294, 92, 324, 69, 71),
      (-89, 86, 282, 81, 84),
      (64, 79, 268, 79, 58),
    ]

    def shape(z, a, h=0, table=rows, side=s):
      x, y, w, d = curve(table, z)
      h += 1.96 * sin(z * 0.142 + 2.78 * cos(a))
      return (side * (x + (w + h) * cos(a)), y + (d + h) * sin(a), z)

    molded(
      'Knee' + k,
      [[shape(z, a) for a in run(0, tau, 28)[:-1]] for z in run(-827, 64, 55)],
      m['suit'],
      p,
    )
    skin(
      'WearStrip' + k,
      [[shape(z, a, 1.1) for a in run(-0.34, 0.553, 12)] for z in run(-764, 44, 50)],
      m['under'],
      p,
      both=True,
    )
    seam('LegPiping' + k, [shape(z, 0.546, 2) for z in run(-775, 28, 54)], 3.18, m['binding'], p)
    heel = xyz((s * 82, 149, -835))
    boot = mount('Shoe' + k, heel, p)
    molded(
      'Boot' + k,
      [
        [(x, y, z) for x, z in boxpath(0, zc, w, d, 16)]
        for y, zc, w, d in (
          (-18, -1, 33, 41),
          (42, -16, 43, 86),
          (134, -57, 48, 46),
          (196, -79, 42, 21),
          (210, -85, 33, 12),
        )
      ],
      m['under'],
      boot,
    )
    seam(
      'BootStripe' + k,
      path([(s * 34, 25, 2), (s * 46, 47, -34), (s * 46, 121, -62), (s * 32, 182, -85)]),
      6.83,
      m['binding'],
      boot,
    )
    pedal = mount('ServicePedal' if s < 0 else 'AcceleratorPedal', heel, par)
    billet('PedalLever' + k, (0, 65, -86), (21, 194, 18), m['mg'], pedal, 7, (-0.417, 0, 0))
    width = 84 if s < 0 else 55
    billet('Footplate' + k, (0, 143, -113), (width, 129, 14), m['nut'], pedal, 6, (0.061, 0, 0))
    for i in range(6):
      seam(
        'PedalRib' + k + str(i),
        [(x, 98 + 16 * i, -108 + i) for x in (-width * 0.41, width * 0.41)],
        3,
        m['grasp'],
        pedal,
      )


def head(p, m):
  hh = mount('Helmet', xyz((0, 692, 95)), p)
  # Rounded chin bar, low brow and nearly vertical rear shell.
  profile = [
    (-21, 7, 63, 75, 79),
    (-8, -7, 103, 143, 89),
    (12, -16, 117, 155, 111),
    (43, -17, 127, 154, 128),
    (82, -12, 132, 147, 137),
    (117, -7, 135, 143, 139),
    (155, -6, 133, 141, 136),
    (187, -8, 123, 128, 129),
    (218, -15, 105, 99, 108),
    (245, -19, 69, 68, 75),
    (256, -21, 39, 38, 43),
    (260, -22, 4, 4, 4),
  ]

  def section(y, t, h=0):
    z, w, front, rear = curve(profile, y)
    return ((w + h) * sin(t), y, z - ((front if cos(t) >= 0 else rear) + h) * cos(t))

  def stripe(name, low, high, a, b, lift, color):
    skin(
      name,
      [[section(y, t, lift) for t in run(a, b, 60)] for y in run(low, high, 13)],
      m[color],
      hh,
      both=True,
    )

  molded(
    'CrashShell',
    [[section(y, t) for t in run(0, tau, 62)[:-1]] for y in run(-21, 260, 49)],
    m['carbon'],
    hh,
  )
  stripe('Undercut', -9, 6, 0, tau, 1.19, 'ice')
  stripe('VisorSeal', 72, 185, -1.48, 1.48, 2.21, 'grasp')
  stripe('Tint', 80, 176, -1.44, 1.44, 4.86, 'visor')
  stripe('Strip', 168, 192, -1.39, 1.39, 6.23, 'ink')
  stripe('BrowEdge', 189, 193, -1.44, 1.44, 6.54, 'flame')
  stripe('LowerBand', 19, 32, 0, tau, 2.12, 'mint')
  seam('LowerBead', [section(8, a, 1) for a in run(0, tau, 50)], 3.27, m['grasp'], hh)
  seam('TearTab', [section(79, a, 4.85) for a in run(-1.44, 1.44, 40)], 2.52, m['tray'], hh)
  print_on(
    'HelmetName',
    '+     ENDURANCE     +',
    lambda u, v: section(178 + v, -u * 0.0072, 7.63),
    11,
    m['ice'],
    hh,
    0.138,
    0.148,
    0.98,
  )
  for s, k in pair():
    can(
      'VisorBolt' + k,
      (s * 135, 127, -19),
      [(-9, 0.1), (-9, 21), (3, 19), (6, 13), (7, 0.1)],
      m['tray'],
      hh,
      0,
    )
    can(
      'VisorPin' + k, (s * 143, 127, -19), [(-3, 0.1), (-3, 9), (2, 9), (2, 0.1)], m['nut'], hh, 0
    )
    skin(
      'HelmetDart' + k,
      [
        [section(48 + 43 * t + v, s * (0.39 + t * 2.63), 2.18) for v in (-13, 12)]
        for t in run(0, 1, 33)
      ],
      m['ice'],
      hh,
      both=True,
    )
    seam(
      'Reflector' + k,
      [section(56 + 43 * t, s * (0.39 + t * 2.63), 3.52) for t in run(0, 1, 37)],
      3.54,
      m['flame'],
      hh,
    )
    skin(
      'HelmetCrown' + k,
      [
        [section(247 - 57 * t, s * (0.62 + t * 2.49 + v), 1.72) for v in (0, 0.28)]
        for t in run(0, 1, 37)
      ],
      m['coat'],
      hh,
      both=False,
      flip=s < 0,
    )
    for j in range(3):
      a = 0.11 * (j + 1)
      seam(
        'Breather' + k + str(j),
        [section(y, s * a, 2.8) for y in run(38, 59, 8)],
        4.15,
        m['void'],
        hh,
        9,
      )
  seam(
    'CommsCable',
    path([(-121, 69, 79), (-159, 18, 81), (-141, -61, 112), (-123, -105, 128)]),
    4.28,
    m['mg'],
    hh,
  )


def pilot(spec, cabin, m):
  m.update(
    suit=material('FireSuit', 0x9CA09F, 0.925),
    under=material('StretchPanel', 0x1A212A, 0.867),
    binding=material('GreenBinding', 0x219F82, 0.83),
    silver=material('Stitch', 0xD9DFD8, 0.764),
    belt=material('RaceWeb', 0x24252B, 0.814),
    visor=material('GoldShield', 0x4F3423, 0.154, 0.675),
  )
  eye = spec['cameras']['Eye']
  p = mount('Pilot', (0, -spec['ride'] - eye[1], -eye[2]), cabin)
  hip = mount('Hip', parent=p)
  base = mount('HeelBoard', (0, -spec['ride'] - eye[1], -eye[2]), cabin)
  suit(hip, m)
  belts(hip, m)
  legs(hip, base, m)
  head(hip, m)
  return p
