"""B79, 82 and 87. Separate upholstery and controls on the opening door."""

from kit import block, lathe, mount, rail, sheet
from profiles import closed, oval, samples

from .side import boundary, centre, crown


def floor(trim, m):
  p = mount('Carpet', parent=trim)
  closed(
    'FrontRug',
    [
      [(w * u, y + 0.019 * v, z) for u, v in oval(24, 0.311)]
      for w, y, z in [
        (0.688, 0.577, -0.846),
        (0.71, 0.438, -0.82),
        (0.762, 0.311, -0.697),
        (0.816, 0.245, -0.518),
        (0.809, 0.236, 0.217),
        (0.786, 0.224, 0.606),
        (0.689, 0.346, 0.862),
        (0.631, 0.401, 1.113),
      ]
    ],
    m['treadcut'],
    p,
  )
  block('TunnelCarpet', (0, 0.326, 0.044), (0.27, 0.203, 1.43), m['liner'], p, 0.049)
  block('Bulkhead', (0, 0.691, -0.824), (1.558, 0.578, 0.052), m['liner'], p, 0.021)
  for s, key in [(-1, 'L'), (1, 'R')]:
    block('Foot' + key, (s * 0.433, 0.262, -0.346), (0.514, 0.023, 0.462), m['seal'], p, 0.011)
    block(
      'Riser' + key,
      (s * 0.669, 0.425, -0.701),
      (0.135, 0.35, 0.202),
      m['liner'],
      p,
      0.045,
      (-0.284, 0, 0),
    )
    for i in range(17):
      x = s * (0.203 + 0.028 * i)
      rail(
        'FluteMat' + key + str(i),
        [(x, 0.274, -0.131), (x, 0.275, -0.443), (x, 0.288, -0.564), (x, 0.337, -0.684)],
        0.004,
        m['rubber'],
        p,
        steps=6,
      )
    block('RearMat' + key, (s * 0.431, 0.247, 0.461), (0.493, 0.034, 0.334), m['seal'], p, 0.016)
    block('SillPad' + key, (s * 0.742, 0.25, 0.47), (0.112, 0.1, 0.309), m['gasket'], p, 0.027)
    # Parcel shelf and wheel housing trims close the gaps to the rear belt line.
    closed(
      'WheelTrim' + key,
      [
        [(s * (0.72 + w * u), y + h * v, z) for u, v in oval(26, 0.423)]
        for z, w, y, h in [
          (0.822, 0.064, 0.504, 0.272),
          (1.011, 0.074, 0.649, 0.254),
          (1.301, 0.081, 0.794, 0.181),
          (1.456, 0.079, 0.839, 0.159),
          (1.61, 0.052, 0.91, 0.088),
        ]
      ],
      m['liner'],
      p,
    )
    rail(
      'UpperBelt' + key,
      [(s * 0.695, 1.035, 1.244), (s * 0.674, 1.041, 1.214), (s * 0.68, 1.027, 1.207)],
      0.019,
      m['seal'],
      p,
    )
    closed(
      'PillarPad' + key,
      [
        [(s * (x + u * 0.028), y, z + 0.048 * v) for u, v in oval(20, 0.39)]
        for y, z, x in [
          (0.278, 0.346, 0.768),
          (0.911, 0.365, 0.762),
          (1.046, 0.386, 0.762),
          (1.213, 0.426, 0.721),
          (1.387, 0.451, 0.66),
        ]
      ],
      m['seal'],
      p,
    )
    block(
      'Adjuster' + key,
      (s * 0.717, 1.169, 0.407),
      (0.036, 0.141, 0.054),
      m['rubber'],
      p,
      0.014,
      (0.19, 0, s * 0.17),
    )
    path = [(0.729, 0.333, 0.242), (0.722, 0.74, 0.283), (0.694, 1.125, 0.388), (0.7, 1.208, 0.414)]
    sheet(
      'FrontBelt' + key,
      [[(s * x, y, z + w * 0.024) for w in [-1, 0, 1]] for x, y, z in path],
      m['belt'],
      p,
      flip=s < 0,
    )


