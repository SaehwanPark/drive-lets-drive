"""Asymmetric full-width front apron. Coordinates run around the bumper."""

from math import cos, sin, tau

from kit import block, lathe, mesh, mount, rail, sheet

from .bonnet import front
from .section import SIDES, at, lerp, mix, section, smooth, steps

# Arc, X, forward projection, outer normal.
LINE = [
  (0, 0, 2.175, 0, -1),
  (0.382, 0.382, 2.164, 0.038, -0.999),
  (0.588, 0.588, 2.14, 0.14, -0.987),
  (0.715, 0.715, 2.108, 0.414, -0.91),
  (0.802, 0.797, 2.044, 0.798, -0.602),
  (0.872, 0.84, 1.966, 0.947, -0.318),
  (0.951, 0.861, 1.864, 0.991, -0.099),
  (1.055, 0.865, 1.767, 1, 0),
  (1.165, 0.868, 1.648, 1, 0),
]


def position(s, k, h, depth):
  x, z, dx, dz = at(k, LINE)
  # Tuck the shoulder back to the lamp. It has a much shorter return
  # down the side than on the longitudinal centreline.
  q = mix(1, 0.37, smooth((k - 0.66) / 0.294))
  return (s * (x - depth * dx * q), h, -z - depth * dz * q)


def upper(s, k):
  return [
    position(s, k, y, d)
    for y, d in [
      (0.489, 0.159),
      (0.488, 0.066),
      (0.49, 0.038),
      (0.492, 0.026),
      (0.497, 0.019),
      (0.507, 0.016),
      (0.519, 0.019),
      (0.534, 0.027),
      (0.542, 0.045),
      (0.55, 0.078),
      (0.551, 0.094),
      (0.554, 0.113),
      (0.554, 0.151),
    ]
  ]


def lower(s, k):
  fold = 0.035 * smooth((k - 0.42) / 0.49)
  return [
    position(s, k, h + fold, d)
    for h, d in [
      (0.158, 0.16),
      (0.156, 0.057),
      (0.158, 0.034),
      (0.163, 0.014),
      (0.168, 0.009),
      (0.179, 0.003),
      (0.187, 0),
      (0.213, 0),
      (0.24, 0.006),
      (0.251, 0.013),
      (0.255, 0.026),
      (0.255, 0.14),
    ]
  ]


def brakes(root, m, s, key):
  # Two separate rolled edges return into a shadowed recess. Use a
  # variable height rather than a flat cap across the curved spoiler.
  for i, (a, b) in enumerate(((0, 0.448), (0.711, 1.165))):
    sheet(
      'Spoiler' + key + str(i), [lower(s, t) for t in steps(a, b, 29)], m['coat'], root, flip=s < 0
    )
  floor = []
  roof = []
  for k in steps(0.448, 0.711, 25):
    path = lower(s, k)
    dh = 0.035 * smooth((k - 0.42) / 0.49)
    r = 0.013 * (1 - smooth(min(k - 0.448, 0.711 - k) / 0.022))
    floor.append(
      path[:7]
      + [
        position(s, k, y + r + dh, d) for y, d in [(0.188, 0.0004), (0.191, 0.006), (0.192, 0.047)]
      ]
    )
    roof.append(
      [position(s, k, y - r + dh, d) for y, d in [(0.229, 0.047), (0.23, 0.009), (0.233, 0.004)]]
      + path[8:]
    )
  sheet('LowerLip' + key, floor, m['coat'], root, flip=s < 0)
  sheet('UpperLip' + key, roof, m['coat'], root, flip=s < 0)
  sheet(
    'BrakeDuct' + key, [[a[-1], b[0]] for a, b in zip(floor, roof)], m['liner'], root, flip=s < 0
  )
  for j, i in enumerate((0, -1)):
    path = floor[i][-3:] + roof[i][:3]
    mesh(
      'DuctRib' + key + str(j),
      path,
      [(0, 1, 2, 3, 4, 5) if (s > 0) == (j == 0) else (5, 4, 3, 2, 1, 0)],
      m['dark'],
      root,
    )


