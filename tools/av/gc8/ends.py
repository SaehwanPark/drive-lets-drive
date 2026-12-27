"""Moulded end caps. Depth is measured along the bumper, even at a lamp return."""

from mathutils import Matrix, Vector
from kit import sheet, rail, block, lathe, local
from surface import steps, curve, mix

profiles = {
  -1: curve(
    [
      (0.134, 2.151),
      (0.156, 2.175),
      (0.19, 2.171),
      (0.214, 2.153),
      (0.285, 2.135),
      (0.433, 2.137),
      (0.481, 2.159),
      (0.511, 2.154),
      (0.528, 2.138),
      (0.541, 2.116),
      (0.681, 2.081),
      (0.72, 2.039),
    ]
  ),
  1: curve(
    [
      (0.18, 2.032),
      (0.237, 2.116),
      (0.381, 2.165),
      (0.51, 2.175),
      (0.551, 2.164),
      (0.573, 2.139),
      (0.581, 2.126),
      (0.62, 2.131),
      (0.811, 2.107),
      (0.868, 2.078),
      (0.905, 2.018),
    ]
  ),
}
shoulder = {-1: 0.720, 1: 0.905}
floor = {-1: 0.134, 1: 0.18}
join = 1.71
width = 0.814


def nose(s, x, y, gap=0):
  a = x / width
  return s * (profiles[s](y)[0] - 0.045 * a * a - 0.146 * a**8 + gap)


def cap(p, m, s, trim=None):
  name = 'Valance' if s < 0 else 'Skirt'
  u = steps(124, -width, width)
  levels = steps(96, floor[s], shoulder[s])
  sheet(
    name,
    [
      [(x, y, trim.valance(x, y, nose(s, x, y)) if s > 0 and trim else nose(s, x, y)) for x in u]
      for y in levels
    ],
    m['coat'],
    p,
    flip=s < 0,
  )
  for hand in (-1, 1):

    def side(y, t):
      return hand * (width + 0.018 * (2 * t - t * t)), y, mix(nose(s, width, y), join * s, t)

    sheet(
      name + 'Return' + str(hand),
      [[side(y, t) for y in levels] for t in steps(15)],
      m['coat'],
      p,
      flip=s * hand > 0,
    )

  def top(v, t):
    h = shoulder[s]
    x = v * (width + 0.018 * (2 * t - t * t))
    return x, h + 0.027 * (1 - v * v) * t + 0.044 * t, mix(nose(s, width * v, h), join * s, t)

  sheet(
    name + 'Hinge', [[top(x, t) for x in steps(90, -1, 1)] for t in steps(16)], m['coat'], p, flip=s < 0
  )
  sheet(
    name + 'Under',
    [[(x, y, s * join), (x, y, nose(s, x, y))] for x in u for y in [floor[s]]],
    m['liner'],
    p,
    flip=s > 0,
  )
  h = 0.528 if s < 0 else 0.576
  rail(name + 'Seam', [(x, h, nose(s, x, h, 0.003)) for x in u], 0.003, m['gasket'], p)


def badge(p, m, s):
  # Slice across a rounded rect so the lens follows the corner instead of
  # cutting a flat chord. Lens fronts and recessed gaskets use separate paths.
  def lens(name, x, y, w, h, depth, material, r=0.01, slope=0, warp=0):
    r = min(r, h * 0.468, w * 0.46)

    def row(q):
      z = q * w * 0.5
      v = max(0, abs(z) - w * 0.5 + r)
      span = h * 0.5 - r + max(0, r * r - v * v) ** 0.5
      j = x + z
      cy = y + slope * z
      return [
        (j + warp * t * span, cy + span * t, nose(s, j + warp * t * span, cy + span * t, depth))
        for t in steps(max(3, int(h * 118)), -1, 1)
      ]

    part = sheet(name, [row(q) for q in steps(max(8, int(177 * w)), -1, 1)], m[material], p, flip=s > 0)
    center = Vector(local((x, y, nose(s, x, y, depth))))
    part.data.transform(Matrix.Translation(-center))
    part.location = center

  return lens


