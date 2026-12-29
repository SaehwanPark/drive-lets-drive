"""Two friction faces with open ventilation and staggered cross-drillings."""

from math import cos, sin, tau

from kit import block, lathe, mesh, mount
from profiles import closed, mix, oval


def skin(drum, x0, x1, radius, s, tag, m):
  points, faces = [], []
  # Cut the holes in polar cells. Adjacent cells share all four straight
  # subdivisions on each edge, both on the inside and outside skin.
  grid = {}
  count = 17
  inner = radius - 0.057

  def corner(x, j, k):
    j %= 4 * count
    key = (x, j, k)
    if key not in grid:
      a = j * tau / (count * 4) + 0.121 * k / 12
      r = mix(inner, radius, k / 12)
      grid[key] = len(points)
      points.append((s * x, r * cos(a), r * sin(a)))
    return grid[key]

  def bridge(a, b):
    faces.extend((a[i - 1], a[i], b[i], b[i - 1]) for i in range(len(a)))

  for i in range(count):
    for band in range(3):
      h, k = 4 * i, 4 * band
      angle = (i + 0.5) * tau / count + 0.121 * (band + 0.5) / 3
      mid = mix(inner, radius, (band + 0.5) / 3)
      last = None
      for x in [x0, x1]:
        border = [corner(x, h + j, k) for j in range(4)]
        border += [corner(x, h + 4, k + j) for j in range(4)]
        border += [corner(x, h + 4 - j, k + 4) for j in range(4)]
        border += [corner(x, h, k + 4 - j) for j in range(4)]
        hole = []
        for j in border:
          _, y, z = points[j]
          dy = y - mid * cos(angle)
          dz = z - mid * sin(angle)
          length = (dy * dy + dz * dz) ** 0.5
          hole.append(len(points))
          points.append((s * x, y - dy * (1 - 0.0030 / length), z - dz * (1 - 0.0030 / length)))
        bridge(border, hole)
        if last:
          bridge(last, hole)
        last = hole
  for edge in (0, 12):
    bridge(*[[corner(x, i, edge) for i in range(count * 4)] for x in (x0, x1)])
  mesh('Drilled' + tag, points, faces, m['disc'], drum, closed=True)


def braking(steer, spin, s, label, m):
  front = label[0] == 'F'
  r = 0.17018 if front else 0.16256
  disc = mount('Disk' + label, parent=spin)
  caliper = mount('Clamp' + label, parent=steer)
  gap = 0.008 if front else 0.005
  for key, x in (('Out', 0.018 + gap), ('In', 0.012 - gap)):
    skin(disc, x - 0.003, x + 0.003, r, s, label + key, m)
  lathe(
    'Bell' + label,
    [
      (s * x, y)
      for x, y in [
        (-0.034, 0.044),
        (-0.007, 0.104),
        (0.021, r - 0.056),
        (0.024, r - 0.056),
        (0.028, 0.078),
        (0.05, 0.073),
        (0.057, 0.061),
        (0.057, 0.024),
        (0.037, 0.023),
        (-0.022, 0.034),
      ]
    ],
    m['iron'],
    disc,
  )
  lathe(
    'AxleEnd' + label,
    [
      (s * x, y)
      for x, y in [
        (-0.048, 0.009),
        (-0.043, 0.027),
        (-0.01, 0.039),
        (0.019, 0.027),
        (0.019, 0.002),
        (-0.046, 0.001),
      ]
    ],
    m['barrel'],
    disc,
    steps=20,
  )
  for j in range(31):
    a = tau * j / 31
    closed(
      'Cooling' + str(j) + label,
      [
        [
          (s * (0.015 + gap * u), d * cos(b) - 0.002 * v * sin(b), d * sin(b) + 0.002 * v * cos(b))
          for u, v in oval(8, 0.42)
        ]
        for d, b in [(r - 0.06, a), (r - 0.032, a + 0.048), (r - 0.001, a + 0.118)]
      ],
      m['iron'],
      disc,
    )
  # On the left, viewed square on, the front clamp trails the axle.
  direction = 1 if front else -1
  span = 0.108 if front else 0.069
  crown = 0.204 if front else 0.194
  bands = [
    (-1, 0.017, 0.013),
    (-0.88, 0.039, 0.026),
    (-0.58, 0.044, 0.035),
    (0.54, 0.044, 0.035),
    (0.84, 0.039, 0.029),
    (1, 0.016, 0.012),
  ]
  closed(
    'Lime' + label,
    [
      [
        (s * (0.009 + w * u), c * span, direction * (crown - 0.036 - 0.036 * c * c + d * v))
        for u, v in oval(24, 0.407)
      ]
      for c, w, d in bands
    ],
    m['acid'],
    caliper,
  )
  for j in (-1, 1):
    block(
      'Jaw' + str(j) + label,
      (s * 0.02, j * span * 0.62, direction * (r - 0.012)),
      (0.074, 0.027, 0.069),
      m['acid'],
      caliper,
      0.009,
      (-direction * j * 0.33, 0, 0),
    )
    lathe(
      'Bleed' + str(j) + label,
      [(s * x, d) for x, d in ((0.051, 0.004), (0.06, 0.004), (0.06, 0.002), (0.051, 0.002))],
      m['black'],
      caliper,
      center=(0, span * j * 0.69, direction * (r + 0.003)),
      steps=12,
    )
  for i in range(3 if front else 1):
    y = span * 0.51 * (i - 1) if front else 0
    lathe(
      'Piston' + str(i) + label,
      [
        (s * x, d)
        for x, d in [(0.048, 0.013), (0.052, 0.019), (0.056, 0.017), (0.056, 0.001), (0.05, 0.001)]
      ],
      m['acid'],
      caliper,
      center=(0, y, direction * (r - 0.012)),
      steps=22,
    )
  block(
    'CaliperBar' + label,
    (s * 0.055, 0, direction * (r - 0.008)),
    (0.005, 0.065, 0.008),
    m['black'],
    caliper,
    0.002,
  )
