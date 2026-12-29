"""Pre-facelift nose, the deflected aluminium line and its four U guides."""

from math import exp, pi, sin

from kit import block, lathe, mount, rail, sheet
from profiles import mix, samples, smooth, stations

from .pressing import NOSE, OZ, skin

width = stations(
  [
    (0.152, 0.811),
    (0.184, 0.829),
    (0.232, 0.814),
    (0.334, 0.808),
    (0.448, 0.817),
    (0.503, 0.824),
    (0.543, 0.826),
    (0.58, 0.825),
    (0.623, 0.814),
    (0.714, 0.816),
    (0.765, 0.808),
    (0.81, 0.788),
    (0.826, 0.756),
  ]
)
bow = stations(
  [
    (0.15, 2.163),
    (0.163, 2.174),
    (0.199, 2.15),
    (0.239, 2.142),
    (0.361, 2.14),
    (0.415, 2.153),
    (0.473, 2.158),
    (0.507, 2.155),
    (0.557, 2.147),
    (0.578, 2.137),
    (0.642, 2.116),
    (0.699, 2.107),
    (0.82, 2.031),
  ]
)


def face(s, u, y, d=0):
  reach = (bow(y)[0] + NOSE) * (1 - 0.386 * u * u - 0.386 * u**6 - 0.228 * u**17)
  return s * width(y)[0] * u, y, NOSE - reach + d


def hem(u):
  return 0.702 + 0.124 * smooth((u - 0.568) / 0.432)


def bonnet(s, u, t):
  x, y, z = face(s, u, hem(u))
  tailz = OZ - 0.143 * (1 - u * u)
  end = skin(s, OZ, 0.947)
  along = OZ * t + NOSE * (1 - t)
  edge = skin(s, along, 0.947)
  axis = 1 - u**2
  # Hold both boundary curves. Grow the ridges off the tips of the
  # headlamps, then flatten under the resting wipers.
  h = mix(y, end[1] + axis * 0.043, t) + sin(pi * t) * 0.041
  crease = 0.009 * exp(-(((u - 0.588 - 0.274 * t) / 0.028) ** 2)) - 0.007 * exp(
    -(((u - 0.623 - 0.29 * t) / 0.037) ** 2)
  )
  return (
    mix(x, end[0] * u, t) + u**3 * (edge[0] - mix(s * 0.756, end[0], t)),
    h
    + crease * sin(pi * t) ** 0.66
    + u**4 * (edge[1] - (mix(0.826, end[1], t) + sin(pi * t) * 0.041)),
    mix(z, tailz, t),
  )


def stamp(s, key, p, m):
  us = sorted(
    {round(u, 6) for u in samples(0, 1, 46) + [0.588, 0.602, 0.62, 0.855, 0.885, 0.95, 0.978]}
  )
  sheet(
    'Bonnet' + key,
    [[bonnet(s, u, t) for u in us] for t in samples(0, 1, 33)],
    m['coat'],
    p,
    flip=s > 0,
  )
  rail(
    'HoodCut' + key,
    [bonnet(s, 0.593 + 0.289 * t, t) for t in samples(0, 1, 36)],
    0.0026,
    m['gasket'],
    p,
  )
  rail('Leading' + key, [bonnet(s, u, 0) for u in us], 0.0038, m['seal'], p)
  rail('Scuttle' + key, [bonnet(s, u, 1) for u in us], 0.006, m['liner'], p)

  # Side wrap below the bonnet. The small longitudinal return closes the
  # stamp independent of the crown slope.
  def corner(h):
    x, y, z = skin(s, NOSE, h)
    return (x, y, z)

  levels = [
    0.189,
    0.22,
    0.25,
    0.269,
    0.28,
    0.323,
    0.36,
    0.446,
    0.503,
    0.567,
    0.61,
    0.71,
    0.744,
    0.79,
    0.81,
    0.835,
    0.87,
    0.89,
    0.91,
    0.93,
    0.946,
  ]
  link = []
  for k in levels:
    x, y, _ = corner(k)
    link.append(
      [
        face(s, 0.989, y),
        (s * max(abs(x), width(y)[0] * 0.997), y, NOSE - 0.003),
        (x, y, NOSE + 0.003),
      ]
    )
  sheet('Corner' + key, link, m['coat'], p, flip=s > 0)


