"""Curved bumper, dark slats, paired rolled outlets and flat lower face."""

from kit import block, mount, rail, sheet
from profiles import closed, mix, oval, samples, smooth, stations

from .skin import BACK, port
from .tail import BASE

curve = stations(
  [
    (0.292, 2.133),
    (0.31, 2.15),
    (0.35, 2.173),
    (0.375, 2.188),
    (0.4, 2.204),
    (0.437, 2.215),
    (0.471, 2.213),
    (0.502, 2.20),
    (0.533, 2.158),
    (0.547, 2.135),
    (0.589, 2.125),
    (0.623, 2.124),
  ]
)


def form(s, u, y):
  pos = y + 0.052 * smooth((u - 0.355) / 0.116) * (1 - smooth((y - 0.292) / 0.157)) * (
    1 - smooth((u - 0.842) / 0.158)
  )
  x = port(s, pos, BACK)[0] * u
  z = mix(curve(y)[0], BACK, u**3)
  z -= 0.051 * (1 - smooth((u - 0.243) / 0.047)) * (1 - smooth((y - 0.395) / 0.042))
  y = pos
  return x, y, z


def bumper(waist, m):
  node = mount('Valance', parent=waist)
  vent = mount('Slats', parent=waist)
  for lab, s in [('L', -1), ('R', 1)]:
    rows = [
      [form(s, u, y) for u in samples(0, 1, 72)] for y in sorted(samples(0.292, BASE, 34) + [0.437])
    ]
    sheet('Wrap' + lab, rows, m['coat'], node, flip=s < 0)
    rail('Joint' + lab, [form(s, u, 0.551) for u in samples(0, 1, 53)], 0.0027, m['gasket'], node)
    sheet(
      'Underturn' + lab,
      [rows[0], [(x, y - 0.016, z - 0.058) for x, y, z in rows[0]]],
      m['coat'],
      node,
      flip=s > 0,
    )
    ends = []
    for u in samples(0.864, 1, 16):
      x, y, z = form(s, u, 0.292)
      ends.append(
        [
          (x, y, z),
          (x, y - 0.037, z - 0.023),
          (x - s * 0.028, y - 0.079, z - 0.066),
          (x - s * 0.069, y - 0.094, z - 0.187),
        ]
      )
    sheet('HaunchEnd' + lab, ends, m['coat'], node, flip=s < 0)
    rail('UndertrayLip' + lab, [(x, y - 0.003, z) for x, y, z in rows[0]], 0.004, m['soot'], vent)
    block(
      'EndRib' + lab,
      (s * 0.438, 0.253, 2.08),
      (0.044, 0.135, 0.147),
      m['seal'],
      vent,
      0.016,
      (-0.359, 0, 0),
    )
  block('RearStay', (0, 0.352, 2.145), (0.367, 0.193, 0.034), m['gasket'], node, 0.009)
  block('Registration', (0, 0.35, 2.164), (0.324, 0.158, 0.007), m['reflector'], node, 0.003)
  for k, x in enumerate([-0.11, 0.11]):
    block('Tab' + str(k), (x, 0.444, 2.149), (0.066, 0.019, 0.025), m['lens'], node, 0.006)
  block('Shroud', (0, 0.274, 2.002), (0.963, 0.181, 0.125), m['soot'], vent, 0.027)
  for k in range(4):
    rows = []
    for u in samples(-1, 1, 24):
      y = 0.187 + 0.032 * k + 0.018 * u**2
      z = 2.101 - 0.059 * u * u + 0.009 * k
      rows.append(
        [
          (0.486 * u, y + dy, z + dz)
          for dy, dz in [
            (-0.008, -0.056),
            (-0.007, 0.006),
            (0.003, 0.009),
            (0.009, 0.003),
            (0.01, -0.057),
          ]
        ]
      )
    closed('OutletBlade' + str(k), rows, m['black'], vent)


