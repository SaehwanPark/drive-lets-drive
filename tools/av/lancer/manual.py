"""Leather three spoke SRS wheel and short manual lever in the floor console."""

from math import cos, pi, sin, tau

from kit import block, lathe, material, mount, rail, sheet

from .section import SIDES, ring, section, smooth, steps


def grip(root, m, r):
  loops = []
  for a in steps(0, tau, 152):
    v = sin(a)
    u = cos(a)
    thumb = 0.006 * smooth((v - 0.065) / 0.192) * smooth((0.534 - v) / 0.18)
    rim = []
    for t in steps(0, tau, 16)[:-1]:
      radius = r + 0.015 * cos(t) - thumb * 0.5 * (1 - cos(t))
      rim.append((u * radius, v * radius, 0.0169 * sin(t)))
    loops.append(rim)
  sheet('LeatherRim', loops, m['leather'], root, wrap=True, flip=True)
  for i in (0, 0.84, 2.297, pi, 3.923, 5.501):
    rail(
      'Joint' + str(i),
      [
        ((r + 0.0153 * cos(t)) * cos(i), (r + 0.0153 * cos(t)) * sin(i), 0.0171 * sin(t))
        for t in steps(0, tau, 17)
      ],
      0.0011,
      m['seal'],
      root,
      steps=6,
    )
  path = []
  for i, a in enumerate(steps(0, tau, 356)):
    p = r - 0.0136 + 0.0011 * (i % 2)
    path.append((cos(a) * p, sin(a) * p, 0.0076 + (i % 2) * 0.003))
  rail('WheelCord', path, 0.00064, m['thread'], root, steps=5)


def wheel(cabin, m, r, drop):
  # The steering-angle sample turns only the child about its own Z.
  rack = mount('Rack', (0, -drop, -0.405), cabin)
  rack.rotation_euler.x = -0.315
  root = mount('Handwheel', parent=rack)
  grip(root, m, r)
  lathe(
    'BossRubber',
    [
      (-0.132, 0.041),
      (-0.084, 0.05),
      (-0.058, 0.055),
      (-0.034, 0.049),
      (-0.029, 0.03),
      (-0.13, 0.027),
    ],
    m['trim'],
    rack,
    axis=2,
  )
  for key, s in SIDES:
    rail(
      'Stalk' + key,
      [
        (s * x, y, z)
        for x, y, z in [
          (0.024, -0.005, -0.116),
          (0.078, -0.009, -0.102),
          (0.111, 0.023, -0.092),
          (0.143, 0.032, -0.083),
        ]
      ],
      0.009,
      m['seal'],
      rack,
    )
    block(
      'Cap' + key,
      (s * 0.144, 0.031, -0.083),
      (0.051, 0.032, 0.038),
      m['trim'],
      rack,
      0.014,
      (0, -s * 0.165, s * 0.124),
    )
    for j in range(3):
      lathe(
        'Knurl' + key + str(j),
        [(0, 0.016), (0.001, 0.016), (0.001, 0.014), (0.0001, 0.014)],
        m['gasket'],
        rack,
        center=(s * (0.138 + j * 0.006), 0.032, -0.082),
        steps=18,
      )
  for idx, angle in enumerate((0.155, pi - 0.155, -pi / 2)):
    rows = []
    for d, w, y, z in [
      (0.046, 0.056, 0, -0.018),
      (0.074, 0.043, 0, -0.016),
      (0.096, 0.029, 0.002, -0.015),
      (0.131, 0.023, 0.004, -0.013),
      (0.151, 0.021, 0.003, -0.01),
      (0.17, 0.026, 0.001, -0.009),
    ]:
      if idx == 2:
        w *= 0.81
      rows.append(
        [
          (d * cos(angle) - (a + y) * sin(angle), d * sin(angle) + (a + y) * cos(angle), z + b)
          for a, b in ring(w, 0.017, 0.011, 5)
        ]
      )
    section('SpokePad' + str(idx), rows, m['leather'], root, soft=True)
  # The padded triangular boss is distinct from the satin retaining ring.
  pad = []
  for z, w in [
    (-0.061, 0.059),
    (-0.047, 0.077),
    (-0.024, 0.082),
    (0.002, 0.079),
    (0.013, 0.064),
    (0.016, 0.048),
  ]:
    loop = []
    for a in steps(0, tau, 60)[:-1]:
      k = 1 + 0.107 * sin(3 * a)
      loop.append((w * k * cos(a) * 1.08, w * k * sin(a), z))
    pad.append(loop)
  section('SRS', pad, m['leather'], root, soft=True)
  lathe(
    'Retainer',
    [
      (0.011, 0.043),
      (0.017, 0.044),
      (0.019, 0.041),
      (0.019, 0.029),
      (0.016, 0.028),
      (0.012, 0.032),
    ],
    m['cooler'],
    root,
    axis=2,
  )
  lathe(
    'HornButton',
    [(0.012, 0.029), (0.018, 0.029), (0.021, 0.026), (0.02, 0.0006), (0.013, 0.0006)],
    m['seal'],
    root,
    axis=2,
  )
  for j in range(6):
    a = tau * j / 6 + pi / 6
    lathe(
      'RetainerBolt' + str(j),
      [(0.019, 0.0035), (0.02, 0.0035), (0.02, 0.0014), (0.018, 0.0014)],
      m['dark'],
      root,
      axis=2,
      center=(0.036 * cos(a), 0.036 * sin(a), 0),
      steps=12,
    )
  for k, s in SIDES:
    block(
      'Tongue' + k,
      (s * 0.119, 0.024, 0.005),
      (0.032, 0.036, 0.007),
      m['grain'],
      root,
      0.003,
      (0, 0, s * 0.162),
    )
    for j in range(3):
      for l in range(3):
        lathe(
          'Punch' + k + str(j) + str(l),
          [(0, 0.002), (0.001, 0.002), (0.001, 0.0003), (0, 0.0002)],
          m['seal'],
          root,
          axis=2,
          center=(s * (0.11 + j * 0.008), 0.015 + l * 0.009, 0.009),
          steps=12,
        )


