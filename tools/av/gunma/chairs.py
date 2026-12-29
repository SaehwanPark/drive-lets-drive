"""B52, 55 and 70. Separate headrests and a red panel across each shoulder bolster."""

from kit import block, lathe, mount, rail, sheet
from profiles import closed, oval, samples, stations


def cushion(t, z):
  a = abs(t)
  bump = (1 - a**6) * 0.009
  return 0.159 * t, 0.47 - 0.129 * (z + 0.201) + bump + 0.009 * a * a, z


def joint(p, m, key, s, at):
  # Catch release and red webbing.
  x, y, z = at
  block(
    'Receiver' + key, (x, y, z), (0.041, 0.076, 0.051), m['seal'], p, 0.009, (0.213, 0, -0.169 * s)
  )
  block(
    'Release' + key,
    (x + 0.007 * s, y + 0.037, z + 0.01),
    (0.029, 0.012, 0.038),
    m['belt'],
    p,
    0.005,
    (0.213, 0, -0.169 * s),
  )


def base(p, m, key, s):
  for j in (-1, 1):
    x = j * 0.176
    block('Mount' + key + str(j), (x, 0.289, 0.026), (0.051, 0.057, 0.517), m['black'], p, 0.012)
    block('Track' + key + str(j), (x, 0.313, 0.021), (0.028, 0.018, 0.498), m['machine'], p, 0.004)
    for k in (-1, 1):
      lathe(
        'BoltSeat' + key + str(j) + str(k),
        [(0.311, 0.003), (0.312, 0.012), (0.323, 0.012), (0.324, 0.003)],
        m['rim'],
        p,
        1,
        (x, 0, k * 0.22 + 0.023),
        steps=6,
      )
  rail(
    'Slider' + key,
    [
      (-0.116, 0.341, -0.122),
      (-0.12, 0.318, -0.246),
      (-0.096, 0.318, -0.275),
      (0.094, 0.318, -0.275),
      (0.117, 0.318, -0.246),
      (0.113, 0.337, -0.126),
    ],
    0.006,
    m['machine'],
    p,
  )
  closed(
    'Saddle' + key,
    [
      [(w * u, y + d * v, z) for u, v in oval(24, 0.512)]
      for z, w, y, d in [
        (-0.251, 0.158, 0.409, 0.027),
        (-0.231, 0.194, 0.407, 0.055),
        (-0.18, 0.244, 0.398, 0.072),
        (-0.071, 0.249, 0.387, 0.073),
        (0.138, 0.248, 0.367, 0.059),
        (0.261, 0.228, 0.366, 0.053),
        (0.295, 0.191, 0.369, 0.032),
      ]
    ],
    m['grain'],
    p,
  )
  sheet(
    'CentreCloth' + key,
    [[cushion(t, z) for t in samples(-1, 1, 19)] for z in samples(-0.222, 0.227, 22)],
    m['inlay'],
    p,
    flip=True,
  )
  for i, z in enumerate((-0.116, -0.094, -0.072, -0.05, -0.028)):
    rail(
      'KneeStitch' + key + str(i),
      [cushion(t, z) for t in samples(-0.974, 0.974, 16)],
      0.0011,
      m['fabric'],
      p,
      steps=6,
    )
  for n in [-1, 1]:
    tag = key + str(n)
    arc = [
      (-0.252, 0.169, 0.406, 0.012, 0.024),
      (-0.213, 0.186, 0.44, 0.043, 0.049),
      (-0.146, 0.202, 0.454, 0.056, 0.059),
      (0.004, 0.202, 0.446, 0.057, 0.063),
      (0.125, 0.203, 0.42, 0.056, 0.057),
      (0.212, 0.191, 0.412, 0.052, 0.033),
      (0.251, 0.181, 0.403, 0.039, 0.021),
    ]
    closed(
      'Knee' + tag,
      [[(n * (x + w * u), y + h * v, z) for u, v in oval(22, 0.783)] for z, x, y, w, h in arc],
      m['grain'],
      p,
    )
    sheet(
      'KneePanel' + tag,
      [
        [
          (n * (x + w * u), y + h * (1 - u ** (2 / 0.783)) ** (0.783 / 2) + 0.0018, z)
          for u in samples(0.192, 0.679, 8)
        ]
        for z, x, y, w, h in arc
      ],
      m['race'],
      p,
      flip=n > 0,
    )
    rail(
      'CushionPiping' + tag,
      [(n * (x + 0.692 * w), y + 0.838 * h, z) for z, x, y, w, h in arc],
      0.0019,
      m['stitch'],
      p,
      steps=6,
    )
  closed(
    'FrontPadding' + key,
    [
      [(0.157 * u, y + 0.023 * v, z) for u, v in oval(22, 0.437)]
      for z, y in [(-0.254, 0.414), (-0.251, 0.437), (-0.233, 0.453), (-0.208, 0.455)]
    ],
    m['inlay'],
    p,
  )
  block(
    'KnobBody' + key,
    (s * 0.241, 0.366, 0.041),
    (0.041, 0.099, 0.326),
    m['seal'],
    p,
    0.018,
    (-0.067, 0, 0),
  )
  lathe(
    'Ratchet' + key,
    [(s * x, r) for x, r in [(0.253, 0.003), (0.258, 0.038), (0.269, 0.036), (0.274, 0.002)]],
    m['rubber'],
    p,
    0,
    (0, 0.363, 0.031),
    steps=27,
  )
  block(
    'LeverSeat' + key,
    (s * 0.265, 0.372, -0.043),
    (0.024, 0.034, 0.178),
    m['trim'],
    p,
    0.009,
    (0.143, 0, 0),
  )
  joint(p, m, 'Front' + key, -s, (-s * 0.248, 0.485, 0.143))


