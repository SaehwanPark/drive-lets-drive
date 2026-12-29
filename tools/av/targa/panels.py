"""Door cards, deep angled handgrips, front speakers and silver release trim (B159–183)."""

from math import cos, pi, sin

from kit import block, lathe, rail, sheet
from profiles import closed, mix, oval, samples, smooth

from .flank import SPLIT, end, start, wall


def liner(p, m, s, k):
  def lining(u, v):
    x, y, z = wall(s, mix(start(v) + 0.0028, end(v) - 0.0028, u), mix(SPLIT + 0.007, 1, v))
    roll = smooth(min(1 - u, u) / 0.073) * smooth(min(v, 1 - v) / 0.081)
    return mix(x - s * 0.05, s * (0.706 + 0.009 * cos(5 * v) + 0.015 * u * u), roll), y, z

  levels = samples(0, 0.308, 14)[:-1] + samples(0.308, 0.844, 19)[:-1] + samples(0.844, 1, 14)
  us = samples(0, 1, 68)
  for tag, lo, hi, mat in [
    ('Kick', 0, 0.308, 'seat'),
    ('Pad', 0.308, 0.844, 'tan'),
    ('Waist', 0.844, 1, 'roll'),
  ]:
    sheet(
      'Card' + tag + k,
      [[lining(u, v) for u in us] for v in levels if lo - 1e-8 <= v <= hi + 1e-8],
      m[mat],
      p,
      flip=s < 0,
    )
  rail('WindowSlot' + k, [lining(u, 1) for u in us], 0.008, m['gasket'], p)
  rail('TopPiping' + k, [lining(u, 0.972) for u in us], 0.0012, m['welt'], p)
  rail('MapJoin' + k, [lining(u, 0.309) for u in us], 0.002, m['gasket'], p)
  # The upper satin ribbon follows the backwards rise of the window sill.
  ribbon = []
  for u in samples(0.116, 0.93, 49):
    x, y, z = lining(u, 0.799)
    height = 0.034 - 0.012 * smooth((u - 0.74) / 0.19)
    y += 0.024 * u
    ribbon.append(
      [
        (s * 0.701, y + dy, z) if j == 0 else (s * 0.688, y + dy, z)
        for j, dy in [(0, 0), (1, 0.003), (1, height - 0.002), (0, height)]
      ]
    )
  sheet('CardBand' + k, ribbon, m['alloy'], p, flip=s > 0)
  for i, d in enumerate((0, 0.008)):
    path = [
      (s * 0.694, y + d, z)
      for y, z in [
        (0.656, -0.227),
        (0.681, -0.037),
        (0.699, 0.24),
        (0.694, 0.322),
        (0.681, 0.348),
        (0.62, 0.369),
        (0.521, 0.349),
        (0.497, 0.308),
      ]
    ]
    rail('Cord' + str(i) + k, path, 0.00145, m['welt'], p, steps=6)
  closed(
    'CardElbow' + k,
    [
      [(s * (0.651 + a * w), y + b * h, z) for a, b in oval(24, 0.464)]
      for w, h, y, z in [
        (0.062, 0.029, 0.473, -0.199),
        (0.071, 0.032, 0.475, -0.133),
        (0.074, 0.031, 0.478, 0.197),
        (0.062, 0.028, 0.474, 0.283),
        (0.039, 0.016, 0.467, 0.325),
      ]
    ],
    m['tan'],
    p,
  )
  rail(
    'ArmStitch' + k,
    [(s * (0.59 - 0.007 * sin(pi * u)), 0.498, -0.186 + 0.448 * u) for u in samples(0, 1, 19)],
    0.00138,
    m['welt'],
    p,
    steps=6,
  )
  # Grip on the rising arm. The speaker beneath has a recessed, dark return.
  curve = [
    (-0.614, 0.451, 0.678),
    (-0.573, 0.492, 0.647),
    (-0.47, 0.577, 0.611),
    (-0.447, 0.579, 0.607),
    (-0.401, 0.562, 0.602),
    (-0.196, 0.481, 0.596),
    (-0.168, 0.457, 0.602),
    (-0.215, 0.412, 0.647),
  ]
  grip = []
  for z, y, x in curve:
    grip.append([(s * (x + 0.034 * a), y + 0.027 * b, z - 0.007 * b) for a, b in oval(24, 0.64)])
  closed('Handhold' + k, grip, m['tan'], p)
  rail(
    'SilverSweep' + k, [(s * (x - 0.026), y - 0.013, z) for z, y, x in curve], 0.008, m['alloy'], p
  )
  # The map pocket narrows towards the low aft edge of the card.
  rows = []
  for z, h, w in [
    (-0.21, 0.054, 0.014),
    (-0.18, 0.061, 0.039),
    (0.072, 0.067, 0.051),
    (0.257, 0.059, 0.043),
    (0.29, 0.034, 0.023),
  ]:
    rows.append([(s * (0.684 + w * a), 0.371 + h * b + z * 0.027, z) for a, b in oval(20, 0.527)])
  closed('Pocket' + k, rows, m['neutral'], p)
  block('PocketThroat' + k, (s * 0.665, 0.437, 0.04), (0.036, 0.014, 0.357), m['liner'], p, 0.006)
  block('DoorLamp' + k, (s * 0.633, 0.325, 0.171), (0.026, 0.021, 0.082), m['lacquer'], p, 0.008)
  for i, (r, h, mat) in enumerate([(0.106, 0.679, 'trim'), (0.094, 0.666, 'liner')]):
    closed(
      'Bass' + str(i) + k,
      [
        [(s * x, 0.408 + r * b, -0.436 + r * 1.485 * a - 0.048 * b) for a, b in oval(32, 0.716)]
        for x in (h + 0.031, h)
      ],
      m[mat],
      p,
    )
  for j, b in enumerate(samples(-1, 1, 12)):
    r = 0.114 * (1 - 0.591 * b**4)
    rail(
      f'Lattice{j}' + k,
      [(s * 0.665, 0.408 + 0.076 * b, -0.436 + r * t - 0.041 * b) for t in (-1, 1)],
      0.00105,
      m['neutral'],
      p,
      steps=4,
    )
  switches(p, m, s, k)
  handle(p, m, s, k)


