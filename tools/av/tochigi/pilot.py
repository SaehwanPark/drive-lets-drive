"""Reclined occupant, clear brow and leather driving gloves."""

from math import cos, pi, sin, sqrt

from kit import block, local, material, mount, rail, sheet
from mathutils import Quaternion, Vector
from profiles import closed, mix, oval, samples, stations

from .steering import RAKE, REACH

SIDES = (('L', -1), ('R', 1))


def head(body, m):
  head = mount('Helmet', (0.344, 0.977, 0.065), body)
  profile = stations(
    [
      (-0.128, 0.062, 0.101, -0.027),
      (-0.109, 0.094, 0.134, -0.022),
      (-0.069, 0.113, 0.141, -0.01),
      (0.002, 0.119, 0.141, -0.001),
      (0.066, 0.112, 0.133, 0.007),
      (0.102, 0.086, 0.109, 0.009),
      (0.132, 0.052, 0.062, 0.013),
      (0.144, 0.013, 0.016, 0.015),
    ]
  )

  def contour(t, a, d=0):
    w, r, z = profile(t)
    return (w + d) * sin(a), t, z - (r + d) * cos(a)

  closed(
    'ShellPearl',
    [[contour(t, a) for a in samples(-pi, pi, 56)[:-1]] for t in samples(-0.127, 0.144, 36)],
    m['dove'],
    head,
  )
  for k, t in enumerate([-0.122, -0.111, 0.081]):
    rail(
      'HelmetLine' + str(k),
      [contour(t, a, 0.0006) for a in samples(-pi, pi, 54)],
      0.0043 if k == 0 else 0.0026,
      m['jacket'] if k != 1 else m['saffron'],
      head,
    )
  rows = []
  for t in samples(0, 1, 12):
    row = []
    for a in samples(-1.43, 1.43, 40):
      y = mix(-0.025, 0.074, t) + 0.009 * sin(a) ** 2 * (1 - 2 * t)
      row.append(contour(y, a, 0.006))
    rows.append(row)
  sheet('Visor', rows, m['visor'], head, flip=True)
  for j in [0, -1]:
    rail('VisorTrim' + str(j), rows[j], 0.004, m['seal'], head)
  for key, s in SIDES:
    block(
      'VisorBolt' + key, (s * 0.121, 0.027, -0.019), (0.012, 0.035, 0.037), m['iron'], head, 0.005
    )
    rail(
      'Breather' + key,
      [(s * 0.023, -0.076, -0.151), (s * 0.051, -0.069, -0.141), (s * 0.067, -0.061, -0.126)],
      0.006,
      m['soot'],
      head,
    )


def posture(parent, m):
  hip = mount('Hip', (0.344, 0.428, 0.056), parent)
  base = mount('Suit', (-0.344, -0.428, -0.056), hip)
  rows = []
  for h, z, w, r in [
    (0.341, 0.021, 0.113, 0.076),
    (0.372, 0.05, 0.171, 0.108),
    (0.423, 0.037, 0.167, 0.112),
    (0.488, 0.038, 0.143, 0.109),
    (0.531, 0.039, 0.133, 0.106),
    (0.641, 0.067, 0.155, 0.109),
    (0.747, 0.096, 0.176, 0.104),
    (0.802, 0.119, 0.201, 0.087),
    (0.837, 0.116, 0.153, 0.077),
    (0.854, 0.097, 0.084, 0.06),
    (0.896, 0.089, 0.048, 0.057),
  ]:
    rows.append([(0.344 + w * x, h, z + r * t) for x, t in oval(36, 0.718)])
  closed('Jacket', rows, m['jacket'], base)
  rail('Zip', [r[27] for r in rows[2:10]], 0.004, m['soot'], base)
  for key, s in SIDES:
    rail(
      'Harness' + key,
      [
        (0.344 + s * x, y, z)
        for x, y, z in [
          (0.112, 0.827, 0.217),
          (0.108, 0.845, 0.12),
          (0.106, 0.816, 0.052),
          (0.095, 0.733, 0.004),
          (0.067, 0.524, -0.058),
          (0.036, 0.434, -0.074),
        ]
      ],
      0.018,
      m['denim'],
      base,
    )
    rail(
      'Cording' + key,
      [
        (0.344 + s * x, y, z)
        for x, y, z in [(0.145, 0.814, 0.056), (0.134, 0.826, 0.056), (0.076, 0.851, 0.068)]
      ],
      0.004,
      m['saffron'],
      base,
    )
    leg = []
    for z, x, h, r, w in [
      (0.1, 0.067, 0.403, 0.045, 0.052),
      (0.02, 0.08, 0.408, 0.072, 0.071),
      (-0.15, 0.102, 0.427, 0.064, 0.064),
      (-0.254, 0.114, 0.442, 0.057, 0.06),
      (-0.322, 0.121, 0.448, 0.059, 0.052),
      (-0.347, 0.122, 0.448, 0.039, 0.041),
      (-0.357, 0.122, 0.443, 0.017, 0.027),
    ]:
      leg.append([(0.344 + s * x + u * w, h + v * r, z) for u, v in oval(24, 0.91)])
    closed('Thigh' + key, leg, m['jacket'], base)
    leg = []
    for t in samples(0, 1, 16):
      x = 0.344 + s * mix(0.12, 0.127, t)
      y = mix(0.445, 0.274, t)
      z = mix(-0.319, -0.531, t)
      r = 0.052 - 0.021 * t + 0.008 * sin(pi * t)
      leg.append([(x + u * r, y + v * r * 0.78, z - v * r * 0.63) for u, v in oval(26, 0.82)])
    closed('Shin' + key, leg, m['jacket'], base)
    block(
      'Shoe' + key,
      (0.344 + s * 0.126, 0.278, -0.553),
      (0.08, 0.076, 0.167),
      m['hide'],
      base,
      0.031,
      (0.427, 0, 0),
    )
  head(base, m)


