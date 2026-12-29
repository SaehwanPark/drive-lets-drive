"""Local driver, centred on the fixed eye. The right shoulder clears the tunnel in second."""

from math import cos, pi, sin, tau

from kit import block, lathe, local, mount, rail, sheet
from mathutils import Vector
from profiles import closed, oval, samples, stations

from .felt import webbing
from .four import reach
from .roof import side


def helmet(hip, m):
  head = mount('Helmet', (-0.338, 1.107, 0.073), hip)
  cap = stations(
    [
      (-0.157, 0.069, 0.086, -0.043),
      (-0.149, 0.101, 0.123, -0.035),
      (-0.133, 0.122, 0.142, -0.027),
      (-0.082, 0.133, 0.156, -0.017),
      (-0.034, 0.136, 0.154, -0.012),
      (0.018, 0.134, 0.152, -0.011),
      (0.06, 0.126, 0.142, -0.008),
      (0.094, 0.109, 0.122, -0.005),
      (0.122, 0.082, 0.094, -0.002),
      (0.137, 0.05, 0.063, -0.001),
      (0.143, 0.015, 0.023, 0),
    ]
  )

  def shell(a, y, d):
    w, h, z = cap(y)
    return (w + d) * sin(a), y, z - (h + d) * cos(a)

  closed(
    'CrashShell',
    [[shell(a, y, 0) for a in samples(0, tau, 62)[:-1]] for y in samples(-0.157, 0.143, 35)],
    m['porcelain'],
    head,
  )
  for j, (y, r) in enumerate([(-0.149, 0.005), (-0.135, 0.0027)]):
    rail(
      'NeckBrace' + str(j), [shell(a, y, 0.001) for a in samples(-pi, pi, 72)], r, m['gasket'], head
    )
  for i, (tag, mat, d) in enumerate(
    [('GoggleSeal', 'gasket', 0.004), ('PilotVisor', 'lens', 0.007)]
  ):

    def point(u, v, i=i, d=d):
      t = u * (1.406 - 0.03 * i)
      y = 0.066 + 0.004 * cos(2 * t) - 0.005 * i - v * (0.116 - 0.013 * i - 0.056 * u**6)
      return shell(t, y, d + 0.0022 * sin(pi * v))

    sheet(tag, [[point(u, v) for u in samples(-1, 1, 48)] for v in samples(0, 1, 14)], m[mat], head)
  for k, s in [('L', -1), ('R', 1)]:
    for j, (w, low, mat) in enumerate([(0.019, 0.012, 'satin'), (0.008, 0.034, 'web')]):

      def path(u, t, w=w, low=low, s=s):
        return shell(s * t, low + w * u + 0.063 * sin(t / 2) ** 4, 0.0017)

      sheet(
        'CapStripe' + k + str(j),
        [[path(u, t) for t in samples(1.217, pi, 29)] for u in samples(0, 1, 5)],
        m[mat],
        head,
        flip=s > 0,
      )
    lathe(
      'VisorRatchet' + k,
      [
        (s * d, r)
        for d, r in [
          (0.121, 0.004),
          (0.131, 0.025),
          (0.137, 0.026),
          (0.14, 0.024),
          (0.145, 0.016),
          (0.146, 0.003),
        ]
      ],
      m['rubber'],
      head,
      center=(0, 0.003, -0.046),
      steps=36,
    )
    lathe(
      'PivotPin' + k,
      [(s * d, r) for d, r in [(0.138, 0.003), (0.143, 0.011), (0.146, 0.009), (0.147, 0.002)]],
      m['oxide'],
      head,
      center=(0, 0.003, -0.046),
      steps=28,
    )
  for i, a in enumerate(samples(-0.41, 0.41, 6)):
    rail(
      'AirSlit' + str(i),
      [shell(a, y, 0.001) for y in samples(-0.123, -0.096, 6)],
      0.0032,
      m['liner'],
      head,
      steps=7,
    )
  block('AirPort', (0, -0.074, -0.172), (0.088, 0.012, 0.005), m['gasket'], head, 0.0021)