# Centre of bolster with half-breadth and fore/aft depth at each section.
contour = stations(
  [
    (0.409, 0.179, 0.218, 0.042, 0.037),
    (0.468, 0.198, 0.17, 0.058, 0.087),
    (0.552, 0.202, 0.153, 0.063, 0.105),
    (0.676, 0.199, 0.157, 0.064, 0.124),
    (0.825, 0.198, 0.184, 0.061, 0.123),
    (0.927, 0.193, 0.233, 0.062, 0.094),
    (1.025, 0.183, 0.299, 0.058, 0.074),
    (1.082, 0.164, 0.325, 0.048, 0.063),
    (1.112, 0.142, 0.34, 0.034, 0.042),
    (1.125, 0.125, 0.346, 0.016, 0.027),
  ]
)


def flank(n, k, y):
  x, z, w, d = contour(y)
  return n * (x + w * k), y, z - d * (1 - abs(k) ** 2.27) ** 0.446 - 0.0024


def face(t, y):
  z = 0.156 + 0.222 * (y - 0.464) + 0.023 * ((y - 0.894) / 0.498) ** 2
  return t * (0.168 - 0.026 * (y - 0.436)), y, z - 0.021 * t * t


def back(p, m, key, s):
  closed(
    'SeatFrame' + key,
    [
      [(w * u, y, z + d * v) for u, v in oval(28, 0.452)]
      for w, y, z, d in [
        (0.178, 0.381, 0.255, 0.053),
        (0.213, 0.439, 0.23, 0.057),
        (0.233, 0.623, 0.291, 0.077),
        (0.237, 0.78, 0.328, 0.074),
        (0.239, 0.955, 0.346, 0.066),
        (0.218, 1.072, 0.361, 0.063),
        (0.196, 1.119, 0.366, 0.054),
        (0.113, 1.132, 0.363, 0.038),
      ]
    ],
    m['grain'],
    p,
  )
  sheet(
    'Insert' + key,
    [[face(t, y) for t in samples(-1, 1, 22)] for y in samples(0.416, 1.114, 26)],
    m['inlay'],
    p,
    flip=True,
  )
  for j, y in enumerate((0.728, 0.751, 0.774, 0.797, 0.875)):
    rail(
      'RibStitch' + key + str(j),
      [face(t, y) for t in samples(-0.94, 0.94, 16)],
      0.0014,
      m['fabric' if j < 4 else 'seal'],
      p,
      steps=6,
    )
  for n in [-1, 1]:
    tag = key + str(n)
    rows = []
    for y in samples(0.408, 1.125, 39):
      x, z, w, d = contour(y)
      rows.append([(n * (x + w * u), y, z + d * v) for u, v in oval(28, 0.895)])
    closed('WingSeat' + tag, rows, m['grain'], p)

    def ribbon(k, t, n=n):
      f = (k + 0.911) / 1.895
      return flank(n, k, 0.813 + 0.162 * f + (0.052 + 0.053 * f) * t)

    sheet(
      'ShoulderPanel' + tag,
      [[ribbon(k, t) for k in samples(-0.911, 0.954, 23)] for t in samples(0, 1, 10)],
      m['race'],
      p,
      flip=n > 0,
    )
    for j, t in enumerate([0.046, 0.945]):
      rail(
        'Piped' + tag + str(j),
        [ribbon(k, t) for k in samples(-0.92, 0.944, 27)],
        0.0015,
        m['stitch'],
        p,
        steps=6,
      )
    rail(
      'Spine' + tag,
      [flank(n, 0.931, h) for h in samples(0.505, 0.908, 30)],
      0.0012,
      m['stitch'],
      p,
      steps=6,
    )
  if s > 0:
    block('MapPocket', (0, 0.647, 0.406), (0.356, 0.282, 0.064), m['grain'], p, 0.024, (0.19, 0, 0))
    rail(
      'PocketLip',
      [
        (-0.179, 0.784, 0.444),
        (-0.107, 0.778, 0.457),
        (0.089, 0.773, 0.455),
        (0.176, 0.784, 0.444),
      ],
      0.011,
      m['seal'],
      p,
    )
  else:
    for j, x in enumerate((-0.166, 0.166)):
      rail(
        'SeatSeam' + str(j),
        [(x, 0.536, 0.348), (x, 0.787, 0.399), (x, 0.956, 0.411), (x, 1.064, 0.425)],
        0.0015,
        m['stitch'],
        p,
        steps=6,
      )


