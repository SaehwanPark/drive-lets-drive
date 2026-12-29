"""Fingers close around the two vertical grips. Axes are local to the column."""

from math import cos, sin, tau

from kit import local, mount
from mathutils import Vector
from meuspath.form import curve, molded, run, seam, skin, xyz

from .form import pair, path, print_on
from .yoke import PITCH


def glove(p, s, k, m):
  cuff = (s * 28, -39, 92)
  mount('Cuff' + k, xyz(cuff), p)
  body = []
  sections = [
    (-20, 23, 0, 9, 29),
    (-12, 25, 0, 14, 39),
    (7, 25, -1, 16, 44),
    (21, 20, -1, 23, 45),
    (31, 15, -3, 27, 47),
    (44, 12, -7, 31, 49),
    (59, 15, -15, 32, 46),
    (78, 22, -26, 32, 43),
    (94, 29, -38, 33, 41),
    (108, 35, -43, 34, 42),
  ]

  def sample(t, z, d=0):
    x, y, r, h = curve(sections, z)
    return (s * (x + (r + d) * cos(t)), y + (h + d) * sin(t), z)

  for z in run(-20, 108, 34):
    body.append([sample(t, z) for t in run(0, tau, 24)[:-1]])
  molded('Palm' + k, body, m['palm'], p)
  skin(
    'BackOfHand' + k,
    [[sample(t, z, 1.26) for t in run(-1.325, 1.61, 18)] for z in run(-14, 108, 30)],
    m['glove'],
    p,
    both=True,
  )
  for j, t in enumerate([-1.23, 0.98]):
    seam(
      'PipingGlove' + k + str(j),
      [sample(t, z, 2.7) for z in run(0, 105, 26)],
      1.78,
      m['wrist'],
      p,
      7,
    )
  for j, (a, b) in enumerate([(43, 51), (56, 85)]):
    skin(
      'Gauntlet' + k + str(j),
      [[sample(t, z, 2.62) for t in run(0, tau, 26)[:-1]] for z in run(a, b, 6)],
      m['wrist'],
      p,
      both=True,
      wrap=True,
    )
  print_on(
    'TeamGlove' + k,
    'VX',
    lambda x, y: sample(0.20 + y / 43, 69 - s * x, 5.4),
    13,
    m['glove'],
    p,
    0.143,
    0.216,
  )
  group = mount('Fingers' + k, xyz((s * 31, 0, 0)), p)
  for j, y in enumerate([29.7, 9.6, -10.5, -29.9]):
    # Fold the four fingertips towards the LCD, keeping the index finger
    # on the handgrip. This car has no shift paddle.
    tip = mount('Finger' + k + str(j), xyz((0, y, 0)), group)
    f = 1 - 0.082 * abs(1 - j)
    pts = path(
      [
        (s * (27 - 31), -1, 9),
        (s * (29 - 31), 2, -6),
        (s * (24 - 31), 3, -21),
        (s * (7 - 31), 2, -31),
        (s * (-11 * f - 31), 1, -29),
        (s * (-23 * f - 31), 0, -17),
        (s * (-26 * f - 31), -1, -6 + 9 * f),
      ]
    )
    finger('FingerGlove' + k + str(j), pts, 9.95 * f, tip, m)
  pts = path(
    [
      (s * 9, -14, 50),
      (s * -8, -5, 38),
      (s * -20, 11, 28),
      (s * -27, 25, 19),
      (s * -31, 37, 5),
      (s * -31, 39, -4),
    ]
  )
  finger('Thumb' + k, pts, 14.8, p, m)
  return Vector(xyz(cuff))


