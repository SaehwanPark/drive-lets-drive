"""Two seats integrated into the carbon tub.

Fixed backrest, padded wing, pass-through, ventilation inserts and belt.
The harness on the driver is routed over the suit in pilot.py.
"""

from flugplatz.form import billet, pair, print_on
from kit import material, mount
from meuspath.form import boxpath, curve, molded, run, seam, skin

# Height above the road, centre line, half span and return at the bolster.
BACK = [
  (171, 28, 176, 55),
  (244, 48, 202, 98),
  (328, 78, 207, 133),
  (462, 112, 193, 117),
  (563, 163, 208, 86),
  (644, 191, 224, 63),
  (696, 212, 227, 51),
  (749, 235, 211, 39),
  (801, 259, 175, 31),
  (844, 281, 136, 25),
  (926, 308, 104, 16),
  (974, 327, 93, 13),
  (992, 338, 75, 7),
  (1000, 345, 48, 3),
]


def pad(s, y, u, d=0):
  z, w, h = curve(BACK, y)
  a = abs(u)
  return s * (308 + w * u), y, z - h * (0.27 * a * a + 0.73 * a**5) + d


def area(s, y, x, d=0):
  return pad(s, y, x / curve(BACK, y)[1], d)


def insert(s, k, p, m):
  # Eight transverse pads below the two shoulder holes and two above.
  for i, (y, r) in enumerate(
    [
      (294, 54),
      (349, 66),
      (404, 75),
      (459, 84),
      (514, 91),
      (569, 99),
      (624, 108),
      (679, 111),
      (909, 69),
      (957, 57),
    ]
  ):
    tag = k + str(i)

    def loop(a, d, y=y, r=r):
      return [
        area(s, v, s * u, d + 1.61 * (u / r) ** 2) for u, v in boxpath(0, y, r + a, 14 + a, 13 + a)
      ]

    skin(
      'SeatRim' + tag,
      [loop(4, -2), loop(2, -6), loop(0, -7), loop(-1, -5)],
      m['velour'],
      p,
      wrap=True,
      both=True,
    )
    molded('VentPad' + tag, [loop(0, -1), loop(-1, -6), loop(-3, -7)], m['rib'], p)
    line = loop(5, -1.4)
    seam('Recess' + tag, [*line, line[0]], 0.84, m['cord'], p)

  def place(x, y):
    return area(s, 843 + y, -s * x, -3.5)

  print_on('SeatEmbroidery' + k, 'APEX', place, 21, m['thread'], p, 0.151, 0.179, 1.17)


def harness(s, k, p, m):
  for j, (a, b) in enumerate(((0, 714), (789, 1000))):
    lo = 171 if not a else a
    rows = [[pad(s, y, u) for u in run(-1, 1, 26)] for y in run(lo, b, 44 if not j else 24)]
    skin('SeatBack' + k + str(j), rows, m['hide'], p, flip=s > 0)
  for j, (a, b) in enumerate([(-1, -0.55), (-0.017, 0.017), (0.55, 1)]):
    skin(
      'Cheek' + k + str(j),
      [[pad(s, y, u) for u in run(a, b, 12)] for y in run(714, 789, 13)],
      m['hide'],
      p,
      flip=s > 0,
    )
  for i, sg in enumerate((-1, 1)):
    tag = k + str(i)

    def loop(d, z, sg=sg):
      return [
        pad(s, y, sg * (0.291 + u / 205), z) for u, y in boxpath(0, 751.5, 57 + d, 37.5 + d, 15 + d)
      ]

    skin(
      'SeatPortal' + tag,
      [loop(3, 1), loop(3, -6), loop(1, -9), loop(-6, -8), loop(-9, -4), loop(-9, 17)],
      m['mach'],
      p,
      both=True,
      wrap=True,
    )
    skin(
      'ShoulderTunnel' + tag,
      [loop(-9, 16), loop(-10, 53), loop(-12, 86)],
      m['tray'],
      p,
      both=True,
      wrap=True,
    )
  for j, edge in enumerate((1, -1)):
    skin(
      'SeatRoll' + k + str(j),
      [
        [
          pad(s, y, edge * u, d)
          for u, d in [(1, 0), (1.025, 6), (1.034, 11), (1.009, 31), (0.98, 46), (0.951, 64)]
        ]
        for y in run(180, 1000, 52)
      ],
      m['carbon'],
      p,
      both=True,
    )
    for i, u in enumerate([0.921, 0.948]):
      seam(
        'SeatSeam' + k + str(2 * j + i),
        [pad(s, y, edge * u, -1.7) for y in run(242, 990, 58)],
        1.11,
        m['thread'],
        p,
      )
  skin(
    'ShoulderCap' + k,
    [[pad(s, 1000, u, d) for u in run(-1, 1, 10)] for d in (0, 9, 55)],
    m['velour'],
    p,
    both=True,
  )


