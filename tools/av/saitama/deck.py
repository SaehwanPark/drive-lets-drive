"""High, abruptly cut deck with a recessed plate and tapered lens ends."""

from math import sin

from kit import block, mount, rail, sheet
from profiles import mix, oval, samples, smooth, stations
from stencil import Ink

from .flanks import BACK, belt, mid, side

sweep = stations(
  [
    (0.288, 0.214, -0.038),
    (0.345, 0.24, -0.022),
    (0.389, 0.269, -0.013),
    (0.408, 0.278, -0.009),
    (0.442, 0.301, -0.005),
    (0.564, 0.312, 0),
    (0.644, 0.295, 0),
    (0.697, 0.256, 0.002),
    (0.715, 0.245, 0.003),
    (0.733, 0.254, 0.005),
    (0.79, 0.266, 0.005),
    (0.918, 0.235, 0.014),
    (0.989, 0.222, 0.021),
    (1.038, 0.247, 0.024),
    (1.052, 0.241, 0.026),
  ]
)


def point(u, v, d=0):
  over, lift = sweep(v)
  curvature = max(0, 1 - 0.34 * u * u - 0.66 * abs(u) ** 7) ** 0.663
  return u * mid(BACK, v), v + lift * curvature, BACK + over * curvature + d


def crown(u, t):
  x, y, z = point(u, 1.052)
  end = 1.835 - 0.21 * u * u
  z = mix(z, end, t)
  edge = belt(1, min(BACK, z))
  x = mix(x, u * edge[0], smooth(t * 3))
  y = mix(y, 1.104 - 0.042 * u * u, t) + 0.007 * sin(t * 3.14159)
  return x, mix(y, edge[1], smooth((abs(u) - 0.83) / 0.17)), z


def lid(p, m):
  sheet(
    'BootLid', [[crown(u, v) for u in samples(-1, 1, 92)] for v in samples(0, 1, 35)], m['coat'], p
  )
  for s in [-1, 1]:
    path = [crown(s * (0.789 + 0.067 * t), t) for t in samples(1, 0, 20)]
    path.extend(point(s * 0.789, y) for y in samples(1.05, 0.715, 33))
    rail('BootSeam' + str(s), path, 0.0035, m['gasket'], p)
  rail('Tongue', [point(u, 0.715) for u in samples(-0.782, 0.782, 46)], 0.0049, m['gasket'], p)

  def layer(title, x, y, a, b, mat):
    sheet(title, [[point(u, v) for u in samples(x, y, 84)] for v in samples(a, b, 17)], m[mat], p)

  layer('UpperStamp', -1, 1, 0.918, 1.052, 'coat')
  layer('Valance', -1, 1, 0.696, 0.717, 'coat')
  for side_id, s in enumerate([-1, 1]):
    layer('Stamp' + str(side_id), *sorted([s * 0.464, s]), 0.717, 0.777, 'coat')

  def step(q, v):
    d = 0.073 * smooth((v - 0.718) / 0.056) * (1 - smooth((abs(q) - 0.417) / 0.047))
    return point(q, v, -d)

  sheet(
    'ChiselledLip',
    [[step(q, v) for q in samples(-0.464, 0.464, 56)] for v in samples(0.717, 0.777, 17)],
    m['coat'],
    p,
  )

  # Deep relief around the plate. A rolled lip separates paint from black gasket.
  def band(u, v):
    return point((2 * u - 1) * (0.368 - 0.052 * (2 * v - 1)), 0.777 + 0.141 * v, -0.064)

  sheet(
    'NumberBack',
    [[band(u, v) for u in samples(0, 1, 26)] for v in samples(0, 1, 14)],
    m['gasket'],
    p,
  )
  block('PlateCradle', (0, 0.834, 2.254), (0.503, 0.191, 0.036), m['shroud'], p, 0.014)
  block('Registration', (0, 0.834, 2.277), (0.36, 0.161, 0.008), m['reflector'], p, 0.0033)
  for idx, s in [('L', -1), ('R', 1)]:
    rows = []
    for v in samples(0, 1, 16):
      q = 0.464 - 0.101 * v
      h = 0.777 + 0.141 * v
      rows.append(
        [
          point(s * q, h),
          point(s * (q - 0.004), h, -0.009),
          point(s * (q - 0.032), h, -0.042),
          point(s * (q - 0.045), h, -0.073),
        ]
      )
    sheet('PlateRelief' + idx, rows, m['coat'], p, flip=s < 0)
  # Extend the leading and trailing lips into the opening.
  sheet(
    'FasciaRoll',
    [
      [point(u, 0.918, -d) for u in samples(-0.364, 0.364, 37)]
      for d in [0, 0.003, 0.009, 0.044, 0.076]
    ],
    m['coat'],
    p,
    flip=True,
  )
  for i, x in enumerate([-0.171, 0.171]):
    block('PermitLight' + str(i), (x, 0.919, 2.29), (0.074, 0.01, 0.019), m['reflector'], p, 0.0035)
  crest = mount('BootBadge', point(0, 0.985, 0.006), p)
  rail(
    'BootRoundel',
    [(0.051 * u, 0.039 * v, 0) for u, v in oval(34, 0.43) + [(1, 0)]],
    0.0042,
    m['lip'],
    crest,
  )
  c = Ink(0.004)
  c.text('C', 0, 0, 0.05, aspect=0.899, slope=0.133, weight=0.166)
  c.apply('CityMark', m['lip'], crest)
  # Independent letters follow the compound curvature of the trunk.
  for i, glyph in enumerate('CENTER CITY'):
    if glyph == ' ':
      continue
    x = 0.451 + i * 0.018
    o = mount('Letter' + str(i), point(x / 0.818, 0.956, 0.006), p)
    o.rotation_euler.z = 0.13 + 0.027 * i
    ink = Ink(0)
    ink.text(glyph, 0, 0, 0.0165, aspect=0.85, slope=0.22, weight=0.16)
    ink.apply('LetterChrome' + str(i), m['lip'], o)


