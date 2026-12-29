"""Titan-black interior, five independent headrests, shell seams and floor."""

from kit import block, lathe, material, mount, rail, sheet
from profiles import closed, mix, oval, samples, stations

from .canopy import a, edge
from .pressing import dogleg, jamb, pillar, skin


def trim_colors(m):
  m.update(
    seam=material('Thread', 0xADB0AB, 0.711, 0.026, 0x1E2021),
    hide=material('Grain', 0x313137, 0.628, 0.016, 0x121216),
    tape=material('Webbing', 0x15181B, 0.844, 0.02, 0x060708),
    accent=material('DoorStrip', 0x88ADD2, 0.32, 0.38, 0x164885),
    red=material('Release', 0xBF251F, 0.51, 0.09),
    silver=material('Aluminium', 0xA7ACAF, 0.274, 0.72, 0x202326),
    weave=material('Weave', 0x38393E, 0.536, 0.117, 0x15161A),
    light=material('Numeral', 0xEEEEED, 0.36, 0.08, 0xC5DBE9),
    cool=material('BlueNeedle', 0x619AFE, 0.263, 0.19, 0x126BFF),
    warn=material('DialRed', 0xEC413F, 0.31, 0.07, 0xD10D06),
    screen=material('Onyx', 0x050911, 0.652, 0.04, 0x060912),
    print=material('GreyScale', 0x94A8BD, 0.322, 0.12, 0x506071),
    leather=material('Palm', 0x393D42, 0.665, 0.057, 0x171A20),
  )


def headrest(p, m, key, x, y, z, w, h, d):
  for sign in (-1, 1):
    rail(
      f'Stay{sign}Head' + key,
      [(x + w * 0.525 * sign, y - h - 0.079, z), (x + w * 0.525 * sign, y - h + 0.018, z)],
      0.007,
      m['silver'],
      p,
    )
    block(
      'RestClip' + str(sign) + key,
      (x + w * 0.525 * sign, y - h - 0.03, z),
      (0.036, 0.016, 0.032),
      m['tape'],
      p,
      0.007,
    )

  def cover(u, v, a):
    return (x + w * a, y + h * u, z + d * v + 0.021 * u)

  rings = [
    (-1, 0.751),
    (-0.964, 0.924),
    (-0.824, 0.993),
    (-0.4, 1),
    (0.38, 1),
    (0.835, 0.992),
    (0.957, 0.914),
    (1, 0.76),
  ]
  closed(
    'Rest' + key,
    [[cover(u * r, v * r, a) for u, v in oval(32, 0.565)] for a, r in rings],
    m['hide'],
    p,
  )
  for sign in (-1, 1):
    rim = oval(48, 0.569)
    rail(
      'Piping' + str(sign) + key,
      [cover(u * 0.978, v * 0.978, sign * 0.898) for u, v in rim + rim[:1]],
      0.00145,
      m['seam'],
      p,
      steps=6,
    )


