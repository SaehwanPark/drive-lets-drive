"""Three cooling mouths, inset fog lamps and clear prismatic indicators."""

from kit import block, mount, rail, sheet
from profiles import closed, glaze, mix, oval, samples, smooth

from .projectors import point
from .skin import FRONT, port


def bumper(s, u, y):
  x = port(s, y, FRONT)[0]
  recess = 0.009 * smooth((0.346 - y) / 0.113) + 0.016 * smooth((y - 0.409) / 0.091)
  recess += (
    0.022
    * (1 - smooth((u - 0.223) / 0.148))
    * smooth((y - 0.354) / 0.018)
    * (1 - smooth((y - 0.43) / 0.051))
  )
  return u * x, y, -2.215 + 0.171 * u**3.4 + recess * (1 - u**3.4)


def offset(p, d):
  x, y, z = p
  return x, y, z + d


def corner(label, s, u, h, dx, dy, parent, m):
  # Small concave fillets where the rolled lips turn into the duct.
  from math import cos, pi, sin

  rows = []
  for v in samples(0, 1, 10):
    a = smooth(v) * pi / 2
    end = bumper(s, u + dx * (1 - cos(a)), h + dy * (1 - sin(a)))
    start = bumper(s, u, h)
    rows.append([start, offset(end, -0.00076), offset(end, 0.0045), offset(end, 0.028)])
  # A fan around the corner avoids collapsed quads on the boundary.
  from kit import mesh

  points = [rows[0][0]] + [r[1] for r in rows]
  faces = [(0, i + 1, i + 2) for i in range(len(rows) - 1)]
  if (dx * dy > 0) == (s < 0):
    faces = [face[::-1] for face in faces]
  mesh(label, points, faces, m['coat'], parent)
  sheet('Wall' + label, [r[1:] for r in rows], m['coat'], parent, flip=(dx * dy > 0) == (s > 0))


def rim(label, s, a, b, lo, hi, depth, parent, m):
  # Leave the centre of the mouth open. The bottom and side surfaces
  # return into the bumper at their own depth.
  grid = [[bumper(s, u, y) for u in samples(a, b, 18)] for y in samples(lo, hi, 9)]
  for j, row in enumerate([grid[0], grid[-1], [r[0] for r in grid], [r[-1] for r in grid]]):
    if a == 0 and j == 2:
      continue
    sheet(
      'Return' + label + str(j),
      [[offset(p, d) for p in row] for d in [0.0, 0.003, 0.014, depth]],
      m['coat'],
      parent,
      flip=(s > 0) == (j in [0, 3]),
    )
  w = 0.021 if label.startswith('Side') else 0.035
  for i, u in enumerate((a, b)):
    if u == 0:
      continue
    for k, y in enumerate([lo, hi]):
      corner(
        f'Arc{label}{i}{k}', s, u, y, w * (-1 if i else 1), w * 0.74 * (-1 if k else 1), parent, m
      )
  sheet(
    'Tunnel' + label,
    [[offset(p, depth) for p in row] for row in grid],
    m['soot'],
    parent,
    flip=s > 0,
  )


def marker(s, lab, node, m):
  rim('Side' + lab, s, 0.527, 0.959, 0.402, 0.489, 0.046, node, m)

  def surface(name, a, b, lo, hi, d, mat):
    pivot = offset(bumper(s, (a + b) / 2, (lo + hi) / 2), d)
    lamp = mount(name + 'Datum' + lab, pivot, node)

    def local(u, y):
      return tuple(p - q for p, q in zip(offset(bumper(s, u, y), d), pivot, strict=True))

    sheet(
      name + lab,
      [[local(u, y) for u in samples(a, b, 21)] for y in samples(lo, hi, 3)],
      m[mat],
      lamp,
      flip=s > 0,
    )

  surface('Field', 0.532, 0.951, 0.407, 0.483, 0.037, 'reflector')
  surface('Signal_F', 0.648, 0.824, 0.415, 0.475, 0.031, 'signal')
  surface('FogWindow', 0.539, 0.944, 0.409, 0.481, 0.014, 'prism')
  for j, t in enumerate(samples(0.545, 0.94, 35)):
    start = 0.411 if j % 3 else 0.42
    rail(
      f'Prism{lab}{j}',
      [offset(bumper(s, t, y), 0.019) for y in samples(start, 0.48, 6)],
      0.0018 if j % 5 else 0.0027,
      m['lens'] if j % 2 else m['foil'],
      node,
      steps=6,
    )
  for j, t in enumerate(samples(0.413, 0.478, 5)):
    rail(
      f'Cutline{lab}{j}',
      [offset(bumper(s, u, t), 0.013) for u in samples(0.539, 0.943, 23)],
      0.00136,
      m['foil'],
      node,
      steps=6,
    )