def finger(name, pts, r, tip, m):
  loops = []
  for i, pt in enumerate(pts):
    t = i / (len(pts) - 1)
    n = Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(0, i - 1)])
    u = n.cross(Vector((0, 1, 0))).normalized()
    v = n.cross(u).normalized()
    size = (
      r
      * curve(
        [
          (0, 0.931),
          (0.22, 1.077),
          (0.52, 1.02),
          (0.78, 0.988),
          (0.92, 0.861),
          (0.98, 0.52),
          (1, 0.26),
        ],
        t,
      )[0]
    )
    loops.append([Vector(pt) + size * (u * cos(a) + v * sin(a)) for a in run(0, tau, 13)[:-1]])
  molded(name, loops, m['glove'], tip)
  seam('Gusset' + name, [row[3] for row in loops], 1.42, m['palm'], tip, 6)


def arm(s, k, upper, p, start, stop, m):
  axis = mount(('Upper' if upper else 'Lower') + k, start, p)
  delta = stop - start
  axis['span'] = delta.length
  axis.rotation_mode = 'QUATERNION'
  axis.rotation_quaternion = Vector((0, -1, 0)).rotation_difference(
    Vector(local(delta)).normalized()
  )
  sizes = (
    [
      (-0.133, 35),
      (-0.036, 61),
      (0.05, 65),
      (0.24, 58),
      (0.43, 56),
      (0.51, 57),
      (0.59, 52),
      (0.77, 49),
      (0.81, 52),
      (0.89, 49),
      (0.934, 51),
      (1.045, 46),
      (1.104, 28),
    ]
    if upper
    else [
      (-0.12, 20),
      (-0.041, 45),
      (0.034, 49),
      (0.082, 48),
      (0.18, 51),
      (0.29, 52),
      (0.43, 49),
      (0.57, 46),
      (0.65, 47),
      (0.73, 41),
      (0.88, 42),
      (0.93, 43),
      (1.053, 38),
    ]
  )

  def station(z, t, d=0):
    r = curve(sizes, z)[0] + d + 1.58 * sin(t * 5 + 3 * z)
    return r * cos(t), r * sin(t) * 0.936, z * delta.length * 1000

  low, high = sizes[0][0], sizes[-1][0]
  molded(
    'Sleeve' + axis.name,
    [[station(z, t) for t in run(0, tau, 26)[:-1]] for z in run(low, high, 53)],
    m['suit'],
    axis,
  )
  seam(
    'Line' + axis.name, [station(z, s * 0.63, 1.8) for z in run(0, 1, 38)], 2.85, m['panel'], axis
  )
  for j, (lo, hi, key) in enumerate(
    [(-0.05, 0.18, 'panel'), (0.19, 0.217, 'braid'), (0.866, 0.89, 'panel')]
    if upper
    else [(0.32, 0.36, 'braid'), (0.68, 0.732, 'panel'), (0.753, 1.033, 'wrist')]
  ):
    skin(
      'SleeveBand' + axis.name + str(j),
      [[station(z, t, 2.2) for t in run(0, tau, 26)[:-1]] for z in run(lo, hi, 14)],
      m[key],
      axis,
      both=True,
      wrap=True,
    )


def arms(p, cabin, m):
  col = next(obj for obj in cabin.children if obj.name == 'Column')
  d = col.location - p.location
  for s, k in pair():
    grip = Vector((d.x + s * 0.139, d.z, -d.y))
    hand = mount('Grip' + k, grip, p)
    hand.rotation_euler.x = PITCH
    cuff = glove(hand, s, k, m)
    c = Vector(local(cuff))
    c.rotate(hand.rotation_euler)
    target = grip + Vector((c.x, c.z, -c.y))
    origin = Vector((s * 0.157, 0.596, 0.069))
    pole = Vector((s * 0.177, -1, 0.14))
    length = (target - origin).length
    n = (target - origin).normalized()
    a, b = 0.309, 0.282
    u = (length * length + a * a - b * b) / (2 * length)
    joint = origin + u * n + (a * a - u * u) ** 0.5 * (pole - n * pole.dot(n)).normalized()
    arm(s, k, True, p, origin, joint, m)
    arm(s, k, False, p, joint, target, m)