def front_seat(trim, s, key, m):
  p = mount('Seat' + key, (s * 0.37, 0, 0), trim)
  block('Pan' + key, (0, 0.339, 0.105), (0.427, 0.17, 0.469), m['seal'], p, 0.052)
  for t in [-1, 1]:
    block(f'Rack{t}' + key, (t * 0.153, 0.265, 0.107), (0.039, 0.07, 0.581), m['dark'], p, 0.008)
  block('Base' + key, (0, 0.433, 0.083), (0.46, 0.132, 0.514), m['seat'], p, 0.04, (-0.041, 0, 0))
  for i in range(6):
    z = -0.125 + i * 0.083
    block(
      f'Panel{i}' + key,
      (0, 0.477 + 0.017 * ((i - 3) / 3) ** 2, z),
      (0.307, 0.067, 0.091),
      m['hide'],
      p,
      0.016,
    )
  back = stations(
    [
      (0.491, 0.252, 0.211, 0.067),
      (0.605, 0.255, 0.245, 0.079),
      (0.737, 0.304, 0.252, 0.067),
      (0.902, 0.349, 0.235, 0.069),
      (1.047, 0.375, 0.216, 0.074),
      (1.119, 0.407, 0.151, 0.052),
    ]
  )
  ys = samples(0.487, 1.119, 32)
  closed(
    'Squab' + key,
    [[(w * u, y, z + d * v) for u, v in oval(28, 0.467)] for y in ys for z, w, d in [back(y)]],
    m['seat'],
    p,
  )
  for t in (-1, 1):
    tag = str(t) + key
    zs = [
      (-0.201, 0.193, 0.466, 0.029, 0.031),
      (-0.18, 0.197, 0.48, 0.044, 0.056),
      (-0.11, 0.199, 0.492, 0.062, 0.071),
      (0.056, 0.197, 0.493, 0.066, 0.074),
      (0.168, 0.196, 0.503, 0.069, 0.068),
      (0.228, 0.196, 0.489, 0.031, 0.04),
    ]
    closed(
      'HipRoll' + tag,
      [[(t * (x + u * w), y + h * v, z) for u, v in oval(22, 0.704)] for z, x, y, w, h in zs],
      m['hide'],
      p,
    )
    rail(
      'PadSeam' + tag,
      [(t * (x - 0.25 * w), y + h * 0.981, z) for z, x, y, w, h in zs],
      0.00129,
      m['seam'],
      p,
      steps=6,
    )
    bolsters = [
      (0.5, 0.194, 0.198, 0.04, 0.046),
      (0.56, 0.2, 0.189, 0.068, 0.097),
      (0.65, 0.204, 0.207, 0.074, 0.103),
      (0.749, 0.207, 0.245, 0.061, 0.093),
      (0.877, 0.196, 0.295, 0.061, 0.082),
      (0.95, 0.192, 0.306, 0.062, 0.089),
      (1.033, 0.165, 0.349, 0.066, 0.061),
      (1.086, 0.139, 0.386, 0.054, 0.044),
      (1.107, 0.106, 0.403, 0.041, 0.032),
    ]
    closed(
      'Support' + tag,
      [[(t * (x + w * u), y, z + d * v) for u, v in oval(30, 0.703)] for y, x, z, w, d in bolsters],
      m['hide'],
      p,
    )
    rail(
      'SupportSeam' + tag,
      [(t * (x + w * 0.455), y, z - 0.967 * d) for y, x, z, w, d in bolsters],
      0.0017,
      m['seam'],
      p,
      steps=6,
    )
  for i in range(5):
    y = 0.577 + 0.084 * i
    z, _, d = back(y)
    block(
      f'Baffle{i}' + key,
      (0, y, z - d + 0.012),
      (0.313, 0.095, 0.05),
      m['hide'],
      p,
      0.018,
      (-0.224, 0, 0),
    )
  # A separate doubled welt at the shoulder, then the adjustable head pad.
  closed(
    'Yoke' + key,
    [
      [(w * u, y, z + h * v) for u, v in oval(29, 0.421)]
      for y, z, w, h in (
        (0.937, 0.329, 0.133, 0.035),
        (0.995, 0.334, 0.143, 0.048),
        (1.063, 0.373, 0.188, 0.069),
        (1.112, 0.396, 0.139, 0.05),
        (1.124, 0.404, 0.116, 0.03),
      )
    ],
    m['hide'],
    p,
  )
  for j in range(2):
    rail(
      f'Embroidered{j}' + key,
      [(-0.018 + 0.022 * j, 1.025, 0.279), (-0.006 + 0.022 * j, 1.046, 0.285)],
      0.0024,
      m['seam'],
      p,
      steps=6,
    )
  headrest(p, m, key, 0, 1.244, 0.417, 0.135, 0.106, 0.068)
  block(
    'Release' + key,
    (-s * 0.251, 0.524, 0.176),
    (0.038, 0.099, 0.061),
    m['seal'],
    p,
    0.011,
    (0.16, 0, 0),
  )
  block('BeltButton' + key, (-s * 0.251, 0.575, 0.186), (0.034, 0.011, 0.043), m['red'], p, 0.004)
  for j in range(2):
    block(
      'Control' + str(j) + key,
      (s * 0.213, 0.342, 0.131 * j),
      (0.028, 0.029 + 0.04 * j, 0.09 - 0.065 * j),
      m['trim'],
      p,
      0.013,
    )
  block(
    'Pocket' + key, (0, 0.775, 0.382), (0.374, 0.253, 0.046), m['hide'], p, 0.019, (-0.19, 0, 0)
  )


