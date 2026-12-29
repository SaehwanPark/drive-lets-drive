"""Manual selector, folding gaiter, rear trim and the long door linings."""

from math import pi

from kit import block, lathe, mount, rail, sheet

from .cluster import lettering
from .flanks import cant
from .sections import SIDES, outline, softened, steps


def transmission(frame, m):
  tunnel = mount('Transmission', parent=frame)
  block('Carpet', (0, 0.226, 0), (1.34, 0.046, 1.59), m['foam'], tunnel, 0.021)
  block('TunnelCarpet', (0, 0.299, -0.03), (0.202, 0.155, 1.275), m['boot'], tunnel, 0.064)
  block('BaseTower', (-0.009, 0.372, -0.146), (0.202, 0.097, 0.492), m['cover'], tunnel, 0.017)
  block('LowerTower', (-0.009, 0.411, -0.346), (0.206, 0.114, 0.111), m['brow'], tunnel, 0.009)
  block('GateRim', (-0.012, 0.417, -0.105), (0.184, 0.014, 0.204), m['trim'], tunnel, 0.006)
  block('GateHole', (-0.012, 0.425, -0.105), (0.173, 0.013, 0.194), m['brow'], tunnel, 0.005)
  rows = []
  for step in range(5):
    w = 0.077 - 0.0098 * step
    h = w + 0.009 - 0.002 * step
    for u, dy in [(-0.007, 0), (0.001, 0.004), (0.002, 0.008), (-0.001, 0.011), (-0.01, 0.014)]:
      ring = softened(
        [(-w - u, -h - u), (w + u, -h - u), (w + u, h + u), (-w - u, h + u)], 0.012, 4
      )
      rows.append([(x - 0.012, 0.43 + 0.016 * step + dy, z - 0.105) for x, z in ring])
  sheet('Bellows', rows, m['cover'], tunnel, wrap=True)
  block('Throat', (-0.012, 0.506, -0.105), (0.062, 0.006, 0.067), m['brow'], tunnel, 0.002)
  root = mount('Selector', (-0.012, 0.475, -0.105), tunnel)
  lathe(
    'Shaft',
    [(0.008, 0.002), (0.01, 0.011), (0.094, 0.009), (0.098, 0.011), (0.102, 0.003)],
    m['brow'],
    root,
    axis=1,
    steps=32,
  )
  lathe(
    'Collar',
    [(0.082, 0.009), (0.082, 0.014), (0.086, 0.014), (0.086, 0.009)],
    m['raw'],
    root,
    axis=1,
    steps=32,
  )
  top = mount('Knob', (0, 0.126, 0), root)
  lathe(
    'Pommel',
    [
      (-0.042, 0.002),
      (-0.042, 0.015),
      (-0.019, 0.022),
      (-0.01, 0.028),
      (0.008, 0.03),
      (0.019, 0.026),
      (0.025, 0.018),
      (0.026, 0.005),
      (0.026, 0.001),
    ],
    m['seat'],
    top,
    axis=1,
    steps=44,
  )
  cap = mount('Inlay', (0, 0.026, 0), top)
  cap.rotation_euler[0] = -pi / 2
  block('Crossgate', (0, 0, 0), (0.023, 0.001, 0.0013), m['raw'], cap)
  for j, name in enumerate(['12', '34', '5R']):
    x = (j - 1) * 0.011
    block('Gate' + name, (x, 0, 0), (0.001, 0.011, 0.0013), m['raw'], cap)
    for k, label in enumerate(name):
      lettering('Gear' + label, label, x, 0.009 - 0.018 * k, 0.0006, 0.005, m['raw'], cap)
  block('RearCup', (0, 0.372, 0.305), (0.163, 0.112, 0.451), m['belt'], tunnel, 0.029)
  block('Storage', (0, 0.409, 0.38), (0.148, 0.092, 0.227), m['boot'], tunnel, 0.018)
  block('Tray', (0, 0.453, 0.372), (0.129, 0.009, 0.205), m['brow'], tunnel, 0.004)
  block(
    'BrakeBoot',
    (0.016, 0.428, 0.153),
    (0.063, 0.054, 0.218),
    m['foam'],
    tunnel,
    0.02,
    (0.129, 0, 0),
  )
  block(
    'Parking', (0.016, 0.471, 0.112), (0.035, 0.045, 0.226), m['seat'], tunnel, 0.016, (0.193, 0, 0)
  )
  block(
    'ButtonLock',
    (0.016, 0.491, -0.006),
    (0.014, 0.013, 0.024),
    m['raw'],
    tunnel,
    0.006,
    (0.193, 0, 0),
  )
  for s, side in SIDES:
    block(
      'Mat' + side, (s * 0.371, 0.253, -0.413), (0.478, 0.008, 0.493), m['liner'], tunnel, 0.003
    )
    for i in range(11):
      block(
        'CarpetStrip' + side + str(i),
        (s * 0.372, 0.257, -0.647 + 0.023 * i),
        (0.423, 0.004, 0.006),
        m['foam'],
        tunnel,
      )
  for i, (x, y, z, w, h) in enumerate(
    [
      (0.224, 0.36, -0.616, 0.06, 0.071),
      (0.334, 0.36, -0.619, 0.069, 0.072),
      (0.433, 0.337, -0.641, 0.042, 0.131),
    ]
  ):
    rail(
      'Link' + str(i), [(x, y, z), (x, 0.474, -0.709), (x, 0.567, -0.654)], 0.011, m['iron'], tunnel
    )
    block('Foot' + str(i), (x, y, z), (w, h, 0.023), m['seal'], tunnel, 0.01, (-0.37, 0, 0))
    for k in range(5):
      block(
        'RibPad' + str(i) + str(k),
        (x, y + (k - 2) * 0.011, z + 0.012 - (k - 2) * 0.0042),
        (w * 0.82, 0.005, 0.005),
        m['brow'],
        tunnel,
        0.001,
      )
  return root