def legs(hip, m):
  for k, w, foot in [('L', -0.455, -0.498), ('R', -0.247, -0.215)]:
    closed(
      'SuitLeg' + k,
      [
        [(x + a * r, y + b * r * 0.881, z) for a, b in oval(32, 0.861)]
        for x, y, z, r in [
          (w, 0.462, 0.099, 0.078),
          (w, 0.45, 0.039, 0.089),
          (w, 0.471, -0.142, 0.081),
          (w, 0.498, -0.313, 0.067),
          (w, 0.493, -0.352, 0.068),
          (w, 0.475, -0.387, 0.044),
          (w, 0.462, -0.394, 0.023),
        ]
      ],
      m['suit'],
      hip,
    )
    closed(
      'Shin' + k,
      [
        [(x + r * a, y + r * 0.806 * b, z + b * r * 0.551) for a, b in oval(32)]
        for x, y, z, r in [
          (w, 0.489, -0.339, 0.064),
          (w, 0.433, -0.398, 0.062),
          (w, 0.391, -0.439, 0.061),
          (foot, 0.328, -0.497, 0.047),
          (foot, 0.301, -0.532, 0.044),
        ]
      ],
      m['suit'],
      hip,
    )
    closed(
      'Shoe' + k,
      [
        [(foot + 0.043 * a, y + h * b, z) for a, b in oval(22, 0.684)]
        for z, y, h in [
          (-0.685, 0.363, 0.023),
          (-0.665, 0.356, 0.038),
          (-0.565, 0.293, 0.049),
          (-0.527, 0.289, 0.056),
          (-0.493, 0.291, 0.029),
        ]
      ],
      m['skin'],
      hip,
    )
    for i in range(3):
      rail(
        'Lace' + k + str(i),
        [(foot + d, 0.342 + i * 0.014, -0.557 - i * 0.021) for d in [-0.036, 0.036]],
        0.0026,
        m['satin'],
        hip,
        steps=5,
      )


def torso(hip, m):
  closed(
    'Suit',
    [
      [(-0.338 + w * a, y, z + d * b) for a, b in oval(40, 0.869)]
      for y, w, d, z in [
        (0.424, 0.119, 0.081, 0.032),
        (0.493, 0.163, 0.112, 0.015),
        (0.587, 0.148, 0.098, 0.022),
        (0.729, 0.158, 0.104, 0.039),
        (0.806, 0.177, 0.116, 0.042),
        (0.881, 0.193, 0.1, 0.065),
        (0.916, 0.169, 0.089, 0.069),
        (0.949, 0.081, 0.077, 0.074),
        (0.993, 0.071, 0.07, 0.078),
      ]
    ],
    m['suit'],
    hip,
  )
  lathe(
    'SuitCollar',
    [(0.917, 0.079), (0.932, 0.095), (0.954, 0.086), (0.956, 0.079), (0.939, 0.071)],
    m['satin'],
    hip,
    axis=1,
    center=(-0.338, 0, 0.068),
    steps=36,
  )
  rail(
    'Zip',
    [
      (-0.338, y, z)
      for y, z in [(0.48, -0.09), (0.62, -0.077), (0.809, -0.077), (0.882, -0.038), (0.932, -0.019)]
    ],
    0.004,
    m['gasket'],
    hip,
  )
  x, y, z = side(-1, 1.082, 0.665, -0.081)
  webbing(
    'ShoulderBelt',
    hip,
    m,
    [
      (x + 0.032, y - 0.018, z, 0.021, -0.001, 0.004),
      (-0.542, 1.024, 0.354, 0.022, 0, 0),
      (-0.53, 0.997, 0.173, 0.021, 0.004, -0.002),
      (-0.501, 0.948, 0.055, 0.02, 0.009, -0.009),
      (-0.477, 0.912, -0.035, 0.019, 0.013, -0.011),
      (-0.421, 0.832, -0.077, 0.018, 0.014, -0.005),
      (-0.33, 0.733, -0.077, 0.017, 0.015, 0.002),
      (-0.24, 0.608, -0.063, 0.02, 0.014, -0.007),
      (-0.189, 0.568, -0.039, 0.019, 0.014, -0.012),
      (-0.146, 0.559, -0.02, 0.013, 0.018, -0.009),
      (-0.119, 0.544, 0.009, 0.005, 0.02, -0.007),
      (-0.087, 0.498, 0.016, 0.003, 0.011, -0.019),
    ],
  )
  webbing(
    'LapBelt',
    hip,
    m,
    [
      (-0.087, 0.5, 0.014, 0.005, 0.02, 0.004),
      (-0.162, 0.539, -0.032, 0.002, 0.019, -0.009),
      (-0.254, 0.549, -0.092, 0, 0.018, -0.013),
      (-0.365, 0.541, -0.1, 0, 0.02, -0.008),
      (-0.473, 0.548, -0.067, -0.004, 0.019, -0.01),
      (-0.547, 0.541, 0.023, -0.003, 0.018, -0.012),
      (-0.599, 0.489, 0.1, -0.006, 0.019, -0.01),
      (-0.625, 0.278, 0.237, -0.004, 0.015, -0.017),
    ],
  )


