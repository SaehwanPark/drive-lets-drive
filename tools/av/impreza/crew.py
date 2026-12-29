"""Seated right-hand driver. Separate sleeves and a leather palm around each grip."""

from math import cos, sin, tau

from kit import block, lathe, local, material, mount, rail, sheet
from mathutils import Vector

from .handwheel import RADIUS
from .metal import SIDES, press, roll, steps


def cloth(name, sections, c, parent):
  press(
    name,
    [[(x, y, z + v) for x, v in roll(w, d, 0.397 * min(w, d))] for y, z, w, d in sections],
    c,
    parent,
  )


def rider(pilot, m):
  rider = mount('Hip', (0.335, 0.496, 0.138), pilot)
  cloth(
    'Navy suit',
    [
      (0.006, -0.014, 0.343, 0.164),
      (0.092, 0.004, 0.337, 0.198),
      (0.231, 0.01, 0.317, 0.206),
      (0.363, 0.021, 0.377, 0.227),
      (0.46, 0.039, 0.401, 0.21),
      (0.507, 0.042, 0.314, 0.164),
      (0.53, 0.057, 0.142, 0.156),
    ],
    m['suit'],
    rider,
  )
  lathe(
    'Collar neck',
    [(0.487, 0.016), (0.505, 0.083), (0.608, 0.071), (0.612, 0.013)],
    m['felt'],
    rider,
    1,
    (0, 0, 0.06),
    28,
  )
  look = mount('Look', (0, 0.691, 0.054), rider)
  cloth(
    'Crown shell',
    [
      (-0.098, 0.026, 0.178, 0.18),
      (-0.062, 0.005, 0.237, 0.257),
      (0.024, 0.002, 0.254, 0.278),
      (0.083, 0.009, 0.237, 0.259),
      (0.131, 0.013, 0.178, 0.205),
      (0.155, 0.016, 0.074, 0.091),
      (0.158, 0.014, 0.025, 0.036),
    ],
    m['shell'],
    look,
  )
  cloth(
    'Chin bar',
    [
      (-0.125, -0.062, 0.149, 0.129),
      (-0.112, -0.043, 0.218, 0.227),
      (-0.069, -0.036, 0.239, 0.241),
      (-0.041, -0.041, 0.226, 0.235),
    ],
    m['shell'],
    look,
  )
  rows = []
  for y, b in [(-0.046, 1), (-0.033, 1.04), (0.029, 1.073), (0.064, 1.03), (0.071, 1)]:
    rows.append(
      [
        (0.128 * b * sin(a), y - 0.015 * cos(a), -0.147 * b * cos(a))
        for a in steps(-1.554, 1.554, 30)
      ]
    )
  sheet('Eye shield', rows, m['visor'], look, flip=True)
  for y, row in enumerate((rows[0], rows[-1])):
    rail('Shield bead' + str(y), row, 0.005, m['cord'], look)
  for s, key in SIDES:
    lathe(
      'Shield hinge' + key,
      [(-0.012, 0.002), (-0.013, 0.02), (0.01, 0.021), (0.014, 0.018), (0.014, 0.002)],
      m['cord'],
      look,
      0,
      (s * 0.128, 0.001, -0.007),
      26,
    )
    x = s * 0.105
    rail(
      'Thigh' + key,
      [(x, 0.082, 0.007), (x * 1.26, 0.069, -0.192), (x * 1.32, 0.095, -0.355)],
      0.08,
      m['suit'],
      rider,
      steps=18,
    )
    rail(
      'Calf' + key,
      [(x * 1.32, 0.096, -0.355), (x * 1.36, -0.019, -0.421), (x * 1.28, -0.139, -0.566)],
      0.059,
      m['suit'],
      rider,
      steps=14,
    )
    block(
      'Knee guard' + key, (x * 1.32, 0.089, -0.351), (0.151, 0.157, 0.149), m['suit'], rider, 0.071
    )
    block(
      'Driving shoe' + key,
      (x * 1.28, -0.133, -0.604),
      (0.106, 0.104, 0.219),
      m['dot'],
      rider,
      0.041,
      (-0.181, 0, 0),
    )
  rail(
    'Lap belt',
    [
      (-0.202, 0.095, 0.012),
      (-0.106, 0.118, -0.111),
      (0.126, 0.116, -0.118),
      (0.201, 0.092, 0.027),
    ],
    0.021,
    m['cord'],
    rider,
  )
  sheet(
    'Shoulder harness',
    [
      [(x + u, y - u * 0.63, z) for u in [-0.021, 0.021]]
      for x, y, z in [
        (0.331, 0.682, 0.231),
        (0.194, 0.481, 0.014),
        (0.144, 0.444, -0.048),
        (0.077, 0.366, -0.104),
        (-0.071, 0.211, -0.112),
        (-0.197, 0.092, -0.093),
      ]
    ],
    m['cord'],
    rider,
    flip=False,
  )


