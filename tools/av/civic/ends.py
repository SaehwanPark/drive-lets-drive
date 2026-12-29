"""Front apron and split rear gate. The pockets are holes in the cover."""

from math import pi, sin

from kit import lathe, local, material, mount, rail
from mathutils import Matrix, Vector

from .forms import bead, ellipse, grid, mix, pad, profile, scallop, span
from .roof import bonnet, screen
from .sides import ARCH, FRONT, NOSE, REAR, SIDES, SILL, TAIL, belt, edge, wing

CUT, SHUT = 0.537, 0.548
front = profile(
  (SILL, 2.086),
  (0.219, 2.108),
  (0.243, 2.114),
  (0.322, 2.131),
  (0.441, 2.149),
  (0.482, 2.150),
  (0.504, 2.146),
  (0.526, 2.131),
  (CUT, 2.103),
)
back = profile(
  (SILL, 1.939),
  (0.238, 2.013),
  (0.286, 2.051),
  (0.309, 2.088),
  (0.335, 2.101),
  (0.364, 2.094),
  (0.414, 2.138),
  (0.454, 2.150),
  (0.509, 2.140),
  (0.533, 2.126),
  (SHUT, 2.068),
)


def width(u):
  return max(0, 1 - u**4) ** 0.54


def push(x, y, z, u, side, d):
  return x + d * u**7, y, z + side * d * (1 - 0.77 * abs(u) ** 7)


def cover(u, y, d=0, side=-1):
  end = NOSE if side < 0 else TAIL
  nose = front(y) if side < 0 else back(y)
  return push(u * edge(end, y), y, mix(end, side * nose, width(u)), u, side, d)


def face(u, t, d=0, side=-1):
  end = NOSE if side < 0 else TAIL
  start = CUT if side < 0 else SHUT
  _, y, z = cover(u, start, 0, side)
  _, ty, tz = bonnet(u, NOSE) if side < 0 else screen(u, 0, 0, True)
  x = u * edge(end, mix(start, belt(end), t))
  crown = sin(t * pi) * (0.007 if side < 0 else 0.019) * width(u)
  return push(x, mix(y, ty, t), mix(z, tz, t) + side * crown, u, side, d)


def center(part, point):
  # The engine locates the actual optical centres from the rigid nodes.
  part.data.transform(Matrix.Translation(-Vector(local(point))))
  part.location = local(point)
  return part


def return_under(name, fn, height, m, parent, direction):
  path = span(-1, 1, 72)

  def underside(u, t):
    x, y, z = fn(u, height)
    return x * (1 - 0.19 * t), y + 0.012 * t, mix(z, -1.740 if direction < 0 else 1.628, t)

  grid(name, underside, path, [0, 0.5, 1], m['liner'], parent, (0, -1, 0))


def rub(name, y, radius, mat, parent, rear=False):
  a, b = (TAIL, REAR + ARCH) if rear else (NOSE, FRONT - ARCH)
  curve = [cover(u, y, 0, 1 if rear else -1) for u in span(-1, 1, 108)]
  left = [wing(-1, z, y) for z in span(b, a, 8)[:-1]]
  right = [wing(1, z, y) for z in span(a, b, 8)[1:]]
  rail(name, left + curve + right, radius, mat, parent)


def apron(m, parent):
  p = mount('FrontBumper', parent=parent)
  fore = (0, 0, -1)
  for tag, lo, hi, n in [('Chin', SILL, 0.248, 9), ('Rail', 0.433, CUT, 15)]:
    grid('Front' + tag, cover, span(-1, 1, 88), span(lo, hi, n), m['coat'], p, fore)
  for name, y, r, mat in [
    ('ChinFold', 0.211, 0.006, 'coat'),
    ('Lip', 0.190, 0.010, 'seal'),
    ('ImpactGroove', 0.506, 0.0021, 'dark'),
    ('FrontJoin', CUT, 0.0035, 'gasket'),
  ]:
    rub(name, y, r, m[mat], p)
  # Main radiator mouth, with a continuous black return behind the fins.
  surround = (-0.533, 0.533, 0.248, 0.433)
  mouth = (-0.506, 0.506, 0.258, 0.423)
  scallop('Mouth', cover, surround, mouth, 7, 0.081, m['coat'], m['liner'], p, fore, 32)
  for i, y in enumerate([0.300, 0.341, 0.382]):
    rail(
      'Grille' + str(i),
      [cover(u, y, -0.023) for u in span(-0.497, 0.497, 30)],
      0.0064,
      m['trim'],
      p,
      steps=8,
    )
  for i in range(-2, 3):
    rail(
      'Backing' + str(i),
      [cover(i * 0.191, y, -0.032) for y in span(0.260, 0.422, 9)],
      0.0065,
      m['seal'],
      p,
      steps=8,
    )
  for h, tag in SIDES:
    fn = lambda u, y, d=0, h=h: cover(u * h, y, d)
    scallop(
      'Blank' + tag,
      fn,
      (0.533, 1, 0.248, 0.433),
      (0.573, 0.866, 0.284, 0.409),
      5,
      0.054,
      m['coat'],
      m['seal'],
      p,
      fore,
      24,
    )
    for j, y in enumerate([0.322, 0.365]):
      rail(
        'Louvre' + tag + str(j),
        [fn(u, y, -0.025) for u in span(0.586, 0.862, 13)],
        0.0046,
        m['trim'],
        p,
        steps=8,
      )
  return_under('ChinUnder', cover, SILL, m, p, -1)