def glove(pilot, m, s, k, spec, origin):
  pivot = mount(
    'Grip' + k, (origin[0] + s * spec['rim'], origin[1] - spec['drop'], origin[2] + reach), pilot
  )
  roll = mount('Fingers' + k, parent=pivot)
  # Palm cups the back of the rim. Low wrist reaches toward the driver.
  palm = [
    (-0.096, 0.021, 0.029, 0.074, 0.032),
    (-0.074, 0.015, 0.041, 0.062, 0.032),
    (-0.039, 0.006, 0.043, 0.049, 0.032),
    (-0.008, 0.008, 0.042, 0.036, 0.023),
    (0.019, 0.008, 0.039, 0.033, 0.021),
    (0.035, 0.012, 0.032, 0.028, 0.017),
    (0.048, 0.012, 0.011, 0.018, 0.012),
  ]
  closed(
    'Palm' + k,
    [[(s * (x + w * u), y, z + d * v) for u, v in oval(26, 0.855)] for y, x, w, z, d in palm],
    m['suede'],
    pivot,
  )
  rail(
    'GlovePiping' + k,
    [(s * (x + 0.72 * w), y, z + 0.721 * d) for y, x, w, z, d in palm],
    0.0015,
    m['satin'],
    pivot,
    steps=6,
  )
  for j, y in enumerate([0.036, 0.013, -0.009, -0.029]):
    r = 0.0119 - 0.00084 * max(0, j - 1)
    ring = [
      (0.023, 0.035, 0.992),
      (0.034, 0.025, 1.07),
      (0.033, 0.002, 1.02),
      (0.023, -0.018, 1),
      (0.003, -0.027, 0.926),
      (-0.012, -0.024, 0.915),
      (-0.019, -0.019, 0.698),
      (-0.021, -0.015, 0.35),
    ]
    rows = []
    for i, (x, z, f) in enumerate(ring):
      a, b, _ = ring[max(0, i - 1)]
      c, d, _ = ring[min(i + 1, len(ring) - 1)]
      norm = ((d - b) ** 2 + (c - a) ** 2) ** 0.5
      dx, dz = (d - b) / norm, (a - c) / norm
      rows.append(
        [
          (s * (x + r * dx * f * u - 0.003 * j), y + r * v * f - 0.216 * z, z + r * dz * f * u)
          for u, v in oval(16)
        ]
      )
    closed('Digit' + k + str(j), rows, m['suede'], roll)
    rail(
      'FingerJoint' + k + str(j),
      [row[4] for row in rows[1:-1]],
      0.00083,
      m['leather'],
      roll,
      steps=5,
    )
  closed(
    'Thumb' + k,
    [
      [(s * (x + a * r), y + b * r, z - 0.428 * b * r) for a, b in oval(20)]
      for x, y, z, r in [
        (-0.016, -0.029, 0.048, 0.018),
        (-0.027, -0.006, 0.043, 0.022),
        (-0.035, 0.016, 0.023, 0.018),
        (-0.031, 0.031, 0.008, 0.015),
        (-0.022, 0.037, -0.003, 0.012),
        (-0.018, 0.037, -0.008, 0.006),
      ]
    ],
    m['suede'],
    pivot,
  )
  cuff = mount('Cuff' + k, (0.018 * s, -0.074, 0.068), pivot)
  cuff.rotation_euler.x = -0.799
  closed(
    'Gauntlet' + k,
    [
      [(a * r, b, z * r) for a, z in oval(28)]
      for b, r in [
        (-0.052, 0.039),
        (-0.041, 0.046),
        (-0.023, 0.047),
        (-0.017, 0.045),
        (0.003, 0.043),
        (0.013, 0.039),
        (0.024, 0.03),
      ]
    ],
    m['leather'],
    cuff,
  )
  for j, b in enumerate([-0.035, -0.014]):
    lathe(
      'Piping' + k + str(j),
      [(b - 0.003, 0.045), (b, 0.0478), (b + 0.002, 0.047), (b + 0.003, 0.042), (b - 0.002, 0.042)],
      m['satin' if j else 'web'],
      cuff,
      axis=1,
      steps=28,
    )
  block('Fastener' + k, (0, -0.017, 0.046), (0.046, 0.022, 0.006), m['rubber'], cuff, 0.0028)
  return cuff.location + pivot.location