def liner(frame, trim, m, s, key):
  p = mount('Card' + key, parent=frame)
  rows = []
  for v in samples(0, 1, 24):
    y = 0.234 + 0.725 * v
    z0 = boundary(v) + 0.015
    z1 = centre(y) - 0.021
    rows.append(
      [(s * (0.799 + 0.034 * u), y, z0 + (z1 - z0) * (0.5 + 0.5 * t)) for u, t in oval(34, 0.45)]
    )
  closed('InnerDoor' + key, rows, m['rubber'], p)
  closed(
    'WaistPad' + key,
    [
      [(s * (0.796 + 0.047 * u), crown(z) - 0.058 + 0.059 * v, z) for u, v in oval(18, 0.68)]
      for z in (-0.809, -0.643, -0.247, 0.111, 0.264, 0.286)
    ],
    m['grain'],
    p,
  )
  # Inset diagonally stitched strip between the chrome latch and the B trim.
  sheet(
    'Quilt' + key,
    [
      [
        (s * (0.763 - 0.005 * t), 0.701 + 0.159 * t + 0.013 * u, -0.36 + 0.576 * u - 0.067 * t)
        for u in samples(0, 1, 8)
      ]
      for t in samples(0, 1, 7)
    ],
    m['inlay'],
    p,
    flip=s < 0,
  )
  for j in range(6):
    for k in range(2):
      rail(
        'Sewn' + key + str(j) + str(k),
        [
          (s * (0.762 - 0.005 * t), 0.711 + 0.135 * t, -0.325 + 0.093 * j - 0.053 * t + 0.005 * k)
          for t in (0, 0.3, 0.67, 1)
        ],
        0.0007,
        m['race'],
        p,
        steps=5,
      )
  block('LatchRecess' + key, (s * 0.76, 0.789, -0.517), (0.034, 0.091, 0.167), m['gloss'], p, 0.014)
  rail(
    'BrightPull' + key,
    [
      (s * 0.745, 0.809, -0.458),
      (s * 0.724, 0.779, -0.464),
      (s * 0.724, 0.772, -0.562),
      (s * 0.733, 0.786, -0.58),
    ],
    0.009,
    m['foil'],
    p,
  )
  block('LockFlag' + key, (s * 0.738, 0.805, -0.466), (0.009, 0.024, 0.014), m['race'], p, 0.003)
  closed(
    'ElbowPad' + key,
    [
      [(s * (x + w * u), y + 0.049 * v, z) for u, v in oval(22, 0.54)]
      for z, x, y, w in [
        (-0.641, 0.755, 0.669, 0.033),
        (-0.56, 0.732, 0.655, 0.058),
        (-0.339, 0.718, 0.631, 0.065),
        (-0.081, 0.727, 0.617, 0.068),
        (0.233, 0.746, 0.612, 0.054),
        (0.271, 0.755, 0.617, 0.033),
      ]
    ],
    m['grain'],
    p,
  )
  block(
    'KeyDeck' + key,
    (s * 0.715, 0.689, -0.371),
    (0.098, 0.023, 0.364),
    m['gloss'],
    p,
    0.01,
    (0.108, 0, 0),
  )
  block(
    'FingerPull' + key, (s * 0.719, 0.671, -0.083), (0.076, 0.012, 0.166), m['gasket'], p, 0.005
  )
  rail(
    'TrimStrip' + key,
    [
      (s * 0.68, 0.694, -0.551),
      (s * 0.663, 0.674, -0.412),
      (s * 0.653, 0.648, -0.164),
      (s * 0.659, 0.646, -0.009),
    ],
    0.004,
    m['foil'],
    p,
  )
  rail(
    'SoftGrip' + key,
    [
      (s * 0.676, 0.665, -0.173),
      (s * 0.676, 0.697, -0.133),
      (s * 0.682, 0.691, -0.045),
      (s * 0.685, 0.665, 0.015),
    ],
    0.007,
    m['trim'],
    p,
  )
  for i in range(4 if s < 0 else 1):
    z = -0.279 - 0.094 * (i // 2)
    x = s * (0.694 + 0.042 * (i % 2))
    block(
      'WindowKey' + key + str(i),
      (x, 0.707 - 0.108 * (z + 0.37), z),
      (0.032, 0.016, 0.054),
      m['seal'],
      p,
      0.005,
      (0.147, 0, 0),
    )
    block(
      'WindowMark' + key + str(i),
      (x, 0.719 - 0.108 * (z + 0.37), z - 0.012),
      (0.014, 0.002, 0.003),
      m['reflector'],
      p,
      0.0007,
    )
  block('DoorSwitch' + key, (s * 0.715, 0.715, -0.456), (0.029, 0.018, 0.048), m['trim'], p, 0.005)
  if s < 0:
    lathe(
      'AdjustMirror',
      [(0.695, 0.002), (0.695, 0.025), (0.733, 0.021), (0.735, 0.001)],
      m['seal'],
      p,
      1,
      (-0.72, 0, -0.514),
      steps=24,
    )
  # A U-shaped cross section leaves an actual opening over the bin.
  closed(
    'DoorBin' + key,
    [
      [
        (s * (0.768 - (0.768 - x) * q), 0.345 + (y - 0.345) * h, z)
        for x, y in [
          (0.768, 0.318),
          (0.74, 0.287),
          (0.684, 0.284),
          (0.663, 0.307),
          (0.653, 0.356),
          (0.652, 0.424),
          (0.66, 0.443),
          (0.671, 0.441),
          (0.672, 0.339),
          (0.68, 0.322),
          (0.745, 0.334),
          (0.763, 0.371),
        ]
      ]
      for z, q, h in [
        (-0.514, 0.21, 0.41),
        (-0.442, 0.811, 0.974),
        (-0.359, 1, 1.072),
        (-0.135, 0.956, 0.927),
        (0.013, 0.918, 0.788),
        (0.139, 0.749, 0.61),
        (0.219, 0.467, 0.49),
        (0.264, 0.134, 0.191),
      ]
    ],
    m['rubber'],
    p,
  )
  block('DoorPocket' + key, (s * 0.763, 0.43, -0.204), (0.008, 0.184, 0.456), m['liner'], p, 0.003)
  block(
    'PocketFloor' + key, (s * 0.721, 0.339, -0.191), (0.076, 0.017, 0.458), m['liner'], p, 0.006
  )
  closed(
    'SpeakerCase' + key,
    [
      [(s * x, 0.427 + r * (v - 0.243 * u), -0.577 + r * 1.164 * u) for u, v in oval(30, 0.716)]
      for x, r in ((0.775, 0.137), (0.743, 0.14), (0.718, 0.124), (0.701, 0.103))
    ],
    m['rubber'],
    p,
  )
  closed(
    'SpeakerFace' + key,
    [
      [(s * x, 0.427 + r * (v - 0.243 * u), -0.574 + r * 1.164 * u) for u, v in oval(30, 0.716)]
      for x, r in [(0.711, 0.108), (0.702, 0.108), (0.698, 0.097)]
    ],
    m['liner'],
    p,
  )
  for j, t in enumerate(samples(-0.82, 0.82, 18)):
    reach = 0.102 * (1 - abs(t) ** 2.77) ** 0.367
    rail(
      'SpeakerBar' + key + str(j),
      [(s * 0.697, 0.425 + 0.094 * t - 0.217 * z, -0.574 + z) for z in [-reach, 0, reach]],
      0.0015,
      m['rubber'],
      p,
      steps=5,
    )
  # Fixed rear panels step up over the rear wheel, clear of the moving front leaf.
  closed(
    'RearCard' + key,
    [
      [(s * (x + w * u), y + h * v, z) for u, v in oval(26, 0.38)]
      for x, w, z, y, h in [
        (0.781, 0.05, 0.364, 0.618, 0.331),
        (0.778, 0.056, 0.501, 0.624, 0.347),
        (0.776, 0.059, 0.732, 0.639, 0.336),
        (0.774, 0.061, 0.913, 0.721, 0.249),
        (0.779, 0.059, 1.159, 0.828, 0.161),
        (0.777, 0.051, 1.347, 0.879, 0.099),
      ]
    ],
    m['grain'],
    trim,
  )
  block('BackRecess' + key, (s * 0.715, 0.83, 0.526), (0.013, 0.052, 0.149), m['seal'], trim, 0.006)
  block(
    'BackPullStrip' + key, (s * 0.699, 0.82, 0.534), (0.018, 0.022, 0.096), m['rim'], trim, 0.007
  )
  block('SidePad' + key, (s * 0.716, 0.631, 0.639), (0.099, 0.119, 0.51), m['grain'], trim, 0.044)
