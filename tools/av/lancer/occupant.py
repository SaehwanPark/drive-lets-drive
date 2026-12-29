"""A seated figure, with articulated sleeves working in the pilot frame."""

from math import cos, sin, sqrt, tau

from kit import block, lathe, local, material, mount, rail, sheet
from mathutils import Quaternion, Vector

from .section import SIDES, ring, section, steps


def helmet(parent, m):
  node = mount('Helmet', (0.348, 1.232, 0.216), parent)
  rows = []
  for h, w, r, off in [
    (-0.138, 0.061, 0.078, -0.046),
    (-0.121, 0.102, 0.124, -0.044),
    (-0.082, 0.122, 0.141, -0.031),
    (-0.05, 0.126, 0.14, -0.006),
    (0.019, 0.127, 0.144, 0.002),
    (0.063, 0.118, 0.137, 0.006),
    (0.098, 0.092, 0.111, 0.01),
    (0.125, 0.061, 0.074, 0.014),
    (0.134, 0.021, 0.024, 0.015),
  ]:
    rows.append([(w * cos(a), h, r * sin(a) + off) for a in steps(0, tau, 36)[:-1]])
  section('CrownShell', rows, m['pearl'], node, soft=True)
  glass = []
  for h, w, r, z in [
    (-0.059, 0.127, 0.164, -0.009),
    (-0.053, 0.129, 0.166, -0.009),
    (-0.026, 0.13, 0.161, -0.005),
    (0.026, 0.13, 0.161, -0.002),
    (0.055, 0.128, 0.155, 0.002),
  ]:
    glass.append([(w * sin(a), h, z - r * cos(a)) for a in steps(-1.392, 1.392, 38)])
  sheet('Smoke', glass, m['visor'], node, flip=True)
  for i in (0, 4):
    rail('Eyebrow' + str(i), glass[i], 0.004, m['seal'], node)
  rail('Gasket', rows[1] + rows[1][:1], 0.005, m['trim'], node)
  for k, s in SIDES:
    lathe(
      'Clip' + k,
      [
        (s * x, r)
        for x, r in [(0.125, 0.019), (0.132, 0.019), (0.133, 0.014), (0.131, 0.002), (0.117, 0.002)]
      ],
      m['trim'],
      node,
      center=(0, 0.006, -0.018),
      steps=28,
    )
    for j in range(3):
      block(
        'VentChin' + k + str(j),
        (s * 0.026, -0.09 - 0.009 * j, -0.171),
        (0.038, 0.005, 0.007),
        m['gasket'],
        node,
        0.002,
      )
  rail('Neck', [(0, -0.229, 0.023), (0, -0.085, 0.021)], 0.079, m['suit'], node, steps=20)


