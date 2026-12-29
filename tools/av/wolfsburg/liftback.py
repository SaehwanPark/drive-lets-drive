"""Tailgate and divided North American rear clusters, in ground coordinates."""

from kit import block, lathe, mount, rail, sheet
from profiles import closed, mix, oval, samples, smooth, stations

from .canopy import screen
from .pressing import TAIL, skin

skin_depth = stations(
  [
    (0.184, 2.076),
    (0.219, 2.119),
    (0.239, 2.137),
    (0.253, 2.143),
    (0.306, 2.155),
    (0.411, 2.177),
    (0.477, 2.18),
    (0.507, 2.168),
    (0.529, 2.125),
    (0.564, 2.114),
    (0.625, 2.108),
    (0.66, 2.108),
    (0.77, 2.133),
    (0.799, 2.141),
    (0.824, 2.137),
    (0.994, 2.102),
    (1.019, 2.098),
  ]
)


def htool(y):
  if y <= 0.744:
    return y
  if y <= 0.868:
    return 0.744 + (y - 0.744) * 0.091 / 0.124
  return 0.835 + (y - 0.868) * 0.112 / 0.139


def aft(s, u, y, delta=0):
  w = skin(1, TAIL, htool(y))[0]
  pocket = (
    (1 - smooth((u - 0.43 + 0.15 * smooth((y - 0.32) / 0.12)) / 0.158))
    * smooth((y - 0.231) / 0.044)
    * (1 - smooth((y - 0.417) / 0.053))
  )
  depth = skin_depth(y)[0]
  offset = mix(depth, 2.114, pocket) - TAIL
  bulge = mix(0.2 * u * u + 0.51 * u**5 + 0.29 * u**14, u * u, smooth((y - 0.908) / 0.099))
  return s * w * u, y, TAIL + offset * (1 - bulge) + delta


def skin_gate(s, key, p, m):
  us = samples(0, 1, 48)
  levels = [
    0.206,
    0.222,
    0.233,
    0.237,
    0.25,
    0.259,
    0.267,
    0.281,
    0.3,
    0.323,
    0.367,
    0.41,
    0.42,
    0.43,
    0.443,
    0.455,
    0.463,
    0.471,
    0.482,
    0.49,
    0.506,
    0.516,
    0.523,
    0.529,
    0.532,
    0.541,
    0.548,
    0.564,
    0.594,
    0.624,
    0.65,
    0.661,
    0.68,
    0.721,
    0.765,
    0.79,
    0.816,
    0.837,
    0.86,
    0.867,
    0.878,
    0.9,
    0.935,
    0.962,
    0.985,
    1.002,
  ]
  rows = [[aft(s, u, y) for u in us] for y in levels]
  rows.append([screen(s, u, 0, False) for u in us])
  sheet('Apron' + key, rows, m['coat'], p, flip=s < 0)
  rail('WindowSeal' + key, rows[-1], 0.007, m['gasket'], p)
  rail(
    'GateLow' + key,
    [aft(s, u, 0.52 + 0.016 * u**5, 0.001) for u in samples(0, 0.814, 24)],
    0.0037,
    m['seal'],
    p,
  )
  rail(
    'LiftEdge' + key,
    [
      aft(s, u, y, 0.002)
      for u, y in (
        (0.81, 0.526),
        (0.844, 0.535),
        (0.876, 0.557),
        (0.897, 0.603),
        (0.9, 0.66),
        (0.877, 0.74),
        (0.896, 0.815),
        (0.884, 0.909),
        (0.871, 0.987),
        (0.866, 1.006),
      )
    ],
    0.0034,
    m['gasket'],
    p,
  )
  rail(
    'LowerCut' + key,
    [aft(s, u, 0.237 + 0.003 * smooth((u - 0.4) / 0.22), 0.001) for u in us],
    0.004,
    m['seal'],
    p,
  )
  rail('BottomChamfer' + key, [aft(s, u, 0.22 + 0.01 * u, 0.002) for u in us], 0.006, m['gloss'], p)
  # Recessed diffuser. Leave four gaps around the separate tips.
  sheet(
    'Diffuser' + key,
    [
      [aft(s, u, y, shift) for u in us]
      for y, shift in (
        (0.146, -0.092),
        (0.166, -0.054),
        (0.189, -0.018),
        (0.202, 0.005),
        (0.222, 0.008),
        (0.237, 0.006),
      )
    ],
    m['gloss'],
    p,
    flip=s < 0,
  )
  for j, u in enumerate((0.146, 0.346, 0.491)):
    x, y, z = aft(s, u, 0.183)
    block(
      'GuideFin' + str(j) + key,
      (x, y, z - 0.137),
      (0.011, 0.065, 0.246),
      m['dark'],
      p,
      0.004,
      (-0.089, 0, 0),
    )
  # The lens in the bumper rolls under the corner.
  contour = [(1.743, 0.304), (1.79, 0.301), (1.94, 0.309), (1.998, 0.314)]
  for i, (dy, dx, mat) in enumerate([(0.015, 0.003, 'gasket'), (0.01, 0.006, 'reflectorRed')]):
    pts = [skin(s, z, h, dx) for z, h in contour]
    pts.extend([aft(s, u, y, dx) for u, y in ((0.982, 0.313), (0.938, 0.311), (0.89, 0.316))])
    closed(
      'Reflex' + str(i) + key,
      [
        [(x + s * v * 0.003, y + dy * k * w, z + v * 0.002) for v, w in oval(14, 0.56)]
        for (x, y, z), k in zip(pts, [0.16, 0.74, 1, 1, 1, 0.9, 0.22], strict=True)
      ],
      m[mat],
      p,
    )


