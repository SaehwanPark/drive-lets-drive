"""Cowl-to-knee sections with a separate eyebrow and a shallow upper display."""

from math import cos, pi, sin

from kit import block, mount, rail, sheet
from profiles import closed, oval, samples
from stencil import Ink


def desk(trim, m):
  p = mount('Panel', parent=trim)
  # Continuous defroster shelf. Stop behind the instrument casting.
  closed(
    'ShelfFront',
    [
      [
        (x, y - 0.016 * (x / 0.776) ** 4, z + 0.027 * (x / 0.776) ** 2)
        for z, y in [
          (-0.809, 0.899),
          (-0.789, 0.943),
          (-0.734, 0.958),
          (-0.666, 0.973),
          (-0.612, 0.984),
          (-0.604, 0.983),
          (-0.602, 0.975),
          (-0.606, 0.766),
          (-0.804, 0.735),
        ]
      ]
      for x in samples(-0.77, 0.77, 42)
    ],
    m['trim'],
    p,
  )
  for s, key in [(-1, 'L'), (1, 'R')]:
    for i in range(6):
      block(
        'Defrost' + key + str(i),
        (s * 0.321, 0.956 + 0.0022 * i, -0.739 + 0.009 * i),
        (0.445, 0.006, 0.004),
        m['gasket'],
        p,
        0.001,
        (0, -s * 0.035, 0),
      )
    block(
      'SideVent' + key,
      (s * 0.664, 0.961, -0.651),
      (0.101, 0.017, 0.066),
      m['seal'],
      p,
      0.008,
      (-0.186, 0, -s * 0.166),
    )
    for j in range(4):
      block(
        'SideBarVent' + str(j) + key,
        (s * 0.664, 0.97 + 0.003 * j, -0.672 + 0.014 * j),
        (0.086, 0.004, 0.005),
        m['rubber'],
        p,
        0.001,
        (-0.17, 0, -s * 0.166),
      )
  # Broad passenger side and a narrower cheek on the driver's side.
  for left, key in [(True, 'Out'), (False, 'Right')]:
    xs = samples(-0.763, -0.545, 18) if left else samples(-0.173, 0.772, 33)
    closed(
      'CrashPad' + key,
      [
        [
          (x, y - 0.023 * (abs(x) / 0.77) ** 3, z - 0.034 * (abs(x) / 0.77) ** 3)
          for z, y in [
            (-0.689, 0.856),
            (-0.674, 0.969),
            (-0.615, 0.997),
            (-0.559, 1.024),
            (-0.492, 1.031),
            (-0.431, 1.019),
            (-0.393, 0.994),
            (-0.371, 0.945),
            (-0.367, 0.908),
            (-0.379, 0.867),
            (-0.412, 0.827),
            (-0.505, 0.801),
            (-0.674, 0.801),
          ]
        ]
        for x in xs
      ],
      m['dash'],
      p,
    )
  closed(
    'KneeRoll',
    [
      [
        (x, y, z - 0.031 * (abs(x) / 0.76) ** 2)
        for z, y in [
          (-0.774, 0.85),
          (-0.612, 0.929),
          (-0.477, 0.914),
          (-0.415, 0.875),
          (-0.407, 0.812),
          (-0.447, 0.719),
          (-0.484, 0.651),
          (-0.526, 0.624),
          (-0.713, 0.616),
          (-0.775, 0.694),
        ]
      ]
      for x in samples(-0.751, 0.751, 22)
    ],
    m['seal'],
    p,
  )
  block(
    'GloveBox',
    (0.384, 0.751, -0.434),
    (0.383, 0.175, 0.064),
    m['grain'],
    p,
    0.028,
    (0.294, 0.037, 0),
  )
  block('BoxGrip', (0.362, 0.802, -0.391), (0.115, 0.024, 0.011), m['gasket'], p, 0.004)
  for i, name in enumerate(('ShadowTrim', 'LineTrim')):
    closed(
      name,
      [
        [(x, 0.866 + 0.011 * u, 0.025 * v - 0.382 - 0.032 * x) for u, v in oval(10, 0.417)]
        if not i
        else [(x, 0.864 + 0.003 * u, 0.006 * v - 0.352 - 0.032 * x) for u, v in oval(10, 0.42)]
        for x in [0.156, 0.18, 0.51, 0.648, 0.711]
      ],
      m['gloss' if not i else 'edge'],
      p,
    )
  for s, key in [(-1, 'L'), (1, 'R')]:
    vents(p, m, key, (s * 0.661, 0.936, -0.393), 0.116, 0.084, -0.108, -s * 0.179)
  eyebrow(p, m)
  screen(p, m)


