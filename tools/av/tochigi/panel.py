"""Swept crash pad and hood over the instrument recess."""

from kit import block, material, mount, rail
from profiles import closed, mix, oval, samples, stations

from .canopy import screen

# The scuttle ends on the wraparound glazing. The driver portion extends
# towards the seat, with a separate tunnel over the instrument cards.
curve = stations(
  [
    (-0.715, 0.745, -0.593),
    (-0.615, 0.782, -0.559),
    (-0.374, 0.798, -0.556),
    (-0.156, 0.803, -0.595),
    (-0.098, 0.789, -0.759),
    (0.096, 0.79, -0.755),
    (0.119, 0.784, -0.684),
    (0.369, 0.786, -0.708),
    (0.547, 0.759, -0.68),
    (0.603, 0.754, -0.614),
    (0.673, 0.756, -0.58),
    (0.72, 0.759, -0.606),
  ]
)


def cover(room, m):
  node = mount('CowlPad', parent=room)
  row = []
  for u in samples(-1, 1, 99):
    x = 0.719 * u
    xb, yb, zb = screen(x / 0.752, 0)
    y, z = curve(x)
    row.append(
      [
        (xb, yb - 0.026, zb + 0.013),
        (x, yb - 0.008, zb + 0.031),
        (x, mix(yb, y, 0.61), mix(zb, z, 0.371)),
        (x, y + 0.004, mix(zb, z, 0.692)),
        (x, y, z - 0.024),
        (x, y - 0.006, z - 0.01),
        (x, y - 0.019, z),
        (x, y - 0.051, z + 0.007),
        (x, y - 0.079, z + 0.006),
        (x, y - 0.11, z - 0.016),
        (x, 0.578, z - 0.056),
        (x, 0.456, z - 0.081),
        (x, 0.43, z - 0.131),
        (x, 0.423, min(z - 0.19, zb + 0.08)),
        (x, 0.627, zb + 0.045),
      ]
    )
  closed('CrushPad', row, m['soft'], node)
  for key, s in [('L', -1), ('R', 1)]:
    rail(
      'Demist' + key,
      [
        (s * x, y - 0.001, z + 0.063)
        for x, y, z in [screen(t, 0) for t in samples(0.18, 0.793, 32)]
      ],
      0.008,
      m['soot'],
      node,
    )
    block('Knee' + key, (s * 0.395, 0.503, -0.661), (0.567, 0.211, 0.218), m['seat'], node, 0.054)
    block('Heel' + key, (s * 0.603, 0.468, -0.674), (0.182, 0.431, 0.158), m['liner'], node, 0.061)
    vent = mount('Nozzle' + key, (s * 0.622, 0.679, -0.557), node)
    vent.rotation_euler.z = -s * 0.243
    block('Face' + key, (0, 0, -0.024), (0.113, 0.125, 0.073), m['hide'], vent, 0.021)
    block('VentBox' + key, (0, 0.003, 0.01), (0.084, 0.085, 0.019), m['gasket'], vent, 0.008)
    for i in range(7):
      block(
        f'VentBlade{key}{i}',
        (0, 0.011 * (i - 3), 0.021),
        (0.075, 0.005, 0.019),
        m['trim'],
        vent,
        0.002,
        (-0.212, 0, 0),
      )
    block('Twist' + key, (0, 0.002, 0.029), (0.031, 0.013, 0.014), m['black'], vent, 0.005)
  block('Counter', (0, 0.637, -0.811), (0.266, 0.242, 0.129), m['seat'], node, 0.039)
  block('Stowage', (-0.342, 0.608, -0.622), (0.439, 0.221, 0.158), m['soot'], node, 0.035)
  block('GloveLid', (-0.342, 0.619, -0.569), (0.431, 0.168, 0.047), m['hide'], node, 0.029)
  block('StowagePocket', (-0.342, 0.643, -0.545), (0.102, 0.043, 0.013), m['gasket'], node, 0.006)
  block('GloveLatch', (-0.342, 0.653, -0.539), (0.084, 0.016, 0.012), m['trim'], node, 0.005)
  rail(
    'GloveRail',
    [
      (
        x,
        0.708 - 0.012 * (abs(x + 0.315) / 0.244) ** 4,
        -0.54 - 0.012 * (abs(x + 0.322) / 0.22) ** 6,
      )
      for x in samples(-0.551, -0.118, 38)
    ],
    0.006,
    m['soot'],
    node,
  )
  for i, (x, h, w, y) in enumerate(
    [(0.228, 0.076, 0.068, 0.304), (0.353, 0.074, 0.071, 0.309), (0.491, 0.108, 0.055, 0.297)]
  ):
    block(
      'PedalRubber' + str(i), (x, y, -0.643), (w, h, 0.024), m['seat'], node, 0.009, (-0.268, 0, 0)
    )
    rail(
      'PedalArm' + str(i),
      [(x, y, -0.654), (x, 0.357, -0.692), (x, 0.44, -0.674)],
      0.009,
      m['iron'],
      node,
    )
    for j in range(5):
      block(
        f'Tread{i}_{j}',
        (x, y + 0.011 * (j - 2), -0.631 - 0.003 * (j - 2)),
        (w * 0.76, 0.005, 0.007),
        m['seal'],
        node,
        0.002,
        (-0.268, 0, 0),
      )