def sleeves(pilot, m, k, s, wrist):
  shoulder = Vector(local((-0.338 + s * 0.171, 0.869, 0.068)))
  forward = wrist - shoulder
  length = forward.length
  forward.normalize()
  a, b = 0.304, 0.272
  vector = Vector(local((s * 0.269, -1, 0.062)))
  pole = (vector - forward * vector.dot(forward)).normalized()
  projection = (a * a - b * b + length**2) / (2 * length)
  elbow = shoulder + projection * forward + pole * (a * a - projection**2) ** 0.5
  for tag, base, tip, span, shape in [
    (
      'Upper',
      shoulder,
      elbow,
      a,
      [
        (-0.052, 0.021),
        (-0.022, 0.058),
        (0.003, 0.068),
        (0.078, 0.07),
        (0.155, 0.06),
        (0.184, 0.057),
        (0.189, 0.06),
        (0.195, 0.06),
        (0.247, 0.054),
        (0.283, 0.052),
        (0.302, 0.05),
        (0.327, 0.027),
      ],
    ),
    (
      'Lower',
      elbow,
      wrist,
      b,
      [
        (-0.035, 0.027),
        (-0.023, 0.047),
        (0.008, 0.054),
        (0.039, 0.057),
        (0.071, 0.057),
        (0.104, 0.056),
        (0.131, 0.051),
        (0.157, 0.052),
        (0.188, 0.047),
        (0.218, 0.038),
        (0.243, 0.032),
        (0.264, 0.024),
        (0.272, 0.018),
      ],
    ),
  ]:
    anchor = mount(tag + k, parent=pilot)
    anchor.location = base
    anchor['span'] = span
    anchor.rotation_mode = 'QUATERNION'
    anchor.rotation_quaternion = Vector(local((0, 0, 1))).rotation_difference(tip - base)
    closed(
      tag + 'Suit' + k,
      [[(w * u, w * v, z) for u, v in oval(24)] for z, w in shape],
      m['suit'],
      anchor,
    )
    for j, theta in enumerate([-0.563, -0.395]):
      rail(
        tag + 'Piping' + k + str(j),
        [(w * s * cos(theta), w * sin(theta), z) for z, w in shape[:-2]],
        0.00221,
        m['satin' if j else 'thread'],
        anchor,
        steps=6,
      )


def person(cabin, m, spec, origin):
  pilot = mount('Pilot', tuple(-a for a in origin), cabin)
  hip = mount('Hip', parent=pilot)
  torso(hip, m)
  legs(hip, m)
  helmet(hip, m)
  for s, k in [(-1, 'L'), (1, 'R')]:
    sleeves(pilot, m, k, s, glove(pilot, m, s, k, spec, origin))
