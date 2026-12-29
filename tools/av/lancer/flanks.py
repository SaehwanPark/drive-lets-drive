"""Rolled front wings, overlapping rear extensions and the four door skins."""

from itertools import pairwise
from math import cos, pi, sin, sqrt

from kit import block, mount, rail, sheet

from .section import (
  SIDES,
  at,
  belt,
  flank,
  mix,
  on_side,
  panel,
  ring,
  section,
  skin,
  smooth,
  spine,
  steps,
)


def wheelhouse(leaf, m, s, name, front):
  # The flange rotates into the well. Leave the full 35 degree steering
  # envelope and jounce, including the sidewall, behind that return.
  c = -1.255 if front else 1.255
  key = ('Fore' if front else 'Aft') + name
  root = mount('Wheelhouse' + key, parent=leaf)
  z_in, h_in = (0.358, 0.378) if front else (0.345, 0.374)
  z_out, h_out = (0.400, 0.411) if front else (0.425, 0.455)
  y0 = 0.348
  rim = 0.885 if front else 0.884

  def contour(u, f):
    return c + mix(z_in, z_out, f) * sin(u), y0 + mix(h_in, h_out, f) * cos(u)

  def station(z):
    return y0 + h_out * sqrt(max(0, 1 - ((z - c) / z_out) ** 2))

  arc = steps(-pi / 2, pi / 2, 72)
  zs = [contour(a, 1)[0] for a in arc]
  flank('Crown' + key, s, zs, station, m['coat'], root)

  def curve(u, v, down=0):
    z, h = contour(u, v)
    y = h - down
    outer = skin(y, z)
    fold = at(
      v,
      (
        (0, rim - 0.012),
        (0.085, rim - 0.002),
        (0.23, rim),
        (0.45, rim - 0.002),
        (0.82, outer + 0.010),
        (1, outer + (0.003 if not front else 0)),
      ),
    )[0]
    # The pressed front edge and the bolted rear flare die away
    # into the skirt and the bumper extensions at different rates.
    return s * mix(fold, outer, smooth(down / 0.19) * 0.38), y, z

  params = (
    [(-pi / 2, d) for d in (0.142, 0.12, 0.083, 0.044, 0.022)]
    + [(a, 0) for a in arc]
    + [(pi / 2, d) for d in (0.022, 0.044, 0.083, 0.12, 0.142)]
  )
  lip = [
    [curve(a, v, d) for v in (0, 0.026, 0.085, 0.14, 0.23, 0.36, 0.45, 0.56, 0.68, 0.82, 0.92, 1)]
    for a, d in params
  ]
  sheet('Rolled' + key, lip, m['coat'], root, flip=s < 0)
  if not front:
    rail('Join' + key, [r[-1] for r in lip], 0.0022, m['gasket'], root, steps=7)
  returns = []
  for row in lip:
    x, y, z = row[0]
    returns.append(
      [
        (x, y, z),
        (x - s * 0.003, y, z),
        (x - s * 0.022, y, z),
        (s * 0.732, y, z),
        (s * (0.475 if front else 0.572), y, z),
      ]
    )
  sheet('Hem' + key, [r[:3] for r in returns], m['coat'], root, flip=s > 0)
  sheet('WheelLiner' + key, [r[2:] for r in returns], m['liner'], root, flip=s > 0)
  panel('StrutTower' + key, [r[-1] for r in returns], (-s * 0.009, 0, 0), m['liner'], root)


def handle(node, m, s, key, z):
  h = belt(z)[0] - 0.103

  def loop(x, w, a, r, shift=0):
    return [on_side(s, h + j + shift, z + k, x) for k, j in ring(w, a, r)]

  bowl = [
    loop(0.001, 0.092, 0.036, 0.020),
    loop(0.004, 0.086, 0.034, 0.019),
    loop(0.004, 0.075, 0.028, 0.016),
  ]
  sheet('ValueLine' + key, bowl, m['coat'], node, wrap=True, flip=s > 0)
  section(
    'HandleBowl' + key,
    [loop(0.001, 0.080, 0.030, 0.018), loop(0.003, 0.074, 0.026, 0.013)],
    m['trim'],
    node,
  )
  section(
    'Paddle' + key,
    [
      loop(0.004, 0.084, 0.014, 0.009, 0.012),
      loop(0.012, 0.084, 0.014, 0.010, 0.012),
      loop(0.018, 0.078, 0.011, 0.008, 0.013),
    ],
    m['coat'],
    node,
    soft=True,
  )
  if key[0] == 'F':
    mount('PullPoint' + key[-1], on_side(s, h + 0.009, z, 0.02), node)
    block(
      'Lock' + key,
      on_side(s, h - 0.006, z + 0.103, 0.003),
      (0.008, 0.014, 0.014),
      m['foil'],
      node,
      0.003,
    )


