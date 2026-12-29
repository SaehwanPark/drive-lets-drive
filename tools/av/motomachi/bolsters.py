"""Sports seats with a horseshoe around a short, fixed head pad."""

from math import cos, pi, sin

from kit import block, lathe, mount, rail
from profiles import closed, oval, samples, stations


def front(x, s, key, room, m):
  seat = mount('Bucket' + key, (x, 0, 0), room)
  for j in [-1, 1]:
    block(
      'Track' + key + str(j + 1),
      (0.175 * j, 0.339, 0.214),
      (0.036, 0.061, 0.556),
      m['seal'],
      seat,
      0.014,
    )
    block(
      'Runner' + key + str(j + 1),
      (0.175 * j, 0.367, 0.211),
      (0.042, 0.025, 0.51),
      m['titanium'],
      seat,
      0.011,
    )
  # Cushion pitches down towards the hip. The thin dark piping follows
  # the valley rather than drawing a seam over the lateral support.
  pad = stations(
    [
      (-0.082, 0.13, 0.391, 0.037),
      (-0.042, 0.165, 0.392, 0.063),
      (0.053, 0.164, 0.398, 0.07),
      (0.132, 0.156, 0.395, 0.062),
      (0.28, 0.166, 0.388, 0.053),
      (0.368, 0.17, 0.376, 0.052),
      (0.476, 0.134, 0.391, 0.046),
    ]
  )

  def at(z, u, v):
    w, y, h = pad(z)
    return u * w, y + v * h - 0.006 * (1 - u * u), z

  closed(
    'Squab' + key,
    [[at(z, u, v) for u, v in oval(48, 0.495)] for z in samples(-0.082, 0.476, 32)],
    m['nylon'],
    seat,
  )
  for i, z in enumerate([0.062, 0.17, 0.267, 0.354]):
    rail(
      f'SquabSeam{key}{i}',
      [at(z, u, (1 - u**4) ** 0.25) for u in samples(-0.916, 0.916, 27)],
      0.0018,
      m['piping'],
      seat,
      steps=7,
    )
  cushion = stations(
    [
      (-0.07, 0.166, 0.392, 0.033, 0.039),
      (-0.019, 0.194, 0.407, 0.042, 0.063),
      (0.106, 0.196, 0.416, 0.045, 0.081),
      (0.262, 0.192, 0.431, 0.052, 0.083),
      (0.404, 0.197, 0.407, 0.041, 0.064),
      (0.485, 0.185, 0.393, 0.034, 0.052),
    ]
  )
  contour = stations(
    [
      (0.391, 0.169, 0.518, 0.072),
      (0.484, 0.17, 0.485, 0.062),
      (0.568, 0.174, 0.483, 0.074),
      (0.654, 0.179, 0.504, 0.071),
      (0.755, 0.175, 0.527, 0.069),
      (0.867, 0.163, 0.565, 0.067),
      (0.958, 0.14, 0.592, 0.069),
      (1.036, 0.116, 0.602, 0.046),
    ]
  )

  def back(y, u, v):
    w, z, d = contour(y)
    roll = 0.016 * (1 - u * u)
    return w * u, y, z + v * d + roll

  closed(
    'Upholstery' + key,
    [[back(y, u, v) for u, v in oval(48, 0.47)] for y in samples(0.391, 1.036, 34)],
    m['nylon'],
    seat,
  )
  for i, y in enumerate([0.527, 0.596, 0.658, 0.722, 0.789]):
    rail(
      f'Pleat{key}{i}',
      [back(y - 0.016 * (1 - u * u), u, -((1 - u**4) ** 0.25)) for u in samples(-0.898, 0.898, 32)],
      0.00178,
      m['piping'],
      seat,
      steps=7,
    )
  flank = stations(
    [
      (0.423, 0.186, 0.435, 0.044, 0.094),
      (0.544, 0.189, 0.428, 0.061, 0.132),
      (0.65, 0.19, 0.469, 0.054, 0.106),
      (0.765, 0.19, 0.501, 0.052, 0.099),
      (0.875, 0.172, 0.543, 0.044, 0.089),
      (0.952, 0.143, 0.581, 0.044, 0.076),
      (0.985, 0.133, 0.592, 0.039, 0.067),
    ]
  )
  for j, a in [('In', -s), ('Out', s)]:
    tag = key + j
    closed(
      'Thigh' + tag,
      [
        [(a * (l + w * u), y + h * v, z) for u, v in oval(38, 0.694)]
        for z in samples(-0.07, 0.485, 26)
        for l, y, w, h in [cushion(z)]
      ],
      m['piping'],
      seat,
    )
    rail(
      'ThighPiping' + tag,
      [
        (a * (l - w * 0.65), y + h * 0.832, z)
        for z in samples(-0.057, 0.39, 27)
        for l, y, w, h in [cushion(z)]
      ],
      0.00153,
      m['cord'],
      seat,
      steps=6,
    )
    closed(
      'Rib' + tag,
      [
        [(a * (l + w * u + 0.02 * v), y, z + d * v) for u, v in oval(36, 0.734)]
        for y in samples(0.423, 0.985, 38)
        for l, z, w, d in [flank(y)]
      ],
      m['piping'],
      seat,
    )
    rail(
      'RibPiping' + tag,
      [
        (a * (l - 0.018), y, z - d + 0.001)
        for y in samples(0.463, 0.942, 25)
        for l, z, w, d in [flank(y)]
      ],
      0.00143,
      m['cord'],
      seat,
      steps=6,
    )
  # A single padded horse-shoe rolls forward each side of the crown.
  rings = []
  for t in samples(-1, 1, 48):
    a = t * pi * 0.5
    xh = 0.134 * sin(a)
    yh = 0.943 + 0.147 * cos(a)
    zh = 0.578 + 0.026 * cos(a)
    rings.append(
      [
        (xh + 0.046 * sin(a) * u, yh + 0.057 * cos(a) * u, zh + 0.077 * v)
        for u, v in oval(32, 0.699)
      ]
    )
  closed('Headband' + key, rings, m['piping'], seat)
  for j in [-1, 1]:
    rail(
      'HeadbandTopstitch' + key + str(j + 1),
      [
        (
          (0.134 + 0.046 * 0.47 * j) * sin(a),
          0.943 + (0.147 + 0.057 * 0.47 * j) * cos(a),
          0.578 + 0.026 * cos(a) - 0.073,
        )
        for a in samples(-pi * 0.49, pi * 0.49, 52)
      ],
      0.00156,
      m['cord'],
      seat,
      steps=6,
    )
  lathe(
    'Recline' + key,
    [
      (s * d, r)
      for d, r in [(0.22, 0.004), (0.22, 0.045), (0.249, 0.045), (0.255, 0.037), (0.258, 0.005)]
    ],
    m['temper'],
    seat,
    center=(0, 0.411, 0.455),
    steps=28,
  )
  rail(
    'TipRelease' + key,
    [(s * 0.224, 0.423, 0.448), (s * 0.248, 0.401, 0.265), (s * 0.241, 0.413, 0.076)],
    0.017,
    m['dash'],
    seat,
  )
  block(
    'Catch' + key,
    (-s * 0.232, 0.453, 0.302),
    (0.039, 0.107, 0.054),
    m['temper'],
    seat,
    0.014,
    angles=(0.237, 0, 0),
  )
  block(
    'Push' + key,
    (-s * 0.232, 0.504, 0.315),
    (0.028, 0.015, 0.038),
    m['run'],
    seat,
    0.005,
    angles=(0.237, 0, 0),
  )
  # Offside vertical web slides under the belt guide at shoulder height.
  block(
    'BeltGuide' + key, (s * 0.38, 1.067, 0.689), (0.057, 0.044, 0.056), m['temper'], seat, 0.018
  )
  rail(
    'Web' + key,
    [(s * 0.345, 0.329, 0.457), (s * 0.356, 0.757, 0.621), (s * 0.376, 1.067, 0.688)],
    0.016,
    m['rubber'],
    seat,
  )