def shifter(root, m):
  stick = mount('Selector', (0.003, 0.46, -0.129), root)
  # The moving stem disappears through the final fold of the boot.
  lathe(
    'ShiftRod',
    [(0.018, 0.01), (0.156, 0.01), (0.156, 0.001), (0.018, 0.001)],
    m['rim'],
    stick,
    axis=1,
    steps=28,
  )
  boot = []
  for j, (dy, w, l) in enumerate(
    [
      (-0.009, 0.08, 0.09),
      (0.019, 0.069, 0.081),
      (0.026, 0.064, 0.074),
      (0.034, 0.059, 0.061),
      (0.056, 0.044, 0.055),
      (0.072, 0.043, 0.044),
      (0.077, 0.037, 0.038),
      (0.088, 0.035, 0.03),
      (0.106, 0.017, 0.02),
    ]
  ):
    row = []
    for t in steps(0, tau, 46)[:-1]:
      x, y = cos(t), sin(t)
      k = 1 + 0.081 * cos(5 * t - 0.7 * j) + 0.067 * sin(9 * t + 0.4 * j)
      row.append((0.003 + w * k * x, 0.458 + dy + 0.004 * sin(3 * t + j), -0.129 + l * y * k))
    boot.append(row)
  sheet('Gaiter', boot, m['leather'], root, wrap=True, flip=True)
  lathe(
    'BootClamp',
    [(0.095, 0.018), (0.115, 0.017), (0.115, 0.008), (0.098, 0.01)],
    m['seal'],
    stick,
    axis=1,
    steps=33,
  )
  knob = mount('Knob', (0, 0.16, 0), stick)
  lathe(
    'Palm',
    [
      (h, r)
      for h, r in [
        (-0.038, 0.012),
        (-0.03, 0.019),
        (-0.015, 0.029),
        (-0.004, 0.033),
        (0.01, 0.031),
        (0.019, 0.027),
        (0.026, 0.021),
        (0.026, 0.0006),
        (-0.039, 0.001),
      ]
    ],
    m['leather'],
    knob,
    axis=1,
    steps=44,
  )
  for i in (-1, 0, 1):
    rail(
      'Parallel' + str(i),
      [(i * 0.01, 0.027, z) for z in (-0.011, 0.011)],
      0.00085,
      m['foil'],
      knob,
      steps=6,
    )
  rail('CrossSlot', [(-0.01, 0.027, 0), (0.01, 0.027, 0)], 0.00085, m['foil'], knob, steps=6)


def console(room, m):
  c = mount('Console', parent=room)
  rows = []
  for z, w, y in [
    (-0.434, 0.132, 0.521),
    (-0.343, 0.127, 0.491),
    (-0.284, 0.115, 0.469),
    (-0.193, 0.107, 0.457),
    (-0.021, 0.101, 0.448),
    (0.087, 0.092, 0.442),
    (0.296, 0.086, 0.437),
    (0.467, 0.104, 0.448),
    (0.56, 0.112, 0.41),
  ]:
    rows.append(
      [
        (a * w, h, z)
        for a, h in [
          (-1, 0.288),
          (-0.967, y - 0.049),
          (-0.903, y - 0.012),
          (-0.797, y),
          (0.797, y),
          (0.903, y - 0.012),
          (0.967, y - 0.049),
          (1, 0.288),
        ]
      ]
    )
  section('TrimTunnel', rows, m['seat'], c, soft=True)
  block('BootRing', (0.003, 0.45, -0.129), (0.193, 0.026, 0.213), m['trim'], c, 0.012)
  block('Bin', (0, 0.482, 0.32), (0.166, 0.129, 0.255), m['grain'], c, 0.029)
  block('Armrest', (0, 0.557, 0.316), (0.177, 0.049, 0.249), m['seat'], c, 0.022)
  rail(
    'Handbrake',
    [(0.049, 0.428, 0.176), (0.055, 0.478, 0.126), (0.059, 0.527, 0.012), (0.059, 0.536, -0.027)],
    0.016,
    m['seal'],
    c,
  )
  block('Button', (0.059, 0.536, -0.029), (0.019, 0.019, 0.023), m['foil'], c, 0.004)
  shifter(c, m)


def pedals(room, m):
  root = mount('Footplate', parent=room)
  for j, (x, w, h) in enumerate(
    [(0.124, 0.07, 0.135), (0.242, 0.062, 0.067), (0.352, 0.061, 0.065), (0.483, 0.055, 0.119)]
  ):
    rail(
      'PedalArm' + str(j),
      [(x, 0.64, -0.612), (x, 0.48, -0.683), (x, 0.419, -0.641)],
      0.01,
      m['trim'],
      root,
    )
    block('Pad' + str(j), (x, 0.409, -0.626), (w, 0.017, h), m['seal'], root, 0.007, (0.915, 0, 0))
    for n in (-1, 0, 1):
      block(
        'Ridge' + str(j) + str(n),
        (x + n * 0.013, 0.42, -0.619),
        (0.004, 0.005, h * 0.68),
        m['seat'],
        root,
        0.001,
        (0.915, 0, 0),
      )


def build(spec, cabin, room, m):
  m['leather'] = material('LeatherWheel', 0x21232D, 0.44, 0.046, 0x090A0D)
  wheel(cabin, m, spec['rim'], spec['drop'])
  console(room, m)
  pedals(room, m)