def bumper(p, m):
  ys = [
    0.288,
    0.307,
    0.345,
    0.356,
    0.376,
    0.39,
    0.4,
    0.407,
    0.413,
    0.423,
    0.441,
    0.45,
    0.466,
    0.497,
    0.519,
    0.549,
    0.564,
    0.599,
    0.629,
    0.644,
    0.666,
    0.691,
    0.696,
  ]
  sheet('RearSkin', [[point(u, y) for u in samples(-1, 1, 126)] for y in ys], m['coat'], p)
  rail('ValanceShut', [point(u, 0.697) for u in samples(-1, 1, 94)], 0.0034, m['gasket'], p)
  for idx, s in [('L', -1), ('R', 1)]:
    for name, w, h, d, mat in [
      ('CatPocket', 0.147, 0.018, 0.001, 'black'),
      ('CatEye', 0.136, 0.012, 0.004, 'lacquer'),
    ]:
      sheet(
        name + idx,
        [
          [point(s * (0.542 + u * r * w), 0.365 + h * r * v, d) for u, v in oval(58, 0.473)]
          for r in (0.011, 0.76, 0.963, 1)
        ],
        m[mat],
        p,
        flip=s > 0,
        wrap=True,
      )


def lens(p, s, idx, m):
  name = 'Cavity' + idx
  q = mount(name, parent=p)

  def aperture(t, v, d=0):
    return point(s * mix(0.464 - 0.101 * v, 1, t), 0.777 + 0.141 * v, d)

  sheet(
    'Garnish' + idx,
    [[aperture(u, v, -0.017) for u in samples(0, 1, 32)] for v in samples(0, 1, 12)],
    m['lacquer'],
    q,
    flip=s < 0,
  )
  for j in range(2):
    rail(f'Bead{idx}{j}', [aperture(u, j) for u in samples(0, 1, 42)], 0.0026, m['gasket'], q)

  # Triangular side reflector meets the belt just ahead of the deck return.
  def wing(t, v, k):
    z = mix(1.87 + 0.175 * v, BACK, t)
    return side(s, z, 0.777 + 0.141 * v, k)

  sheet(
    'LensCorner' + idx,
    [[wing(t, v, 0.0034) for t in samples(0, 1, 16)] for v in samples(0, 1, 12)],
    m['lacquer'],
    q,
    flip=s > 0,
  )
  rail('GarnishTip' + idx, [wing(0, t, 0.005) for t in samples(0, 1, 13)], 0.0024, m['gasket'], q)

  def circle(label, u, r, mix_in, mat):
    base = point(s * u, 0.847, 0)

    def relative(x, y, d):
      x, y, z = point(s * (u + x / 0.844), 0.847 + y, d)
      return x - base[0], y - base[1], z - base[2]

    # Radius and offset through the annular fresnel shoulders.
    rows = [[relative(r * a * f, r * b * f, d) for a, b in oval(54)] for f, d in mix_in]
    disk = sheet(label + idx, rows, m[mat], q, flip=s > 0, wrap=True)
    disk.location = base[0], -base[2], base[1]

  clear = s > 0
  circle(
    'BackupRing',
    0.527,
    0.054,
    [(0.3, -0.01), (0.81, -0.006), (0.925, 0.002), (0.99, 0.001), (1, -0.007)],
    'foil',
  )
  circle(
    'Reverse_' if clear else 'WetLight',
    0.527,
    0.045,
    [(0.009, -0.002), (0.632, -0.001), (0.956, -0.003), (1, -0.005)],
    'reverse' if clear else 'lacquer',
  )
  for j in range(2):
    u = 0.689 + 0.175 * j
    circle(
      'TailSeat' + str(j),
      u,
      0.066,
      [(0.03, -0.008), (0.835, -0.011), (0.963, -0.002), (0.982, 0.001), (1, -0.004)],
      'run',
    )
    circle(
      'Brake_' if j else 'BrakeIn',
      u,
      0.058,
      [(0.012, -0.001), (0.518, -0.004), (0.907, -0.004), (1, -0.008)],
      'stop',
    )
    for k in range(3):
      r = 0.014 + 0.014 * k
      circle(f'Scatter{j}{k}', u, r, [(0.947, -0.005), (0.965, -0.002), (1, -0.001)], 'run')

  # Amber turn crescent behind an uncoloured outer cap.
  def prism(t, v, d):
    return point(s * mix(0.919 + 0.039 * (1 - v), 0.996, t), mix(0.802, 0.908, v), d)

  sheet(
    'CornerCap' + idx,
    [[prism(u, v, -0.002) for u in samples(0, 1, 17)] for v in samples(0, 1, 15)],
    m['dark'],
    q,
    flip=s < 0,
  )
  for j in range(11):
    rail(
      f'TurnRidge{idx}{j}',
      [prism(t, 0.05 + j * 0.091, 0.0048) for t in samples(0, 1, 15)],
      0.00137,
      m['cast'],
      q,
      steps=5,
    )
  circle(
    'Signal_R', 0.971, 0.016, [(0.031, 0.002), (0.559, 0.001), (0.883, 0.001), (1, 0.001)], 'signal'
  )
  for i in range(36):
    u = 0.596 + 0.009 * i
    rail(
      f'Fresnel{idx}{i}',
      [point(s * u, v, 0.002) for v in samples(0.787, 0.906, 9)],
      0.00079,
      m['ruby'],
      q,
      steps=6,
    )
  for j, (a, b, mat) in enumerate(
    [(0.001, 0.327, 'prism'), (0.327, 0.889, 'ruby'), (0.889, 1, 'ruby')]
  ):
    sheet(
      f'Wrap{idx}{j}',
      [
        [aperture(t, v, 0.0041 + 0.0036 * sin(v * 3.14159)) for t in samples(a, b, 30)]
        for v in samples(0, 1, 14)
      ],
      m[mat],
      q,
      flip=s < 0,
    )
  rail(
    'Split' + idx,
    [point(s * 0.789, v, 0.01) for v in samples(0.777, 0.918, 17)],
    0.003,
    m['gasket'],
    q,
  )


def build(waist, m):
  p = mount('Luggage', parent=waist)
  bumper(p, m)
  lid(p, m)
  for idx, s in [('L', -1), ('R', 1)]:
    lens(p, s, idx, m)