def rest(p, m, tag, x, y, z, w, h, d):
  for n in [-1, 1]:
    lathe(
      'PostHead' + tag + str(n),
      [(y - h - 0.084, 0.004), (y - h - 0.084, 0.007), (y, 0.007), (y, 0.003)],
      m['rim'],
      p,
      1,
      (x + n * w * 0.508, 0, z),
      steps=14,
    )
  rows = [
    (-1, 0.677, 0.489),
    (-0.924, 0.948, 0.889),
    (-0.735, 1, 1),
    (0.358, 0.949, 0.987),
    (0.785, 0.817, 0.802),
    (0.968, 0.686, 0.502),
    (1, 0.495, 0.233),
  ]

  def pt(k, u, v):
    f, a, b = k
    return x + w * u * a, y + h * f, z + d * v * b + 0.014 * f

  closed('Rest' + tag, [[pt(k, u, v) for u, v in oval(24, 0.695)] for k in rows], m['grain'], p)
  u, v = oval(24, 0.695)[3]
  for n in [-1, 1]:
    rail(
      'Roll' + tag + str(n),
      [pt(k, n * u, -v) for k in rows] + [pt(k, n * u, v) for k in reversed(rows)],
      0.0013,
      m['stitch'],
      p,
      steps=6,
    )


def chairs(trim, m):
  for key, s in [('L', -1), ('R', 1)]:
    p = mount('Chair' + key, (s * 0.382, 0, 0.036 if s < 0 else 0.051), trim)
    base(p, m, key, s)
    back(p, m, key, s)
    rest(p, m, 'Front' + key, 0, 1.237, 0.387, 0.137, 0.104, 0.09)