def fog(s, lab, node, m):
  rim('Fog' + lab, s, 0.606, 0.94, 0.215, 0.338, 0.113, node, m)
  for j, (d, e, w, h, mat) in enumerate(
    [
      (0.093, 0.034, 0.085, 0.057, 'seal'),
      (0.053, 0.024, 0.077, 0.048, 'iron'),
      (0.046, 0.022, 0.072, 0.044, 'lens'),
      (0.032, 0.017, 0.069, 0.039, 'crystal'),
    ]
  ):
    closed(
      f'FogLamp{lab}{j}',
      [
        [offset(bumper(s, 0.731 + u * w / 0.76, 0.274 + v * h), z) for u, v in oval(24, 0.37)]
        for z in [d, e + 0.006, e]
      ],
      m[mat],
      node,
    )
  for k, u in enumerate(samples(0.656, 0.811, 12)):
    rail(
      'Flute' + lab + str(k),
      [offset(bumper(s, u, y), 0.020) for y in samples(0.247, 0.303, 4)],
      0.0016,
      m['foil'] if k % 2 else m['iron'],
      node,
      steps=6,
    )


def build(waist, m):
  m['prism'] = glaze('RibGlass', 0xAFBBC0, 0.497, 0.142, 0.37)
  node = mount('Lip', parent=waist)
  for lab, s in [('L', -1), ('R', 1)]:
    for k, (a, b, lo, hi) in enumerate(
      [
        (0, 1, 0.168, 0.215),
        (0.531, 0.606, 0.215, 0.338),
        (0.94, 1, 0.215, 0.338),
        (0.531, 1, 0.338, 0.369),
        (0, 1, 0.369, 0.402),
        (0, 0.527, 0.402, 0.489),
        (0.959, 1, 0.402, 0.489),
      ]
    ):
      sheet(
        f'Bumper{lab}{k}',
        [
          [bumper(s, u, h) for u in samples(a, b, 36 if b - a > 0.4 else 7)]
          for h in samples(lo, hi, 6)
        ],
        m['coat'],
        node,
        flip=s > 0,
      )
    top = []
    for u in samples(0, 1, 52):
      x0, y0, z0 = bumper(s, u, 0.489)
      x1, y1, z1 = point(s, u, FRONT)
      top.append(
        [(mix(x0, x1, t), mix(y0, y1, t**0.68), mix(z0, z1, t**1.48)) for t in samples(0, 1, 13)]
      )
    sheet('Wedge' + lab, top, m['coat'], node, flip=s < 0)
    # Shape the lip as a return beneath the entire inlet, not an
    # extension beyond the end planes of the car.
    rows = []
    for u in samples(0, 1, 40):
      x, y, z = bumper(s, u, 0.168)
      rows.append(
        [
          (x + dx * s * u, y + dy, z + dz)
          for dx, dy, dz in [
            (-0.011, 0.01, 0.007),
            (0.001, 0.003, -0.002),
            (0.002, -0.016, -0.003),
            (-0.003, -0.029, 0),
            (-0.018, -0.031, 0.023),
            (-0.024, -0.016, 0.09),
          ]
        ]
      )
    closed('Splitter' + lab, rows, m['seal'], node)
    rail(
      'Break' + lab, [bumper(s, u, 0.369) for u in samples(0.534, 1, 21)], 0.0015, m['gasket'], node
    )
    rim('Inlet' + lab, s, 0, 0.531, 0.215, 0.369, 0.149, node, m)
    for k, y in enumerate(samples(0.229, 0.355, 10)):
      rail(
        f'Cooler{lab}{k}',
        [offset(bumper(s, u, y), 0.143) for u in samples(0, 0.527, 21)],
        0.0031,
        m['iron'],
        node,
        steps=5,
      )
    rail(
      'CentreRib' + lab,
      [offset(bumper(s, u, 0.286), 0.018) for u in samples(0, 0.532, 21)],
      0.0091,
      m['coat'],
      node,
      steps=9,
    )
    marker(s, lab, node, m)
    fog(s, lab, node, m)
    rows = []
    for z in samples(FRONT, -1.623, 11):
      x, y, _ = port(s, 0.179, z)
      h = smooth((z - FRONT) / 0.417)
      rows.append(
        [
          (x + s * dx, y + dy + 0.008 * h, z)
          for dx, dy in [
            (-0.015, 0.009),
            (0.001, 0.004),
            (0.004, -0.019),
            (0.001, -0.038),
            (-0.008, -0.04),
            (-0.066, -0.026),
          ]
        ]
      )
    closed('Cheek' + lab, rows, m['seal'], node)
  block('PlateStay', (0, 0.349, -2.202), (0.353, 0.173, 0.021), m['gasket'], node, 0.006)
  block('FrontPlaque', (0, 0.35, -2.2133), (0.324, 0.155, 0.0014), m['dark'], node)
  for i, x in enumerate([-0.052, -0.031, 0.031, 0.052]):
    block(
      'Flash' + str(i),
      (x, 0.35, -2.2145),
      (0.009, 0.033, 0.0009),
      m['foil'],
      node,
      angles=(0, 0, 0.273),
    )
