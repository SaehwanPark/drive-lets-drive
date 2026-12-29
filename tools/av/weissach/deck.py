"""Lid with an open grille and rising, rearward-travelling perimeter (B71, S29)."""

from kit import block, lathe, mount, rail, sheet
from profiles import closed, mix, oval, samples, smooth

from .press import edge, tail
from .roof import heel, soffit

well = 1.619
half = 0.165
mouth = 0.508


def skin(x, t, h=0):
  # t is the longitudinal plane at the shoulder seam. Across the lid the
  # actual panel curves up and back, following the heater glass at the top.
  w, y = edge(t)
  u = x / w
  j = 1 - u * u
  f = smooth((t - heel) / (tail - heel))
  return (
    x,
    y + (0.024 - 0.006 * f) * (0.73 * j + 0.27 * (1 - u**10)) + h,
    t + (0.061 + 0.009 * f) * j,
  )


def outline():
  p = samples(-1, 1, 46)[:-1]
  q = samples(-1, 1, 30)[:-1]
  return [(u, -1) for u in p] + [(1, v) for v in q] + [(-u, 1) for u in p] + [(-1, -v) for v in q]


def bend(u, v, d=0, lift=0):
  # Rounded corners without poles at the ends of the four straight sides.
  x = u * (1 - 0.5 * abs(v) ** 10) ** 0.1
  z = v * (1 - 0.5 * abs(u) ** 10) ** 0.1
  return skin(x * (mouth - d), well + z * (half - d), lift)


def surround(c, m, height):
  screen = soffit(height)
  ring = outline()

  def gap(u, v):
    t = mix(heel, tail, 0.5 + 0.5 * v)
    w = edge(t)[0]
    return u * w, t

  def around(u, v, f):
    x, t = gap(u, v)
    a, _, _ = bend(u, v)
    z = well + half * v * (1 - 0.5 * abs(u) ** 10) ** 0.1
    return skin(mix(a, x, f), mix(z, t, f))

  rows = [[around(u, v, f) for u, v in ring] for f in samples(0, 1, 29)]
  sheet('Deck', rows, m['coat'], c, wrap=True)
  initial = [screen(u, heel) for u in samples(-1, 1, 46)]
  sheet('SillCap', [initial, rows[-1][:47]], m['coat'], c, flip=True)
  rail('LidRadius', rows[0] + [rows[0][0]], 0.0031, m['seal'], c)
  for k, s in [('L', -1), ('R', 1)]:
    rail(
      'DeckLine' + k,
      [(s * edge(t)[0], edge(t)[1], t) for t in samples(heel, tail, 49)],
      0.0027,
      m['gasket'],
      c,
    )
  sheet(
    'Throat',
    [
      [bend(u, v, d, h) for u, v in ring]
      for d, h in ((0, 0), (0.003, -0.006), (0.006, -0.015), (0.011, -0.111), (0.036, -0.205))
    ],
    m['port'],
    c,
    wrap=True,
    flip=True,
  )
  block('PlenumWell', (0, 0.548, 1.634), (0.939, 0.043, 0.402), m['gasket'], c, 0.019)
  # Fine fixed guard over the front part of the fan inlet.
  for i, z in enumerate(samples(1.469, 1.546, 6)):
    rail(
      'Guard' + str(i),
      [skin(x, z, -0.013) for x in samples(-0.499, 0.499, 37)],
      0.0028,
      m['lug'],
      c,
      steps=8,
    )
  for i, x in enumerate(samples(-0.45, 0.45, 9)):
    rail(
      'ScreenRod' + str(i),
      [skin(x, t, -0.017) for t in samples(1.457, 1.55, 11)],
      0.0024,
      m['optic'],
      c,
      steps=7,
    )
  for i, x in enumerate((-0.34, 0, 0.34)):
    lathe(
      'GuardPin' + str(i),
      [(-0.008, 0.004), (-0.008, 0.008), (0.002, 0.008), (0.002, 0.004)],
      m['oxide'],
      c,
      axis=1,
      center=skin(x, 1.47, -0.009),
      steps=14,
    )


def carriage(c):
  pivot = (0, 0.769, 1.681)
  rail_angle = 0.542
  track = mount('LiftRack', pivot, c)
  track.rotation_euler.x = rail_angle
  flap = mount('Tailplane', parent=track)
  flap['travelRadians'] = 0.307
  flap['raiseMetres'] = 0.128
  level = mount('CounterPitch', parent=flap)
  level.rotation_euler.x = -rail_angle
  return mount('Cowl', tuple(-q for q in pivot), level)


