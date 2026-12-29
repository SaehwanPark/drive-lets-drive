"""Deck, two-stage wing and its factory high-mounted stop strip."""

from kit import block, lathe, mount, rail, sheet

from .roof import windshield
from .section import SIDES, at, belt, mix, section, smooth, steps


def deck(u, v):
  h, x, _ = belt(mix(1.62, 2.027, v))
  _, _, z = windshield(u, 0, True)
  return x * u, h + (1 - u * u) * mix(0.017, 0.014, v), mix(z, 2.027 + 0.06 * (1 - u * u), v)


def lid(waist, m):
  root = mount('Lid', parent=waist)
  us = steps(-1, 1, 42)
  sheet('Luggage', [[deck(u, v) for u in us] for v in steps(0, 1, 19)], m['coat'], root, flip=True)
  for key, s in SIDES:
    rail('LidCut' + key, [deck(s * 0.945, v) for v in steps(0, 1, 19)], 0.0027, m['seal'], root)
  # Projecting lip above the number plate. The shoulders taper inwards;
  # the combination lenses will occupy the other half of this seam.
  profile = [
    (0.651, 2.08, 0.468),
    (0.666, 2.101, 0.48),
    (0.688, 2.114, 0.486),
    (0.716, 2.115, 0.492),
    (0.722, 2.112, 0.496),
    (0.729, 2.09, 0.499),
    (0.743, 2.061, 0.504),
    (0.87, 2.057, 0.563),
    (0.886, 2.066, 0.571),
    (0.89, 2.114, 0.572),
    (0.899, 2.121, 0.575),
    (0.945, 2.117, 0.591),
    (0.988, 2.108, 0.606),
    (1.007, 2.101, 0.611),
    (1.022, 2.098, 0.612),
    (1.031, 2.087, 0.612),
  ]
  rows = []
  for y, z, w in profile:
    rows.append(
      [
        (
          u * w,
          y - 0.014 * u * u * smooth((y - 0.964) / 0.057),
          z - 0.060 * u * u * smooth((y - 0.68) / 0.269),
        )
        for u in us
      ]
    )
  sheet('Trunk', rows, m['coat'], root)
  for k, s in SIDES:
    edge = [r[0 if s < 0 else -1] for r in rows]
    rail('CutEnd' + k, edge, 0.0027, m['gasket'], root)
    sheet(
      'Return' + k,
      [[(x, y, z), (x + s * 0.012, y, z - 0.048)] for x, y, z in edge],
      m['dark'],
      root,
      flip=s < 0,
    )
    sheet(
      'InnerRebate' + k,
      [
        [(x, y, z - 0.003), (x - s * 0.035, y, z - 0.015), (x - s * 0.035, y, z - 0.123)]
        for x, y, z in edge
      ],
      m['dark'],
      root,
      flip=s > 0,
    )
  block('PlateFrame', (0, 0.806, 2.072), (0.343, 0.173, 0.021), m['dark'], root, 0.005)
  block('Registration', (0, 0.806, 2.084), (0.33, 0.165, 0.007), m['reflector'], root, 0.0028)
  for k, s in SIDES:
    block('Wash' + k, (s * 0.083, 0.889, 2.089), (0.06, 0.009, 0.029), m['reverse'], root, 0.003)
  lathe(
    'LockBarrel',
    [(0, 0.017), (0.004, 0.017), (0.006, 0.011), (0.006, 0.004), (0, 0.004)],
    m['foil'],
    root,
    axis=2,
    center=(0.314, 0.804, 2.058),
    steps=28,
  )
  # Simple metal pull and an inset in place of marque badges.
  block('CatchPlinth', (0, 0.949, 2.119), (0.07, 0.02, 0.005), m['dark'], root, 0.002)
  block('CatchTrim', (0, 0.948, 2.122), (0.064, 0.012, 0.003), m['foil'], root, 0.001)


def blade(upper, t, u):
  a = abs(u)
  if upper:
    y = 1.262 - 0.004 * a * a
    z = mix(1.957, 2.105, t) + 0.002 * a * a
    w = 0.668 - 0.025 * t
    height = at(t, [(0, -0.006), (0.115, 0), (0.472, 0.001), (0.83, 0.009), (1, 0.018)])[0]
    d = 0.009 + 0.012 * (1 - t)
  else:
    y = 1.106 - 0.039 * a * a
    z = mix(1.796, 2.105, t) + 0.002 * a * a
    w = 0.677 - 0.039 * t
    height = at(t, [(0, -0.018), (0.27, -0.008), (0.813, 0.002), (1, 0.009)])[0]
    d = 0.016 + 0.017 * (1 - t) + 0.013 * a * a
  return u * w, y + height, z, d