def surround(root, m, s, key):
  sheet('Bumper' + key, [upper(s, t) for t in steps(0, 1.165, 64)], m['coat'], root, flip=s < 0)
  brakes(root, m, s, key)

  # Side radius wrapping behind each fog pod towards the arch. Keep
  # the two lateral slots below it open where air leaves the core.
  def outer(t):
    return [
      position(s, t, y + delta * 0.035 * smooth((t - 0.42) / 0.49), d)
      for y, d, delta in [
        (0.243, 0.021, 1),
        (0.259, 0.022, 1),
        (0.265, 0.026, 1),
        (0.302, 0.019, 0.83),
        (0.364, 0.011, 0.64),
        (0.41, 0.012, 0.41),
        (0.459, 0.016, 0.23),
        (0.49, 0.023, 0.11),
        (0.505, 0.029, 0),
      ]
    ]

  sheet('Jaw' + key, [outer(t) for t in steps(0.797, 1.165, 26)], m['coat'], root, flip=s < 0)
  sheet(
    'JawEnd' + key,
    [[p, (p[0] - s * 0.073, p[1], p[2])] for p in outer(1.165)],
    m['trim'],
    root,
    flip=s > 0,
  )
  # Flatten the outer ring against the crease instead of planting a
  # cylindrical lamp on a flat fascia.
  loops = []
  cx = 0.673
  for theta in steps(0, tau, 52)[:-1]:
    x, y = cos(theta), sin(theta)
    radius = 1 / max(abs(x), abs(y))
    edge = (
      cx + (0.137 if x < 0 else 0.131) * x * radius,
      0.394 + (0.115 if y > 0 else 0.128) * y * radius,
    )
    bore = cx + 0.087 * x, 0.395 + 0.086 * y
    row = []
    for t, d in [
      (0, 0.116),
      (0, 0.031),
      (0.026, 0.016),
      (0.101, 0.009),
      (0.218, 0.008),
      (0.54, 0.012),
      (0.86, 0.019),
      (1, 0.021),
    ]:
      k, h = lerp(bore, edge, t)
      row.append(position(s, k, h, d))
    loops.append(row)
  sheet('Eyeball' + key, loops + loops[:1], m['coat'], root, flip=s > 0)
  for name, i, x, w in [('Inner', 0, 0.39, 0.041), ('Outer', 1, 0.549, 0.046)]:
    section(
      name + 'Pier' + key,
      [
        [
          position(s, x + v, y, d)
          for v, d in [
            (-w / 2, 0.117),
            (-w / 2, 0.037),
            (-w * 0.41, 0.021),
            (-w * 0.3, 0.018),
            (w * 0.3, 0.018),
            (w / 2, 0.023),
            (w / 2, 0.118),
          ]
        ]
        for y in (0.244, 0.258, 0.484, 0.509)
      ],
      m['coat'],
      root,
      soft=True,
    )
  # Opposite the offset plate is the separate cooler duct.
  sheet(
    'Recess' + key,
    [
      [
        position(s, k, y, d)
        for y, d in [(0.254, 0.028), (0.263, 0.022), (0.268, 0.125), (0.486, 0.125), (0.489, 0.032)]
      ]
      for k in steps(0.407, 0.543, 6)
    ],
    m['seal'],
    root,
    flip=s < 0,
  )
  for j, x in enumerate((0.407, 0.539)):
    sheet(
      'Baffle' + key + str(j),
      [[position(s, x, y, d) for d in (0.025, 0.15)] for y in (0.256, 0.493)],
      m['liner'],
      root,
      flip=(s < 0) == (j == 0),
    )
  for j in range(7):
    rail(
      'Oil' + key + str(j),
      [position(s, x, 0.285 + j * 0.029, 0.096) for x in (0.407, 0.47, 0.543)],
      0.0043,
      m['rim'],
      root,
      steps=6,
    )
  # Return from the fog ring to the chin.
  sheet(
    'FogFoot' + key,
    [
      [
        position(s, x, y + 0.035 * smooth((x - 0.42) / 0.49), d)
        for y, d in [(0.243, 0.018), (0.25, 0.014), (0.263, 0.016), (0.287, 0.027)]
      ]
      for x in steps(0.53, 0.821, 17)
    ],
    m['coat'],
    root,
    flip=s < 0,
  )
  # Small side-facing vents on the cooler side of the apron.
  if s > 0:
    for i in range(3):
      y = 0.321 + i * 0.052
      path = [
        position(s, k, h, 0.005)
        for k, h in ((0.951, y), (0.996, y), (0.983, y + 0.035), (0.934, y + 0.035))
      ]
      mesh('Exit' + str(i), path, [(3, 2, 1, 0)], m['gasket'], root)