def glove(pad, m, k, s):
  # Index and middle fingers curl behind the rim, the thumb returns on
  # the near side. The wrist anchor is at the elastic cuff.
  rows = []
  for z, x, y, w, h in [
    (-0.031, 0.025, 0.007, 0.011, 0.031),
    (-0.014, 0.03, 0.006, 0.017, 0.041),
    (0.003, 0.034, 0.007, 0.017, 0.042),
    (0.024, 0.031, 0.006, 0.024, 0.042),
    (0.044, 0.025, 0.001, 0.026, 0.041),
    (0.064, 0.019, -0.005, 0.023, 0.033),
    (0.08, 0.018, -0.009, 0.022, 0.029),
  ]:
    rows.append([(s * (x + u * w), y + v * h, z) for u, v in oval(26, 0.783)])
  closed('Palm' + k, rows, m['nappa'], pad)
  back = rows
  base = mount('Knuckles' + k, (s * 0.026, 0, -0.022), pad)
  for i in range(4):
    y = 0.035 - i * 0.019
    width = 0.0098 - 0.00048 * i
    finger = mount(f'Finger{k}{i}', (0, y, 0), base)
    rows = []
    for x, z, r in [
      (0.011, 0.018, 0.69),
      (0.005, 0.005, 1),
      (-0.004, -0.005, 1.02),
      (-0.022, -0.012, 0.941),
      (-0.034, -0.01, 0.86),
      (-0.044, -0.004, 0.817),
      (-0.049, 0.006, 0.799),
      (-0.048, 0.017, 0.72),
      (-0.044, 0.024, 0.45),
    ]:
      count = len(rows)
      dy = 0.0034 * sin(i + 0.27 * count)
      # Cross-section curves with the two distal phalanges.
      a = 1.45 - 0.394 * count
      rows.append(
        [
          (s * (x + u * width * r * sin(a)), dy + v * width * r, z - u * width * r * cos(a))
          for u, v in oval(16, 0.914)
        ]
      )
    closed(f'Bent{k}{i}', rows, m['nappa'], finger)
    rail(f'Piping{k}{i}', [r[4] for r in rows[:6]], 0.00083, m['line'], finger, steps=5)
    for j in (3, 6):
      rail(f'Flex{k}{i}_{j}', rows[j] + [rows[j][0]], 0.00071, m['welting'], finger, steps=5)
  thumb = []
  for x, y, z, w, a in [
    (0.034, 0.012, 0.033, 0.017, 0.91),
    (0.02, 0.022, 0.035, 0.017, 0.8),
    (0.004, 0.036, 0.027, 0.013, 0.721),
    (-0.009, 0.048, 0.022, 0.012, 0.56),
    (-0.017, 0.054, 0.014, 0.012, 0.237),
    (-0.02, 0.055, 0.004, 0.011, 0.029),
    (-0.021, 0.055, -0.005, 0.009, -0.118),
    (-0.021, 0.055, -0.011, 0.004, -0.137),
  ]:
    thumb.append([(s * (x + w * u * cos(a)), y + w * v, z - w * u * sin(a)) for u, v in oval(18)])
  closed('ThumbGlove' + k, thumb, m['nappa'], pad)
  rail('OuterSeam' + k, [r[4] for r in thumb], 0.00084, m['line'], pad, steps=6)
  for j in (1, 24):
    rail(f'PullSeam{k}{j}', [r[j] for r in back[1:-1]], 0.00091, m['soot'], pad, steps=6)
  for i in range(3):
    for h in range(3):
      x, y, z = back[i + 2][h - 1]
      block(
        f'Eyelet{k}{i}_{h}', (x + s * 0.0004, y, z), (0.002, 0.003, 0.003), m['soot'], pad, 0.00084
      )
  for j in (2, 6, 21):
    rail(f'GloveSeam{k}{j}', [r[j] for r in back], 0.00087, m['line'], pad, steps=5)
  band = mount('Cuff' + k, (s * 0.018, -0.01, 0.078), pad)
  for j, (z, d, w, mat) in enumerate(
    [
      (-0.018, 0.038, 0.034, 'nappa'),
      (-0.013, 0.004, 0.035, 'saffron'),
      (0.009, 0.005, 0.035, 'welting'),
    ]
  ):
    closed(
      f'CuffBand{k}{j}',
      [[(w * u, 0.036 * v, q) for u, v in oval(28, 0.868)] for q in [z, z + d]],
      m[mat],
      band,
    )
  block('TabGlove' + k, (s * 0.029, 0.003, 0), (0.018, 0.033, 0.031), m['soot'], band, 0.008)
  return band


