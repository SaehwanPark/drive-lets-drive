"""Composite cell, crash structure and isolation bulkheads in road coordinates."""

from math import pi, sin

from kit import lathe, material, mount
from meuspath.form import run, seam, skin, xyz

from .canopy import crown, wall
from .form import billet, pair, path, ribs


def survival(trim, m):
  cell = mount('Cell', parent=trim)
  m.update(
    pad=material('Viscoelastic', 0x212429, 0.88),
    flock=material('MotorFlock', 0x191E26, 0.953),
    weave=material('RaceCloth', 0x474C56, 0.872),
    cage=material('WeldedTube', 0x28374B, 0.296, 0.4),
    hot=material('MainCut', 0xD93317, 0.345, 0.15),
    lemon=material('Isolate', 0xFBC817, 0.398, 0.246),
    dial=material('YokeWhite', 0xCED7DE, 0.748, 0.054),
  )
  billet('Board', (0, 97, -261), (932, 34, 1450), m['sock'], cell, 11)
  billet('FrontWall', (0, 322, -976), (935, 419, 44), m['sock'], cell, 9)
  billet('HeelPlate', (-48, 117, -732), (424, 14, 464), m['hub'], cell, 4)
  for j in range(6):
    billet('GripStrip' + str(j), (-48, 126, -626 - j * 29), (316, 6, 7), m['rubber'], cell, 2)
  for s, k in pair():
    covers = []
    for p in run(0, 1, 34):
      x, y, z = wall(s, 0, p)
      covers.append(
        [
          (x, y, z),
          (x - 20 * s, y - 5, z),
          (x - 37 * s, y - 17, z),
          (x - 45 * s, y - 39, z),
          (x - 48 * s, 314, z),
          (s * 372, 161, z),
          (s * 359, 91, z),
        ]
      )
    skin('SideMat' + k, covers, m['carbon'], cell, both=True)
    seam('SillSeam' + k, [r[2] for r in covers], 3, m['mg'], cell)
    seam(
      'Cage' + k,
      path(
        [
          (s * 337, 147, -669),
          (s * 385, 384, -577),
          (s * 423, 548, -482),
          (s * 387, 709, -321),
          (s * 323, 823, -132),
          (s * 309, 863, 73),
          (s * 296, 836, 387),
          (s * 316, 607, 442),
          (s * 359, 390, 473),
          (s * 352, 133, 520),
        ]
      ),
      18.5,
      m['cage'],
      cell,
      16,
    )
    seam(
      'DoorBar' + k,
      [(s * 395, 458, -518), (s * 398, 434, -118), (s * 380, 391, 438)],
      18,
      m['cage'],
      cell,
      14,
    )
    seam('KneeBar' + k, [(s * 322, 169, -676), (s * 352, 483, 441)], 15.8, m['gloss'], cell, 14)
    seam('LegSeal' + k, [(s * 337, 154, -665), (s * 356, 254, -624)], 22, m['rubber'], cell, 14)
    for j, p in enumerate([0.238, 0.593, 0.811]):
      x, y, z = wall(s, 0, p)
      lathe(
        'SillLock' + k + str(j),
        [(-0.006, 0.008), (0.012, 0.01), (0.016, 0.009), (0.016, 0.002)],
        m['mg'],
        cell,
        1,
        xyz((x - s * 22, y - 14, z)),
        steps=8,
      )
    # End the aft wall exactly on the centre canopy split, including the
    # outboard shoulders. Side windows remain clear in both driving views.
    rear = []
    for a in run(0, 1, 28):
      x, y, z = crown(s, a, 1)
      rear.append(
        [
          (x, y, z),
          (x, y - 24, z + 7),
          (x, y - 88, z + 22),
          (s * 435 * a, 587, 485),
          (s * 459 * a, 352, 470),
          (s * 462 * a, 94, 459),
        ]
      )
    skin('BackMat' + k, rear, m['flock'], cell, both=True)
    skin(
      'Closeout' + k,
      [
        rear[-1],
        [wall(s, t, 1) for t in (1, 0.90, 0.64, 0)] + [(s * 463, 312, 526), (s * 423, 85, 513)],
      ],
      m['sock'],
      cell,
      both=True,
    )
    seam(
      'Diagonal' + k,
      [(s * 297, 821, 367), (s * 43, 477, 425), (s * -273, 151, 434)],
      18,
      m['cage'],
      cell,
      16,
    )
    billet('HarnessPost' + k, (s * 213, 433, 396), (116, 140, 75), m['floor'], cell, 11)
  for j, (y, z) in enumerate([(712, 357), (522, 398), (468, -716)]):
    seam('CrossTube' + str(j), [(-339, y, z), (339, y, z)], 18, m['cage'], cell, 16)
  seam(
    'RoofHoop',
    [
      (x, y - 36, z - 29)
      for x, y, z in [crown(-1, a, 1) for a in run(0.903, 0, 16)]
      + [crown(1, a, 1) for a in run(0.055, 0.903, 16)]
    ],
    17.5,
    m['cage'],
    cell,
    16,
  )
  for s, k in pair():
    skin(
      'KickPanel' + k,
      [
        [(s * 460, 513, -974), (s * 415, 365, -974), (s * 346, 105, -974)],
        [(s * 432, 551, -706), (s * 421, 372, -706), (s * 326, 110, -706)],
        [(s * 449, 554, -501), (s * 432, 321, -501), (s * 366, 111, -501)],
      ],
      m['floor'],
      cell,
      both=True,
    )
    seam(
      'KneeBrace' + k,
      [(s * 413, 532, -489), (s * 338, 472, -718), (s * 248, 169, -954)],
      16,
      m['cage'],
      cell,
      14,
    )
  bucket(cell, m)
  pedals(cell, m)


