"""Three broad arms and the flattened, perforated rim in B189, B192 and B196."""

from math import cos, pi, sin, tau

from kit import block, lathe, mesh, mount, rail
from profiles import closed, mix, oval, samples, smooth
from stencil import Ink

from .five import disk


def rim(p, m, radius):
  def point(t, a, d=0):
    u, v = cos(t), sin(t)
    dip = smooth((abs(u) - 0.72) / 0.25)
    grip = 0.004 * smooth((v - 0.019) / 0.185) * smooth((0.411 - v) / 0.147) * dip
    w = 0.0178 + 0.0018 * dip + grip
    r = radius + (w + d) * cos(a)
    z = (0.021 + grip + d) * sin(a) - 0.0016 * dip
    # Flatten the lower section tangent to the two radiused returns.
    y = r * v
    if v < -0.784:
      y = mix(y, -0.16 - (w + d) * cos(a), smooth((-0.791 - v) / 0.129))
    return r * u, y, z

  for j, (t, b) in enumerate(
    [(-0.806, 0.696), (0.696, pi - 0.696), (pi - 0.696, pi + 0.806), (pi + 0.806, tau - 0.806)]
  ):
    rows = [[point(i, a) for a in samples(0, tau, 27)[:-1]] for i in samples(t, b, 50)]
    closed('Arc' + str(j), rows, m['hide' if j % 2 else 'seat'], p)
    rail('JoinRim' + str(j), rows[0] + [rows[0][0]], 0.0014, m['seal'], p, steps=6)
    rail(
      'Lacing' + str(j),
      [point(i, pi - 0.57, 0.00011) for i in samples(t, b, 32)],
      0.00115,
      m['neutral'],
      p,
      steps=6,
    )
    if j % 2 == 0:
      dots = []
      faces = []
      for n, angle in enumerate(samples(0.217, 2.9, 11)):
        for v in samples(t + 0.032, b - 0.036, 44):
          start = len(dots)
          for du, dv in oval(6):
            dots.append(point(v + 0.0055 * du + 0.014 * (n % 2), angle + 0.057 * dv, 0.00051))
          faces.append(tuple(range(start, start + 6)))
      mesh('Perforation' + str(j), dots, faces, m['gasket'], p)


def handwheel(cabin, spec, m):
  stem = mount('Column', (0, -spec['drop'], -0.395), cabin)
  stem.rotation_euler = (-0.285, 0, 0)
  p = mount('Handwheel', parent=stem)
  rim(p, m, spec['rim'])
  closed(
    'Cowling',
    [
      [(w * a, y - 0.02 + h * b, z) for a, b in oval(32, 0.494)]
      for z, w, h, y in [
        (-0.174, 0.086, 0.049, -0.012),
        (-0.143, 0.082, 0.047, 0.002),
        (-0.083, 0.069, 0.044, 0.008),
        (-0.058, 0.057, 0.039, 0.007),
      ]
    ],
    m['seat'],
    stem,
  )
  lathe(
    'Boss',
    [
      (-0.117, 0.041),
      (-0.052, 0.049),
      (-0.032, 0.058),
      (-0.017, 0.061),
      (-0.011, 0.059),
      (-0.01, 0.003),
      (-0.114, 0.003),
    ],
    m['trim'],
    p,
    axis=2,
    steps=48,
  )
  for s, k in [(-1, 'L'), (1, 'R')]:
    rows = []
    for x, y, h, d, z in [
      (0.024, 0.001, 0.057, 0.029, -0.025),
      (0.055, 0.006, 0.046, 0.026, -0.027),
      (0.085, 0.014, 0.031, 0.023, -0.025),
      (0.125, 0.009, 0.022, 0.021, -0.013),
      (0.155, 0.004, 0.019, 0.02, 0.001),
      (0.181, 0.003, 0.019, 0.019, 0.001),
    ]:
      rows.append([(s * x, y + h * a, z + d * b) for a, b in oval(22, 0.56)])
    closed('WingPad' + k, rows, m['seat'], p)
    rail(
      'RibJoin' + k,
      [
        (s * x, y, z)
        for x, y, z in [
          (0.06, 0.029, -0.002),
          (0.093, 0.035, -0.004),
          (0.136, 0.019, 0.007),
          (0.167, 0.019, 0.017),
        ]
      ],
      0.0018,
      m['seal'],
      p,
    )
    rail(
      'Stalk' + k,
      [(s * 0.044, 0.007, -0.086), (s * 0.098, 0.021, -0.081), (s * 0.124, 0.03, -0.078)],
      0.008,
      m['gasket'],
      stem,
    )
    block(
      'Lever' + k,
      (s * 0.136, 0.032, -0.076),
      (0.061, 0.023, 0.026),
      m['seat'],
      stem,
      0.009,
      angles=(-0.114, -s * 0.089, 0.168 * s),
    )
    ink = Ink(-0.062)
    ink.text('TURN' if s < 0 else 'WIPE', s * 0.132, 0.031, 0.0044)
    ink.apply('Label' + k, m['white'], stem)
    rail(
      'Satellite' + k,
      [(s * 0.053, -0.011, -0.118), (s * 0.098, -0.036, -0.099), (s * 0.145, -0.039, -0.083)],
      0.009,
      m['gasket'],
      stem,
    )
    block(
      'ShortKey' + k,
      (s * 0.132, -0.039, -0.083),
      (0.053, 0.023, 0.023),
      m['seal'],
      stem,
      0.009,
      angles=(0, -s * 0.18, 0),
    )
  closed(
    'Leg',
    [
      [(a * w, y, z + b * d) for a, b in oval(20, 0.537)]
      for y, w, z, d in [
        (-0.025, 0.05, -0.022, 0.025),
        (-0.061, 0.038, -0.019, 0.023),
        (-0.106, 0.024, -0.011, 0.019),
        (-0.141, 0.022, -0.001, 0.017),
        (-0.16, 0.022, 0.002, 0.02),
      ]
    ],
    m['hide'],
    p,
  )
  for x in [-0.02, 0.02]:
    rail(
      'LegSeam' + str(x),
      [(x, -0.166, 0.024), (x, -0.143, 0.021), (x * 0.88, -0.122, 0.012)],
      0.00148,
      m['gasket'],
      p,
    )
  lathe(
    'CushionRing',
    [
      (-0.035, 0.064),
      (-0.009, 0.071),
      (0.006, 0.068),
      (0.016, 0.065),
      (0.017, 0.062),
      (0.014, 0.059),
      (0.003, 0.057),
      (-0.028, 0.024),
    ],
    m['hide'],
    p,
    axis=2,
  )
  lathe(
    'GrooveAir',
    [(-0.011, 0.064), (0.013, 0.064), (0.015, 0.057), (0.011, 0.055), (-0.011, 0.04)],
    m['seal'],
    p,
    axis=2,
  )
  closed(
    'Airbag',
    [
      [(a * r, b * r, z) for a, b in oval(56)]
      for z, r in [(0.009, 0.059), (0.02, 0.058), (0.025, 0.053), (0.032, 0.031), (0.033, 0.018)]
    ],
    m['seat'],
    p,
  )
  disk('BadgeBase', p, m['jacket'], 0, 0.006, 0.034, 0.018, 0.004)
  logo = Ink(0.0347)
  logo.text('RS', 0, 0.006, 0.0123, aspect=0.61, weight=0.174, slope=0.195)
  logo.apply('WheelMark', m['blade'], p)