def lower(s, key, p, m):
  def ribbon(name, rows, finish='coat', seg=24):
    sheet(
      name + key,
      [[face(s, u, y, d) for u in samples(a, b, seg)] for y, a, b, d in rows],
      m[finish],
      p,
      flip=s > 0,
    )

  ribbon(
    'FlatFloor',
    [(0.151, 0, 1, 0.157), (0.1518, 0, 1, 0.002), (0.159, 0, 1, -0.002), (0.167, 0, 1, 0)],
    'dark',
    42,
  )
  ribbon(
    'Lip',
    [
      (0.166, 0, 1, 0),
      (0.176, 0, 1, -0.002),
      (0.185, 0, 1, 0),
      (0.197, 0, 1, 0.001),
      (0.202, 0, 1, 0.001),
      (0.211, 0, 1, 0.006),
      (0.216, 0, 1, 0.023),
    ],
    seg=44,
  )
  ribbon(
    'Valance',
    [
      (0.198, 0, 0.736, 0.062),
      (0.214, 0, 0.715, 0.047),
      (0.361, 0, 0.647, 0.053),
      (0.404, 0, 0.617, 0.058),
    ],
    'gasket',
  )
  ribbon('Radiator', [(0.208, 0, 0.708, 0.073), (0.397, 0, 0.62, 0.104)], 'liner')
  ribbon(
    'Bumper',
    [
      (0.362, 0, 1, 0.073),
      (0.386, 0, 1, 0.017),
      (0.404, 0, 1, 0.005),
      (0.426, 0, 1, 0),
      (0.46, 0, 1, 0),
      (0.473, 0, 1, 0),
      (0.511, 0, 1, 0),
      (0.542, 0, 1, 0),
      (0.56, 0, 1, 0),
      (0.58, 0, 1, 0.002),
    ],
    seg=43,
  )
  ribbon(
    'Duct',
    [
      (0.193, 0.731, 0.992, 0.041),
      (0.243, 0.718, 0.992, 0.051),
      (0.388, 0.693, 0.983, 0.045),
      (0.403, 0.66, 0.987, 0.031),
    ],
    'gloss',
  )
  ribbon(
    'Bridge',
    [
      (0.209, 0.703, 0.89, 0.019),
      (0.21, 0.706, 0.881, -0.001),
      (0.218, 0.706, 0.856, -0.003),
      (0.274, 0.671, 0.797, -0.003),
      (0.364, 0.624, 0.727, -0.002),
      (0.389, 0.607, 0.713, 0.004),
      (0.406, 0.59, 0.707, 0.008),
    ],
    seg=11,
  )
  ribbon(
    'End',
    [
      (0.195, 0.859, 1, 0),
      (0.22, 0.944, 1, -0.001),
      (0.278, 0.973, 1, 0),
      (0.348, 0.974, 1, 0),
      (0.395, 0.955, 1, 0.002),
    ],
    seg=8,
  )
  for j, y in enumerate([0.218, 0.253, 0.289, 0.328, 0.367]):
    end = 0.705 - (y - 0.21) * 0.53
    ribbon(
      'Louvre' + str(j),
      [
        (y - 0.01, 0, end, 0.048),
        (y - 0.003, 0, end, 0.011),
        (y + 0.003, 0, end, 0.011),
        (y + 0.009, 0, end, 0.047),
      ],
      'ebony',
    )
  for j, y in enumerate([0.237, 0.308, 0.375]):
    start = 0.829 - (y - 0.237) * 0.81
    ribbon(
      'Blade' + str(j),
      [
        (y - 0.014, start, 0.976, 0.044),
        (y - 0.007, start, 0.979, 0.002),
        (y + 0.003, start, 0.981, 0.001),
        (y + 0.006, start, 0.981, 0.003),
        (y + 0.017, start, 0.978, 0.036),
      ],
      'ebony',
      13,
    )
    ribbon(
      'Flash' + str(j),
      [(y - 0.001, start, 0.978, 0.0003), (y + 0.002, start, 0.978, 0)],
      'dark',
      13,
    )
  for j, u in enumerate([0.088, 0.224, 0.363, 0.494, 0.6]):
    ribbon(
      'Stay' + str(j),
      [
        (0.211, u, u + 0.009, 0.028),
        (0.272, u, u + 0.009, 0.029),
        (0.337, u, u + 0.009, 0.031),
        (0.389, u, u + 0.009, 0.041),
      ],
      'black',
      2,
    )
  ribbon(
    'Smile',
    [
      (0.57, 0, 0.59, 0.026),
      (0.583, 0, 0.6, 0.008),
      (0.657, 0, 0.634, 0.011),
      (0.707, 0, 0.665, 0.022),
    ],
    'gloss',
  )
  for j, y in enumerate([0.589, 0.654, 0.685]):
    ribbon(
      'Stack' + str(j),
      [
        (y - 0.009, 0, 0.604, 0.011),
        (y, 0, 0.611, 0.002),
        (y + 0.004, 0, 0.61, 0.003),
        (y + 0.01, 0, 0.61, 0.012),
      ],
      'ebony',
    )
  ribbon(
    'Band',
    [
      (0.604, 0, 0.592, 0.01),
      (0.608, 0, 0.596, -0.002),
      (0.615, 0, 0.598, -0.003),
      (0.619, 0, 0.602, 0.009),
    ],
    'cut',
  )
  # Carry the apron right under the outer rising tip. Its return
  # follows the bottom edge of the gasket rather than a straight chord.
  sheet(
    'LipUnderLamp' + key,
    [
      [
        face(
          s,
          0.551 + 0.391 * u,
          mix(0.549, 0.567 + 0.01 * u + 0.034 * smooth((u - 0.55) / 0.45), t),
          0.005 - 0.002 * t,
        )
        for u in samples(0, 1, 30)
      ]
      for t in samples(0, 1, 5)
    ],
    m['coat'],
    p,
    flip=s > 0,
  )
  sheet(
    'BumperFoot' + key,
    [
      [
        (s * 0.741, h, z),
        (s * (0.79 + 0.017 * t), h + 0.002, z),
        (s * (0.83 + 0.013 * t), h + 0.012, z),
        (s * (0.828 + 0.021 * t), 0.203, z),
      ]
      for t in samples(0, 1, 8)
      for h, z in [(0.152 + 0.025 * t, mix(NOSE - 0.002, -1.734, t))]
    ],
    m['coat'],
    p,
    flip=s < 0,
  )
  # Recess outside the upper lenses.
  sheet(
    'Cheek' + key,
    [[face(s, u, mix(0.566, hem(u), t)) for u in samples(0.939, 1, 12)] for t in samples(0, 1, 12)],
    m['coat'],
    p,
    flip=s > 0,
  )
  # Little cap for the headlamp wash jet.
  rail(
    'Wash' + key,
    [
      face(s, u, y, -0.002)
      for u, y in (
        (0.712, 0.532),
        (0.725, 0.548),
        (0.812, 0.548),
        (0.817, 0.522),
        (0.704, 0.52),
        (0.712, 0.532),
      )
    ],
    0.0018,
    m['seal'],
    p,
  )


