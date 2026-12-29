"""Under-spoiler, intercooler grille surround and the closed fog lamp pads."""

from math import pi, sin

from kit import block, mount, rail, sheet

from .metal import SIDES, mix, press, profile, roll, steps


# Nominal transverse distance along the bumper. Beyond 750 mm this
# follows the return around the bumper corner into the wheel opening.
def skin(x, y, recess=0):
  sign = -1 if x < 0 else 1
  a = abs(x)
  rise = max(0, y - 0.527)
  curl = profile(
    y,
    [
      (0.161, 0.004),
      (0.19, 0),
      (0.224, 0.008),
      (0.243, 0.018),
      (0.269, 0.015),
      (0.467, 0),
      (0.499, 0.004),
      (0.52, 0.016),
      (0.564, 0.055),
    ],
  )
  nose = profile(
    a,
    [
      (0, -2.175),
      (0.29, -2.162),
      (0.486, -2.144),
      (0.736, -2.069),
      (0.832, -1.992),
      (1.04, -1.641),
    ],
  )
  straight = (
    profile(a, [(0.736, 0.736), (0.789, 0.781), (0.833, 0.798), (0.911, 0.814), (1.04, 0.824)])
    if a > 0.736
    else a
  )
  bend = min(1, max(0, (a - 0.721) / 0.22))
  z = nose + (recess + curl) * (1 - bend)
  return sign * (straight - (recess + curl) * bend + rise * 0.175), y, z


def face(parent, name, mat, x, y, d=0):
  sheet(name, [[skin(u, t, d) for u in x] for t in y], mat, parent, flip=True)


def borders(cover, m, node, x, y, name, w, h):
  rows = []
  for r, w0, h0, z in [
    (0.018, w + 0.009, h + 0.007, 0.0025),
    (0.017, w, h, -0.002),
    (0.014, w - 0.011, h - 0.012, -0.008),
    (0.013, w - 0.034, h - 0.023, -0.011),
  ]:
    rows.append([skin(x + a, y + b, z) for a, b in roll(w0, h0, r, 6)])
  press('Bezel' + name, rows, m['coat' if cover else 'sill'], node)
  rail('Bead' + name, rows[0] + rows[0][:1], 0.0029, m['cord'], node, steps=7)
  return rows


def recess(s, k, node, m):
  panel = mount('Pad' + k, parent=node)
  edges = []
  for t in steps(0.246, 0.471, 17):
    u = (t - 0.246) / 0.225
    lo = 0.425 - 0.026 * u
    hi = 0.669 + 0.097 * u + 0.025 * sin(pi * u)
    edges.append((lo, hi, t))
  sheet(
    'Blister' + k,
    [[skin(s * mix(0.369, a, u), y, 0) for u in steps(0, 1, 5)] for a, b, y in edges],
    m['coat'],
    node,
    flip=s > 0,
  )
  sheet(
    'Cheek lip' + k,
    [[skin(s * mix(b, 0.796, u), y) for u in steps(0, 1, 5)] for a, b, y in edges],
    m['coat'],
    node,
    flip=s > 0,
  )
  for j in (0, 1):
    sheet(
      'Brake well' + k + str(j),
      [
        [
          skin(s * (row[j] + (0.007 if not j else -0.007) * q), row[2], q * 0.067)
          for q in [0, 0.08, 0.13, 0.32, 1]
        ]
        for row in edges
      ],
      m['coat'],
      panel,
      flip=(s > 0) == bool(j),
    )
  sheet(
    'Inlet' + k,
    [[skin(s * mix(a, b, u), y, 0.05) for u in steps(0, 1, 11)] for a, b, y in edges],
    m['pit'],
    node,
    flip=s > 0,
  )
  for j in range(5):
    y = 0.262 + 0.015 * j
    rail(
      'Brake rib' + k + str(j),
      [skin(s * u, y, 0.03) for u in steps(0.543, 0.66 + j * 0.007, 9)],
      0.0048,
      m['sill'],
      panel,
      steps=6,
    )
  for j, row in enumerate([edges[0], edges[-1]]):
    sheet(
      'Mould' + k + str(j),
      [[skin(s * mix(row[0], row[1], u), row[2], d) for u in steps(0, 1, 16)] for d in [0, 0.063]],
      m['coat'],
      panel,
      flip=(s < 0) == bool(j),
    )
  sheet(
    'Divider' + k,
    [
      [skin(s * u, y, d) for u in steps(0.439, 0.735, 15)]
      for y, d in [
        (0.328, 0.028),
        (0.333, 0.004),
        (0.338, 0.0003),
        (0.352, 0.0002),
        (0.357, 0.005),
        (0.36, 0.035),
      ]
    ],
    m['coat'],
    panel,
    flip=s > 0,
  )
  face(
    panel,
    'Cover pan' + k,
    m['sill'],
    steps(s * 0.394, s * 0.607, 10),
    steps(0.258, 0.457, 6),
    0.013,
  )
  x = s * 0.511
  # The moulded cover is plain. No maker's logos or option lamps.
  press(
    'Blanking plate' + k,
    [
      [skin(x + a, 0.359 + b, d) for a, b in roll(0.19 - 0.006 * j, 0.204 - 0.005 * j, 0.042, 8)]
      for j, d in enumerate([0.027, 0.006, 0.003, -0.001])
    ],
    m['coat'],
    panel,
  )
  for idx, v in enumerate([-0.065, 0.069]):
    block(
      'Screw' + k + str(idx),
      skin(x + v, 0.272, -0.002),
      (0.008, 0.008, 0.006),
      m['steel'],
      panel,
      0.002,
    )
  sx, sy = s * 0.676, 0.406
  borders(False, m, panel, sx, sy, k, 0.137, 0.084)
  signal = mount('Signal_F' + k, skin(sx, sy, -0.012), panel)
  pivot = skin(sx, sy, -0.012)
  press(
    'Repeater lens' + k,
    [
      [
        tuple(v - r for v, r in zip(skin(sx + a, sy + b, z), pivot))
        for a, b in roll(0.121 - 0.005 * j, 0.071 - 0.005 * j, 0.016, 5)
      ]
      for j, z in enumerate([-0.007, -0.014, -0.017])
    ],
    m['signal'],
    signal,
  )
  for j, u in enumerate(steps(-0.05, 0.05, 9)):
    rail(
      'Prism' + k + str(j),
      [skin(sx + u, sy + t, -0.018) for t in [-0.024, 0.024]],
      0.0014,
      m['smoked'],
      panel,
      steps=5,
    )