def spoiler(c, m):
  car = carriage(c)
  ring = outline()

  def frame(u, v, d, b, h):
    return bend(u, v, d, b + h * (0.5 + 0.5 * v))

  section = [
    (0.041, -0.016, 0.007),
    (0.038, -0.009, 0.018),
    (0.039, 0.005, 0.022),
    (0.037, 0.01, 0.023),
    (0.031, 0.012, 0.024),
    (0.014, 0.012, 0.023),
    (0.008, 0.01, 0.022),
    (0.005, 0.006, 0.019),
    (0.005, -0.006, 0.011),
    (0.01, -0.011, 0.005),
    (0.041, -0.016, 0.007),
  ]
  sheet(
    'IntakeLip', [[frame(u, v, *at) for u, v in ring] for at in section], m['coat'], car, wrap=True
  )
  # A separate folded leading edge and rolled black vane for every slot.
  # The top faces come up toward the trailing edge of the wing.
  for i, z in enumerate(samples(well - 0.125, well + 0.124, 13)):
    dz = abs((z - well) / 0.13)
    span = 0.474 * (1 - dz**10) ** 0.1
    lift = 0.001 + 0.023 * ((z - well) / 0.25 + 0.5)
    closed(
      'Slat' + str(i),
      [
        [
          skin(x, z + t, lift + rise)
          for t, rise in [
            (-0.013, -0.008),
            (-0.012, -0.003),
            (-0.009, 0.001),
            (-0.004, 0.0026),
            (0.009, 0.0016),
            (0.011, -0.001),
            (0.01, -0.004),
            (-0.004, -0.006),
            (-0.011, -0.011),
          ]
        ]
        for x in samples(-span, span, 47)
      ],
      m['lug'],
      car,
    )
  for i, x in enumerate(samples(-0.39, 0.39, 5)):
    rail(
      'SlatBack' + str(i),
      [
        skin(x, z, -0.012 + 0.023 * ((z - well) / 0.25 + 0.5))
        for z in samples(well - 0.134, well + 0.134, 16)
      ],
      0.0053,
      m['gasket'],
      car,
    )
  return car


def bellows(car, c, m):
  # Rear curtain retracts inside the well. Match the swept path of the
  # sliding rails so neither the folds nor the feet break the painted lip.
  folds = []
  for i in range(10):
    for a, d in ((0, 0.003), (0.32, 0.014), (0.5, 0.014), (0.92, 0.003)):
      f = (i + a) / 10
      folds.append(
        [skin(x, 1.76 - 0.104 * f + d, 0.002 - 0.226 * f) for x in samples(-0.413, 0.413, 36)]
      )
  sheet('Pleats', folds, m['seal'], car, flip=True)
  # Viewed from the sides the bellows turn inward against the two rails.
  for k, s in [('L', -1), ('R', 1)]:
    sidewall = []
    for n, row in enumerate(folds):
      x, y, z = row[-1 if s > 0 else 0]
      sidewall.append(
        [(x, y, z), (x + s * 0.004, y, z - 0.013), (x + s * 0.009, y + 0.018, z - 0.143)]
      )
    sheet('Gaiter' + k, sidewall, m['seal'], car, flip=s > 0)
  for k, s in [('L', -1), ('R', 1)]:
    x = 0.439 * s
    block('Channel' + k, (x, 0.618, 1.674), (0.057, 0.174, 0.193), m['port'], c, 0.008)
    for j, z in enumerate((1.579, 1.709)):
      label = k + str(j)
      high = skin(x, z, -0.011)
      slide = [(x, high[1] - 0.194 * f, high[2] - 0.107 * f) for f in samples(0, 1, 10)]
      closed(
        'SlidingLink' + label,
        [[(a + u * 0.014, b, j + 0.021 * v) for u, v in oval(18, 0.533)] for a, b, j in slide],
        m['optic'],
        car,
      )
      lathe(
        'Bolt' + label,
        [(-0.02, 0.005), (-0.02, 0.013), (0.02, 0.013), (0.02, 0.005)],
        m['oxide'],
        car,
        center=high,
        steps=20,
      )
    block(
      'ShutterCheek' + k,
      (s * 0.456, 0.749, 1.658),
      (0.013, 0.037, 0.248),
      m['seal'],
      car,
      0.005,
      angles=(0.236, 0, 0),
    )
    for j, z in enumerate((1.558, 1.691)):
      lathe(
        'Socket' + k + str(j),
        [(-0.015, 0.004), (0.009, 0.004), (0.009, 0.009), (-0.015, 0.009)],
        m['lug'],
        car,
        center=skin(x, z, -0.016),
        steps=6,
      )


def tailgate(c, m, height):
  surround(c, m, height)
  car = spoiler(c, m)
  bellows(car, c, m)
  displacement(c, m)


def displacement(c, m):
  # Discreet numerals on the declining panel. Strokes are projected onto
  # the compound curve, with a slight rake toward the passenger's side.
  curves = [
    [
      (-1.32, 0.73),
      (-1.1, 0.89),
      (-0.74, 0.924),
      (-0.41, 0.91),
      (-0.22, 0.784),
      (-0.246, 0.653),
      (-0.48, 0.561),
      (-0.819, 0.53),
      (-0.45, 0.501),
      (-0.264, 0.43),
      (-0.235, 0.281),
      (-0.431, 0.143),
      (-0.777, 0.091),
      (-1.106, 0.101),
      (-1.373, 0.231),
    ],
    [(-0.016, 0.121), (0.042, 0.121), (0.063, 0.129)],
    [
      (1.225, 0.827),
      (1.042, 0.907),
      (0.731, 0.896),
      (0.536, 0.803),
      (0.39, 0.643),
      (0.302, 0.404),
      (0.343, 0.248),
      (0.453, 0.131),
      (0.739, 0.082),
      (1.016, 0.109),
      (1.228, 0.249),
      (1.254, 0.377),
      (1.137, 0.498),
      (0.891, 0.541),
      (0.642, 0.518),
      (0.408, 0.41),
    ],
  ]
  for i, coords in enumerate(curves):
    line = [skin(0.071 * (a + 0.315 * (v - 0.5)), 1.93 - 0.081 * v, 0.003) for a, v in coords]
    rail('Capacity' + str(i), line, 0.0043, m['gloss'], c)
