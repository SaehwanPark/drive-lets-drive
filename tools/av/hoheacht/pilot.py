"""Anonymous, fully enclosed driver. Belt webbing threads both real seat slots."""

from math import cos, pi, sin, tau

from kit import material, mount
from meuspath.form import boxpath, curve, molded, run, seam, skin, xyz

from .cell import pad
from .chrono import barrel
from .surface import sides


def suit(p, m):
  spine = [
    (348, 111, 92, 109),
    (390, 133, 127, 70),
    (463, 147, 131, 64),
    (519, 136, 139, 82),
    (630, 140, 148, 88),
    (727, 158, 163, 92),
    (796, 177, 177, 90),
    (845, 170, 187, 80),
    (872, 134, 191, 68),
    (894, 94, 195, 63),
    (909, 77, 193, 52),
  ]
  rows = []
  for y in run(348, 909, 31):
    a, z, b = curve(spine, y)
    rows.append([(x, y, t) for x, t in boxpath(0, z, a, b, a * 0.74, b * 0.71, 8)])
  molded('Suit', rows, m['suit'], p)
  for i, s in enumerate((-1, 1)):

    def line(y, d=s):
      _, z, b = curve(spine, y)
      return 5 * d, y, z - b

    seam('Zip' + str(i), [line(y) for y in run(430, 865, 25)], 2, m['piping'], p)
  molded(
    'Collar',
    [
      [(x, y, q) for x, q in boxpath(0, z, a, b, 65, 58, 7)]
      for y, z, a, b in (
        (857, 204, 84, 68),
        (889, 189, 87, 73),
        (934, 192, 80, 69),
        (967, 213, 63, 57),
      )
    ],
    m['suit'],
    p,
  )
  for s, k in sides():
    rows = []
    for z in run(-327, 161, 26):
      x, y, r, h = curve(
        [
          (-327, 117, 437, 43, 44),
          (-304, 116, 441, 53, 58),
          (-237, 98, 452, 61, 63),
          (-141, 83, 433, 71, 71),
          (-63, 74, 421, 77, 68),
          (55, 72, 415, 82, 73),
          (161, 68, 423, 72, 61),
        ],
        z,
      )
      rows.append([(u, v, z) for u, v in boxpath(s * x, y, r, h, 44, 46, 6)])
    molded('ThighSuit' + k, rows, m['suit'], p)
    seam('ThighZip' + k, [row[0 if s > 0 else len(row) // 2] for row in rows], 2.37, m['piping'], p)
    leg = []
    for x, y, z, w, h in (
      (109, 464, -266, 55, 63),
      (113, 436, -291, 56, 58),
      (121, 377, -322, 52, 46),
      (122, 311, -359, 43, 44),
      (123, 228, -389, 33, 34),
    ):
      leg.append([(u, y, v) for u, v in boxpath(s * x, z, w, h, 32, 31)])
    molded('Shin' + k, leg, m['suit'], p)
    pad('DrivingBoot' + k, s * 124, 268, -403, 91, 172, 77, 35, m['rubber'], p, (-0.299, 0, 0))


def belts(p, m):
  # Locate the rear anchors relative to the shoulder slot at x +/-101, y 894.
  # The waist buckle closes above the zip and below the lap.
  for s, k in sides():
    shoulder = [
      (101, 830, 569),
      (101, 849, 545),
      (101, 886, 383),
      (101, 894, 323),
      (103, 897, 269),
      (111, 897, 207),
      (119, 891, 153),
      (121, 857, 109),
      (119, 815, 85),
      (103, 748, 70),
      (91, 693, 61),
      (81, 641, 51),
      (69, 551, 48),
      (49, 495, 39),
      (23, 458, 30),
    ]
    rows = []
    for i, (x, y, z) in enumerate(shoulder):
      tilt = pi * 0.5 * min(1, max(0, (i - 4) / 4))
      rows.append(
        [(s * (x + u), y + d * cos(tilt), z + d * sin(tilt)) for u, d in boxpath(0, 0, 29, 2.6, 2)]
      )
    molded('Harness' + k, rows, m['belt'], p)
    for n in (0, 10):
      seam('HarnessLine' + k + str(n), [r[n] for r in rows], 1.38, m['tape'], p)
    pad('Slider' + k, s * 107, 750, 70, 66, 52, 9, 3.8, m['gun'], p, (0.18, 0, -s * 0.142))
    pad('ShoulderLock' + k, s * 107, 750, 63, 57, 26, 6, 2.71, m['belt'], p, (0.18, 0, -s * 0.142))
    lap = [(179, 346, 135), (161, 435, 115), (134, 467, 77), (74, 466, 40), (22, 450, 27)]
    molded(
      'Waist' + k,
      [[(s * x, y + u, z + v) for u, v in boxpath(0, 0, 24, 3, 2)] for x, y, z in lap],
      m['belt'],
      p,
    )
    molded(
      'SubmarineStrap' + k,
      [
        [(s * x + u, y, z + d) for u, d in boxpath(0, 0, 14, 2.4, 1)]
        for x, y, z in ((16, 349, -60), (14, 411, -52), (14, 439, 6), (11, 449, 22))
      ],
      m['belt'],
      p,
    )
  lock = mount('HarnessBuckle', xyz((0, 451, 14)), p)
  lock.rotation_euler.z = pi
  barrel(
    'TwistLock', 0, 0, [(-11, 0.4), (-11, 38), (6, 38), (10, 33), (11, 0.4)], m['gun'], lock, 36
  )
  pad('Release', 0, 0, 11, 51, 13, 15, 6, m['belt'], lock, (0, 0, -0.33))


# y, half width, fore and aft radii of the shell relative to the neck
CASQUE = [
  (-136, 46, -84, 41),
  (-123, 88, -157, 72),
  (-104, 103, -169, 92),
  (-72, 114, -166, 119),
  (-43, 118, -158, 127),
  (17, 122, -152, 135),
  (63, 119, -140, 129),
  (94, 109, -117, 110),
  (126, 81, -88, 76),
  (141, 49, -51, 47),
  (148, 12, -13, 12),
]


def helmet(p, m):
  head = mount('Helmet', xyz((0, 1061, 189)), p)

  def point(t, y, d=0):
    a, f, r = curve(CASQUE, y)
    return (a + d) * sin(t), y, (r + f) * 0.5 - ((r - f) * 0.5 + d) * cos(t)

  molded(
    'CrashShell',
    [[point(t, y) for t in run(0, tau, 56)[:-1]] for y in run(-132, 148, 36)],
    m['pearl'],
    head,
  )

  def strip(name, lo, hi, mat, d, phi=pi):
    # Toward each ear the side band climbs up behind the shield hinge.
    skin(
      name,
      [[point(t, y + 17 * (1 - cos(t)), d) for t in run(-phi, phi, 54)] for y in run(lo, hi, 6)],
      mat,
      head,
      flip=True,
    )

  strip('ChinGraphic', -111, -77, m['belt'], 1.1)
  strip('ChinPin', -73, -69, m['pearl'], 1.41)
  strip('ChinBand', -67, -48, m['sapphire'], 1.21)
  strip('HelmetBand', 68, 90, m['suit'], 1.4)
  strip('BandKeyline', 87, 92, m['thread'], 2.21)

  def visor(t, u):
    q = cos(t)
    return point(t, -21 - 14 * q + (53 + 40 * q) * u, 5.6 + 4 * (1 - (2 * u - 1) ** 2) + 4 * q * q)

  glass = [[visor(t, u) for t in run(-1.59, 1.59, 51)] for u in run(0, 1, 11)]
  skin('Shield', glass, m['shield'], head, flip=True)
  for i in (0, -1):
    seam('SealShield' + str(i), glass[i], 3.74, m['gun'], head)
  for s, k in sides():
    hinge = mount('ShieldPin' + k, xyz((s * 120, 4, -7)), head)
    hinge.rotation_euler.z = s * pi / 2
    barrel(
      'ShieldCatch' + k,
      0,
      0,
      [(-4, 0.2), (-4, 17), (13, 16), (15, 12), (15, 0.16)],
      m['gun'],
      hinge,
      24,
    )
    barrel(
      'ShieldScrew' + k,
      0,
      0,
      [(14, 0.12), (14, 7), (16, 7), (17, 6), (17, 0.13)],
      m['cnc'],
      hinge,
      19,
    )
    seam(
      'Jaw' + k,
      [point(s * t, -113 + 27 * t, 3.1) for t in run(0.1, 1.48, 17)],
      3.45,
      m['gun'],
      head,
    )
    for i in range(4):
      a = s * (0.139 + i * 0.067)
      seam(
        'Snorkel' + k + str(i), [point(a, -103, 1.28), point(a, -86, 2.53)], 2.45, m['deep'], head
      )
    seam(
      'OutletSeal' + k,
      [point(s * (0.53 + y * 0.00037), y, 1.42) for y in run(79, 126, 14)],
      4.71,
      m['gun'],
      head,
    )
  pad('Breather', 0, -57, -162, 51, 24, 13, 5.1, m['face'], head, (0.17, 0, 0))
  for i in range(5):
    pad('Slot' + str(i), 8 * i - 16, -57, -168, 4, 15, 6, 1.83, m['deep'], head, (0.17, 0, 0.23))
  # Rear radio hose meets the collar below the seat opening.
  seam(
    'Feed',
    [(94, -64, 56), (94, -99, 83), (92, -146, 64), (98, -178, 37), (130, -192, 3), (125, -212, -3)],
    7.4,
    m['rubber'],
    head,
    10,
  )


def driver(cabin, offset, m):
  from .gloves import arms

  m.update(
    suit=material('Nomex', 0x252C37, 0.891, 0.012),
    stripe=material('Yoke', 0xD2D0C9, 0.807, 0.02),
    piping=material('Zip', 0x828381, 0.635, 0.083),
    tape=material('Bind', 0x730E1B, 0.736),
    pearl=material('HelmetLacquer', 0xDDDCD5, 0.217, 0.392),
    sapphire=material('HelmetAccent', 0x29446F, 0.263, 0.517),
    shield=material('SmokeShield', 0x1C2533, 0.133, 0.594),
    palm=material('Palms', 0x35383F, 0.925, 0.04),
    glove=material('Fireproof', 0x171C25, 0.769, 0.032),
    flash=material('GloveInsert', 0xE05922, 0.65, 0.086),
  )
  rig = mount('Pilot', (0, offset[1], offset[2]), cabin)
  hip = mount('Hip', parent=rig)
  suit(hip, m)
  belts(hip, m)
  helmet(hip, m)
  arms(rig, cabin, m)
