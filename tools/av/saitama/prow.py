"""Shield, lamp baskets and three submerged apertures on one swept bumper."""

from math import cos, sin, tau

from kit import block, mount, rail, sheet
from profiles import mix, oval, samples, smooth
from stencil import Ink

from .flanks import FRONT, belt, mid


def face(u, v, d=0):
  q = abs(u)
  # Side contours meet the forward section of the wing at both corners.
  round = max(0.0, 1 - 0.44 * q * q - 0.56 * q**6) ** 0.64
  chin = 0.034 * (1 - smooth((v - 0.219) / 0.075))
  retreat = 0.033 * smooth((v - 0.531) / 0.203)
  return (
    u * mid(FRONT, v),
    v + round * (0.009 + 0.035 * smooth((v - 0.32) / 0.444)),
    FRONT - (0.328 - retreat - chin) * round + d,
  )


def top(u):
  return face(u, 0.762)


def broad(p, name, fn, m, n=44, r=10):
  sheet(name, [[fn(u, v) for u in samples(0, 1, n)] for v in samples(0, 1, r)], m, p, flip=True)


def slot(parent, name, f, m, depth, edge, width):
  curve = (
    [(u, 0) for u in samples(0, 1, 25)]
    + [(1, v) for v in samples(0, 1, 12)[1:]]
    + [(u, 1) for u in samples(1, 0, 25)[1:]]
    + [(0, v) for v in samples(1, 0, 12)[1:]]
  )
  inner = [f(u, v, depth) for u, v in curve]
  outer = [f(u, v, 0) for u, v in curve]
  sheet(name + 'Throat', [outer, inner], m['shroud'], parent, flip=True, smooth=False)
  broad(parent, name + 'Black', lambda u, v: f(u, v, depth), m['gasket'], 30, 8)
  rail(name + 'Rim', outer, width, m[edge], parent, steps=12)


def surface(u, t):
  x, y, z = top(u)
  ex, ey, ez = belt(1, -1.138 + 0.142 * u * u)
  q = abs(u)
  z = mix(z, ez, t)
  edge = belt(1, min(z, -0.996))
  w = mix(x, edge[0] * u, smooth(t * 4))
  w = mix(w, ex * u, smooth((t - 0.88) / 0.12))
  # The two ridges run out to the A-pillars rather than a flat bonnet.
  h = mix(y, ey + 0.044 * (1 - q * q), t) + 0.025 * sin(t * 3.141593)
  h = mix(h, edge[1], smooth((q - 0.83) / 0.17))
  line = 0.532 + 0.269 * t
  h += (
    0.013
    * (1 - smooth(abs((q - line) / 0.108)))
    * smooth(t / 0.16)
    * (1 - 0.76 * smooth((t - 0.82) / 0.18))
  )
  return w, h, z


def cowl(waist, m):
  p = mount('Hood', parent=waist)
  sheet(
    'Clamshell',
    [[surface(u, t) for u in samples(-1, 1, 128)] for t in samples(0, 1, 50)],
    m['coat'],
    p,
    flip=True,
  )
  for s in (-1, 1):
    rail(
      'HoodGap' + str(s),
      [surface(s * (0.903 + 0.034 * t), t) for t in samples(0, 1, 63)],
      0.003,
      m['gasket'],
      p,
    )
  rail('HoodLatch', [surface(u, 0) for u in samples(-0.925, 0.925, 80)], 0.0029, m['gasket'], p)
  return surface


def shield(u):
  return 0.547 + 0.06 * abs(u) ** 1.41


def lamps(u):
  return 0.594 + 0.059 * u


def upper(t):
  return 0.415 + 0.074 * smooth(t * 0.95)


def high(u, v, d=0):
  q = 2 * u - 1
  return face(q * upper(v), mix(shield(q), 0.759, v), d)


def lamp(s, u, v, d=0):
  a = 0.445 + 0.097 * v
  b = 0.994 - 0.016 * (v - 0.5) ** 2
  return face(s * mix(a, b, u), mix(lamps(u), 0.759 - 0.016 * u * u, v), d)


def lower(v):
  return 0.497 + 0.067 * v**0.81


def corner(v):
  return 0.636 - 0.031 * v


def outside(v):
  return 0.901 + 0.027 * sin(v * 3.14159) ** 0.34


def lo(u, v, d=0):
  return face((2 * u - 1) * lower(v), mix(0.281, 0.442, v), d)


def fog(s, u, v, d=0):
  return face(s * mix(corner(v), outside(v), u), mix(0.281, 0.442, v), d)