def front(p, m, detail=False):
  trim = badge(p, m, -1)
  trim('Cooling', 0, 0.339, 0.781, 0.262, 0.007, 'gasket', 0.048)
  trim('Radiator', 0, 0.324, 0.722, 0.191, 0.009, 'liner', 0.029)
  for i in range(12):
    trim('Tube' + str(i), 0, 0.241 + 0.015 * i, 0.694, 0.003, 0.011, 'trim', 0.001)
  trim('RailFront', 0, 0.37, 0.766, 0.018, 0.014, 'black')
  trim('Cradle', 0, 0.451, 0.343, 0.079, 0.015 if detail else 0.018, 'seal')
  trim('UpperMesh', 0, 0.613, 0.719, 0.151, 0.008, 'gasket', 0.062)
  for i in range(-12, 13):
    trim('Rib' + str(i), i * 0.026, 0.615, 0.003, 0.113, 0.011, 'trim', 0.001)
  trim('InletLip', 0, 0.548, 0.587, 0.008, 0.012, 'dark')
  for h, t in ((-1, 'L'), (1, 'R')):

    def add(tag, x, y, w, height, depth, mat, r=0.01, slope=0, warp=0):
      trim(tag + t, x * h, y, w, height, depth, mat, r, h * slope, h * warp)

    add('FogSurround', 0.557, 0.347, 0.246, 0.243, 0.011, 'dark', 0.057, 0, -0.096)
    add('FogWell', 0.557, 0.347, 0.225, 0.228, 0.012 if detail else 0.006, 'seal', 0.052, 0, -0.096)
    add(
      'FogCover',
      0.557,
      0.347,
      0.219 if detail else 0.205,
      0.217 if detail else 0.206,
      0.014,
      'coat',
      0.047,
      0,
      -0.096,
    )
    add('CornerSlit', 0.733, 0.295, 0.116, 0.105, 0.011, 'gasket', 0.022, 0.20, 0.136)
    for i in range(3):
      add('Louvre' + str(i), 0.734, 0.268 + i * 0.027, 0.095, 0.006, 0.014, 'trim', 0.002, 0.2)
    add('SignalFelt', 0.745, 0.418, 0.129, 0.106, 0.011, 'seal', 0.019, 0.026)
    add('Signal_F', 0.745, 0.418, 0.114, 0.088, 0.016, 'signal', 0.015, 0.026)
    add('BrowLine', 0.683, 0.361, 0.253, 0.018, 0.024, 'coat', 0.006, 0.054)
    add('Splitter', 0.649, 0.201, 0.198, 0.037, 0.012, 'gasket', 0.009, 0.012)
    add('LampGasket', 0.582, 0.611, 0.455, 0.149, 0.01, 'gasket', 0.026, 0.036, 0.19)
    add('Reflector', 0.579, 0.611, 0.433, 0.134, 0.015, 'reflector', 0.023, 0.036, 0.19)
    add('Head_', 0.505, 0.607, 0.268, 0.106, 0.021, 'head', 0.024, 0.036, 0.19)
    add('CornerGlass', 0.728, 0.616, 0.115, 0.121, 0.022, 'reverse', 0.019, 0.036, 0.19)
    add('Prism', 0.656, 0.613, 0.011, 0.134, 0.023, 'dark', 0.003, 0.036, 0.19)
    for n in range(8):
      add('Flute' + str(n), 0.452 + n * 0.022, 0.606, 0.002, 0.096, 0.024, 'reflector', 0.001, 0.036, 0.19)


def rear(p, m, detail=None, revision=False):
  trim = badge(p, m, 1)
  if detail:
    detail.plate(p, m)
  else:
    trim('PlateFrame', 0, 0.38, 0.529, 0.234, 0.006, 'dark', 0.023)
    trim('PlateWell', 0, 0.38, 0.502, 0.216, 0.01, 'liner', 0.015)
    block('Registration', (0, 0.38, 2.173), (0.33, 0.165, 0.004), m['disc'], p, 0.0018)
  trim('DeckLock', 0, 0.731, 0.028, 0.024, 0.004, 'dark', 0.01)
  trim('LockCore', 0, 0.731, 0.016, 0.015, 0.006, 'foil', 0.007)
  if not revision:
    trim('Lip', 0, 0.837, 0.899, 0.009, 0.004, 'dark', 0.004)
  for h, t in ((-1, 'L'), (1, 'R')):

    def add(name, x, y, w, height, depth, mat, r=0.012):
      trim(name + t, h * x, y, w, height, depth, mat, r, -0.026 * h, 0.074 * h)

    if revision:
      if revision is True:
        from .saloon import cluster

        cluster(add)
      else:
        revision.cluster(add)
      continue
    add('Socket', 0.543, 0.703, 0.506, 0.216, 0.009, 'gasket', 0.045)
    add('Lens', 0.543, 0.705, 0.49, 0.201, 0.012, 'lacquer', 0.041)
    add('Tail', 0.544, 0.748, 0.462, 0.095, 0.016, 'run', 0.031)
    add('Brake_', 0.516, 0.748, 0.369, 0.069, 0.02, 'stop', 0.024)
    add('Lattice', 0.538, 0.655, 0.457, 0.069, 0.017, 'reflector', 0.019)
    add('Signal_R', 0.67, 0.653, 0.176, 0.053, 0.021, 'signal')
    add('Reverse_', 0.431, 0.658, 0.194, 0.056, 0.021, 'reverse')
    add('Divider', 0.559, 0.654, 0.01, 0.067, 0.023, 'trim')
    add('LampLine', 0.537, 0.689, 0.446, 0.006, 0.025, 'lacquer')
    for i in range(3):
      add('PrismRear' + str(i), 0.542, 0.64 + 0.014 * i, 0.431, 0.0025, 0.023, 'rim', 0.001)
    add('ApronCut', 0.621, 0.237, 0.325, 0.031, 0.005, 'dark')
  # One tail pipe on the left with a dark return.
  block('Silencer', (-0.445, 0.182, 1.851), (0.262, 0.122, 0.344), m['trim'], p, 0.054)
  lathe(
    'Exhaust',
    [(-0.162, 0.051), (0.083, 0.054), (0.095, 0.051), (0.095, 0.046), (-0.158, 0.045)],
    m['foil'],
    p,
    axis=2,
    center=(-0.445, 0.157, 2.075),
  )
  lathe(
    'Soot',
    [(-0.095, 0.001), (-0.095, 0.046), (0.09, 0.046), (0.09, 0.043), (-0.081, 0.042), (-0.081, 0.001)],
    m['liner'],
    p,
    axis=2,
    center=(-0.445, 0.157, 2.075),
  )
