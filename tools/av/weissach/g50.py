"""From the bolted floor pivot to the raised, left-set lever. See C table 4 and B141,145,147,157."""

from math import cos, pi, sin, tau

from kit import block, lathe, mount, rail, sheet
from profiles import closed, oval, samples
from stencil import Ink


def pedal(p, m, x, z, tag, angle):
  part = mount(tag + 'Pedal', (x, 0.246, z), p)
  part.rotation_euler.x = angle
  lathe(
    tag + 'Hinge',
    [(-0.035, 0.005), (-0.035, 0.012), (0.034, 0.012), (0.034, 0.005)],
    m['lug'],
    p,
    center=(x, 0.247, z),
    steps=20,
  )
  if tag == 'Accelerator':
    closed(
      'ThrottleBlade',
      [
        [(x1 + w * u, y, 0.001 + v * 0.011) for u, v in oval(24, 0.34)]
        for y, x1, w in [
          (0, 0, 0.026),
          (0.024, 0, 0.031),
          (0.184, 0.017, 0.032),
          (0.207, 0.021, 0.029),
          (0.212, 0.022, 0.022),
        ]
      ],
      m['gasket'],
      part,
    )
    for i in range(3):
      rail(
        'ThrottleRib' + str(i),
        [
          (x1 + 0.014 * (i - 1), y, 0.012)
          for x1, y in [(0, 0.006), (0, 0.025), (0.017, 0.184), (0.021, 0.206)]
        ],
        0.0013,
        m['rubber'],
        part,
        steps=6,
      )
    for i, y in enumerate(samples(0.068, 0.196, 10)):
      x1 = (y - 0.024) * 0.104
      rail(
        'ThrottleTread' + str(i),
        [(x1 + d, y, 0.012) for d in [-0.03, 0.03]],
        0.0011,
        m['thread'],
        part,
        steps=6,
      )
    return
  rail(
    tag + 'Link',
    [(0, 0, 0), (0, 0.068, -0.018), (0.001, 0.127, -0.02), (0.001, 0.154, -0.011)],
    0.012,
    m['lug'],
    part,
  )
  pad = mount(tag + 'Pivot', (0, 0.151, 0), part)
  pad.rotation_euler.x = -0.251
  closed(
    tag + 'Pad',
    [
      [(a * (0.033 + 0.005 * b), b * 0.047, f) for a, b in oval(36, 0.482)]
      for f in [-0.014, -0.004, 0.007]
    ],
    m['gasket'],
    pad,
  )
  lathe(
    tag + 'Round',
    [(0.006, 0.0154), (0.008, 0.017), (0.01, 0.016), (0.009, 0.015)],
    m['rubber'],
    pad,
    axis=2,
    steps=24,
  )
  for j, y in enumerate([0.013, 0.023, 0.033, 0.043, -0.02, -0.03]):
    w = 0.032 if y > 0 else 0.024
    rail(
      tag + 'Tread' + str(j),
      [
        (u * w, y - 0.69 * abs(u) * w, 0.008)
        for u in samples(-1, 1, 10)
        if y < 0 or y > 0.023 or abs(u) >= 0.42
      ],
      0.00177,
      m['rubber'],
      pad,
      steps=6,
    )
  return part


def pedals(p, m):
  block('HeelBoard', (-0.33, 0.243, -0.592), (0.381, 0.008, 0.242), m['skin'], p, 0.0031)
  for j, x in enumerate(samples(-0.515, -0.144, 6)):
    rail(
      'HeelSeam' + str(j),
      [(x, 0.248, -0.472), (x, 0.25, -0.559), (x, 0.249, -0.702)],
      0.0016,
      m['gasket'],
      p,
      steps=6,
    )
  pedal(p, m, -0.469, -0.669, 'Clutch', -0.082)
  pedal(p, m, -0.323, -0.667, 'Service', -0.105)
  pedal(p, m, -0.222, -0.646, 'Accelerator', -0.39)


