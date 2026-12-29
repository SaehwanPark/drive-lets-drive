"""Curved transverse sections around the four outlets and US plate (B18, B72, B93)."""

from math import cos, pi, sin, sqrt

from kit import block, rail, sheet
from profiles import mix, samples, smooth, stations

from .flank import BACK, elevation
from .tub import welded

# Rear ordinate on centreline / at corner / z at centre.
arc = stations(
  [
    (0.137, 0.181, 2.027),
    (0.165, 0.192, 2.074),
    (0.211, 0.219, 2.106),
    (0.256, 0.254, 2.133),
    (0.277, 0.276, 2.142),
    (0.288, 0.288, 2.142),
    (0.318, 0.318, 2.133),
    (0.356, 0.356, 2.145),
    (0.458, 0.458, 2.178),
    (0.507, 0.507, 2.18),
    (0.538, 0.536, 2.174),
    (0.571, 0.569, 2.156),
    (0.609, 0.604, 2.122),
    (0.641, 0.622, 2.092),
    (0.676, 0.642, 2.088),
    (0.706, 0.655, 2.097),
    (0.716, 0.662, 2.096),
    (0.737, 0.689, 2.065),
    (0.755, 0.711, 2.012),
    (0.788, 0.749, 1.913),
    (0.82, 0.777, BACK),
  ]
)


def skin(q, h, offset=0, *, fixed=True):
  """q is the signed fraction across the wrap. h labels a section, not height at the side."""
  edge, depth = arc(h)
  width, _, _ = elevation(1, BACK, edge)
  x = width * q
  y = mix(h, edge, mix(q * q, q**4, smooth((h - 0.52) / 0.12) * smooth((0.82 - h) / 0.087)))
  c = sqrt(max(0, 1 - q * q))
  across = c**0.73
  z = BACK + (depth - BACK) * across
  # Continue the falling shoulder in plan, rounding the lamp tip.
  x -= q**7 * 0.216 * (z - BACK) * smooth((0.82 - h) / 0.042)
  # Recess with drafted edges and a round corner just below the sensor row.
  a = abs(x)
  if a < 0.281 and h < 0.51:
    gap = 0.25 - 0.29 * max(h - 0.297, 0) - 0.035 * smooth((h - 0.431) / 0.049) - a
    plate = smooth(gap / 0.035) * smooth((0.486 - h) / 0.034) * smooth((h - 0.289) / 0.048)
    z = mix(z, 2.087 - 0.017 * (h - 0.32), plate)
  if fixed and 0.693 < h < 0.764:
    # A dark fixed shelf sits under the moving spoiler.
    bed = (
      smooth((h - 0.693) / 0.012) * smooth((0.764 - h) / 0.011) * smooth((0.694 - abs(q)) / 0.047)
    )
    y -= 0.031 * bed
    z -= 0.039 * bed
  return x + 0.52 * q * offset, y + 0.67 * offset * smooth((h - 0.685) / 0.075), z + offset * across


def lower(q):
  # Rising cut-outs either side of the central diffuser, measured
  # between the upper edge and the track below the split.
  r = abs(q)
  centre = 0.188 - 0.012 * smooth(r / 0.38)
  h = mix(centre, 0.137, smooth((r - 0.68) / 0.088))
  return h + 0.081 * smooth((r - 0.372) / 0.104) * smooth((0.771 - r) / 0.106)


def quad(tag, q, h, p, m):
  return sheet(tag, [[skin(u, v) for u in q] for v in h], m, p)