def base(s, k, p, m):
  def shape(z, t):
    h, r, w = curve(
      [
        (-521, 182, 13, 165),
        (-421, 225, 25, 185),
        (-313, 236, 51, 201),
        (-185, 212, 73, 205),
        (-47, 184, 83, 209),
        (95, 171, 117, 211),
        (156, 184, 152, 209),
      ],
      z,
    )
    return s * (308 + t * w), h + r * (0.117 * t * t + 0.883 * t**4), z

  for j, (a, b, mat) in enumerate([(-521, -297, 'hide'), (-297, 156, 'velour')]):
    row = []
    for z in run(a, b, 26):
      top = [shape(z, t) for t in run(-1, 1, 22)]
      x, y, _ = top[-1]
      q, r, _ = top[0]
      row.append(
        [
          *top,
          (x + s * 13, y - 19, z),
          (x + s * 11, 123, z),
          (q - s * 8, 123, z),
          (q - s * 9, r - 22, z),
        ]
      )
    molded('Thigh' + k + str(j), row, m[mat], p)
  for i, e in enumerate((-1, 1)):
    seam(
      'BaseSeam' + k + str(i),
      [(x, y + 1.7, z) for x, y, z in [shape(t, e * 0.674) for t in run(-519, 95, 38)]],
      1.44,
      m['thread'],
      p,
    )
    rows = []
    for y in run(181, 684, 39):
      x, _, z = pad(s, y, 0.994 * e)
      a = 0.89 if e < 0 else 1
      rows.append([(x + s * e * u * a, y, z + v) for u, v in boxpath(6, 0, 25, 42, 21, 26)])
    molded('Bolster' + k + str(i), rows, m['velour'], p)
  billet('Catch' + k, (s * 148, 294, 31), (43, 68, 43), m['rubber'], p, 8, (-0.38, 0, 0))
  billet('ReleaseBelt' + k, (s * 148, 326, 18), (34, 9, 26), m['accent'], p, 3, (-0.38, 0, 0))


def passenger(p, m):
  points = [
    (0, 559, 873, 211),
    (1, 547, 827, 168),
    (2, 519, 753, 124),
    (3, 509, 621, 73),
    (4, 494, 466, 0),
    (5, 488, 291, -8),
    (6, 511, 207, 54),
  ]
  rows = []
  for t in run(0, 6, 46):
    x, y, z = curve(points, t)
    rows.append([(x + u, y - 0.167 * u, z + 0.32 * u) for u in (-24, -22, -19, 0, 19, 22, 24)])
  skin('BeltR', rows, m['web'], p, both=True)
  for i, u in enumerate((0, -1)):
    seam('BeltEdgeR' + str(i), [row[u] for row in rows], 1.33, m['thread'], p)
  billet('TongueR', (508, 614, 65), (59, 14, 33), m['mach'], p, 4, (-0.361, -0.268, -0.214))
  billet('BuckleR', (504, 589, 48), (26, 45, 6), m['mach'], p, 2, (-0.31, -0.28, -0.146))


def seats(trim, m):
  m.update(
    hide=material('SeatLeather', 0x434750, 0.563),
    rib=material('PerforatedInsert', 0x1C1E24, 0.861),
    thread=material('SeatStitch', 0x32B3B4, 0.626),
    cord=material('TopStitch', 0x20212B, 0.728),
    web=material('AquaWeb', 0x414A51, 0.766),
  )
  row = mount('Buckets', parent=trim)
  for s, k in pair():
    chair = mount('Seat' + k, parent=row)
    harness(s, k, chair, m)
    base(s, k, chair, m)
    insert(s, k, chair, m)
  passenger(row, m)