def console(p, m):
  closed(
    'TunnelTrim',
    [
      [(x * w, y + h * v, z) for x, v in oval(32, 0.366)]
      for z, w, y, h in [
        (-0.602, 0.104, 0.354, 0.114),
        (-0.53, 0.093, 0.356, 0.118),
        (-0.441, 0.089, 0.351, 0.098),
        (-0.316, 0.089, 0.342, 0.06),
        (-0.23, 0.084, 0.34, 0.053),
        (-0.079, 0.078, 0.344, 0.049),
        (0.113, 0.075, 0.338, 0.047),
        (0.293, 0.074, 0.34, 0.049),
        (0.438, 0.075, 0.344, 0.046),
        (0.461, 0.064, 0.341, 0.036),
      ]
    ],
    m['skin'],
    p,
  )
  face = mount('SwitchDeck', (0, 0.434, -0.409), p)
  face.rotation_euler.x = -1.229
  block('SwitchPlate', (0, 0, 0), (0.168, 0.19, 0.029), m['skin'], face, 0.014)
  for j, y in enumerate([-0.044, 0.044]):
    block('SwitchStep' + str(j), (0, y, 0.014), (0.152, 0.083, 0.014), m['rubber'], face, 0.0062)
    block('SwitchWell' + str(j), (0, y, 0.02), (0.14, 0.07, 0.009), m['gasket'], face, 0.004)
  lathe(
    'DeckDial',
    [(0.021, 0.004), (0.023, 0.028), (0.028, 0.027), (0.029, 0.024), (0.029, 0.002)],
    m['rubber'],
    face,
    axis=2,
    center=(0, -0.044, 0),
    steps=44,
  )
  block(
    'ToggleGrasp',
    (0, -0.044, 0.035),
    (0.014, 0.05, 0.018),
    m['skin'],
    face,
    0.006,
    angles=(0, 0, -0.285),
  )
  for j, x in enumerate([-0.043, 0, 0.043]):
    block(
      'Rock' + str(j),
      (x, 0.043, 0.027),
      (0.027, 0.047, 0.012),
      m['thread' if j == 1 else 'skin'],
      face,
      0.004,
      angles=(0.169 if j != 1 else 0, 0, 0),
    )
  icon = Ink(0.03544)
  for a, b in [
    ((-0.049, 0.028), (-0.043, 0.038)),
    ((-0.043, 0.038), (-0.037, 0.028)),
    ((-0.037, 0.028), (-0.049, 0.028)),
  ]:
    icon.line(a, b, 0.0015)
  icon.text('I', 0.043, 0.033, 0.0065)
  icon.apply('HazardTriangle', m['stitch'], face)
  # The lever rises above a separate leather handbrake and its shallow tray.
  block('BrakeTray', (0, 0.379, 0.078), (0.134, 0.297, 0.022), m['gasket'], p, 0.009)
  for s, k in [(-1, 'L'), (1, 'R')]:
    rail(
      'TrayRail' + k, [(s * 0.06, 0.386, z) for z in [-0.067, 0.142, 0.217]], 0.0048, m['rubber'], p
    )
  brake = mount('ParkingBrake', (0, 0.393, 0.218), p)
  closed(
    'Handbrake',
    [
      [(x * w, dy + v * h, z) for x, v in oval(28, 0.735)]
      for z, w, h, dy in [
        (-0.289, 0.013, 0.013, 0.031),
        (-0.281, 0.018, 0.019, 0.03),
        (-0.155, 0.017, 0.019, 0.018),
        (-0.053, 0.016, 0.014, 0.01),
        (0.018, 0.02, 0.026, 0),
      ]
    ],
    m['skin'],
    brake,
  )
  lathe(
    'ReleaseRod',
    [(-0.286, 0.007), (-0.302, 0.008), (-0.303, 0.001), (-0.287, 0.001)],
    m['dark'],
    brake,
    axis=2,
    center=(0, 0.031, 0),
    steps=24,
  )
  block('AftTray', (0, 0.39, 0.336), (0.13, 0.19, 0.013), m['gasket'], p, 0.0061)