def eyebrow(room, m):
  hood = mount('Brow', (0.344, 0.658, -0.654), room)
  curve = stations(
    [
      (-0.24, -0.028),
      (-0.212, 0.046),
      (-0.159, 0.093),
      (-0.086, 0.111),
      (0.002, 0.118),
      (0.093, 0.111),
      (0.156, 0.093),
      (0.204, 0.049),
      (0.234, -0.016),
    ]
  )
  rows = []
  for x in samples(-0.239, 0.233, 60):
    y = curve(x)[0] + 0.033 + 0.011 * (x / 0.239) ** 2
    # Deep lip with a return underneath to keep glare off the clear cover.
    z = 0.085 - 0.022 * (x / 0.239) ** 4
    rows.append(
      [
        (x, y + dy, z + dz)
        for dz, dy in [
          (-0.244, -0.021),
          (-0.177, 0.008),
          (-0.081, 0.017),
          (-0.031, 0.011),
          (-0.011, 0.003),
          (0.002, -0.011),
          (0.003, -0.022),
          (-0.008, -0.029),
          (-0.026, -0.033),
          (-0.042, -0.028),
          (-0.149, -0.025),
        ]
      ]
    )
  closed('MeterPeak', rows, m['soft'], hood)
  rail('PressLine', [r[6] for r in rows], 0.0027, m['soot'], hood)
  # The flanks taper down around the stalks.
  for k, s in [('L', -1), ('R', 1)]:
    side = []
    for y in samples(-0.114, 0.042, 16):
      x = 0.199 - 0.016 * (y / 0.124) ** 2
      side.append([(s * (x + u * 0.029), y, 0.018 + v * 0.078) for u, v in oval(24, 0.396)])
    closed('HoodReturn' + k, side, m['soft'], hood)
    block(
      'ClusterKeypad' + k,
      (s * 0.214, -0.055, 0.097),
      (0.043, 0.091, 0.038),
      m['seal'],
      hood,
      0.011,
      (-0.093, 0.066 * s, 0),
    )
    for i in range(3):
      block(
        f'ClusterKey{k}{i}',
        (s * 0.214, -0.079 + 0.026 * i, 0.119),
        (0.029, 0.021, 0.011),
        m['trim'],
        hood,
        0.004,
      )
  block('Shelf', (0, -0.102, -0.008), (0.43, 0.06, 0.174), m['soot'], hood, 0.019)
  block('CrashRail', (0, -0.152, 0.026), (0.425, 0.063, 0.225), m['hide'], hood, 0.024)


def build(room, m):
  m['soft'] = material('SoftTouch', 0x29292C, 0.631, 0.013)
  cover(room, m)
  eyebrow(room, m)
