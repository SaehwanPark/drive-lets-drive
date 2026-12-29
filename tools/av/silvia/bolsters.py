"""Two low sport seats and compact 2+2 bench in charcoal cloth."""

from math import cos, pi

from kit import block, lathe, mount, rail
from profiles import closed, oval, samples, smooth


def horizontal(base, a, x, y, z, w, t, d, m):
  # Individual transverse seams pinch the face into six soft channels.
  block('Squab' + a, (x, y, z), (2 * w, 2 * t, 2 * d), m['side'], base, t * 0.871)
  for j in range(6):
    f = j / 6
    p = z - d * 0.948 + (f + 1 / 12) * 1.845 * d
    b = w * (0.62 + 0.077 * cos(f * pi))
    closed(
      f'Tuck{a}{j}',
      [
        [(x + u * b, y + t + (v * 0.015 + 0.009) * k, q) for u, v in oval(24, 0.623)]
        for q, k in [
          (p - d * 0.158, 0.292),
          (p - d * 0.129, 0.708),
          (p - d * 0.072, 0.911),
          (p + 0.007, 1),
          (p + d * 0.11, 0.822),
          (p + d * 0.154, 0.273),
        ]
      ],
      m['cloth'],
      base,
    )
  for s in [-1, 1]:
    sections = []
    for f, h, q in [
      (-0.994, 0.28, 0.71),
      (-0.893, 0.74, 0.943),
      (-0.556, 1, 0.962),
      (0.125, 0.811, 1.044),
      (0.632, 0.828, 1.094),
      (0.899, 0.63, 0.943),
    ]:
      sections.append(
        [
          (x + s * w * (0.798 + 0.243 * u * q), y + t * h * (0.77 + 0.815 * v), z + d * f)
          for u, v in oval(23, 0.86)
        ]
      )
    closed(f'SideCheek{a}{s}', sections, m['side'], base)
    rail(f'CushionThread{a}{s}', [row[5] for row in sections], 0.00144, m['thread'], base, steps=6)


def upright(base, label, x, y, z, w, rise, slope, m, back):
  def height(h):
    return y + h * rise

  def at(h):
    return z + h * slope

  path = [
    (0.018, 0.867),
    (0.148, 1),
    (0.693, 0.977),
    (0.824, 0.936),
    (0.929, 0.796),
    (0.973, 0.625),
    (1, 0.489),
  ]
  closed(
    'SeatBack' + label,
    [[(x + w * u * b, height(f), at(f) + v * 0.062) for u, v in oval(32, 0.536)] for f, b in path],
    m['side'],
    base,
  )
  for j in range(6):
    face = []
    for k in samples(0, 1, 7):
      v = (j + k) / 6
      h = 0.084 + 0.833 * v
      b = w * (0.698 - 0.144 * v - 0.088 * smooth((v - 0.744) / 0.256))
      depth = 0.057 + 0.011 * (1 - (k * 2 - 1) ** 2) + 0.019 * (1 - v)
      face.append([(x + u * b, height(h), at(h) - depth + t * 0.017) for u, t in oval(24, 0.622)])
    closed(f'FaceWeave{label}{j}', face, m['cloth'], base)
  for s in [-1, 1]:
    ribs = []
    for f, b in path:
      d = 0.051 if back else 0.089
      ribs.append(
        [
          (
            x + s * w * b * (0.789 + u * 0.264),
            height(f),
            at(f) - 0.068 + v * d * (0.82 + 0.18 * b),
          )
          for u, v in oval(24, 0.748)
        ]
      )
    closed(f'UpperPad{label}{s}', ribs, m['side'], base)
    rail(f'BackPiping{label}{s}', [row[17] for row in ribs], 0.0015, m['thread'], base, steps=6)
    if not back:
      rail(
        f'Guide{label}{s}',
        [(x + s * 0.079, height(f), at(f)) for f in [0.913, 1.166]],
        0.0065,
        m['ash'],
        base,
      )
  if not back:
    closed(
      'Headrest' + label,
      [
        [(x + u * b, h, at(1.071) + v * d + 0.112 * (h - 0.999)) for u, v in oval(28, 0.64)]
        for h, b, d in [
          (0.936, 0.104, 0.043),
          (0.955, 0.127, 0.065),
          (1.01, 0.138, 0.072),
          (1.079, 0.128, 0.067),
          (1.103, 0.108, 0.046),
          (1.11, 0.072, 0.031),
        ]
      ],
      m['side'],
      base,
    )
    rail(
      'HeadrestBead' + label,
      [(x + u * 0.133, 1.022 + v * 0.083, at(1.07) + v * 0.012) for u, v in oval(36, 0.651)],
      0.0017,
      m['thread'],
      base,
      steps=6,
    )