def cards(frame, doors, m):
  for s, side in SIDES:
    door = doors[side]
    # Painted hems fold around the window regulator and latch. The
    # narrow reveal stays with the door when viewing the open jamb.
    block(
      'InnerSkin' + side, (s * 0.724, 0.493, -0.027), (0.046, 0.608, 1.412), m['foam'], door, 0.02
    )
    for i, z in enumerate((-0.736, 0.678)):
      outline(
        'DoorFold' + side + str(i),
        [
          (s * x, y, z)
          for x, y in [
            (0.709, 0.168),
            (0.754, 0.171),
            (0.772, 0.544),
            (0.737, cant(z)),
            (0.698, cant(z) - 0.017),
            (0.687, 0.379),
          ]
        ],
        (0, 0, 0.046 if i == 0 else -0.046),
        m['lower'],
        door,
        0.008,
      )
      rail(
        'DoorWeather' + side + str(i),
        [(s * 0.699, 0.19, z), (s * 0.688, 0.418, z), (s * 0.684, 0.69, z), (s * 0.697, 0.801, z)],
        0.009,
        m['brow'],
        door,
      )
    block('Striker' + side, (s * 0.729, 0.644, 0.674), (0.038, 0.075, 0.02), m['iron'], door, 0.007)
    block('Engage' + side, (s * 0.732, 0.643, 0.684), (0.036, 0.016, 0.009), m['belt'], door, 0.004)
    block(
      'InnerRail' + side, (s * 0.71, 0.217, -0.026), (0.073, 0.052, 1.383), m['brow'], door, 0.016
    )
    block('Pulled' + side, (s * 0.712, 0.508, -0.026), (0.07, 0.547, 1.328), m['foam'], door, 0.031)
    block('Card' + side, (s * 0.674, 0.584, -0.029), (0.032, 0.31, 1.238), m['boot'], door, 0.015)
    block('Panel' + side, (s * 0.656, 0.66, -0.021), (0.019, 0.149, 1.222), m['cord'], door, 0.008)
    block(
      'TrayDoor' + side, (s * 0.632, 0.466, -0.054), (0.079, 0.066, 0.744), m['foam'], door, 0.023
    )
    block(
      'TrayEdge' + side, (s * 0.614, 0.465, -0.006), (0.056, 0.034, 0.421), m['trim'], door, 0.015
    )
    block(
      'TrayGrab' + side,
      (s * 0.643, 0.537, 0.197),
      (0.059, 0.177, 0.059),
      m['foam'],
      door,
      0.016,
      (-0.152, 0, 0),
    )
    block(
      'Pocket' + side, (s * 0.671, 0.303, -0.099), (0.085, 0.094, 0.747), m['cover'], door, 0.019
    )
    block(
      'LockPlate' + side, (s * 0.643, 0.683, -0.229), (0.023, 0.067, 0.166), m['brow'], door, 0.009
    )
    block(
      'LockInner' + side, (s * 0.631, 0.682, -0.227), (0.009, 0.047, 0.136), m['cove'], door, 0.003
    )
    block(
      'ReleaseDoor' + side,
      (s * 0.622, 0.684, -0.212),
      (0.019, 0.031, 0.092),
      m['trim'],
      door,
      0.007,
    )
    block(
      'LockTab' + side, (s * 0.627, 0.685, -0.282), (0.015, 0.023, 0.03), m['danger'], door, 0.005
    )
    rows = []
    for z in steps(19, -0.679, 0.65):
      h = cant(z)
      rows.append(
        [
          (s * x, h + y, z)
          for x, y in [
            (0.73, -0.081),
            (0.736, -0.024),
            (0.727, -0.005),
            (0.673, -0.005),
            (0.649, -0.016),
            (0.645, -0.056),
            (0.652, -0.095),
            (0.684, -0.1),
          ]
        ]
      )
    sheet('SillRoll' + side, rows, m['seat'], door, wrap=True, flip=s < 0)
    block(
      'InnerQuarter' + side,
      (s * 0.662, 0.743, 0.999),
      (0.088, 0.205, 0.67),
      m['boot'],
      frame,
      0.032,
    )
    block(
      'RearPad' + side, (s * 0.646, 0.758, 1.444), (0.107, 0.213, 0.519), m['foam'], frame, 0.026
    )
    block(
      'TrimBox' + side, (s * 0.615, 0.731, 1.111), (0.215, 0.132, 0.657), m['foam'], frame, 0.042
    )
    block(
      'BReturn' + side, (s * 0.669, 0.487, 0.713), (0.071, 0.565, 0.078), m['trim'], frame, 0.024
    )
