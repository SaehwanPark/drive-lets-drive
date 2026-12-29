"""Three forward beams and four discrete, recessed round tail lamps per side."""

from math import cos, sin, tau

from kit import local, rail, sheet
from mathutils import Vector
from profiles import oval, samples

from .tooling import brink, face


def origin(obj, center):
  p = Vector(local(center))
  for vertex in obj.data.vertices:
    vertex.co -= p
  obj.location = p
  return obj


def shell(frame, m, dies, name, key, s):
  front = name == 'Brow'
  directions = dies[name, s]

  def line(k, d):
    return [face(front, *brink(name, s, a, b, k), d) for a, b in directions]

  def wrap(label, profile, mat):
    sheet(label + key, [line(k, y) for k, y in profile], m[mat], frame, flip=front, wrap=True)

  # A black bead, separate chrome moulding and a gently convex lens.
  wrap(
    name + 'Bead',
    [(0.989, 0.006), (0.98, 0.002), (0.955, 0.001), (0.925, 0.006), (0.914, 0.022)],
    'gasket',
  )
  if front:
    wrap(
      'LampReveal',
      [(0.926, 0.019), (0.912, 0.012), (0.899, 0.012), (0.89, 0.02), (0.873, 0.061)],
      'foil',
    )
    wrap(
      'Faceplate',
      [(0.899, 0.024), (0.885, 0.049), (0.752, 0.064), (0.4, 0.071), (0.013, 0.08)],
      'titanium',
    )
    wrap(
      'SingleLens',
      [(0.958, 0.002), (0.936, -0.001), (0.763, -0.004), (0.48, -0.006), (0.017, -0.007)],
      'crystal',
    )
  else:
    wrap(
      'JewelSurround',
      [
        (0.952, 0.005),
        (0.901, 0.006),
        (0.853, 0.011),
        (0.72, 0.018),
        (0.271, 0.027),
        (0.012, 0.032),
      ],
      'gloss',
    )


def aperture(front, x, y, w, h, s):
  def coord(k, d, a, b):
    return face(front, s * (x + w * k * a), y + h * k * b, d)

  return coord


def projector(frame, m, key, s, num, x, w, h):
  front = aperture(True, x, 0.644 - 0.009 * num, w, h, s)
  name = key + str(num)

  def turn(label, profile, mat):
    return sheet(
      label,
      [[front(r, d, a, b) for a, b in oval(48)] for r, d in profile],
      m[mat],
      frame,
      flip=s > 0,
      wrap=True,
    )

  turn(
    'SilverCup' + name,
    [
      (1.075, 0.049),
      (1.018, 0.024),
      (0.975, 0.015),
      (0.923, 0.014),
      (0.864, 0.018),
      (0.776, 0.037),
      (0.48, 0.052),
      (0.016, 0.058),
    ],
    'foil',
  )
  turn('RubberMask' + name, [(0.91, 0.015), (0.875, 0.015), (0.803, 0.022), (0.75, 0.039)], 'dark')
  # A fluted reflector for high beam. The two other beams use
  # distinct convex windows inside narrower, stepped barrels.
  if num == 0:
    for i in range(11):
      a = -0.72 + 0.144 * i
      end = (0.668 - a * a) ** 0.5
      rail(
        'Prism' + name + str(i),
        [front(1, 0.010 - 0.003 * (1 - q * q), a, q) for q in samples(-end, end, 8)],
        0.00133,
        m['crystal'],
        frame,
        steps=6,
      )
    turn('Bulb' + name, [(0.402, 0.051), (0.337, 0.023), (0.26, 0.02), (0.014, 0.019)], 'reflector')
  else:
    turn(
      'ProjectorWall' + name,
      [(0.782, 0.046), (0.765, 0.014), (0.714, 0.012), (0.686, 0.015), (0.673, 0.033)],
      'titanium',
    )
    turn('Iris' + name, [(0.669, 0.035), (0.561, 0.033), (0.396, 0.025), (0.017, 0.024)], 'lens')
    if num == 1:
      emitter = turn(
        'Head_' + key, [(0.602, 0.032), (0.419, 0.022), (0.143, 0.018), (0.014, 0.018)], 'head'
      )
      origin(emitter, front(0, 0.023, 0, 0))
    else:
      turn('LowFog' + name, [(0.358, 0.023), (0.198, 0.017), (0.016, 0.017)], 'reflector')
    turn(
      'Fresnel' + name,
      [(0.697, 0.025), (0.651, 0.013), (0.503, 0.006), (0.27, 0.003), (0.015, 0.002)],
      'crystal',
    )