def torso(hip, m):
  root = mount('Posture', (-0.348, -0.54, -0.128), hip)
  seat = []
  for h, w, r, z in [
    (0.461, 0.111, 0.1, 0.128),
    (0.522, 0.145, 0.121, 0.151),
    (0.604, 0.138, 0.106, 0.173),
    (0.715, 0.129, 0.102, 0.183),
    (0.838, 0.157, 0.109, 0.19),
    (0.936, 0.183, 0.109, 0.186),
    (0.982, 0.174, 0.091, 0.192),
    (1.024, 0.114, 0.075, 0.205),
    (1.046, 0.08, 0.064, 0.213),
  ]:
    seat.append([(0.348 + w * cos(a), h, z + r * sin(a)) for a in steps(0, tau, 32)[:-1]])
  section('Jacket', seat, m['suit'], root, soft=True)
  rail(
    'Zipper',
    [
      (0.348, y, z)
      for y, z in [(0.548, 0.031), (0.642, 0.071), (0.773, 0.077), (0.912, 0.072), (1.01, 0.113)]
    ],
    0.005,
    m['accent'],
    root,
  )
  for key, s in SIDES:
    leg = mount('Leg' + key, (0.348 + s * 0.077, 0, 0), root)
    section(
      'Thigh' + key + 'Suit',
      [
        [(s * q + x, y + h, z) for x, h in ring(w, 0.071, 0.048, 6)]
        for z, q, y, w in [
          (0.163, 0, 0.533, 0.067),
          (0.016, 0, 0.548, 0.066),
          (-0.151, 0.011, 0.566, 0.073),
          (-0.241, 0.016, 0.577, 0.07),
          (-0.305, 0.021, 0.566, 0.052),
        ]
      ],
      m['suit'],
      leg,
      soft=True,
    )
    rail(
      'Shin' + key,
      [
        (s * 0.017, 0.564, -0.267),
        (s * 0.025, 0.525, -0.346),
        (s * 0.037, 0.414, -0.476),
        (s * 0.042, 0.368, -0.512),
      ],
      0.055,
      m['suit'],
      leg,
      steps=22,
    )
    block(
      'Heel' + key,
      (s * 0.036, 0.38, -0.535),
      (0.083, 0.081, 0.184),
      m['seal'],
      leg,
      0.034,
      (0.394, 0, 0),
    )
    block(
      'BootToe' + key,
      (s * 0.036, 0.411, -0.584),
      (0.092, 0.074, 0.114),
      m['seat'],
      leg,
      0.031,
      (0.493, 0, 0),
    )
  sheet(
    'Harness',
    [
      [(x + u, y - 0.76 * u, z) for u in (-0.024, 0.024)]
      for x, y, z in [
        (0.185, 0.516, 0.135),
        (0.233, 0.609, 0.055),
        (0.364, 0.817, 0.061),
        (0.472, 0.965, 0.088),
        (0.501, 1, 0.119),
        (0.557, 0.998, 0.265),
        (0.596, 0.956, 0.313),
      ]
    ],
    m['trim'],
    root,
    flip=True,
  )
  helmet(root, m)


def glove(node, m, key, s):
  rows = []
  for z, w, h, x in [
    (-0.012, 0.019, 0.041, 0.023),
    (0.003, 0.024, 0.046, 0.025),
    (0.022, 0.031, 0.051, 0.014),
    (0.04, 0.034, 0.047, 0.006),
    (0.058, 0.029, 0.035, 0.008),
    (0.076, 0.031, 0.029, 0.012),
  ]:
    rows.append([(s * (x + u), v - 0.008, z) for u, v in ring(w, h, 0.013, 5)])
  section('Glove' + key, rows, m['mitt'], node, soft=True)
  fold = mount('Knuckles' + key, (s * 0.029, 0, -0.002), node)
  for j in range(4):
    y = 0.029 - 0.0193 * j
    digit = mount('Digit' + key + str(j), (0, y, 0), fold)
    t = 1 if j < 3 else 0.85
    path = [
      (s * x * t, h, z * t)
      for x, h, z in [
        (0.007, 0, 0.016),
        (0.003, 0, -0.009),
        (-0.008, 0, -0.023),
        (-0.024, 0, -0.027),
        (-0.041, -0.003, -0.023),
        (-0.049, -0.005, -0.012),
      ]
    ]
    rail('Finger' + key + str(j), path, 0.0104 if j != 3 else 0.0093, m['mitt'], digit)
    block('Tip' + key + str(j), path[-1], (0.016, 0.016, 0.022), m['seat'], digit, 0.007)
    rail(
      'SeamGlove' + key + str(j),
      [(x + s * 0.002, h + 0.0078, z - 0.006) for x, h, z in path[1:4]],
      0.00145,
      m['accent'],
      digit,
      steps=6,
    )
  rail(
    'Thumb' + key,
    [
      (s * 0.014, -0.01, 0.036),
      (-s * 0.011, 0.006, 0.03),
      (-s * 0.026, 0.015, 0.018),
      (-s * 0.024, 0.032, 0.006),
      (-s * 0.019, 0.041, -0.001),
    ],
    0.013,
    m['mitt'],
    node,
    steps=14,
  )
  block('ThumbTip' + key, (-s * 0.019, 0.04, 0), (0.025, 0.024, 0.024), m['seat'], node, 0.01)
  rail(
    'Piping' + key,
    [
      (s * x, y, z)
      for x, y, z in [
        (0.032, 0.026, 0.019),
        (0.043, 0.023, 0.024),
        (0.041, 0.009, 0.036),
        (0.037, -0.018, 0.043),
        (0.032, -0.032, 0.041),
      ]
    ],
    0.0034,
    m['accent'],
    node,
  )
  block('Patch' + key, (s * 0.013, 0.004, 0.053), (0.046, 0.021, 0.006), m['suit'], node, 0.002)
  return mount('Cuff' + key, (s * 0.012, -0.014, 0.065), node)