def lens(s, key, p, m):
  # Coordinates along the rear wall and round the corner onto the quarter.
  def bulb(u, v, depth=0):
    if u <= 1:
      q = 0.588 + 0.412 * u + 0.069 * smooth(v) * max(0, 1 - u) ** 5
      low = 0.791 - 0.069 * u + 0.02 * (1 - smooth(u / 0.094))
      high = 0.911 + 0.014 * u - 0.076 * (1 - smooth(u / 0.186))
      return aft(s, q, mix(low, high, v), depth + 0.012)
    k = u - 1
    z = mix(TAIL, 1.604 + 0.179 * v, k)
    y = mix(0.722 - 0.003 * k, 0.925 - 0.025 * k, v)
    return skin(s, z, htool(y), 0.011 + depth)

  def strip(name, a, b, c, d, mat, depth, steps=16):
    sheet(
      name + key,
      [[bulb(u, v, depth) for u in samples(a, b, steps)] for v in samples(c, d, 7)],
      m[mat],
      p,
      flip=s < 0,
    )

  for j, (a, b) in enumerate(((0, 0.676), (0.689, 1), (1, 2))):
    tag = str(j) + key
    strip('Carrier' + str(j), a, b, 0, 1, 'lacquer', -0.007)
    strip('Refraction' + str(j), a, b, 0.072, 0.923, 'reflectorRed', -0.004)
    strip('Cover' + str(j), a, b, 0, 1, 'redcap', 0.011)
    for k, v in enumerate([0, 1]):
      rail(
        'Perimeter' + str(k) + tag,
        [bulb(u, v, 0.008) for u in samples(a, b, 24)],
        0.005,
        m['gasket'],
        p,
      )
    for k in range(1, 10):
      u = mix(a, b, k / 10)
      rail(
        f'Prism{k}' + tag,
        [bulb(u, v, -0.001) for v in samples(0.196, 0.864, 6)],
        0.00135,
        m['lacquer'],
        p,
        steps=5,
      )
  for j, u in enumerate((0, 0.675, 0.69, 1.998)):
    rail(
      'Separator' + str(j) + key,
      [bulb(u, v, 0.009) for v in samples(0, 1, 16)],
      0.005,
      m['gasket'],
      p,
    )
  strip('ReverseWindow', 0.185, 0.652, 0.065, 0.166, 'reverse', 0.01)
  strip('LowerMarker', 0.696, 0.996, 0.073, 0.165, 'run', 0.005)
  strip('CornerMarker', 1.012, 1.456, 0.075, 0.164, 'run', 0.005)
  for j, (a, b) in enumerate(((0.186, 0.62), (0.749, 0.989))):
    path = [
      (a, 0.799),
      (a + 0.02, 0.418),
      (a + 0.066, 0.343),
      (b - 0.067, 0.331),
      (b - 0.027, 0.369),
      (b, 0.777),
    ]
    for i, (thick, mat, d) in enumerate([(0.024, 'lacquer', -0.008), (0.016, 'run', 0.003)]):
      rail(f'Band{j}{i}' + key, [bulb(u, v, d) for u, v in path], thick, m[mat], p)
  strip('Garnet', 1, 1.42, 0.545, 0.829, 'run', 0.002)
  rail(
    'SideGuide' + key,
    [bulb(u, v, 0.005) for u, v in ((1, 0.324), (1.23, 0.339), (1.372, 0.377), (1.532, 0.791))],
    0.013,
    m['run'],
    p,
  )
  for name, a, b, bottom, top, mat in [
    ('Brake_', 0.305, 0.555, 0.463, 0.834, 'stop'),
    ('Signal_R', 0.733, 0.97, 0.191, 0.291, 'signal'),
  ]:
    x, y, z = bulb((a + b) / 2, (bottom + top) / 2, 0.004)
    pivot = mount('Bulb' + name + key, (x, y, z), p)
    sheet(
      name + key,
      [
        [(X - x, Y - y, Z - z) for X, Y, Z in [bulb(u, v, 0.005) for u in samples(a, b, 10)]]
        for v in samples(bottom, top, 5)
      ],
      m[mat],
      pivot,
      flip=s < 0,
    )
  strip('SideStop', 0.78, 0.975, 0.482, 0.84, 'stop', 0.005)
  strip('FlankStop', 1, 1.21, 0.462, 0.84, 'stop', 0.007)
  strip('SideMarker', 1.67, 1.97, 0.186, 0.87, 'reflectorRed', 0.004)