def switches(p, m, s, k):
  # Driver has two window keys and the mirror control. Passenger has one.
  block(
    'SwitchPad' + k,
    (s * 0.662, 0.556, -0.322),
    (0.106, 0.041, 0.219),
    m['seal'],
    p,
    0.017,
    angles=(0.389, 0, 0),
  )
  for i, x in enumerate([0.644, 0.681] if s < 0 else [0.66]):
    for tag, dy, dz, size, mat in [
      ('Rocker', 0, 0, (0.03, 0.014, 0.055), 'neutral'),
      ('Bright', 0.001, 0.018, (0.026, 0.0029, 0.004), 'alloy'),
    ]:
      block(
        tag + str(i) + k,
        (s * x, 0.571 + dy, -0.298 + dz),
        size,
        m[mat],
        p,
        0.0013,
        angles=(0.389, 0, 0),
      )
  if s < 0:
    lathe(
      'MirrorSwitch',
      [(0, 0.022), (0.012, 0.022), (0.013, 0.014), (0.014, 0.001), (0, 0.001)],
      m['jacket'],
      p,
      axis=1,
      center=(s * 0.66, 0.603, -0.371),
      steps=24,
    )


def handle(p, m, s, k):
  def cast(a, b, r, d):
    return (
      s * (0.69 - d),
      0.676 + r * (0.034 * b - 0.006 * a),
      -0.289 + r * (0.095 * a + 0.021 * b),
    )

  ring = oval(36, 0.633)
  closed(
    'BlackSocket' + k,
    [
      [cast(a, b, r, d) for a, b in ring]
      for r, d in [(1.249, -0.024), (1.16, 0.015), (1.07, 0.023)]
    ],
    m['gloss'],
    p,
  )
  sheet(
    'Release' + k,
    [
      [cast(a, b, r, d) for a, b in ring]
      for r, d in [(1.077, 0.027), (1.036, 0.038), (0.971, 0.04), (0.919, 0.036), (0.879, 0.025)]
    ],
    m['mill'],
    p,
    wrap=True,
    flip=s < 0,
  )
  rail(
    'PullBar' + k,
    [cast(-0.798, b, 0.93, 0.039) for b in samples(-0.862, 0.849, 8)],
    0.009,
    m['alloy'],
    p,
  )
  # Latch screws and spring on the moving edge.
  for j, v in enumerate((0.489, 0.601)):
    x, y, z = wall(s, end(v) - 0.0028, mix(SPLIT + 0.007, 1, v))
    lathe(
      'CardBolt' + str(j) + k,
      [(0, 0.006), (0.002, 0.006), (0.002, 0.003), (0, 0.003)],
      m['jacket'],
      p,
      axis=2,
      center=(x - 0.029 * s, y, z),
      steps=12,
    )
  x, y, z = wall(s, end(0.545) - 0.0028, mix(SPLIT + 0.007, 1, 0.545))
  block('Jaw' + k, (x - 0.033 * s, y, z), (0.041, 0.018, 0.008), m['gasket'], p, 0.0037)