def back_seat(trim, m):
  p = mount('SixtyForty', parent=trim)
  block('Plinth', (0, 0.355, 1.007), (1.391, 0.244, 0.432), m['liner'], p, 0.062)
  block('BaseRear', (0, 0.467, 1.049), (1.412, 0.137, 0.553), m['seat'], p, 0.046)
  for i, (x, w) in enumerate(((-0.435, 0.246), (0, 0.184), (0.435, 0.246))):
    tag = str(i)
    block(
      'Back' + tag, (x, 0.791, 1.264), (w * 2, 0.655, 0.141), m['seat'], p, 0.038, (-0.246, 0, 0)
    )
    for j in range(5):
      block(
        f'Bench{j}' + tag,
        (x, 0.516, 0.831 + 0.084 * j),
        (w * 1.64, 0.056, 0.092),
        m['hide'],
        p,
        0.015,
      )
      block(
        f'RearCushion{j}' + tag,
        (x, 0.588 + j * 0.097, 1.151 + 0.023 * j),
        (w * 1.603, 0.111, 0.079),
        m['hide'],
        p,
        0.022,
        (-0.24, 0, 0),
      )
    headrest(
      p,
      m,
      'Back' + tag,
      x,
      1.221 - 0.043 * (i == 1),
      1.368,
      0.138 if i != 1 else 0.108,
      0.083,
      0.059,
    )
    if i != 1:
      s = i - 1
      block(
        'RearButton' + tag, (s * 0.217, 0.557, 0.986), (0.035, 0.022, 0.047), m['red'], p, 0.008
      )
      block(
        'RearBolster' + tag,
        (x + s * 0.186, 0.742, 1.17),
        (0.12, 0.491, 0.145),
        m['hide'],
        p,
        0.04,
        (-0.22, 0, 0),
      )
      rail(
        'Web' + tag,
        [(s * 0.661, 1.214, 1.366), (s * 0.634, 1.066, 1.172), (s * 0.654, 0.58, 1.074)],
        0.013,
        m['tape'],
        p,
      )
  block('CentreFlap', (0, 0.79, 1.151), (0.265, 0.464, 0.104), m['hide'], p, 0.031, (-0.193, 0, 0))
  block('Catch', (0, 0.98, 1.137), (0.067, 0.026, 0.029), m['trim'], p, 0.01)
  block('Parcel', (0, 0.914, 1.657), (1.379, 0.063, 0.589), m['liner'], p, 0.028)
  for k in (-1, 1):
    block('Sidemat' + str(k), (k * 0.678, 0.643, 1.646), (0.146, 0.529, 0.566), m['seat'], p, 0.034)
  block('Luggage', (0, 0.499, 1.601), (1.281, 0.129, 0.786), m['liner'], p, 0.037)