def lights(s, key, p, m):
  def pt(u, v, d=0):
    y0 = 0.564 + 0.01 * u + 0.034 * smooth((u - 0.55) / 0.45)
    q = mix(0.551 + 0.061 * v, 0.942 + 0.027 * v - 0.025 * v**5, u)
    return face(s, q, mix(y0, hem(q) - 0.003, v), d)

  def panel(name, d, mat, lo=0, hi=1, h0=0, h1=1):
    sheet(
      name + key,
      [[pt(u, v, d) for u in samples(lo, hi, 24)] for v in samples(h0, h1, 10)],
      m[mat],
      p,
      flip=s > 0,
    )

  panel('Bowl', 0.056, 'liner')
  panel('Visor', 0.032, 'black', h0=0.82)
  for k, edge in enumerate((0, 1)):
    strip = [pt(u, edge) for u in samples(0, 1, 25)]
    sheet(
      'SealReturn' + str(k) + key,
      [strip, [(x, y, z + 0.058) for x, y, z in strip]],
      m['dark'],
      p,
      flip=(s > 0) == (k == 1),
    )
    rail('Gasket' + str(k) + key, strip, 0.006, m['gasket'], p)
    rail('Fillet' + str(k) + key, [pt(edge, v) for v in samples(0, 1, 14)], 0.007, m['gasket'], p)
  for j, (u, r) in enumerate(((0.284, 0.046), (0.674, 0.055))):
    tag = str(j) + key
    centre = pt(u, 0.576, 0.012)
    emitter = mount('Main' + tag, centre, p)
    emitter.rotation_euler.z = -s * (0.27 + j * 0.238)
    lathe(
      'Parabola' + tag,
      [
        (0.027, 0.003),
        (0.035, r * 0.7),
        (0.024, r),
        (-0.004, r * 0.945),
        (-0.012, r * 0.841),
        (-0.009, r * 0.75),
        (0.007, r * 0.6),
        (0.012, 0.004),
      ],
      m['reflector'],
      emitter,
      2,
      steps=44,
    )
    lathe(
      'Cone' + tag,
      [
        (-0.008, r * 0.565),
        (-0.015, r * 0.567),
        (-0.016, r * 0.692),
        (-0.011, r * 0.776),
        (0.018, r * 0.862),
        (0.018, r * 0.666),
      ],
      m['dark'],
      emitter,
      2,
      steps=42,
    )
    lathe(
      ('Head_' if j else 'High_') + key,
      [
        (0.001, 0.0003),
        (0.002, r * 0.583),
        (-0.013, r * 0.582),
        (-0.017, r * 0.455),
        (-0.022, r * 0.223),
        (-0.023, 0.0003),
      ],
      m['head'] if j else m['lens'],
      emitter,
      2,
      steps=40,
    )
    for i, shift in enumerate([0.012, -0.003]):
      rail(
        'Lightpipe' + str(i) + tag,
        [
          pt(u + a, v, shift)
          for a, v in (
            (-0.16, 0.875),
            (-0.17, 0.725),
            (-0.16, 0.361),
            (-0.145, 0.292),
            (-0.095, 0.278),
            (0.126, 0.278),
            (0.158, 0.332),
            (0.166, 0.469),
            (0.163, 0.8),
          )
        ],
        0.012 if not i else 0.007,
        m['reflector'] if not i else m['head'],
        p,
      )
  rail('Spear' + key, [pt(u, 0.263, -0.005) for u in samples(0, 0.854, 19)], 0.0045, m['foil'], p)
  panel('Sidelight', 0.003, 'pin', 0.882, 0.986, 0.26, 0.89)
  x, y, z = pt(0.447, 0.111)
  sig = mount('Blink' + key, (x, y, z), p)
  sheet(
    'Signal_F' + key,
    [
      [(a - x, b - y, c - z) for a, b, c in [pt(u, t, -0.001) for u in samples(0.038, 0.828, 20)]]
      for t in (0.094, 0.142)
    ],
    m['signal'],
    sig,
    flip=s > 0,
  )
  panel('OuterLens', -0.016, 'prism')