def outlet(waist, m):
  node = mount('Silencer', parent=waist)
  block('Resonator', (0, 0.287, 1.827), (1.119, 0.219, 0.264), m['iron'], node, 0.078)
  for lab, s in [('L', -1), ('R', 1)]:
    rail(
      'Feed' + lab,
      [
        (s * 0.198, 0.301, 1.119),
        (s * 0.297, 0.249, 1.357),
        (s * 0.191, 0.219, 1.655),
        (s * 0.236, 0.267, 1.836),
      ],
      0.033,
      m['iron'],
      node,
      steps=16,
    )
    rail(
      'Elbow' + lab,
      [
        (s * 0.431, 0.297, 1.803),
        (s * 0.528, 0.279, 1.824),
        (s * 0.593, 0.237, 1.893),
        (s * 0.611, 0.217, 1.963),
        (s * 0.611, 0.216, 2.031),
      ],
      0.034,
      m['iron'],
      node,
      steps=20,
    )

    def ring(z, r, h, s=s):
      return [(s * 0.611 + r * u, 0.216 + h * v, z - 0.016 * u * s) for u, v in oval(40, 0.941)]

    for j, (name, mat, sections) in enumerate(
      [
        (
          'Sleeve',
          'iron',
          [
            (1.942, 0.04, 0.036),
            (1.991, 0.061, 0.039),
            (2.08, 0.067, 0.039),
            (2.124, 0.068, 0.039),
          ],
        ),
        (
          'Rolled',
          'foil',
          [
            (2.118, 0.068, 0.039),
            (2.166, 0.069, 0.04),
            (2.172, 0.067, 0.039),
            (2.174, 0.065, 0.037),
            (2.172, 0.062, 0.034),
            (2.166, 0.061, 0.033),
            (2.149, 0.061, 0.033),
          ],
        ),
        (
          'Flue',
          'soot',
          [
            (2.155, 0.061, 0.033),
            (2.057, 0.058, 0.032),
            (2.012, 0.051, 0.03),
            (1.991, 0.003, 0.003),
          ],
        ),
      ]
    ):
      sheet(name + lab, [ring(*seq) for seq in sections], m[mat], node, wrap=True)
    closed(
      'SootPlug' + lab,
      [ring(2.063, 0.057, 0.031), ring(2.07, 0.057, 0.031)],
      m['soot'],
      node,
      soft=False,
    )
    block(
      'PipeCover' + lab, (s * 0.599, 0.293, 1.993), (0.223, 0.079, 0.157), m['soot'], node, 0.022
    )
    for i, t in enumerate([0.243, 0.414]):
      block(
        'Band' + lab + str(i), (s * t, 0.278, 1.819), (0.022, 0.223, 0.27), m['dark'], node, 0.009
      )
  return node


def pan(waist, m):
  node = mount('Underside', parent=waist)
  for j, (a, b, w) in enumerate(
    [
      (-2.124, -1.651, 0.677),
      (-1.703, -0.881, 0.443),
      (-0.904, 0.901, 0.718),
      (0.861, 1.679, 0.443),
      (1.649, 1.979, 0.511),
    ]
  ):
    drop = 0.073 if j == 4 else 0
    block(
      'Floor' + str(j),
      (0, 0.171 + drop, (a + b) / 2),
      (w * 2, 0.072, b - a),
      m['seal'],
      node,
      0.026,
    )
    for i, u in enumerate(samples(-0.66, 0.66, 6)):
      block(
        f'Stiffener{j}_{i}',
        (w * u, 0.141 + drop, (a + b) / 2),
        (0.038, 0.015, (b - a) * 0.848),
        m['soot'],
        node,
        0.003,
      )
  block('FrontTank', (0, 0.391, -1.557), (0.888, 0.427, 0.563), m['liner'], node, 0.071)
  block('PedalPan', (0, 0.396, -0.847), (0.889, 0.45, 0.161), m['soot'], node, 0.041)
  block('Radiator', (0, 0.367, -1.926), (1.311, 0.297, 0.132), m['soot'], node, 0.04)
  for lab, s in [('L', -1), ('R', 1)]:
    for k, z in enumerate((-1.265, 1.265)):
      for j, y in enumerate((0.195, 0.39)):
        rail(
          f'Link{lab}{k}{j}',
          [(s * 0.349, y, z - 0.172), (s * 0.62, y, z), (s * 0.349, y, z + 0.172)],
          0.018,
          m['iron'],
          node,
        )
    rail(
      'Shaft' + lab,
      [(s * 0.316, 0.31, 1.128), (s * 0.493, 0.326, 1.227), (s * 0.736, 0.316, 1.265)],
      0.022,
      m['dark'],
      node,
    )
    rail(
      'Coolant' + lab,
      [(s * 0.366, 0.212, -1.793), (s * 0.37, 0.206, 0.857), (s * 0.286, 0.296, 1.094)],
      0.017,
      m['iron'],
      node,
    )


def build(waist, m):
  bumper(waist, m)
  outlet(waist, m)
  pan(waist, m)