def limb(root, m, r, key, s):
  # Pose at ten degrees above the wheel diameter. Runtime re-solves
  # the same two links, using the actual hand target on rim or shifter.
  a = 0.18
  pitch = Quaternion((1, 0, 0), -0.315)
  roll = Quaternion((0, -1, 0), s * a)
  center = Vector(local((0.348, 0.898, -0.227)))
  pad = mount('Grip' + key, parent=root)
  pad.location = center + pitch @ Vector(local((s * r * cos(a), r * sin(a), 0)))
  pad.rotation_mode = 'QUATERNION'
  pad.rotation_quaternion = pitch @ roll
  cuff = glove(pad, m, key, s)
  shoulder = Vector(local((0.348 + s * 0.18, 0.949, 0.165)))
  wrist = pad.location + pad.rotation_quaternion @ cuff.location
  path = wrist - shoulder
  unit = path.normalized()
  pole = Vector(local((s * 0.238, -1, 0.04)))
  pole = (pole - unit * unit.dot(pole)).normalized()
  lengths = (0.279, 0.247)
  mid = (path.length_squared + lengths[0] ** 2 - lengths[1] ** 2) / (2 * path.length)
  elbow = shoulder + unit * mid + pole * sqrt(lengths[0] ** 2 - mid**2)
  for j, (name, base, finish) in enumerate([('Upper', shoulder, elbow), ('Lower', elbow, wrist)]):
    bone = mount(name + key, parent=root)
    bone.location = base
    bone.rotation_mode = 'QUATERNION'
    bone.rotation_quaternion = Vector((0, -1, 0)).rotation_difference(finish - base)
    span = lengths[j]
    bone['span'] = span
    radii = (
      [
        (-0.115, 0.034),
        (-0.057, 0.057),
        (0.05, 0.061),
        (0.25, 0.061),
        (0.56, 0.053),
        (0.864, 0.047),
        (1, 0.046),
        (1.086, 0.033),
      ]
      if j == 0
      else [
        (-0.083, 0.036),
        (0.046, 0.052),
        (0.224, 0.051),
        (0.414, 0.048),
        (0.773, 0.04),
        (0.858, 0.041),
        (0.96, 0.034),
        (1.03, 0.029),
      ]
    )
    section(
      name + 'Sleeve' + key,
      [
        [(r * cos(v), r * 0.94 * sin(v), u * span) for v in steps(0, tau, 20)[:-1]]
        for u, r in radii
      ],
      m['suit'],
      bone,
      soft=True,
    )
    rail(
      'Seam' + name + key,
      [(s * 0.57 * r, 0.776 * r, u * span) for u, r in radii],
      0.0025,
      m['accent'],
      bone,
      steps=6,
    )
    if j:
      lathe(
        'CuffBand' + key,
        [
          (span * 0.755, 0.041),
          (span * 0.834, 0.044),
          (span * 0.88, 0.04),
          (span * 0.873, 0.031),
          (span * 0.746, 0.033),
        ],
        m['mitt'],
        bone,
        axis=2,
        steps=28,
      )


def build(cabin, ref, m, r):
  m.update(
    suit=material('Cordura', 0x253146, 0.766, 0.04, 0x0A0D14),
    mitt=material('DrivingGlove', 0x445775, 0.724, 0.012, 0x0E1421),
    accent=material('Backstitch', 0xD4DBDF, 0.64, 0.093, 0x222831),
    pearl=material('HelmetPearl', 0xC3C7CD, 0.24, 0.37),
    visor=material('Polycarbonate', 0x202D39, 0.068, 0.48),
  )
  root = mount('Pilot', tuple(-v for v in ref), cabin)
  hip = mount('Hip', (0.348, 0.54, 0.128), root)
  torso(hip, m)
  for k, s in SIDES:
    limb(root, m, r, k, s)
