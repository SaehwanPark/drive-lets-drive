"""Bumper stations and lamp carrier depths. All emitter origins lie inside the active glass."""

from kit import mesh, sheet, rail, block, lathe
from surface import steps, curve, mix, blend

half = 0.849
join = 1.69
base = {1: 0.168, -1: 0.126}
crest = {1: 0.891, -1: 0.710}
profile = {
  -1: curve(
    [
      (0.126, 2.158),
      (0.15, 2.175),
      (0.191, 2.17),
      (0.213, 2.147),
      (0.288, 2.135),
      (0.4, 2.141),
      (0.481, 2.163),
      (0.507, 2.157),
      (0.523, 2.134),
      (0.552, 2.114),
      (0.676, 2.078),
      (0.71, 2.04),
    ]
  ),
  1: curve(
    [
      (0.168, 2.106),
      (0.2, 2.148),
      (0.238, 2.144),
      (0.301, 2.145),
      (0.426, 2.175),
      (0.491, 2.16),
      (0.526, 2.138),
      (0.537, 2.091),
      (0.586, 2.104),
      (0.787, 2.089),
      (0.826, 2.1),
      (0.863, 2.081),
      (0.891, 2.022),
    ]
  ),
}


def zed(s, x, y, d=0):
  u = abs(x) / half
  return s * (profile[s](y)[0] - 0.075 * u * u - 0.036 * u**6 - 0.17 * u**20 + d)