def door(node, m, s, name, front):
  tag = ('F' if front else 'R') + name
  a, b = (-0.810, 0.228) if front else (0.231, 0.830)
  flank('Door' + tag, s, steps(a, b, 30), 0.258, m['coat'], node)
  # The thin rubbing strip catches a shadow along the lower edge.
  sheet(
    'Bead' + tag,
    [
      [
        on_side(s, spine(z) + h, z, v)
        for h, v in [(-0.014, 0), (-0.009, 0.004), (-0.005, 0.005), (0, 0.003), (0.003, 0.001)]
      ]
      for z in steps(a, b, 24)
    ],
    m['coat'],
    node,
    flip=s < 0,
  )

  def end(z):
    return [on_side(s, y, z) for y in steps(0.258, belt(z)[0], 44)]

  if front:
    for which, z in (('Hinge', a), ('Catch', b)):
      edge = end(z)
      sheet(
        which + 'Return' + name,
        [[p, (s * 0.728, p[1], p[2])] for p in edge],
        m['coat'],
        node,
        flip=(s > 0) == (z == b),
      )
      rail(which + 'Gap' + name, edge, 0.00245, m['gasket'], node, steps=8)
    sheet(
      'Drain' + name,
      [[on_side(s, 0.258, z), (s * 0.722, 0.258, z)] for z in steps(a, b, 18)],
      m['coat'],
      node,
      flip=s > 0,
    )
  else:
    line = [
      (0.82, 0.258),
      (0.826, 0.325),
      (0.85, 0.476),
      (0.887, 0.566),
      (0.933, 0.628),
      (1.004, 0.70),
      (1.056, 0.787),
      (1.074, 0.879),
      (1.064, belt(1.064)[0]),
    ]
    path = []
    for u, v in pairwise(line):
      for t in steps(0, 1, 8)[:-1]:
        z, h = mix(u[0], v[0], t), mix(u[1], v[1], t)
        path.append(on_side(s, h, z, 0.001))
    rail(
      'RearShut' + name,
      path + [on_side(s, belt(line[-1][0])[0], line[-1][0])],
      0.0024,
      m['gasket'],
      node,
    )
  rail('Shoe' + tag, [on_side(s, 0.259, z) for z in steps(a, b, 18)], 0.0023, m['gasket'], node)
  handle(node, m, s, tag, b - 0.140 if front else 0.899)


def skirts(skirt, m, s, name):
  table = [
    (-0.903, 0.865, 0.246),
    (-0.863, 0.882, 0.264),
    (-0.788, 0.871, 0.255),
    (-0.651, 0.86, 0.234),
    (0.56, 0.852, 0.227),
    (0.768, 0.862, 0.24),
    (0.878, 0.881, 0.279),
    (0.912, 0.863, 0.279),
  ]
  rows = []
  for z in steps(-0.903, 0.912, 54):
    x, h = at(z, table)
    rows.append(
      [
        (s * w, y, z)
        for w, y in [
          (0.733, 0.211),
          (0.760, 0.271),
          (0.806, 0.264),
          (0.812, 0.257),
          (x - 0.021, h - 0.013),
          (x - 0.005, h - 0.021),
          (x, h - 0.03),
          (x, 0.177),
          (x - 0.003, 0.168),
          (x - 0.02, 0.160),
          (0.791, 0.156),
          (0.697, 0.17),
          (0.695, 0.2),
        ]
      ]
    )
  section('Sill' + name, rows, m['coat'], skirt, soft=True)
  rail(
    'Pinch' + name,
    [(s * (at(z, table)[0] - 0.002), 0.172, z) for z in steps(-0.885, 0.908, 38)],
    0.003,
    m['dark'],
    skirt,
  )
  section(
    'SillFlute' + name,
    [
      [
        (s * (at(z, table)[0] + v), h, z)
        for v, h in [(-0.005, 0.173), (0.0005, 0.175), (0.002, k - 0.003), (0.0005, k), (-0.005, k)]
      ]
      for z, k in [
        (-0.683, 0.177),
        (-0.596, 0.199),
        (-0.533, 0.204),
        (0.536, 0.201),
        (0.642, 0.195),
        (0.696, 0.177),
      ]
    ],
    m['coat'],
    skirt,
    soft=True,
  )


def pressings(waist, doors, m):
  skirt = mount('Skirts', parent=waist)
  for side, s in SIDES:
    root = mount('FarSide' if s > 0 else 'NearSide', parent=waist)
    wheelhouse(root, m, s, side, True)
    wheelhouse(root, m, s, side, False)
    for i, (a, b, base) in enumerate(
      ((-1.951, -1.655, 0.224), (-0.855, -0.812, 0.224), (1.68, 2.027, 0.224))
    ):
      flank('Corner' + side + str(i), s, steps(a, b, 21), base, m['coat'], root)
    door(doors[side], m, s, side, True)
    door(root, m, s, side, False)
    skirts(skirt, m, s, side)
    # Turn repeater. The frontmost nominal datum is the chin.
    for j, (depth, w, h, mat) in enumerate(
      ((0.004, 0.043, 0.018, 'gasket'), (0.009, 0.038, 0.015, 'signal'))
    ):
      shape = [
        on_side(s, 0.69 + h * cos(t), -0.96 + w * sin(t), depth) for t in steps(0, 2 * pi, 32)[:-1]
      ]
      panel('Repeater' + side + str(j), shape, (-s * 0.005, 0, 0), m[mat], root, 0.0015)
    if s == 1:
      path = [on_side(s, 0.851 + y, 1.463 + z, 0.0008) for z, y in ring(0.089, 0.078, 0.026, 9)]
      rail('FuelDoor', path + path[:1], 0.002, m['gasket'], root)