def selector(p, m):
  base = mount('ShifterBase', (-0.01, 0.335, -0.176), p)
  # Gather the skirt at the top. A second, tighter sleeve rocks with the shaft.
  shape = oval(56, 0.472)
  folds = []
  for i, (h, w, d) in enumerate(
    [
      (0.051, 0.071, 0.097),
      (0.062, 0.071, 0.096),
      (0.069, 0.062, 0.083),
      (0.077, 0.062, 0.08),
      (0.078, 0.056, 0.067),
      (0.092, 0.042, 0.054),
      (0.103, 0.037, 0.044),
      (0.109, 0.032, 0.037),
    ]
  ):
    row = []
    for j, (x, z) in enumerate(shape):
      a = j * tau / 56
      r = 1 + sin(pi * i / 7) * (0.121 * sin(4 * a + 0.522 * i) + 0.048 * cos(9 * a - 1.13 * i))
      row.append((x * w * r, h + 0.003 * sin(5 * a - 1.57 * i), z * d * r))
    folds.append(row)
  sheet('LowerBoot', folds, m['skin'], base, wrap=True, flip=True)
  rail('BootLip', folds[1] + [folds[1][0]], 0.0027, m['rubber'], base)
  closed(
    'Gather',
    [[(x * 0.032, h, z * 0.038) for x, z in shape] for h in [0.102, 0.11]],
    m['gasket'],
    base,
  )
  lever = mount('Selector', parent=base)
  rows = []
  for j, (h, w) in enumerate(
    [
      (0.073, 0.024),
      (0.09, 0.031),
      (0.108, 0.029),
      (0.113, 0.027),
      (0.126, 0.021),
      (0.136, 0.024),
      (0.15, 0.019),
      (0.184, 0.019),
      (0.212, 0.021),
    ]
  ):
    rows.append(
      [
        ((w + 0.0026 * sin(3 * a + j)) * cos(a), h + 0.002 * sin(4 * a + j), w * sin(a))
        for a in samples(0, tau, 40)[:-1]
      ]
    )
  closed('UpperBoot', rows, m['skin'], lever)
  for i in [9, 10]:
    rail('ShiftSeam' + str(i), [r[i] for r in rows], 0.00094, m['thread'], lever, steps=6)
  grip = mount('Knob', (0, 0.224, 0), lever)
  lathe(
    'ShiftBall',
    [
      (-0.029, 0.018),
      (-0.018, 0.03),
      (-0.006, 0.035),
      (0.008, 0.035),
      (0.021, 0.029),
      (0.026, 0.021),
      (0.026, 0.0009),
      (-0.025, 0.001),
    ],
    m['skin'],
    grip,
    axis=1,
    steps=52,
  )
  cap = mount('Pattern', (0, 0.024, 0), grip)
  cap.rotation_euler.x = -pi / 2
  lathe(
    'ShiftLens',
    [(-0.003, 0.02), (0.001, 0.023), (0.0032, 0.021), (0.0035, 0.001), (-0.003, 0.001)],
    m['gloss'],
    cap,
    axis=2,
    steps=36,
  )
  # B147 reads R 1 3 5 over 2 4. Only the game uses the empty lower right slot.
  ink = Ink(0.00363)
  for j, c in enumerate('R135'):
    x = (j - 1.5) * 0.0083
    ink.text(c, x, 0.009, 0.00533, weight=0.133, aspect=0.897)
    ink.line((x, 0.005), (x, -0.0046 if j in (1, 2) else 0), 0.00082)
    if j in (1, 2):
      ink.text(str(2 * j), x, -0.009, 0.0055, aspect=0.85)
  ink.line((-0.01245, 0), (0.01245, 0), 0.00086)
  ink.apply('FiveSpeed', m['stitch'], cap)