def make(p, m, s, trim=None):
  h = crest[s]
  floor = base[s]

  def skin(name, a, b, a0, a1, n):
    sheet(
      name,
      [
        [(x, y, zed(s, x, y)) for x in steps(n, a, b)]
        for y in steps(max(4, round(146 * (a1 - a0))), a0, a1)
      ],
      m['coat'],
      p,
      flip=s < 0,
    )

  if s > 0:
    skin('DeckPanel', -half, half, floor, h, 144)
  else:
    skin('Chin', -half, half, floor, 0.207, 144)
    skin('Brow', -half, half, 0.452, h, 144)
    skin('PlateSide', -half, -0.361, 0.207, 0.452, 48)
    skin('OilSide', 0.393, half, 0.207, 0.452, 48)
    edge = [(-0.361, 0.207), (0.393, 0.207), (0.393, 0.452), (-0.361, 0.452)]
    for k, point in enumerate(edge):
      lip = [blend(point, edge[(k + 1) % 4], u) for u in steps(31)]
      sheet(
        'Channel' + str(k),
        [[(x, y, mix(zed(-1, x, y), -2.019, t)) for t in steps(6)] for x, y in lip],
        m['trim'],
        p,
        flip=True,
      )
  # turn both corners from the lips onto the front of the wheelhouse.
  for side, tag in [(-1, 'L'), (1, 'R')]:
    x = side * half
    sheet(
      'Return' + str(s) + tag,
      [[(x, y, mix(s * join, zed(s, x, y), u)) for y in steps(42, floor, h)] for u in steps(8)],
      m['coat'],
      p,
      flip=s != side,
    )

  def upper(x, t):
    y = h + 0.023 * t * (1 - (x / half) ** 2)
    return x, y, mix(zed(s, x, h), s * join, t)

  sheet(
    'Cap' + str(s),
    [[upper(x, t) for x in steps(110, -half, half)] for t in steps(15)],
    m['coat'],
    p,
    flip=s < 0,
  )

  def line(key, y, w, r, mat, d=0.003):
    rail(key, [(x, y, zed(s, x, y, d)) for x in steps(103, -w, w)], r, m[mat], p)

  def patch(key, lo, hi, left, right, mat, d, side=1):
    def mapuv(u, v):
      x = side * mix(mix(left[0], left[1], v), mix(right[0], right[1], v), u)
      y = mix(lo, hi, v)
      return (x, y, zed(s, x, y, d))

    c = mapuv(0.5, 0.5)
    points = []
    faces = []
    for r, v in enumerate(steps(8)):
      for k, u in enumerate(steps(26)):
        points.append(tuple(a - b for a, b in zip(mapuv(u, v), c)))
        if k and r:
          i = r * 27 + k
          f = (i - 28, i - 27, i, i - 1)
          faces.append(f if side == s else f[::-1])
    mesh(key, points, faces, m[mat], p, smooth=True, center=c)

  if s < 0:
    line('BonnetShut', 0.691, 0.753, 0.0034, 'seal')
    line('Airdam', 0.518, 0.818, 0.003, 'dark')
    block('Core', (0, 0.329, -2.014), (0.898, 0.302, 0.018), m['gasket'], p, 0.008)
    for i, y in enumerate(steps(15, 0.208, 0.45)):
      block('Cooler' + str(i), (0, y, -2.036), (0.819, 0.009, 0.028), m['trim'], p, 0.002)
      block('Edge' + str(i), (0, y + 0.003, -2.05), (0.819, 0.002, 0.003), m['foil'], p, 0.00065)
    for i, x in enumerate(steps(26, -0.355, 0.393)):
      block('Web' + str(i), (x, 0.333, -2.052), (0.002, 0.254, 0.002), m['dark'], p)
    patch('UpperRubber', 0.531, 0.681, (-0.285, -0.365), (0.285, 0.365), 'dark', 0.006)
    patch('UpperIntake', 0.551, 0.666, (-0.279, -0.342), (0.279, 0.342), 'gasket', 0.009)
    for i, y in enumerate(steps(4, 0.564, 0.655)):
      line('Grate' + str(i), y, 0.276, 0.0028, 'trim', 0.012)
    patch('OilCooler', 0.237, 0.422, (0.452, 0.421), (0.623, 0.626), 'gasket', 0.006)
    for i, y in enumerate(steps(6, 0.252, 0.403)):
      rail(
        'Oil' + str(i), [(x, y, zed(-1, x, y, 0.009)) for x in steps(10, 0.461, 0.617)], 0.003, m['dark'], p
      )
    block('PlatePlinth', (-0.492, 0.33, -2.117), (0.338, 0.186, 0.056), m['coat'], p, 0.017, (0, -0.099, 0))
    block('FrontPlate', (-0.492, 0.33, -2.149), (0.331, 0.165, 0.006), m['disc'], p, 0.002, (0, -0.099, 0))
    for side, t in [(-1, 'L'), (1, 'R')]:
      patch('Housing' + t, 0.534, 0.694, (0.343, 0.386), (0.836, 0.82), 'gasket', 0.006, side)
      patch('SideSlot' + t, 0.14, 0.184, (0.525, 0.543), (0.747, 0.765), 'dark', 0.004, side)
      if trim:
        trim.optic(p, m, side, t, patch)
      else:
        patch('Head_' + t, 0.547, 0.681, (0.361, 0.398), (0.699, 0.71), 'head', 0.013, side)
        patch('Signal_F' + t, 0.548, 0.681, (0.707, 0.718), (0.827, 0.813), 'signal', 0.013, side)
        for k, y in enumerate([0.57, 0.637, 0.667]):
          rail(
            'Prism' + str(k) + t,
            [(x * side, y, zed(-1, x, y, 0.016)) for x in steps(40, 0.403, 0.696)],
            0.0019,
            m['reflector'],
            p,
          )
      x = side * 0.723
      for label, pr, mat in [
        (
          'Nacelle',
          [(-0.031, 0.089), (-0.02, 0.076), (0.013, 0.082), (0.036, 0.123), (-0.013, 0.111)],
          'coat',
        ),
        ('Seal', [(-0.029, 0.089), (-0.026, 0.077), (-0.006, 0.075), (-0.01, 0.09)], 'seal'),
        ('Fog', [(-0.023, 0.001), (-0.016, 0.078), (0.013, 0.077), (0.015, 0.001)], 'reflector'),
      ]:
        lathe(label + t, pr, m[mat], p, axis=2, center=(x, 0.333, -2.069), steps=48)
  else:
    line('BackShut', 0.537, 0.837, 0.004, 'gasket')
    line('BootShut', 0.808, 0.656, 0.003, 'seal')
    patch('LowerMesh', 0.22, 0.254, (-0.548, -0.574), (0.548, 0.574), 'gasket', 0.004)
    patch('Shadow', 0.572, 0.791, (-0.373, -0.39), (0.373, 0.39), 'trim', 0.005)
    patch('Bowl', 0.578, 0.781, (-0.363, -0.379), (0.363, 0.379), 'coat', 0.009)
    block('Registration', (0, 0.671, 2.114), (0.33, 0.165, 0.009), m['disc'], p, 0.004)
    block('BootLatch', (0, 0.766, 2.105), (0.12, 0.021, 0.029), m['dark'], p, 0.008)
    for side, t in [(-1, 'L'), (1, 'R')]:
      patch('LampSeal' + t, 0.552, 0.842, (0.509, 0.386), (0.846, 0.714), 'seal', 0.006, side)
      patch('Bezel' + t, 0.561, 0.832, (0.513, 0.397), (0.844, 0.708), 'lacquer', 0.011, side)
      patch('Brake_' + t, 0.576, 0.704, (0.513, 0.463), (0.838, 0.819), 'stop', 0.017, side)
      patch('Signal_R' + t, 0.713, 0.828, (0.455, 0.405), (0.811, 0.705), 'signal', 0.018, side)
      patch('Backup' + t, 0.716, 0.765, (0.456, 0.443), (0.652, 0.582), 'reverse', 0.022, side)
      for i, y in enumerate([0.593, 0.617, 0.664, 0.686]):
        rail(
          'Step' + str(i) + t,
          [(side * x, y, zed(1, x, y, 0.021)) for x in steps(32, 0.519, 0.807)],
          0.0028,
          m['lacquer'],
          p,
        )
      rail(
        'Trunk' + t,
        [
          (side * x, y, zed(1, x, y, 0.008))
          for x, y in [(0.582, 0.54), (0.546, 0.554), (0.464, 0.711), (0.382, 0.842), (0.383, 0.876)]
        ],
        0.0036,
        m['gasket'],
        p,
      )
    lathe(
      'Muffler',
      [(-0.24, 0.046), (-0.24, 0.067), (0.046, 0.067), (0.073, 0.045)],
      m['dark'],
      p,
      axis=2,
      center=(-0.589, 0.173, 1.924),
    )
    lathe(
      'Tailpipe',
      [(-0.068, 0.041), (-0.068, 0.055), (0.114, 0.055), (0.12, 0.051), (0.113, 0.045), (0.061, 0.041)],
      m['foil'],
      p,
      axis=2,
      center=(-0.589, 0.176, 2.048),
    )
    lathe(
      'Soot',
      [(-0.039, 0.001), (-0.012, 0.04), (0.04, 0.045), (0.008, 0.001)],
      m['gasket'],
      p,
      axis=2,
      center=(-0.589, 0.176, 2.048),
    )
