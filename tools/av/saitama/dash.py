"""Low passenger shelf, compound grain pad, separate binnacle and side nozzles."""

from math import cos, pi, sin

from kit import block, mount, rail, sheet
from profiles import closed, mix, samples, stations

from .canopy import screen
from .stack import outlet


def crown(x, t):
  # Deep screen base, with room above the steering shaft for a free visor lip.
  half = abs(x) / 0.763
  top = 1.006 + 0.032 * (1 - half**3)
  y = mix(0.928 - 0.012 * half, top, t) + 0.017 * sin(t * pi)
  z = mix(-1.068 + 0.155 * half**2, -0.598 - 0.03 * half**2, t)
  return x, y, z


def build(panel, m):
  pad = mount('Bolster', parent=panel)
  sheet(
    'CrashPad',
    [[crown(x, t) for x in samples(-0.762, 0.762, 64)] for t in samples(0, 1, 34)],
    m['grain'],
    pad,
    flip=True,
  )
  rail('ScreenStrip', [crown(x, 0.011) for x in samples(-0.761, 0.761, 45)], 0.007, m['well'], pad)
  # Return the dash to the screen seal. The centre defroster sits over the joint.
  rows = []
  for v in samples(0, 1, 12):
    row = []
    for u in samples(-1, 1, 72):
      a = crown(u * 0.766, 0.392)
      b = screen(u, 0.046)
      row.append(tuple(mix(x, y, v) for x, y in zip(a, b, strict=True)))
    rows.append(row)
  sheet('Defroster', rows, m['grain'], pad)
  rail('DashLip', rows[-1], 0.0067, m['gasket'], pad)
  for i in [6, 8, 10]:
    rail('HeatSlot' + str(i), rows[i][14:58], 0.005, m['black'], pad)
  # Undercut driver side extends to the clutch panel.
  block('FireWall', (0, 0.668, -0.868), (1.515, 0.489, 0.209), m['grain'], pad, 0.065)
  block('KneeGuard', (-0.422, 0.701, -0.663), (0.634, 0.294, 0.247), m['grain'], pad, 0.06)
  block('BinnacleFront', (-0.374, 0.856, -0.591), (0.401, 0.147, 0.115), m['trim'], pad, 0.043)
  # The instrument recess closes at the back, while the hood follows the dial tops.
  shell = []
  for z, rise, width in [
    (-0.899, 0.073, 0.222),
    (-0.738, 0.178, 0.225),
    (-0.576, 0.207, 0.218),
    (-0.515, 0.211, 0.214),
    (-0.411, 0.204, 0.209),
    (-0.403, 0.198, 0.206),
  ]:
    shell.append(
      [(-0.374 + width * cos(a), 0.932 + rise * sin(a) ** 0.803, z) for a in samples(0, pi, 58)]
    )
  sheet('CowlArch', shell, m['grain'], pad)
  inner = [[(x, 0.986 + (y - 0.986) * 0.916, z) for x, y, z in row] for row in shell]
  sheet('CowlFelt', inner, m['mat'], pad, flip=True)
  sheet('CowlSeam', [shell[-1], inner[-1]], m['seat'], pad)
  rail('CowlRoll', shell[-1], 0.0061, m['seat'], pad)
  for j in [-1, 1]:
    rail('EdgeRoll' + str(j), [row[0 if j == 1 else -1] for row in shell], 0.007, m['grain'], pad)
  # Two sides taper into the doors with taller outboard vents.
  for tag, s in [('L', -1), ('R', 1)]:
    frame = mount('Outer' + tag, (s * 0.681, 0.926, -0.553), pad)
    frame.rotation_euler.z = 0.16 * s
    frame.rotation_euler.x = -0.097
    block('Cap' + tag, (0, -0.049, -0.113), (0.178, 0.302, 0.24), m['grain'], frame, 0.044)
    outlet('Corner' + tag, frame, m, 0, 0, 0.011, 0.116, 0.135)
    block('Thumbwheel' + tag, (0, -0.088, 0.009), (0.091, 0.021, 0.019), m['trim'], frame, 0.008)
    rail(
      'Dial' + tag,
      [(-0.026, -0.088, 0.018), (-0.011, -0.088, 0.022), (0.043, -0.088, 0.018)],
      0.005,
      m['black'],
      frame,
    )
    block('TabMark' + tag, (-0.011, -0.088, 0.027), (0.002, 0.008, 0.002), m['cast'], frame, 0.0007)
    rail(
      'Outboard' + tag,
      [crown(s * x, 0.642) for x in samples(0.565, 0.718, 14)],
      0.007,
      m['liner'],
      pad,
    )
  # Glovebox hinge follows the upward sweep on the far side.
  cross = stations(
    [
      (0.136, 1.025, -0.555),
      (0.218, 1.047, -0.501),
      (0.381, 1.04, -0.49),
      (0.613, 1.018, -0.518),
      (0.72, 0.964, -0.587),
    ]
  )
  rows = []
  for x in samples(0.081, 0.71, 46):
    y, z = cross(x)
    rows.append(
      [
        (x, y + dy, z + dz)
        for dy, dz in [
          (-0.26, -0.22),
          (-0.07, -0.27),
          (-0.029, -0.221),
          (-0.009, -0.163),
          (0, -0.097),
          (-0.004, -0.044),
          (-0.013, -0.022),
          (-0.03, -0.005),
          (-0.048, 0.002),
          (-0.087, 0.005),
          (-0.163, 0.002),
          (-0.204, -0.017),
          (-0.222, -0.033),
          (-0.234, -0.059),
          (-0.239, -0.126),
        ]
      ]
    )
  closed('AirbagCover', rows, m['grain'], pad)
  rail(
    'BoxSeam',
    [(x, cross(x)[0] - 0.203, cross(x)[1] - 0.018) for x in samples(0.165, 0.619, 29)],
    0.0036,
    m['gasket'],
    pad,
  )
  block('Bin', (0.408, 0.687, -0.583), (0.536, 0.274, 0.205), m['trim'], pad, 0.045, (-0.246, 0, 0))
  block('GloveCatch', (0.248, 0.781, -0.492), (0.127, 0.047, 0.028), m['black'], pad, 0.013)
  block('GloveLever', (0.235, 0.784, -0.474), (0.078, 0.027, 0.015), m['trim'], pad, 0.006)
  block(
    'DeadPedal',
    (-0.651, 0.401, -0.805),
    (0.118, 0.222, 0.048),
    m['seal'],
    panel,
    0.012,
    (-0.564, 0, 0),
  )
  # Mount metal pedals beneath a rubber tread, including the long floor pedal.
  for i, x in enumerate([-0.516, -0.374, -0.244], 1):
    length = 0.183 if i == 3 else 0.089
    foot = mount('Pedal' + str(i), (x, 0.406, -0.736 if i == 3 else -0.684), panel)
    foot.rotation_euler.x = -0.348
    block('PedalPad' + str(i), (0, 0, 0), (0.065, length, 0.022), m['trim'], foot, 0.009)
    for j, t in enumerate(samples(-0.399 * length, 0.399 * length, 7)):
      block(f'PedalRib{i}-{j}', (0, t, 0.012), (0.054, 0.006, 0.005), m['seal'], foot, 0.002)
    if i in [1, 2]:
      rail(
        'Strut' + str(i),
        [(0, 0, -0.016), (0, 0.087, -0.041), (0, 0.223, -0.038)],
        0.012,
        m['graphite'],
        foot,
      )