def chairs(room, m):
  for a, s in [('L', -1), ('R', 1)]:
    x = s * 0.351
    seat = mount('Bucket' + a, parent=room)
    for i in [-1, 1]:
      block(
        f'Runner{a}{i}',
        (x + i * 0.162, 0.311, 0.184),
        (0.042, 0.041, 0.494),
        m['dark'],
        seat,
        0.007,
      )
    horizontal(seat, a, x, 0.36, 0.143, 0.228, 0.053, 0.243, m)
    upright(seat, a, x, 0.38, 0.368, 0.236, 0.559, 0.152, m, False)
    lathe(
      'Recline' + a,
      [
        (-0.018, 0.001),
        (-0.021, 0.042),
        (-0.014, 0.049),
        (0.017, 0.046),
        (0.022, 0.04),
        (0.018, 0.001),
      ],
      m['grain'],
      seat,
      center=(s * 0.588, 0.352, 0.292),
      steps=32,
    )
    block(
      'Buckled' + a,
      (s * 0.153, 0.414, 0.254),
      (0.042, 0.089, 0.039),
      m['gasket'],
      seat,
      0.006,
      (-0.143, 0, -s * 0.094),
    )
    block('Release' + a, (s * 0.15, 0.457, 0.249), (0.029, 0.009, 0.024), m['needle'], seat, 0.003)
    horizontal(room, 'Rear' + a, x, 0.397, 0.851, 0.252, 0.064, 0.219, m)
    upright(room, 'Rear' + a, x, 0.428, 1.005, 0.271, 0.453, 0.176, m, True)
    rail(
      'BeltFeed' + a,
      [(s * 0.724, 0.363, 0.566), (s * 0.694, 0.75, 0.598), (s * 0.655, 1.05, 0.604)],
      0.013,
      m['hide'],
      room,
    )
    block('Retractor' + a, (s * 0.672, 1.035, 0.602), (0.054, 0.055, 0.055), m['seal'], room, 0.009)
  block('BenchHump', (0, 0.411, 0.913), (0.24, 0.144, 0.334), m['cloth'], room, 0.052)
  block(
    'BackFiller', (0, 0.626, 1.086), (0.24, 0.453, 0.119), m['side'], room, 0.047, (0.365, 0, 0)
  )


def carpets(room, m):
  block('Pile', (0, 0.272, 0.197), (1.432, 0.037, 1.49), m['mat'], room, 0.017)
  block(
    'FireWall', (0, 0.559, -0.687), (1.459, 0.594, 0.083), m['mat'], room, 0.023, (-0.069, 0, 0)
  )
  block('SpeakerShelf', (0, 0.844, 1.416), (1.438, 0.073, 0.584), m['mat'], room, 0.032)
  block('BootLining', (0, 0.611, 1.224), (1.321, 0.496, 0.171), m['side'], room, 0.064)
  for a, s in [('L', -1), ('R', 1)]:
    block('AxlePad' + a, (s * 0.606, 0.521, 0.937), (0.178, 0.577, 0.651), m['side'], room, 0.073)
    block(
      'HeelPad' + a, (s * 0.406, 0.299, -0.288), (0.452, 0.015, 0.473), m['shield'], room, 0.006
    )
    for j in range(7):
      rail(
        f'MatStitch{a}{j}',
        [(s * x, 0.306, z) for x, z in [(0.21, -0.459 + j * 0.055), (0.595, -0.344 + j * 0.055)]],
        0.0015,
        m['thread'],
        room,
        steps=5,
      )
    lathe(
      'Cone' + a,
      [(-0.009, 0.005), (-0.009, 0.096), (0.004, 0.099), (0.007, 0.088), (0.007, 0.005)],
      m['shield'],
      room,
      axis=1,
      center=(s * 0.456, 0.881, 1.352),
      steps=44,
    )
    block('Sill' + a, (s * 0.746, 0.252, -0.102), (0.149, 0.059, 1.363), m['grain'], room, 0.017)
    block('Scuff' + a, (s * 0.782, 0.284, -0.122), (0.054, 0.008, 0.803), m['dark'], room, 0.003)
  for i, x in enumerate([-0.542, -0.444, -0.338, -0.245]):
    high = i in [1, 2]
    p = (x, 0.382 if high else 0.358, -0.529 if high else -0.56)
    block(
      'Pedal' + str(i),
      p,
      (0.065 if high else 0.049, 0.064 if high else 0.119, 0.018),
      m['seal'],
      room,
      0.006,
      (-0.34, 0, 0),
    )
    rail('Treadle' + str(i), [p, (x, 0.497, -0.6), (x, 0.518, -0.621)], 0.008, m['ash'], room)
    for j in [-1, 0, 1]:
      block(
        f'Rib{i}{j}',
        (x, p[1] + 0.016 * j, p[2] + 0.011 - 0.005 * j),
        (0.04, 0.003, 0.003),
        m['thread'],
        room,
      )


def build(room, m):
  carpets(room, m)
  chairs(room, m)
