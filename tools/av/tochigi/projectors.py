"""Low projector cassette and wing tops around the moving pockets."""

from math import cos, sin

from kit import block, lathe, mount, rail, sheet
from profiles import closed, glaze, mix, oval, samples, smooth, stations

from .canopy import FOOT
from .skin import FRONT, edge

PITCH = 0.351
A, B = 0.561, 0.932
LEADING = -1.977
AXIS = -1.59

rise = stations(
  [
    (FRONT, 0.556),
    (-1.916, 0.597),
    (-1.724, 0.646),
    (-1.414, 0.709),
    (-1.117, 0.766),
    (-0.713, 0.789),
  ]
)


def point(s, u, z):
  width, y = edge(z)
  v = smooth((z + 1.51) / 0.797)
  x = s * u * mix(width, 0.752, v)
  h = mix(rise(z)[0], y, smooth((u - 0.489) / 0.456))
  h += 0.0083 * (1 - smooth(u / 0.62)) + 0.009 * sin(max(0, (u - 0.557)) * 7.091)
  h = mix(h, 0.791 - 0.021 * u * u, v**3)
  return x, h, z - 0.354 * v * (1 - u * u)


def field(s, a, b, z0, z1, n=14, r=16):
  return [[point(s, u, z) for u in samples(a, b, n)] for z in samples(z0, z1, r)]


def front(s, lab, node, m):
  for j, (a, b, z0, z1, n, k) in enumerate(
    [
      (0, 1, FRONT, LEADING, 46, 6),
      (0, A, LEADING, AXIS, 26, 14),
      (B, 1, LEADING, AXIS, 7, 14),
      (0, 1, AXIS, FOOT, 46, 37),
    ]
  ):
    sheet('NoseSkin' + lab + str(j), field(s, a, b, z0, z1, n, k), m['coat'], node, flip=s > 0)
  rail(
    'Gutter' + lab,
    [point(s, A + 0.026 * smooth((z - AXIS) / 0.7), z) for z in samples(LEADING, FOOT, 52)],
    0.003,
    m['gasket'],
    node,
  )
  rail(
    'LeadingEdge' + lab,
    [point(s, u, LEADING) for u in samples(0, A, 20)],
    0.0032,
    m['gasket'],
    node,
  )
  rail(
    'WingJoint' + lab,
    [point(s, B + 0.068 * smooth((LEADING - z) / 0.091), z) for z in samples(FRONT, LEADING, 9)],
    0.0029,
    m['gasket'],
    node,
  )


