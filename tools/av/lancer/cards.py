"""CP9A inner steel, sill finishers, door furniture and rear window boards."""

from kit import block, lathe, mount, rail, sheet

from .section import SIDES, belt, mix, ring, section, smooth, steps


def edge(h, z):
  return (
    0.721
    - 0.015 * smooth((0.457 - h) / 0.112)
    - 0.155 * smooth((z - 0.76) / 0.184) * smooth((0.761 - h) / 0.163)
  )


def inset(node, m, k, s, back):
  a, b = (0.288, 0.949) if back else (-0.724, 0.15)
  base = 0.723 if back else 0.675
  center = (a + b) / 2
  width = (b - a) / 2

  def point(x, d, v):
    z = center + width * x
    y = base + v + 0.015 * x
    return s * (edge(y, z) - d), y, z

  loops = []
  for f, d in [(1.12, 0.006), (1.076, 0.013), (1, 0.016), (0.975, 0.011), (0.97, 0.009)]:
    loops.append([point(u * f, d, v * f) for u, v in ring(1, 0.122, 0.103, 8)])
  sheet('CardPiping' + k, loops, m['seat'], node, wrap=True, flip=s < 0)
  section(
    'Insert' + k,
    [loop for loop in (loops[-1], [point(u, 0.004, v) for u, v in ring(1, 0.12, 0.1, 8)])],
    m['blue'],
    node,
  )
  tab = a + 0.178
  y = base + 0.05
  shell = [
    [(s * (edge(y, tab) - dx), y + j, tab + t) for t, j in ring(w, h, r, 6)]
    for dx, w, h, r in [
      (0, 0.079, 0.039, 0.033),
      (0.017, 0.079, 0.039, 0.032),
      (0.024, 0.067, 0.031, 0.029),
      (0.018, 0.056, 0.026, 0.019),
    ]
  ]
  section('PullCup' + k, shell, m['gasket'], node, soft=True)
  rail(
    'Opener' + k,
    [
      (s * (edge(y, tab) - x), y + h, tab + z)
      for x, h, z in [
        (0.023, -0.01, -0.046),
        (0.032, -0.003, -0.038),
        (0.035, 0.005, 0.002),
        (0.032, 0.013, 0.048),
      ]
    ],
    0.0073,
    m['trim'],
    node,
  )
  block(
    'LockTab' + k,
    (s * 0.689, y + 0.006, tab - 0.053),
    (0.025, 0.023, 0.017),
    m['trim'],
    node,
    0.005,
  )
  block('Flag' + k, (s * 0.676, y + 0.009, tab - 0.053), (0.003, 0.004, 0.011), m['caliper'], node)
  # Bowed grab ledge and sunk switch island.
  p, q = (0.355, 0.748) if back else (-0.477, 0.144)
  rows = []
  for t in steps(0, 1, 19):
    z = mix(p, q, t)
    v = 0.047 + 0.058 * smooth(t / 0.26) - 0.021 * smooth((t - 0.84) / 0.16)
    rows.append(
      [
        (s * (0.724 - v * x), base - 0.096 + y + 0.022 * t, z)
        for x, y in [
          (-0.04, -0.073),
          (0.67, -0.043),
          (0.97, -0.017),
          (1, 0.008),
          (0.904, 0.024),
          (0.76, 0.029),
          (0.19, 0.032),
          (-0.061, 0.029),
        ]
      ]
    )
  section('Elbow' + k, rows, m['seat'], node, soft=True)
  block(
    'Grab' + k,
    (s * 0.672, base - 0.047, q - 0.163),
    (0.041, 0.007, 0.148),
    m['gasket'],
    node,
    0.003,
    (-0.04, 0, 0),
  )
  if not back:
    block(
      'SwitchIsland' + k,
      (s * 0.669, base - 0.057, p + 0.165),
      (0.084, 0.014, 0.221),
      m['trim'],
      node,
      0.006,
      (-0.034, 0, 0),
    )
    for j in range(4 if s > 0 else 1):
      z = p + 0.157 + (j // 2) * 0.048
      block(
        'Window' + k + str(j),
        (s * (0.652 + 0.033 * (j % 2)), base - 0.045, z),
        (0.026, 0.018, 0.037),
        m['seal'],
        node,
        0.003,
        (-0.142, 0, 0),
      )
    block(
      'Master' + k,
      (s * 0.675, base - 0.047, p + 0.093),
      (0.043, 0.014, 0.034),
      m['black'],
      node,
      0.004,
    )


def card(root, m, key, s, front):
  tag = ('F' if front else 'R') + key
  node = mount('Card' + tag, parent=root)
  a, b = (-0.793, 0.209) if front else (0.256, 1.062)
  rows = []
  for z in steps(a, b, 32):
    h, w, _ = belt(z)
    rows.append(
      [
        (s * (edge(y, z) + dx), y, z)
        for dx, y in [
          (0.013 if front else -0.042, 0.279),
          (0.002, 0.289),
          (-0.002, 0.322),
          (-0.005, 0.446),
          (0.004, 0.522),
          (0.001, h - 0.164),
          (0.001, h - 0.091),
          (-0.008, h - 0.068),
          (-0.013, h - 0.045),
          (-0.008, h - 0.022),
          (0.005, h - 0.015),
          (w - edge(h, z), h - 0.009),
        ]
      ]
    )
  sheet('CardFace' + tag, rows, m['seat'], node, flip=s > 0)
  rail('InsideSeal' + tag, [r[-1] for r in rows], 0.012, m['seal'], node)
  rail('CardStitch' + tag, [r[-3] for r in rows], 0.0019, m['thread'], node)
  rail('WaistBand' + tag, [r[5] for r in rows], 0.0022, m['gasket'], node)
  for i, j in enumerate((0, -1)):
    sheet(
      'CardEnd' + tag + str(i),
      [[p, (p[0] + s * 0.042, p[1], p[2])] for p in rows[j]],
      m['seal'],
      node,
      flip=(i == 0) == (s > 0),
    )
  inset(node, m, tag, s, not front)
  if not front:
    return
  # Speaker lands below the sweep of the pocket. The mesh is a
  # perforation field with a separate shallow circular surround.
  base = (s * 0.699, 0.44, -0.63)
  lathe(
    'Speaker' + key,
    [
      (s * x, r)
      for x, r in [(-0.007, 0.096), (0.006, 0.104), (0.02, 0.102), (0.02, 0.001), (0.006, 0.001)]
    ],
    m['trim'],
    node,
    center=base,
    steps=54,
  )
  lathe(
    'SpeakerNet' + key,
    [
      (s * x, r)
      for x, r in [(0, 0.089), (0.004, 0.093), (0.007, 0.09), (0.007, 0.0003), (0.001, 0.0003)]
    ],
    m['liner'],
    node,
    center=base,
    steps=54,
  )
  for i in range(-7, 8):
    length = (0.084**2 - (i * 0.011) ** 2) ** 0.5
    rail(
      'Hole' + key + str(i),
      [(s * 0.697, 0.44 + i * 0.011, -0.63 + t) for t in (-length, length)],
      0.0015,
      m['seat'],
      node,
      steps=5,
    )
  block('Pocket' + key, (s * 0.682, 0.391, -0.223), (0.06, 0.146, 0.531), m['seat'], node, 0.026)
  block('Wallet' + key, (s * 0.688, 0.463, -0.226), (0.032, 0.009, 0.487), m['liner'], node, 0.004)


def build(room, doors, m):
  shell = mount('InnerPanels', parent=room)
  block('RearCarpet', (0, 0.307, 0.68), (1.31, 0.046, 0.333), m['liner'], shell, 0.019)
  block('Carpet', (0, 0.28, 0.005), (1.455, 0.062, 1.706), m['liner'], shell, 0.018)
  block(
    'Firewall', (0, 0.557, -0.791), (1.42, 0.508, 0.063), m['liner'], shell, 0.021, (-0.096, 0, 0)
  )
  for key, s in SIDES:
    card(doors[key], m, key, s, True)
    card(shell, m, key, s, False)
    section(
      'SailLiner' + key,
      [
        [
          (s * x, h, z)
          for x, h, z in [
            (0.699, 0.895, -0.78),
            (0.697, 0.916, -0.601),
            (0.689, 0.994, -0.609),
            (0.692, 0.989, -0.646),
          ]
        ],
        [
          (s * x, h, z)
          for x, h, z in [
            (0.73, 0.895, -0.78),
            (0.728, 0.916, -0.601),
            (0.72, 0.994, -0.609),
            (0.723, 0.989, -0.646),
          ]
        ],
      ],
      m['trim'],
      doors[key],
      bevel=0.004,
    )
    block('Step' + key, (s * 0.744, 0.296, 0.019), (0.11, 0.073, 1.696), m['seat'], shell, 0.026)
    block('Jamb' + key, (s * 0.733, 0.591, 0.245), (0.117, 0.628, 0.043), m['trim'], shell, 0.019)
    block(
      'ScuffPlate' + key, (s * 0.735, 0.334, -0.271), (0.078, 0.009, 0.833), m['trim'], shell, 0.003
    )
    rail(
      'Channel' + key,
      [
        (s * x, y, z)
        for x, y, z in [
          (0.739, 0.909, -0.803),
          (0.739, 0.395, -0.802),
          (0.735, 0.336, -0.759),
          (0.735, 0.328, -0.696),
          (0.735, 0.325, 0.12),
          (0.723, 0.361, 0.211),
          (0.718, 0.9, 0.226),
        ]
      ],
      0.009,
      m['gasket'],
      shell,
    )
    block(
      'ToePad' + key, (s * 0.357, 0.318, -0.483), (0.503, 0.011, 0.505), m['seat'], shell, 0.005
    )
    sheet(
      'CornerFill' + key,
      [
        [(s * 0.538, h, z), (s * 0.709, h, z)]
        for h, z in [(0.323, 0.795), (0.485, 0.835), (0.71, 0.965), (0.816, 1.174), (0.994, 1.387)]
      ],
      m['liner'],
      shell,
      flip=s > 0,
    )