def rear(room, m):
  # Rear upholstery spans the axle tunnel as a raised third section.
  closed(
    'RearBridge',
    [
      [(u * 0.131, y + 0.061 * v, z) for u, v in oval(36, 0.572)]
      for y, z in [(0.438, 0.695), (0.458, 0.759), (0.459, 0.947), (0.513, 1.051), (0.612, 1.102)]
    ],
    m['leather'],
    room,
  )
  for key, s in [('L', -1), ('R', 1)]:
    closed(
      'Bench' + key,
      [
        [(s * (0.329 + u * w), y + v * h + 0.081 * u * u, z) for u, v in oval(48, 0.433)]
        for z, y, w, h in [
          (0.683, 0.391, 0.197, 0.055),
          (0.718, 0.384, 0.238, 0.076),
          (0.801, 0.378, 0.247, 0.077),
          (0.945, 0.373, 0.253, 0.068),
          (1.032, 0.419, 0.254, 0.077),
          (1.148, 0.519, 0.237, 0.071),
        ]
      ],
      m['satin'],
      room,
    )
    closed(
      'Fold' + key,
      [
        [(s * (0.272 + u * w), y, z + d * v - 0.042 * u * u) for u, v in oval(44, 0.481)]
        for y, w, z, d in [
          (0.458, 0.252, 1.029, 0.041),
          (0.532, 0.269, 1.074, 0.052),
          (0.669, 0.271, 1.106, 0.059),
          (0.781, 0.264, 1.173, 0.067),
          (0.875, 0.256, 1.204, 0.067),
          (0.902, 0.225, 1.205, 0.033),
        ]
      ],
      m['satin'],
      room,
    )
    for j, u in enumerate([-0.61, 0.59]):
      rail(
        'RearPleat' + key + str(j),
        [
          (s * (0.272 + u * 0.264), y, z - 0.042 * u * u)
          for y, z in [
            (0.493, 0.998),
            (0.536, 1.024),
            (0.672, 1.051),
            (0.781, 1.111),
            (0.873, 1.141),
            (0.902, 1.187),
          ]
        ],
        0.0022,
        m['piping'],
        room,
        steps=6,
      )
    block(
      'BeltReceptacle' + key,
      (s * 0.131, 0.523, 0.946),
      (0.049, 0.039, 0.099),
      m['dash'],
      room,
      0.013,
      angles=(0.318, 0, 0),
    )
    block(
      'BeltRelease' + key, (s * 0.131, 0.538, 0.899), (0.039, 0.025, 0.012), m['run'], room, 0.005
    )


def build(room, m):
  rear(room, m)
  for key, s in [('L', -1), ('R', 1)]:
    front(0.364 * s, s, key, room, m)