def bucket(cell, m):
  tub = mount('Shell', (-0.048, 0, 0), cell)
  # Behind the shoulder blades the bolsters flare out to support
  # a reclined upper body. The head pads are separate replaceable inserts.
  rail = [
    (-355, 201, 188, 87, 14, 44),
    (-277, 165, 192, 137, 9, 66),
    (-130, 136, 202, 150, -7, 98),
    (26, 159, 210, 151, -39, 103),
    (102, 216, 204, 148, -89, 93),
    (166, 341, 186, 132, -112, 62),
    (215, 450, 209, 138, -108, 41),
    (256, 543, 254, 137, -143, 41),
    (275, 616, 254, 119, -122, 33),
    (300, 670, 196, 131, -72, 18),
    (321, 751, 187, 127, -48, 17),
    (343, 846, 178, 142, -40, 9),
    (339, 906, 159, 122, -39, 8),
  ]
  rows = []
  lining = []
  for z, y, w, c, dz, dy in path(rail, 6):
    side = []
    for u, a in [
      (0, 0),
      (0.55, 0.043),
      (0.91, 0.117),
      (1, 0.248),
      (1.1, 0.614),
      (1.3, 0.962),
      (1.43, 1),
    ]:
      x = c * min(1, u) + (w - c) * max(0, u - 1) / 0.43
      side.append((x, y + a * dy, z + a * dz))
    rows.append([(-x, h, v) for x, h, v in side[:0:-1]] + side)
    offset = 15 + 7 * sin((y - 134) * pi / 717)
    lining.append(
      [
        (x * 0.954, h + offset * min(1, dy / 52), v + offset * max(-1, dz / 68))
        for x, h, v in rows[-1]
      ]
    )
  skin('Bucket', rows, m['carbon'], tub, both=True)
  skin('ImpactPad', lining, m['pad'], tub, both=True)
  for j, side in enumerate((0, -1)):
    skin(
      'Welt' + str(j),
      [[r[side], q[side]] for r, q in zip(rows, lining)],
      m['carbon'],
      tub,
      both=True,
    )
    seam('Piping' + str(j), [r[side] for r in lining], 5, m['weave'], tub)
    skin('ReturnSeat' + str(j), [rows[side], lining[side]], m['sock'], tub, both=True)
  for j, (a, b) in enumerate([(0, 12), (13, 24), (25, 37), (38, 46), (47, 54), (55, 72)]):
    pad = []
    for q in range(a, b + 1):
      t = (q - a) / (b - a)
      x, h, z = lining[q][10]
      y, w = lining[q][6][1:]
      lift = 31 + 11 * sin(t * pi)
      f = min(1, max(0, (q - 19) / 11))
      pad.append(
        [
          (
            u * x,
            y + (h - y) * u * u + lift * (1 - f) ** 0.5 * (1 - 0.27 * u**4),
            w + (z - w) * u * u - lift * f * (1 - 0.27 * u**4),
          )
          for u in run(-1, 1, 16)
        ]
      )
    skin('Foam' + str(j), pad, m['weave'], tub, both=True)
  for s, k in pair():
    contour = [
      (246, 657),
      (332, 684),
      (349, 842),
      (280, 866),
      (87, 824),
      (53, 792),
      (46, 739),
      (77, 698),
    ]
    ribs('Halo' + k, s, contour, [173, 211], m['carbon'], tub, 12)
    ribs(
      'Restraint' + k,
      s,
      [(z + 6, y * 0.89 + 82) for z, y in contour],
      [151, 181],
      m['pad'],
      tub,
      10,
    )
    seam(
      'HaloEdge' + k,
      [(s * 213, y, z) for z, y in [*contour, contour[0]]],
      3.6,
      m['graphite'],
      tub,
      10,
    )
    for j, z in enumerate([-205, -7]):
      billet('SeatFoot' + k + str(j), (s * 175, 139, z), (47, 59, 104), m['mg'], tub, 6)
      high = 226 if j == 0 else 242
      ribs(
        'FootBrace' + k + str(j),
        s,
        [(z - 44, 154), (z + 42, 154), (z + 35, high - 9), (z, high), (z - 35, high - 4)],
        [155, 169],
        m['hub'],
        tub,
        4,
      )
      lathe(
        'FloorNut' + k + str(j),
        [(-0.009, 0.007), (0.001, 0.01), (0.008, 0.008), (0.009, 0.002)],
        m['hub'],
        tub,
        1,
        xyz((s * 188, 169, z)),
        steps=6,
      )


def pedals(cell, m):
  for i, (name, x, size) in enumerate([('ServicePedal', -146, 85), ('AcceleratorPedal', 44, 68)]):
    p = mount(name, xyz((x, 142, -841)), cell)
    p.rotation_euler.x = 0.108
    billet('Pedestal' + str(i), (x, 138, -846), (87, 39, 117), m['hub'], cell, 6)
    seam('Lever' + str(i), [(0, -3, 0), (0, 82, -40), (0, 131, -41)], 12, m['mg'], p, 10)
    billet('Sole' + str(i), (0, 111, -14), (size, 139, 17), m['mg'], p, 6)
    for j in range(7):
      billet(
        'Tread' + str(i) + str(j), (0, 54 + 19 * j, -4), (size - 12, 8, 4), m['rubber'], p, 1.45
      )