def arm(root, m, k, s, spec, ref):
  pos = mount('Grip' + k, parent=root)
  a = 0.275
  pitch = Quaternion((1, 0, 0), RAKE)
  roll = Quaternion((0, -1, 0), s * a)
  pos.rotation_mode = 'QUATERNION'
  pos.rotation_quaternion = pitch @ roll
  pos.location = Vector(
    local((ref[0], ref[1] - spec['drop'], ref[2] - REACH))
  ) + pos.rotation_quaternion @ Vector(local((s * spec['rim'], 0, 0)))
  wrist = glove(pos, m, k, s)
  target = pos.location + pos.rotation_quaternion @ wrist.location
  origin = Vector(local((0.344 + s * 0.168, 0.786, 0.121)))
  a, b = 0.294, 0.254
  link = target - origin
  direction = link.normalized()
  pole = Vector(local((s * 0.268, -1, 0.206)))
  pole = (pole - direction * direction.dot(pole)).normalized()
  h = (link.length**2 + a * a - b * b) / (2 * link.length)
  elbow = origin + direction * h + pole * sqrt(a * a - h * h)
  for i, (name, start, end, span) in enumerate(
    [('Upper', origin, elbow, a), ('Lower', elbow, target, b)]
  ):
    joint = mount(name + k, parent=root)
    joint.location = start
    joint.rotation_mode = 'QUATERNION'
    joint.rotation_quaternion = Vector((0, -1, 0)).rotation_difference(end - start)
    joint['span'] = span
    rows = []
    for t in samples(-0.075, 1.048, 27):
      w = mix(0.054, 0.045, t) if not i else mix(0.045, 0.029, t)
      w += 0.009 * sin(pi * t) + 0.0021 * sin(34 * t) * sin(pi * t)
      rows.append([(w * u, w * v * 0.972, t * span) for u, v in oval(24)])
    closed('Sleeve' + name + k, rows, m['jacket'], joint)
    for j in (2, 5):
      rail(
        'Trim' + name + k + str(j),
        [row[j] for row in rows],
        0.002,
        m['saffron'] if j == 2 else m['denim'],
        joint,
        steps=6,
      )


def build(cabin, ref, spec, m):
  m.update(
    jacket=material('Midnight', 0x262835, 0.766),
    nappa=material('DrivingHide', 0x464342, 0.46, 0, 0x171513),
    denim=material('Webbing', 0x474552, 0.73),
    dove=material('Glacier', 0xD6D4C7, 0.255, 0.186),
    visor=material('VisorFilm', 0x151723, 0.147, 0.638),
    saffron=material('Saffron', 0xD68D21, 0.471),
  )
  root = mount('Pilot', tuple(-v for v in ref), cabin)
  posture(root, m)
  for k, s in SIDES:
    arm(root, m, k, s, spec, ref)