def cassette(s, lab, node, m):
  # Parent space follows the closed bonnet. Lens sections are drawn in
  # the raised frame so their front faces stay vertical under rotation.
  axis = point(s, (A + B) * 0.5, AXIS)
  lift = mount('Lift_' + lab, axis, node)
  lift['openRadians'] = PITCH

  def local(p):
    return tuple(a - b for a, b in zip(p, axis))

  def tilted(p):
    x, y, z = p
    return x, y * cos(PITCH) + z * sin(PITCH), z * cos(PITCH) - y * sin(PITCH)

  grid = field(s, A + 0.0044, B - 0.0044, LEADING + 0.0035, AXIS - 0.0038, 14, 18)
  top = [[local(p) for p in row] for row in grid]
  sheet('ScoopLid' + lab, top, m['coat'], lift, flip=s > 0)
  surround = (
    top[0] + [row[-1] for row in top[1:]] + top[-1][-2::-1] + [row[0] for row in top[-2::-1]]
  )
  rail('CrownSeal' + lab, [(x, y - 0.0017, z) for x, y, z in surround], 0.0037, m['gasket'], lift)
  sheet(
    'Brow' + lab,
    [[p, (p[0], p[1] - 0.010, p[2] + 0.001)] for p in surround],
    m['coat'],
    lift,
    flip=s < 0,
  )
  inner = field(s, A - 0.009, B + 0.009, LEADING - 0.003, AXIS + 0.008, 15, 15)
  well = [[(x, y - 0.143, z) for x, y, z in row] for row in inner]
  sheet('LampTray' + lab, well, m['liner'], node, flip=s > 0)
  for j, (upper, bottom) in enumerate(
    [
      (inner[0], well[0]),
      (inner[-1], well[-1]),
      ([r[0] for r in inner], [r[0] for r in well]),
      ([r[-1] for r in inner], [r[-1] for r in well]),
    ]
  ):
    sheet(
      'WellEdge' + lab + str(j), [bottom, upper], m['soot'], node, flip=(s < 0) == (j in (0, 3))
    )
  mid = local(point(s, (A + B) / 2, LEADING + 0.009))
  xp, yp, zp = mid
  level = yp * cos(PITCH) - zp * sin(PITCH) - 0.081
  face = yp * sin(PITCH) + zp * cos(PITCH) + 0.027

  def rect(x, y, z, w, h):
    return [tilted((x + a * w, y + b * h, z)) for a, b in oval(32, 0.28)]

  closed(
    'Casing' + lab,
    [
      rect(xp, level, face - 0.002, 0.122, 0.052),
      rect(xp, level, face + 0.002, 0.124, 0.054),
      rect(xp, level - 0.032, face + 0.13, 0.117, 0.045),
      rect(0.49 * xp, level - 0.047, -0.112, 0.091, 0.031),
    ],
    m['black'],
    lift,
  )
  for i in (0, -1):
    sheet(
      'LidCheek' + lab + str(i),
      [
        [
          (x, y - 0.004, z),
          (
            x - s * (0.008 if i else -0.008),
            y - 0.146 + 0.142 * smooth((z + 0.36) / 0.349),
            z + 0.014,
          ),
        ]
        for x, y, z in [row[i] for row in top]
      ],
      m['gasket'],
      lift,
      flip=(i != 0) == (s > 0),
    )
  for j in (-1, 1):
    x = xp + j * 0.053
    centre = tilted((x, level, face - 0.004))
    for k, (pairs, mat) in enumerate(
      [
        (
          [(-0.003, 0.044), (-0.014, 0.044), (-0.015, 0.039), (-0.009, 0.038), (-0.003, 0.037)],
          'iron',
        ),
        ([(-0.008, 0.038), (-0.016, 0.037), (-0.017, 0.035), (-0.005, 0.034)], 'foil'),
        (
          [
            (0.003, 0.037),
            (-0.009, 0.036),
            (-0.014, 0.031),
            (-0.021, 0.017),
            (-0.022, 0.003),
            (0.003, 0.003),
          ],
          'head',
        ),
        (
          [
            (-0.014, 0.036),
            (-0.019, 0.03),
            (-0.022, 0.019),
            (-0.023, 0.004),
            (-0.019, 0.004),
            (-0.011, 0.029),
          ],
          'crystal',
        ),
      ]
    ):
      name = 'Head_' + lab if j == s and k == 2 else f'Beam{lab}{j}_{k}'
      part = lathe(name, pairs, m[mat], lift, axis=2, center=centre, steps=32)
      part.rotation_euler.x = -PITCH
  # The closed cassette tucks into the wing. Keep the lower stem and
  # pivot behind the raised opening and off the front tyre.
  block('Riser' + lab, (0, -0.119, -0.093), (0.168, 0.086, 0.155), m['iron'], lift, 0.013)
  block('Axle' + lab, (0, -0.046, -0.016), (0.212, 0.031, 0.058), m['seal'], lift, 0.009)


def build(waist, m):
  m['crystal'] = glaze('Globe', 0x98B2C5, 0.231, 0.054, 0.31)
  nose = mount('FrontSkin', parent=waist)
  pods = mount('Pods', parent=waist)
  for lab, s in [('L', -1), ('R', 1)]:
    front(s, lab, nose, m)
    cassette(s, lab, pods, m)