def bumper(p, m):
  # Even sampling at the outer tangent, denser along the plate return.
  width = [sin(t * pi * 0.5) for t in samples(-1, 1, 176)]
  width += samples(-0.33, 0.33, 104)
  width = sorted({round(u, 6) for u in width})
  layers = sorted(
    set(
      [
        0.284,
        0.29,
        0.294,
        0.298,
        0.305,
        0.314,
        0.319,
        0.324,
        0.327,
        0.335,
        0.341,
        0.349,
        0.435,
        0.446,
        0.452,
        0.456,
        0.46,
        0.466,
        0.47,
        0.476,
        0.478,
        0.482,
        0.487,
        0.67,
        0.69,
        0.694,
        0.701,
        0.707,
        0.714,
        0.721,
        0.726,
        0.733,
        0.748,
        0.753,
        0.759,
        0.762,
        0.777,
        0.79,
        0.811,
        0.818,
      ]
      + samples(0.28, 0.82, 54)
    )
  )
  layers = sorted({round(t, 6) for t in layers})
  core = quad('Crown', width, layers, p, m['coat'])
  pieces = [core]
  for s, k in [(-1, 'L'), (1, 'R')]:
    qs = [
      s * u
      for u in samples(0.766, 0.938, 22)
      + [0.949, 0.961, 0.971, 0.98, 0.987, 0.992, 0.996, 0.999, 1]
    ]
    corner = sheet(
      'QuarterLip' + k,
      [[skin(q, h) for q in qs] for h in samples(0.137, 0.28, 18)],
      m['coat'],
      p,
      flip=s < 0,
    )
    sheet(
      'LowerReturn' + k,
      [
        [skin(q, 0.137) for q in qs],
        [(x, y - 0.001, z - 0.075) for x, y, z in [skin(q, 0.137) for q in qs]],
      ],
      m['seal'],
      p,
      flip=s < 0,
    )
    pieces.append(corner)
    for i, q in enumerate([0.322, 0.83]):
      # Flush painted puck, textured gasket around it.
      rail(
        f'Ranger{i}' + k,
        [
          skin(s * (q + 0.0115 * cos(t)), 0.496 + 0.0095 * sin(t), 0.0003)
          for t in samples(0, 2 * pi, 28)
        ],
        0.00095,
        m['dark'],
        p,
        steps=6,
      )
    # Secondary reflector set down on the bumper.
    for tag, mat, r, d in [('Insert', 'gasket', 1, 0.0013), ('Prism', 'lacquer', 0.94, 0.0029)]:
      panel = []
      for v in samples(-1, 1, 9):
        row = []
        for u in samples(-1, 1, 22):
          q = 0.778 + r * (0.113 * u * (1 - 0.066 * v**4) - 0.007 * v)
          h = 0.339 + r * (v * 0.019 * (1 - 0.19 * u**10) - 0.003 * u)
          row.append(skin(s * q, h, d))
        panel.append(row)
      sheet(tag + k, panel, m[mat], p, flip=s < 0)
  welded('TailPressing', pieces, m['coat'], p)
  span = samples(-0.766, 0.766, 178)
  lip = [[skin(q, mix(lower(q), 0.28, t), -0.002) for q in span] for t in samples(0, 1, 10)]
  sheet('LowerPanel', lip, m['neutral'], p)
  sheet(
    'SmallCheeks',
    [lip[0], [(x, y + 0.012, z - 0.067) for x, y, z in lip[0]]],
    m['gasket'],
    p,
    flip=True,
  )
  rail('DiffuserEdge', [skin(q, lower(q), 0) for q in span], 0.004, m['seat'], p)
  rail('ApronBreak', lip[-1], 0.0038, m['seal'], p)
  for q in [-0.287, -0.156, 0.156, 0.287]:
    x, y, z = skin(q, lower(q))
    block(
      'DiffuserTab' + str(q),
      (x, y - 0.006, z - 0.094),
      (0.012, 0.043, 0.152),
      m['gasket'],
      p,
      0.0046,
      angles=(-0.078, 0, 0),
    )
  block('Pad', (0, 0.385, 2.099), (0.309, 0.155, 0.043), m['gasket'], p, 0.014)
  block('Registration', (0, 0.385, 2.122), (0.305, 0.151, 0.01), m['reflector'], p, 0.0045)