def intake(node, m):
  for s, k in SIDES:
    sheet(
      'Mouth wall' + k,
      [
        [
          skin(s * u, h, d)
          for u, d in [(0.369, 0), (0.36, 0.004), (0.354, 0.01), (0.342, 0.037), (0.315, 0.125)]
        ]
        for h in steps(0.246, 0.471, 16)
      ],
      m['coat'],
      node,
      flip=s < 0,
    )
  for j, y in enumerate([0.246, 0.471]):
    sheet(
      'Throat' + str(j),
      [
        [skin(u, y + (1 - 2 * j) * d * 0.111, d) for u in steps(-0.369, 0.369, 30)]
        for d in [0, 0.005, 0.016, 0.061, 0.127]
      ],
      m['liner'],
      node,
      flip=j == 0,
    )
  block('Radiator backing', (0, 0.36, -1.989), (0.784, 0.271, 0.04), m['pit'], node, 0.007)
  face(node, 'Radiator', m['pit'], steps(-0.369, 0.369, 28), [0.233, 0.496], 0.119)
  for i, y in enumerate(steps(0.269, 0.447, 19)):
    rail(
      'Cooling' + str(i),
      [skin(x, y, 0.11) for x in steps(-0.338, 0.338, 15)],
      0.0022,
      m['iron'],
      node,
      steps=5,
    )
  for i, x in enumerate(steps(-0.312, 0.312, 6)):
    block(
      'Square tube' + str(i), skin(x, 0.363, 0.083), (0.012, 0.2, 0.022), m['crush'], node, 0.004
    )
  sheet(
    'Crossbar',
    [
      [skin(x, y, d) for x in steps(-0.367, 0.367, 32)]
      for y, d in [
        (0.327, 0.037),
        (0.332, 0.016),
        (0.339, 0.013),
        (0.351, 0.013),
        (0.359, 0.018),
        (0.364, 0.039),
      ]
    ],
    m['coat'],
    node,
    flip=True,
  )
  block('Number plinth', (0, 0.397, -2.158), (0.344, 0.17, 0.021), m['sill'], node, 0.007)
  block('Front enamel', (0, 0.397, -2.17), (0.329, 0.156, 0.006), m['pike'], node, 0.002)
  for s, k in SIDES:
    block(
      'Fastener' + k, (s * 0.105, 0.449, -2.1735), (0.013, 0.013, 0.002), m['file'], node, 0.00065
    )


def apron(node, m):
  xs = steps(-1.04, 1.04, 104)
  face(node, 'Corners', m['coat'], xs, [0.471, 0.478, 0.496, 0.51, 0.528, 0.54, 0.55])
  sheet(
    'Shoulder land',
    [[skin(u, 0.55 + q * 0.007, q * 0.084) for u in xs] for q in [0, 0.1, 0.26, 1]],
    m['coat'],
    node,
    flip=True,
  )
  face(
    node, 'Spoiler', m['coat'], xs, [0.163, 0.167, 0.173, 0.191, 0.209, 0.225, 0.233, 0.241, 0.246]
  )
  sheet(
    'Undertray',
    [
      [skin(u, 0.163 + q * 0.01, q * 0.213) for u in steps(-0.84, 0.84, 50)]
      for q in [0, 0.052, 0.5, 1]
    ],
    m['liner'],
    node,
  )
  for s, k in SIDES:
    face(node, 'Return' + k, m['coat'], steps(s * 0.796, s * 1.04, 19)[::s], steps(0.246, 0.471, 9))
    rail(
      'Division' + k,
      [skin(s * u, 0.236, -0.0001) for u in steps(0.366, 1.04, 32)],
      0.0024,
      m['deep'],
      node,
    )
    openings = [
      [skin(s * 0.554 + u, 0.202 + y, d) for u, y in roll(w, h, 0.008, 4)]
      for w, h, d in [(0.123, 0.028, -0.002), (0.116, 0.023, -0.006)]
    ]
    press('Slot' + k, openings, m['pit'], node)
    recess(s, k, node, m)
  intake(node, m)