def core(root, m):
  block('Shade', (0, 0.373, -1.97), (0.959, 0.277, 0.07), m['gasket'], root, 0.021)
  block('Core', (0, 0.368, -2.039), (0.666, 0.266, 0.081), m['dark'], root, 0.008)
  for s in (-1, 1):
    k = 'Left' if s < 0 else 'Right'
    block('EndTank' + k, (s * 0.351, 0.373, -2.029), (0.037, 0.255, 0.08), m['rim'], root, 0.014)
    rail(
      'Hose' + k,
      [
        (s * 0.332, 0.348, -2.036),
        (s * 0.416, 0.355, -2.017),
        (s * 0.485, 0.354, -1.951),
        (s * 0.519, 0.36, -1.831),
      ],
      0.038,
      m['dark'],
      root,
    )
  for j in range(25):
    block(
      'FlatTube' + str(j),
      (0, 0.255 + j * 0.00984, -2.084),
      (0.668, 0.0037, 0.0096),
      m['cooler'],
      root,
    )
  # Folded fins run in the gap behind the flat tubes.
  pts = []
  faces = []
  for i in range(93):
    x = -0.326 + 0.00708 * i
    k = len(pts)
    for y in (0.247, 0.496):
      pts.extend([(x, y, -2.0796), (x + 0.0028, y, -2.082), (x + 0.006, y, -2.0796)])
    faces.extend([(k, k + 3, k + 4, k + 1), (k + 1, k + 4, k + 5, k + 2)])
  mesh('CoolerFins', pts, faces, m['rim'], root)
  block(
    'Offset', (-0.376, 0.38, -2.149), (0.343, 0.179, 0.014), m['trim'], root, 0.005, (0, 0.071, 0)
  )
  block(
    'FrontPlate',
    (-0.377, 0.381, -2.158),
    (0.326, 0.165, 0.004),
    m['reflector'],
    root,
    0.0014,
    (0, 0.071, 0),
  )
  for i, s in SIDES:
    lathe(
      'Screw' + i,
      [(0, 0.005), (0.003, 0.005), (0.003, 0.001), (0, 0.001)],
      m['dark'],
      root,
      axis=2,
      center=(-0.377 + 0.098 * s, 0.436, -2.165 - 0.007 * s),
      steps=14,
    )


def grille(root, m):
  rows = []
  for t in steps(-1, 1, 22):
    rows.append(
      [
        (x * t, y, front(x * t) + dz)
        for x, y, dz in [
          (0.268, 0.543, 0.031),
          (0.267, 0.55, -0.022),
          (0.266, 0.563, -0.016),
          (0.264, 0.571, 0.005),
          (0.257, 0.576, 0.066),
          (0.25, 0.587, 0.083),
          (0.298, 0.69, 0.091),
          (0.312, 0.697, 0.046),
          (0.32, 0.699, 0.002),
          (0.326, 0.706, 0),
        ]
      ]
    )
  sheet('Intake', rows, m['liner'], root)
  for key, s in SIDES:
    cols = []
    for t in steps(0, 1, 18):
      y = mix(0.55, 0.702, t)
      x = mix(0.26, 0.313, t)
      cols.append(
        [
          (s * (x + k), y, front(x + k) + d)
          for k, d in [
            (-0.016, 0.106),
            (-0.009, 0.065),
            (0, 0.018),
            (0.007, 0.0002),
            (0.029, -0.008),
            (0.044, -0.007),
            (0.048, 0.038),
          ]
        ]
      )
    sheet('Beak' + key, cols, m['coat'], root, flip=s > 0)
  # Twin sets of oblique strands are recessed in the dark opening.
  pts = []
  faces = []
  for s in (-1, 1):
    for i in range(-25, 26):
      x0 = i * 0.014
      path = []
      for t in steps(0, 1, 22):
        x = x0 + 0.091 * s * (t - 0.5)
        if abs(x) > 0.244 + 0.045 * t:
          continue
        path.append((x, 0.58 + t * 0.112, front(x) + 0.048 + 0.002 * s))
      if len(path) < 2:
        continue
      idx = len(pts)
      for x, y, z in path:
        pts.extend([(x - 0.001, y, z), (x + 0.001, y, z)])
      faces.extend((j, j + 2, j + 3, j + 1) for j in range(idx, len(pts) - 2, 2))
  mesh('Meshwork', pts, faces, m['trim'], root)


def build(waist, m):
  root = mount('Dam', parent=waist)
  for key, s in SIDES:
    surround(root, m, s, key)
  grille(root, m)
  core(root, m)