def nose(coach, sight, m):
  p = mount('LeadingEdge', parent=coach)
  for s, key in ((1, 'R'), (-1, 'L')):
    stamp(s, key, sight, m)
    lower(s, key, p, m)
    lights(s, key, p, m)
  # No marque lettering. The centre boss carries a slotted turbine motif.
  lathe(
    'CentreBoss',
    [(0.022, 0.002), (0.022, 0.087), (-0.009, 0.086), (-0.015, 0.073), (-0.015, 0.001)],
    m['gloss'],
    p,
    2,
    (0, 0.645, -2.132),
    64,
  )
  lathe(
    'LipBoss',
    [(0, 0.072), (-0.007, 0.072), (-0.008, 0.076), (-0.005, 0.08), (0.006, 0.08), (0.007, 0.073)],
    m['foil'],
    p,
    2,
    (0, 0.645, -2.148),
    64,
  )
  for j in range(3):
    block(
      'Slash' + str(j),
      ((j - 1) * 0.029, 0.645, -2.152),
      (0.011, 0.091 if j == 1 else 0.063, 0.008),
      m['cut'],
      p,
      0.003,
      (0, 0, -0.385),
    )
  block('USPlinth', (0, 0.492, -2.162), (0.329, 0.164, 0.025), m['liner'], p, 0.005)
  block('ShowPanel', (0, 0.493, -2.177), (0.306, 0.15, 0.006), m['dark'], p, 0.002)