def front_lamps(m, parent):
  p = mount('Headlights', parent=parent)
  fore = (0, 0, -1)
  for h, tag in SIDES:
    fn = lambda u, t, d=0, h=h: face(h * u, t, d)
    outer = (0, 1, 0, 1)
    opening = (0.394, 0.992, 0.048, 0.935)
    # Press the blank central nose and roll into the two shallow eyelets.
    scallop('Frontal' + tag, fn, outer, opening, 3.1, 0.043, m['coat'], m['gasket'], p, fore, 36)
    bead('EyeSeal' + tag, fn, opening, 3.1, -0.001, 0.0043, m['gasket'], p, 24)
    optic = (0.407, 0.973, 0.095, 0.893)
    pad('OpticBucket' + tag, fn, optic, 3.0, -0.014, m['reflector'], p, fore, 30)
    lamp = (0.425, 0.802, 0.131, 0.845)
    center(
      pad('Head_' + tag, fn, lamp, 3.1, -0.008, m['head'], p, fore, 24), fn(0.607, 0.487, -0.008)
    )
    for i, u in enumerate([0.524, 0.707]):
      bead(
        'Concave' + tag + str(i),
        fn,
        (u - 0.076, u + 0.076, 0.168, 0.827),
        2.2,
        -0.004,
        0.004,
        m['foil'],
        p,
        12,
      )
      ellipse(
        'BulbCap' + tag + str(i),
        fn(u, 0.506, -0.001),
        (0.010, 0.010, 0.005),
        m['zinc'],
        p,
        steps=16,
        rings=8,
      )
    center(
      pad(
        'Signal_F' + tag, fn, (0.808, 0.969, 0.182, 0.802), 2.65, -0.006, m['signal'], p, fore, 16
      ),
      fn(0.882, 0.476, -0.006),
    )
    rail(
      'ReflectorWall' + tag,
      [fn(0.807, t, 0.001) for t in span(0.128, 0.838, 8)],
      0.0036,
      m['dark'],
      p,
    )
    for i, u in enumerate(span(0.444, 0.949, 30)):
      r = 0.373 * max(0, 1 - abs((u - 0.687) / 0.282) ** 3) ** (1 / 3)
      rail(
        'Prism' + tag + str(i),
        [fn(u, t, 0.001) for t in span(0.49 - r, 0.49 + r, 6)],
        0.0011,
        m['flute'],
        p,
        steps=5,
      )
    pad('Lens' + tag, fn, optic, 3.0, 0.005, m['optic'], p, fore, 32)
  rail('LeadingEdge', [bonnet(u, NOSE) for u in span(-1, 1, 80)], 0.0029, m['gasket'], p)
  ellipse(
    'NosePin',
    bonnet(0, NOSE + 0.052, 0.001),
    (0.033, 0.004, 0.022),
    m['foil'],
    p,
    steps=24,
    rings=9,
  )


def bumper(m, parent):
  p = mount('RearBumper', parent=parent)
  # The factory pipe sits in a shallow relief in the turned-under valance.
  # Fade the notch out before the lower moulding, keeping the bumper tip.
  outlet = 0.408

  def fn(u, y, d=0):
    x, high, z = cover(u, y, d, 1)
    arc = max(0, 1 - ((x - outlet) / 0.062) ** 2)
    return x, high + 0.049 * arc**1.4 * max(0, 1 - (y - SILL) / 0.113), z

  grid('Overrider', fn, span(-1, 1, 176), span(SILL, SHUT, 47), m['coat'], p, (0, 0, 1))
  for name, y, radius, mat in [
    ('BumperBead', 0.364, 0.004, 'dark'),
    ('LowerRub', 0.307, 0.008, 'seal'),
    ('LipShut', 0.542, 0.005, 'gasket'),
  ]:
    rub(name, y, radius, m[mat], p, True)
  return_under('ApronUnder', fn, SILL, m, p, 1)
  casing = material('Heat shield steel', 0x494643, 0.697, 0.42)
  tube = material('Exhaust steel', 0x77736B, 0.463, 0.66)
  ellipse('Backbox', (0.445, 0.198, 1.787), (0.155, 0.046, 0.141), casing, p)
  lathe(
    'Tailpipe',
    [
      (-0.066, 0.025),
      (0.035, 0.025),
      (0.050, 0.027),
      (0.054, 0.027),
      (0.056, 0.026),
      (0.056, 0.024),
      (0.054, 0.023),
      (-0.066, 0.023),
    ],
    tube,
    p,
    axis=2,
    center=(outlet, 0.190, 1.950),
    steps=48,
  )
  ellipse('Baffle', (outlet, 0.190, 1.996), (0.024, 0.024, 0.001), m['liner'], p)
  rail(
    'Tow',
    [(-0.031, 0.200, 1.866), (-0.023, 0.158, 1.897), (0.023, 0.158, 1.897), (0.031, 0.200, 1.866)],
    0.007,
    casing,
    p,
  )