def cuff(parent, s, key, m):
  hand = mount('Grip' + key, (s * RADIUS * cos(0.153), RADIUS * sin(0.153), 0), parent)
  # Back of the hand clears the rim while the four finger tips close in front.
  hand.rotation_euler.y = -s * 0.153
  mount('Wrist' + key, (s * 0.014, -0.025, 0.074), hand)
  cloth(
    'Palm' + key,
    [
      (-0.056, 0.039, 0.067, 0.039),
      (-0.043, 0.036, 0.082, 0.051),
      (-0.005, 0.029, 0.085, 0.046),
      (0.036, 0.023, 0.076, 0.041),
      (0.045, 0.018, 0.054, 0.034),
    ],
    m['glove'],
    hand,
  )
  cloth(
    'Pad leather' + key,
    [
      (-0.036, 0.056, 0.041, 0.011),
      (-0.017, 0.053, 0.071, 0.021),
      (0.016, 0.047, 0.068, 0.02),
      (0.032, 0.045, 0.046, 0.008),
    ],
    m['patch'],
    hand,
  )
  rail(
    'Hand band' + key,
    [(s * 0.012, -0.029, 0.04), (s * 0.013, -0.026, 0.066), (s * 0.015, -0.027, 0.088)],
    0.038,
    m['glove'],
    hand,
    steps=16,
  )
  rail(
    'Knuckle thread' + key,
    [(s * 0.028, -0.019, 0.062), (0, 0.012, 0.059), (-s * 0.028, 0.013, 0.055)],
    0.0021,
    m['light'],
    hand,
  )
  finger = mount('Fold' + key, (s * 0.035, 0.006, 0.021), hand)
  for i in range(4):
    y = i * 0.021 - 0.035
    rail(
      'Finger' + key + str(i),
      [
        (s * x, y - 0.003 * t, z)
        for t, (x, z) in enumerate(
          [
            (-0.008, 0.011),
            (0.006, 0),
            (0.004, -0.026),
            (-0.014, -0.044),
            (-0.037, -0.046),
            (-0.052, -0.041),
          ]
        )
      ],
      0.0101 if i else 0.0096,
      m['glove'],
      finger,
      steps=10,
    )
  rail(
    'Thumb' + key,
    [
      (-s * 0.011, -0.019, 0.028),
      (-s * 0.04, 0.002, 0.018),
      (-s * 0.034, 0.034, 0.011),
      (-s * 0.022, 0.051, -0.011),
    ],
    0.014,
    m['glove'],
    hand,
    steps=12,
  )
  return Vector(hand.location) + hand.rotation_euler.to_matrix() @ Vector(
    local((s * 0.014, -0.025, 0.074))
  )


def sleeve(name, parent, a, b, sections, c):
  anchor = mount(name, parent=parent)
  anchor.location = a
  ray = b - a
  anchor.rotation_mode = 'QUATERNION'
  anchor.rotation_quaternion = Vector((0, -1, 0)).rotation_difference(ray.normalized())
  press(
    name + 'Shell',
    [
      [(r * cos(t), r * 0.93 * sin(t), ray.length * dz) for t in steps(0, tau, 18)[:-1]]
      for dz, r in sections
    ],
    c,
    anchor,
  )
  return anchor


def crew(cabin, eye, m):
  m.update(
    suit=material('Twill', 0x273046, 0.852),
    glove=material('Driving glove', 0x283044, 0.648),
    patch=material('Palm patch', 0xAC4031, 0.711),
    shell=material('Helmet', 0xCBD0DC, 0.302, 0.29),
    visor=material('Shield', 0x191F2C, 0.17, 0.47),
  )
  base = mount('Pilot', tuple(-v for v in eye), cabin)
  rider(base, m)
  pivot = mount('Reach', (0.335, 0.896, -0.258), base)
  pivot.rotation_euler.x = -0.334
  for s, key in SIDES:
    wrist = Vector(pivot.location) + pivot.rotation_euler.to_matrix() @ cuff(pivot, s, key, m)
    shoulder = Vector(local((0.335 + s * 0.177, 0.94, 0.176)))
    elbow = Vector(local((0.335 + s * 0.227, 0.671, 0.074)))
    sleeve(
      'Shoulder' + key,
      base,
      shoulder,
      elbow,
      [
        (-0.162, 0.052),
        (-0.09, 0.077),
        (0.22, 0.078),
        (0.64, 0.067),
        (0.715, 0.069),
        (0.737, 0.062),
        (0.818, 0.062),
        (0.884, 0.061),
        (1.045, 0.055),
        (1.116, 0.035),
      ],
      m['suit'],
    )
    arm = sleeve(
      'Elbow' + key,
      base,
      elbow,
      wrist,
      [
        (-0.113, 0.038),
        (-0.067, 0.057),
        (0.211, 0.062),
        (0.562, 0.053),
        (0.632, 0.055),
        (0.656, 0.05),
        (0.749, 0.053),
        (0.777, 0.046),
        (0.94, 0.042),
        (1.055, 0.033),
      ],
      m['suit'],
    )
    end = (wrist - elbow).length
    lathe(
      'Wrist tape' + key,
      [(0.825 * end, 0.038), (0.824 * end, 0.048), (0.85 * end, 0.047), (0.85 * end, 0.038)],
      m['patch'],
      arm,
      2,
      steps=20,
    )