def hatch(coach, m):
  p = mount('AftStamp', parent=coach)
  for s, key in ((-1, 'L'), (1, 'R')):
    skin_gate(s, key, p, m)
    lens(s, key, p, m)
  block('Registration', (0, 0.348, 2.119), (0.31, 0.152, 0.009), m['ebony'], p, 0.004)
  block('Surround', (0, 0.348, 2.114), (0.337, 0.169, 0.01), m['gasket'], p, 0.004)
  for s, key in ((1, 'R'), (-1, 'L')):
    block(
      'TagLight' + key, (s * 0.098, 0.441, 2.136), (0.051, 0.012, 0.017), m['reflector'], p, 0.005
    )
  boss = mount('HatchLock', (0, 0.8, 2.14), p)
  lathe(
    'CameraPlate',
    [(-0.008, 0.002), (-0.01, 0.078), (0.006, 0.078), (0.018, 0.064), (0.021, 0.001)],
    m['gloss'],
    boss,
    2,
  )
  lathe(
    'Bezel',
    [(0.006, 0.076), (0.014, 0.073), (0.016, 0.067), (0.012, 0.062), (0.008, 0.066)],
    m['foil'],
    boss,
    2,
  )
  for k in (-1, 0, 1):
    block(
      'HatchSlash' + str(k),
      (k * 0.027, 0, 0.021),
      (0.011, 0.082 if not k else 0.056, 0.006),
      m['cut'],
      boss,
      0.002,
      (0, 0, -0.385),
    )
  for j in range(2):
    block(
      'ModelTag' + str(j),
      (-0.594 + 0.03 * j, 0.62, 2.081 + 0.005 * j),
      (0.013, 0.036, 0.013),
      m['foil'],
      p,
      0.004,
      (0, -0.36, -0.46),
    )