def jewel(frame, m, key, s, n, x):
  name = key + str(n)
  # Origins and normals follow the curved quarters. All three red
  # brake zones remain driven by the existing brake light state.
  lens = aperture(
    False, x, 0.681 + 0.067 * (x - 0.598), 0.075 if n != 3 else 0.066, 0.073 if n != 3 else 0.069, s
  )

  def part(label, profile, mat):
    return sheet(
      label,
      [[lens(k, d, a, b) for a, b in oval(52)] for k, d in profile],
      m[mat],
      frame,
      flip=s < 0,
      wrap=True,
    )

  part(
    'Well' + name,
    [(1.064, 0.019), (1.032, 0.003), (0.988, 0.0001), (0.934, -0.002), (0.9, 0.009)],
    'gasket',
  )
  material = ['reverse', 'stop', 'stop', 'signal'][n]
  tint = ['prism', 'garnet', 'garnet', 'saffron'][n]
  part(
    'DeepDish' + name,
    [(0.927, 0.003), (0.884, 0.001), (0.817, 0.005), (0.764, 0.011), (0.02, 0.014)],
    ['titanium', 'cherry', 'cherry', 'honey'][n],
  )
  label = ['White' + key, 'Brake_' + key, 'OuterStop' + key, 'Signal_R' + key][n]
  origin(
    part(
      label,
      [
        (0.758, 0.006),
        (0.689, 0.004),
        (0.628, 0.004),
        (0.507, 0.006),
        (0.373, 0.003),
        (0.014, 0.002),
      ],
      material,
    ),
    lens(0, 0.003, 0, 0),
  )
  part(
    'LensBand' + name,
    [(0.653, 0.002), (0.623, -0.001), (0.574, -0.001), (0.557, 0.003)],
    'run' if n in (1, 2) else ('steel' if n == 0 else 'honey'),
  )
  part(
    'Annulus' + name,
    [(0.888, 0.004), (0.834, 0.0005), (0.774, 0.001), (0.731, 0.005)],
    'lacquer' if n in (1, 2) else ('rim' if n == 0 else 'pin'),
  )
  for j in range(-4, 5):
    q = j * 0.116
    f = (0.321 - q * q) ** 0.5
    rail(
      f'PrismLine{name}_{j}',
      [lens(1, -0.001, q, r) for r in samples(-f, f, 5)],
      0.00187,
      m[tint],
      frame,
      steps=5,
    )
  for j in range(23):
    a = tau * j / 23
    rail(
      f'Flute{name}_{j}',
      [lens(r, -0.001, cos(a), sin(a)) for r in [0.68, 0.886]],
      0.00096,
      m[tint],
      frame,
      steps=5,
    )
  part(
    'Dome' + name,
    [
      (0.954, 0.002),
      (0.914, -0.003),
      (0.738, -0.005),
      (0.472, -0.008),
      (0.21, -0.009),
      (0.009, -0.009),
    ],
    tint,
  )


def build(frame, m, dies):
  for key, s in [('L', -1), ('R', 1)]:
    for h in ['Brow', 'Jewel']:
      shell(frame, m, dies, h, key, s)
    for i, (x, w, h) in enumerate(
      [(0.516, 0.071, 0.079), (0.668, 0.061, 0.069), (0.802, 0.052, 0.06)]
    ):
      projector(frame, m, key, s, i, x, w, h)
    for i, x in enumerate([0.372, 0.533, 0.693, 0.847]):
      jewel(frame, m, key, s, i, x)