def eyebrow(p, m):
  contour = oval(62, 0.655)
  # Upward flare on the driver's edge accommodates the oblique line of sight.
  sections = [
    (0.172, 0.081, 1.007, -0.605),
    (0.194, 0.096, 1.012, -0.59),
    (0.21, 0.109, 1.016, -0.561),
    (0.218, 0.117, 1.02, -0.519),
    (0.217, 0.118, 1.022, -0.486),
    (0.211, 0.11, 1.024, -0.472),
    (0.197, 0.096, 1.027, -0.471),
    (0.191, 0.09, 1.022, -0.479),
    (0.185, 0.088, 1.018, -0.55),
    (0.18, 0.085, 1.013, -0.578),
  ]

  def row(w, h, y, z):
    return [(-0.357 + w * u, y + h * v - 0.012 * u * u, z + 0.024 * u * u) for u, v in contour]

  # A rolled edge with a different light response inside the eye hood.
  sheet('HoodUpper', [row(*k) for k in sections[:7]], m['dash'], p, wrap=True)
  sheet('HoodBlack', [row(*k) for k in sections[6:]], m['card'], p, wrap=True)
  path = row(*sections[5])
  rail('BinnacleEdge', path + [path[0]], 0.002, m['rubber'], p)
  block('FillerLeft', (-0.567, 0.9, -0.52), (0.059, 0.185, 0.172), m['dash'], p, 0.027)
  block('FillerRight', (-0.157, 0.887, -0.536), (0.048, 0.166, 0.163), m['dash'], p, 0.02)


def vents(p, m, key, at, w, h, tilt, yaw=0):
  n = mount('Register' + key, at, p)
  n.rotation_euler.x = tilt
  n.rotation_euler.z = yaw
  block('VentChrome' + key, (0, 0, -0.004), (w + 0.009, h + 0.009, 0.02), m['edge'], n, 0.009)
  block('VentBody' + key, (0, 0, 0.001), (w, h, 0.019), m['gasket'], n, 0.008)
  for j, y in enumerate(samples(-0.312 * h, 0.312 * h, 4)):
    block(
      'Louvre' + key + str(j),
      (0, y, 0.011),
      (w - 0.009, 0.004, 0.016),
      m['trim'],
      n,
      0.0017,
      (-0.248, 0, 0),
    )
  block('SliderVent' + key, (0, 0, 0.019), (0.031, 0.013, 0.012), m['rubber'], n, 0.004)
  block('VentHandle' + key, (0, 0, 0.026), (0.028, 0.004, 0.002), m['foil'], n, 0.0008)


def screen(p, m):
  # B59 upper hood. Charge is an animation from the current load and RPM.
  top = mount('MFD', (0, 1.063, -0.511), p)
  closed(
    'InfoHood',
    [
      [(w * u, y + h * v, z) for u, v in oval(28, 0.62)]
      for z, w, y, h in [
        (-0.108, 0.073, -0.062, 0.016),
        (-0.076, 0.097, -0.029, 0.048),
        (-0.047, 0.108, -0.019, 0.06),
        (-0.014, 0.111, -0.02, 0.067),
        (0.001, 0.108, -0.021, 0.061),
      ]
    ],
    m['dash'],
    top,
  )
  block('MFDglass', (0, 0.005, 0.004), (0.187, 0.066, 0.014), m['card'], top, 0.006)
  block('UpperDisplay', (0, 0.004, 0.011), (0.142, 0.052, 0.001), m['glassBlue'], top, 0.0004)
  block('MFDbrow', (0, 0.042, 0.016), (0.217, 0.019, 0.059), m['grain'], top, 0.009)
  rail(
    'InfoSeam',
    [(x, 0.043, 0.046 - 0.004 * (x / 0.107) ** 4) for x in samples(-0.101, 0.101, 16)],
    0.001,
    m['stitch'],
    top,
    steps=7,
  )
  ink = Ink(0.01195)
  ink.text('AWD', -0.058, 0.014, 0.0065)
  ink.text('6MT', 0.056, 0.013, 0.0064)
  ink.text('BOOST', 0, -0.015, 0.0051)
  for i in range(21):
    a = pi * (1.15 - i * 0.064)
    ink.line(
      (0.02 * cos(a), 0.006 + 0.02 * sin(a)), (0.023 * cos(a), 0.006 + 0.023 * sin(a)), 0.0011
    )
  ink.apply('MFDText', m['pale'], top)
  pointer = mount('ChargePointer', (0, 0.006, 0.013), top)
  pointer.rotation_euler.y = -3.61283
  block('ChargeBlade', (0.011, 0, 0), (0.024, 0.0017, 0.0014), m['pointer'], pointer, 0.00062)
  for i in range(8):
    block(
      'Load' + str(i), (-0.066 + 0.0037 * i, -0.003, 0.012), (0.003, 0.009, 0.001), m['warm'], top
    )