def vane(root, m, upper):
  name = 'Upper' if upper else 'Lower'
  rows = []
  for u in steps(-1, 1, 42):
    edge = []
    for t, h in [
      (0, 0.45),
      (0.009, 0.83),
      (0.032, 0.96),
      (0.089, 1),
      (0.22, 1),
      (0.452, 1),
      (0.721, 1),
      (0.935, 1),
      (0.995, 0.91),
      (1, 0.48),
      (0.996, 0.116),
      (0.957, 0.03),
      (0.683, 0),
      (0.45, 0),
      (0.23, 0),
      (0.128, 0.014),
      (0.056, 0.056),
      (0.018, 0.18),
    ]:
      x, y, z, d = blade(upper, t, u)
      edge.append((x, y - d * (1 - h), z))
    rows.append(edge)
  section(name + 'Airfoil', rows, m['coat'], root, soft=True)


def build(waist, m):
  lid(waist, m)
  wing = mount('Wicker', parent=waist)
  vane(wing, m, True)
  vane(wing, m, False)
  for side, s in SIDES:
    shoe = [
      (1.713, 0.518, 0.53),
      (1.751, 0.503, 0.562),
      (1.842, 0.506, 0.602),
      (1.97, 0.52, 0.608),
      (2.018, 0.54, 0.595),
      (2.04, 0.561, 0.585),
    ]
    section(
      'Plinth' + side,
      [
        [
          (s * x, y, z)
          for x, y in [
            (a, 1.013),
            (b, 1.012),
            (b + 0.003, 1.034),
            (b - 0.003, 1.046),
            (a + 0.018, 1.084),
            (a + 0.004, 1.073),
          ]
        ]
        for z, a, b in shoe
      ],
      m['coat'],
      wing,
      soft=True,
    )
    # Vertical plate narrows across the car as it sweeps back.
    outline = [
      (1.683, 1.028),
      (1.704, 1.057),
      (1.771, 1.106),
      (1.897, 1.214),
      (1.941, 1.247),
      (1.987, 1.269),
      (2.044, 1.279),
      (2.111, 1.28),
      (2.124, 1.273),
      (2.121, 1.224),
      (2.111, 1.113),
      (2.104, 1.068),
      (2.079, 1.048),
      (2.032, 1.038),
      (1.869, 1.029),
    ]

    def point(z, h, d, s=s):
      return (
        s * (0.706 - 0.064 * (z - 1.683) / 0.441 + 0.022 * smooth((h - 1.04) / 0.17) + d),
        h,
        z,
      )

    section(
      'Stabilizer' + side,
      [[point(z, h, d) for z, h in outline] for d in (-0.038, 0)],
      m['coat'],
      wing,
      bevel=0.007,
    )
    section(
      'WingFoot' + side,
      [
        [
          (s * x, h, z)
          for x, h in [
            (0.535, 1.027),
            (0.606, 1.024),
            (0.681 - 0.031 * t, 1.038),
            (0.686 - 0.031 * t, 1.068),
            (0.601, 1.079),
            (0.556, 1.063),
          ]
        ]
        for t in steps(0, 1, 14)
        for z in [mix(1.775, 2.039, t)]
      ],
      m['coat'],
      wing,
      soft=True,
    )
    for j, (z, h) in enumerate(((1.974, 1.237), (2.077, 1.241))):
      lathe(
        'AnglePin' + side + str(j),
        [(0, 0.009), (0.003, 0.01), (0.005, 0.007), (0.004, 0.003), (0, 0.003)],
        m['dark'],
        wing,
        center=point(z, h, 0),
        steps=20,
      )
  block('HighChannel', (0, 1.106, 2.106), (0.552, 0.023, 0.016), m['lacquer'], wing, 0.006)
  block('HighStop', (0, 1.106, 2.113), (0.537, 0.012, 0.007), m['stop'], wing, 0.002)
  for i in range(-13, 14):
    block('Diode' + str(i), (i * 0.0196, 1.106, 2.116), (0.012, 0.008, 0.002), m['run'], wing)
