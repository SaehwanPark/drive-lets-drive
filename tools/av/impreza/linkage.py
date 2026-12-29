"""Tunnel sweeps from paired window switches to the short five-speed stick."""

from math import cos, pi, sin

from kit import block, lathe, mount, rail

from .metal import press, roll, steps


def linkage(room, m):
  node = mount('Linkage', parent=room)
  press(
    'Saddle',
    [
      [(x, v + y, z) for x, y in roll(w, h, min(w, h) * 0.22)]
      for z, v, w, h in [
        (-0.507, 0.493, 0.276, 0.49),
        (-0.343, 0.408, 0.253, 0.299),
        (-0.224, 0.388, 0.201, 0.249),
        (-0.113, 0.368, 0.171, 0.225),
        (0.071, 0.358, 0.144, 0.197),
        (0.223, 0.362, 0.137, 0.204),
        (0.487, 0.341, 0.146, 0.157),
        (0.511, 0.309, 0.132, 0.106),
      ]
    ],
    m['vinyl'],
    node,
  )
  block('Switch recess', (0, 0.465, 0.13), (0.099, 0.017, 0.137), m['pit'], node, 0.007)
  for i in [-1, 1]:
    for j in [0, 1]:
      block(
        f'Switch{i}:{j}',
        (i * 0.021, 0.478, 0.093 + j * 0.063),
        (0.032, 0.022, 0.047),
        m['handle'],
        node,
        0.008,
        (0.128, 0, 0),
      )
  block('Armrest', (0, 0.473, 0.357), (0.148, 0.126, 0.293), m['handle'], node, 0.031)
  rail(
    'Parking grip',
    [(0.071, 0.384, 0.236), (0.069, 0.471, 0.135), (0.058, 0.527, 0.007)],
    0.015,
    m['handle'],
    node,
  )
  rail('Plunger', [(0.058, 0.527, 0.007), (0.057, 0.532, -0.008)], 0.01, m['file'], node)
  block(
    'Boot collar', (0, 0.481, -0.121), (0.173, 0.032, 0.19), m['crush'], node, 0.014, (-0.146, 0, 0)
  )
  frame = mount('Selector', (0, 0.471, -0.124), node)
  rings = []
  for y, r in [
    (0.013, 0.083),
    (0.024, 0.087),
    (0.049, 0.067),
    (0.053, 0.073),
    (0.069, 0.056),
    (0.075, 0.062),
    (0.091, 0.041),
    (0.111, 0.036),
    (0.115, 0.023),
  ]:
    rings.append(
      [
        (x * (1 + 0.077 * sin(4 * pi * u / 24)), y - 0.11 * z + 0.023 * x, z)
        for u, (x, z) in enumerate(roll(r * 1.76, r * 2, r * 0.35))
      ]
    )
  press('Gaiter', rings, m['handle'], frame)
  rail('Seam', [r[2] for r in rings], 0.0012, m['thread'], frame)
  lathe(
    'Chrome neck',
    [(0.108, 0.002), (0.107, 0.014), (0.163, 0.014), (0.163, 0.002)],
    m['steel'],
    frame,
    1,
    steps=20,
  )
  ball = mount('Knob', (0, 0.181, 0), frame)
  lathe(
    'Knob wrap',
    [
      (-0.043, 0.003),
      (-0.041, 0.018),
      (-0.018, 0.03),
      (0.006, 0.032),
      (0.023, 0.028),
      (0.028, 0.022),
      (0.029, 0.002),
    ],
    m['handle'],
    ball,
    1,
    steps=36,
  )
  lathe(
    'Shift badge',
    [(0.028, 0.001), (0.028, 0.02), (0.0295, 0.019), (0.0295, 0.001)],
    m['dot'],
    ball,
    1,
    steps=28,
  )
  for j, x in enumerate([-0.011, 0, 0.011]):
    block('Gate' + str(j), (x, 0.03, 0), (0.0014, 0.001, 0.018), m['pike'], ball)
  block('Shift H', (0, 0.0301, 0), (0.022, 0.001, 0.0014), m['pike'], ball)
  rail(
    'Knob stitches',
    [(0.031 * cos(a), -0.008, 0.031 * sin(a)) for a in steps(-pi / 2, pi / 2, 30)],
    0.00087,
    m['thread'],
    ball,
  )
  pedals = mount('Pedals', parent=room)
  for i, x, w in [('Clutch', 0.194, 0.073), ('Brake', 0.327, 0.076), ('Accelerator', 0.463, 0.046)]:
    rail(
      'Mount' + i,
      [(x, 0.658, -0.592), (x, 0.433, -0.614), (x, 0.352, -0.584)],
      0.01,
      m['iron'],
      pedals,
    )
    block(i, (x, 0.36, -0.565), (w, 0.108, 0.022), m['cord'], pedals, 0.008, (-0.277, 0, 0))
    for n in range(-3, 4):
      block(
        'Ridge' + i + str(n),
        (x, 0.364 + 0.012 * n, -0.554 - 0.0035 * n),
        (w * 0.772, 0.005, 0.005),
        m['handle'],
        pedals,
        0.002,
        (-0.277, 0, 0),
      )