def door_card(p, s, key, m, fore):
  mark = ('Front' if fore else 'Rear') + key
  lo, hi = (jamb, pillar) if fore else (pillar, dogleg)
  zl, zr = (-0.727, 0.185) if fore else (0.294, 0.873)

  def place(t, h, depth):
    z = mix(lo(h) + 0.013, hi(h) - 0.012, t)
    _, y, _ = skin(s, z, h)
    return (s * depth, y, z)

  closed(
    'Card' + mark,
    [
      [
        place(t, y, x)
        for y, x in (
          (0.241, 0.833),
          (0.241, 0.747),
          (0.26, 0.724),
          (0.43, 0.709),
          (0.458, 0.722),
          (0.59, 0.738),
          (0.658, 0.732),
          (0.779, 0.704),
          (0.841, 0.708),
          (0.899, 0.703),
          (0.926, 0.712),
          (0.944, 0.731),
          (0.953, 0.801),
          (0.937, 0.837),
          (0.837, 0.853),
          (0.693, 0.862),
          (0.536, 0.844),
          (0.302, 0.824),
        )
      ]
      for t in samples(0, 1, 18)
    ],
    m['seat'],
    p,
  )
  closed(
    'TopRubber' + mark,
    [
      [
        place(t, h, x)
        for h, x in ((0.916, 0.723), (0.949, 0.727), (0.958, 0.774), (0.963, 0.82), (0.924, 0.829))
      ]
      for t in samples(0, 1, 19)
    ],
    m['seal'],
    p,
  )
  # Set the patterned upper inlay in a shallow channel. The pull crosses
  # the brushed strip at the forward end.
  closed(
    'Inlay' + mark,
    [
      [
        place(t, y, d)
        for y, d in (
          (0.758, 0.71),
          (0.767, 0.695),
          (0.781, 0.692),
          (0.859, 0.694),
          (0.871, 0.706),
          (0.866, 0.724),
          (0.78, 0.727),
        )
      ]
      for t in samples(0.051, 0.955, 12)
    ],
    m['gloss'],
    p,
  )
  rail(
    'Line' + mark,
    [place(t, 0.789, 0.688) for t in samples(0.132, 0.936, 23)],
    0.004,
    m['silver'],
    p,
    steps=7,
  )
  rail(
    'Blue' + mark,
    [place(t, 0.778, 0.69) for t in samples(0.134, 0.936, 23)],
    0.0022,
    m['accent'],
    p,
    steps=6,
  )
  for i in range(5):
    rail(
      f'Grain{i}' + mark,
      [place(t, 0.806 + i * 0.009, 0.692) for t in samples(0.154, 0.915, 18)],
      0.00084,
      m['trim'],
      p,
      steps=5,
    )
  low = zl + 0.302
  block(
    'Pad' + mark,
    (s * 0.672, 0.552, (low + zr) / 2),
    (0.13, 0.079, zr - low - 0.017),
    m['hide'],
    p,
    0.027,
  )
  rail(
    'DoorBead' + mark,
    [(s * 0.607, 0.568, z) for z in samples(low + 0.031, zr - 0.058, 13)],
    0.0017,
    m['seam'],
    p,
    steps=6,
  )
  block(
    'Handhold' + mark,
    (s * 0.676, 0.659, zl + 0.241),
    (0.088, 0.054, 0.316),
    m['trim'],
    p,
    0.018,
    (0.697, 0, 0),
  )
  block(
    'LeverCup' + mark, (s * 0.694, 0.812, zl + 0.253), (0.053, 0.061, 0.204), m['seal'], p, 0.021
  )
  closed(
    'Pull' + mark,
    [
      [(s * (x + 0.011 * u), 0.814 + h * v, zl + z) for u, v in oval(16, 0.53)]
      for z, x, h in (
        (0.155, 0.675, 0.007),
        (0.189, 0.654, 0.015),
        (0.263, 0.649, 0.018),
        (0.298, 0.652, 0.027),
        (0.322, 0.674, 0.027),
      )
    ],
    m['silver'],
    p,
  )
  block(
    'Bin' + mark,
    (s * 0.676, 0.37, (zl + zr) * 0.5 + 0.098),
    (0.079, 0.148, zr - zl - 0.217),
    m['liner'],
    p,
    0.028,
  )
  block(
    'PocketRim' + mark,
    (s * 0.634, 0.338, (zl + zr) * 0.5 + 0.083),
    (0.028, 0.096, zr - zl - 0.18),
    m['seat'],
    p,
    0.013,
  )
  for j in range(2 if fore and s < 0 else 1):
    block(
      'Switch' + str(j) + mark,
      (s * 0.664, 0.599, low + 0.065 + j * 0.072),
      (0.054, 0.022, 0.058),
      m['gloss'],
      p,
      0.007,
    )
    block(
      'LiftSwitch' + str(j) + mark,
      (s * 0.664, 0.608, low + 0.079 + j * 0.072),
      (0.038, 0.009, 0.014),
      m['silver'],
      p,
      0.003,
    )
  if fore:
    lathe(
      'Woofer' + mark,
      [
        (s * u, r)
        for u, r in (
          (0.002, 0.004),
          (0.002, 0.096),
          (-0.016, 0.097),
          (-0.021, 0.089),
          (-0.021, 0.005),
        )
      ],
      m['tape'],
      p,
      0,
      (s * 0.694, 0.391, zl + 0.149),
      40,
    )
    for j in range(6):
      r = 0.021 + 0.011 * j
      lathe(
        'Spiral' + str(j) + mark,
        [(s * u, d + r) for u, d in ((0, 0), (0.002, 0.001), (-0.001, 0.002))],
        m['seal'],
        p,
        0,
        (s * 0.67, 0.391, zl + 0.149),
        36,
      )
    if s < 0:
      block(
        'MirrorSwitch', (s * 0.676, 0.808, zl + 0.094), (0.046, 0.046, 0.054), m['trim'], p, 0.017
      )
  block(
    'Courtesy' + mark,
    (s * 0.697, 0.291, zr - 0.063),
    (0.012, 0.027, 0.083),
    m['reflectorRed'],
    p,
    0.004,
  )