def cover(p, m):
  def plank(title, fn, n=32, r=14):
    broad(p, title, lambda u, v: face(*fn(u, v)), m['coat'], n, r)

  plank('BumperLip', lambda u, v: ((2 * u - 1), mix(0.219, 0.281, v)), 130)
  plank('CentreStrip', lambda u, v: ((2 * u - 1) * 0.415, mix(0.442, shield(2 * u - 1), v)))

  def cheek(idx, s):
    def panel(name, fn, n=15, r=12):
      plank(name + idx, lambda u, v: fn(u if s > 0 else 1 - u, v), n, r)

    panel('LowerTie', lambda u, v: (s * mix(lower(v), corner(v), u), mix(0.281, 0.442, v)))
    panel('CornerWrap', lambda u, v: (s * mix(outside(v), 1, u), mix(0.281, 0.442, v)), 20)
    panel(
      'CrossMember',
      lambda u, v: (s * mix(0.415, 0.445, u), mix(0.442, mix(shield(1), lamps(0), u), v)),
    )
    panel('Apron', lambda u, v: (s * mix(0.445, 0.99, u), mix(0.442, lamps(u), v)), 40)
    panel(
      'Bridge',
      lambda u, v: (
        s * mix(upper(v), 0.445 + 0.097 * v, u),
        mix(mix(shield(1), lamps(0), u), 0.759, v),
      ),
    )
    panel('Ear', lambda u, v: (s * mix(0.99, 1, u), mix(0.442, lamps(1), v)))
    panel(
      'Roll',
      lambda u, v: (s * mix(0.994 - 0.016 * (v - 0.5) ** 2, 1, u), mix(lamps(1), 0.743, v)),
      10,
    )
    panel(
      'Brow', lambda u, v: (s * mix(0.542, 0.99, u), mix(0.759 - 0.016 * u * u, 0.762, v)), 32, 4
    )
    panel('BrowEdge', lambda u, v: (s * mix(0.99, 1, u), mix(0.743, 0.762, v)), 12, 4)

  cheek('L', -1)
  cheek('R', 1)
  plank('TopFold', lambda u, v: ((2 * u - 1) * 0.542, mix(0.759, 0.762, v)), 56, 3)
  rail('Spoiler', [face(u, 0.221) for u in samples(-1, 1, 108)], 0.006, m['seal'], p)


def cells(p, m):
  points = []
  # Set the open cells behind the chrome lip. Leave the badge recess clear.
  for j in range(-10, 11):
    for k in range(5):
      u = j * 0.036
      v = 0.603 + 0.032 * k + 0.016 * (j % 2)
      if v < shield(u / 0.48) + 0.024 or v > 0.741 or abs(u) < 0.087 and 0.612 < v < 0.739:
        continue
      points.append(
        [face(u + 0.023 * cos(a), v + 0.0166 * sin(a), 0.024) for a in samples(0, tau, 6)]
      )
  for j, ring in enumerate(points):
    rail('Honey' + str(j), ring, 0.0019, m['black'], p, steps=5)
  badge = mount('Vane', face(0, 0.678, -0.003), p)
  block('BadgeRubber', (0, 0, 0.004), (0.127, 0.105, 0.019), m['gloss'], badge, 0.008)
  rail(
    'BadgeLip',
    [(u * 0.065, v * 0.053, -0.006) for u, v in oval(36, 0.48) + [(1, 0)]],
    0.0034,
    m['lip'],
    badge,
  )
  art = Ink(0.009)
  art.text('C', 0, 0, 0.064, weight=0.16, aspect=0.91, slope=0.16)
  art.apply('CrestC', m['lip'], badge).rotation_euler.z = 3.14159265
  for j, v in enumerate([0.305, 0.342, 0.379, 0.416]):
    rail(
      'IntakeBlade' + str(j),
      [face(u, v, 0.017) for u in samples(-0.524, 0.524, 51)],
      0.006,
      m['black'],
      p,
    )
  for i, u in enumerate([-0.37, -0.17, 0.17, 0.37]):
    rail(
      'Slat' + str(i), [face(u, v, 0.025) for v in samples(0.276, 0.444, 9)], 0.007, m['shroud'], p
    )
  block('FrontCarrier', (0, 0.455, -2.358), (0.565, 0.14, 0.026), m['black'], p, 0.011)
  block('Permit', (0, 0.455, -2.375), (0.52, 0.11, 0.008), m['reflector'], p, 0.003)
  printwork = Ink(0.022)
  printwork.text('CC  24', 0, 0, 0.069, aspect=0.71, tracking=0.36, weight=0.128)
  sign = mount('PrintBase', (0, 0.455, -2.358), p)
  sign.rotation_euler.z = 3.14159265
  printwork.apply('PlateFace', m['black'], sign)


def build(waist, m):
  p = mount('FrontSkin', parent=waist)
  cover(p, m)
  slot(p, 'Shield', high, m, 0.051, 'foil', 0.0113)
  slot(p, 'LowerIntake', lo, m, 0.078, 'black', 0.0055)
  cells(p, m)
  cowl(waist, m)
  for name, s in [('L', -1), ('R', 1)]:
    for part, f in [('Unit', lamp), ('Pocket', fog)]:
      slot(
        p,
        part + name,
        lambda u, v, d, f=f, s=s: f(s, u if s > 0 else 1 - u, v, d),
        m,
        0.118,
        'gasket',
        0.0055,
      )