def surround(trim, s, key, frame, m):
  front_seat(trim, s, key, m)
  door_card(frame, s, key, m, True)
  door_card(trim, s, key, m, False)
  block('Carpet' + key, (s * 0.35, 0.241, 0.064), (0.671, 0.038, 1.661), m['liner'], trim, 0.017)
  block(
    'Overmat' + key, (s * 0.379, 0.267, -0.394), (0.481, 0.019, 0.632), m['fabric'], trim, 0.008
  )
  block('Post' + key, (s * 0.693, 0.826, 0.292), (0.083, 0.984, 0.109), m['seat'], trim, 0.036)
  block('TopStay' + key, (s * 0.683, 1.215, 0.299), (0.077, 0.113, 0.081), m['black'], trim, 0.032)
  closed(
    'Folded' + key,
    [
      [
        (s * x, 1.438 - 0.021 * (x / 0.564) ** 4 + y * 0.008, 0.011 + z * 0.055)
        for y, z in oval(16, 0.295)
      ]
      for x in samples(0.132, 0.525, 13)
    ],
    m['seat'],
    trim,
  )
  block(
    'ShadeCover' + key, (s * 0.336, 1.427, 0.012), (0.199, 0.006, 0.074), m['trim'], trim, 0.002
  )
  rail('Loop' + key, [(s * 0.603, 1.353, z) for z in (0.527, 0.601, 0.692)], 0.013, m['seat'], trim)
  rail(
    'Retractor' + key,
    [
      (s * 0.683, 1.227, 0.302),
      (s * 0.662, 1.156, 0.287),
      (s * 0.648, 0.531, 0.314),
      (s * 0.652, 0.302, 0.354),
    ],
    0.014,
    m['tape'],
    trim,
  )
  # Return surfaces inside the windscreen and the rear side opening.
  sheet(
    'ASeal' + key,
    [
      [
        edge(s, a(v) + dz, v, depth)
        for dz, depth in ((-0.015, 0.061), (0.044, 0.049), (0.09, 0.027), (0.113, 0.001))
      ]
      for v in samples(0, 1, 29)
    ],
    m['seat'],
    trim,
    flip=s < 0,
  )
  rail(
    'Cant' + key,
    [edge(s, z, 0.899, 0.049) for z in samples(0.021, 1.175, 32)],
    0.022,
    m['seat'],
    trim,
  )
