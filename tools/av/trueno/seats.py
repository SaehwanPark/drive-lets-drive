"""Claret cord and black vinyl. Separate bolsters, cloth inserts and head restraints."""

from math import cos, pi, sin

from kit import block, lathe, material, mesh, mount, rail, sheet

from .sections import SIDES, curve, loop, outline, point, section, softened, steps


def surround(key, parent, rows, mat):
  sheet(key, rows, mat, parent, wrap=True)
  for j, ring in enumerate((rows[0], rows[-1])):
    mesh(key + 'End' + str(j), ring, [tuple(range(len(ring)))], mat, parent)


def restraint(code, m, frame):
  # The open handhold goes all the way through the upper pad.
  rest = mount('Rest' + code, (0, 1.016, 0.362), frame)
  rest.rotation_euler[0] = 0.172
  for s, side in SIDES:
    block(
      'PostRest' + code + side,
      (0.103 * s, -0.033, 0.015),
      (0.011, 0.128, 0.013),
      m['raw'],
      rest,
      0.003,
    )

  def shape(w, l, u, d):
    return softened([(-w, l), (w, l), (w * 0.895, u), (-w * 0.895, u)], d, 8)

  outer = shape(0.161, -0.027, 0.2, 0.049)
  inner = shape(0.095, 0.065, 0.143, 0.022)
  rows = []
  for z, t in [
    (0.053, 0.23),
    (0.042, 0.065),
    (0.02, 0),
    (-0.026, 0),
    (-0.046, 0.083),
    (-0.057, 0.33),
    (-0.057, 0.72),
    (-0.049, 0.92),
    (-0.034, 1),
    (0.021, 1),
    (0.043, 0.867),
    (0.053, 0.66),
    (0.053, 0.23),
  ]:
    row = []
    for a, b in zip(outer, inner):
      x, y = point(a, b, t)
      row.append((x, y, z + 0.009 * (x / 0.161) ** 2))
    rows.append(row)
  sheet('OpenRest' + code, rows, m['hideWine'], rest, wrap=True)
  loop('RestPiping' + code, rows[2], 0.0016, m['foam'], rest)
  loop('RestInner' + code, rows[7], 0.0019, m['boot'], rest)
  for s, side in SIDES:
    for i in range(4):
      block(
        'PadRib' + code + side + str(i),
        (s * 0.141, 0.009 + i * 0.0086, -0.004),
        (0.029, 0.0038, 0.081),
        m['foam'],
        rest,
        0.0015,
        (0, 0, s * 0.097),
      )


def front(code, s, m, parent):
  base = mount('Seat' + code, (s * 0.329, 0, 0.035), parent)
  for k, t in SIDES:
    block(
      'Slider' + code + t, (k * 0.14, 0.283, 0.01), (0.037, 0.094, 0.468), m['cover'], base, 0.012
    )
    block(
      'Runner' + code + t, (k * 0.14, 0.245, 0.023), (0.046, 0.028, 0.536), m['iron'], base, 0.009
    )
  block('Pan' + code, (0, 0.337, 0.014), (0.419, 0.099, 0.463), m['boot'], base, 0.036)
  block('SeatFront' + code, (0, 0.373, -0.159), (0.332, 0.083, 0.156), m['velour'], base, 0.027)
  block('Spring' + code, (0, 0.349, 0.042), (0.437, 0.082, 0.448), m['foam'], base, 0.042)
  rake = [
    (0.343, 0.213),
    (0.523, 0.224),
    (0.701, 0.285),
    (0.812, 0.307),
    (0.928, 0.34),
    (0.993, 0.372),
  ]

  def back(y):
    return section(y, rake)

  for k, t in SIDES:
    rows = []
    for y in steps(36, 0.394, 0.982):
      v = (y - 0.394) / 0.588
      w = 0.072 - 0.023 * curve((v - 0.67) * 3.1)
      a = 0.12 - 0.038 * curve((v - 0.58) * 2.21)
      edge = 0.169 - 0.034 * curve((v - 0.83) / 0.17)
      r = 0.23 + 0.77 * sin(pi * v) ** 0.353
      rows.append(
        [
          (k * (edge + w * cos(q) * r), y, back(y) + 0.011 + a * sin(q) * r)
          for q in steps(24, 0, 2 * pi)[:-1]
        ]
      )
    surround('SideRoll' + code + t, base, rows, m['velour'])
    rail('Welt' + code + t, [row[21] for row in rows], 0.0018, m['cord'], base, steps=6)
    rows = []
    for z in steps(26, -0.247, 0.21):
      r = 0.16 + 0.84 * sin(pi * (z + 0.247) / 0.457) ** 0.28
      rows.append(
        [
          (k * (0.176 + 0.055 * cos(a) * r), 0.421 - 0.1 * z + 0.068 * r * sin(a), z)
          for a in steps(24, 0, 2 * pi)[:-1]
        ]
      )
    surround('Squab' + code + t, base, rows, m['velour'])
    rail('SquabEdge' + code + t, [row[4] for row in rows], 0.0019, m['cord'], base, steps=6)
    lathe(
      'Hinge' + code + t,
      [(-0.015, 0.003), (-0.014, 0.036), (0.004, 0.038), (0.011, 0.034), (0.012, 0.003)],
      m['trim'],
      base,
      center=(k * 0.214, 0.407, 0.215),
      steps=26,
    )
  for j in range(7):
    x = 0.042 * (j - 3)
    key = code + str(j)
    rows = []
    for y in steps(35, 0.404, 0.925):
      rows.append(
        [
          (
            x + 0.021 * u,
            y,
            back(y) - 0.018 - 0.016 * (1 - u * u) - 0.019 * curve((y - 0.529) / 0.267),
          )
          for u in steps(8, -1, 1)
        ]
      )
    sheet('CordFlute' + key, rows, m['cord'], base)
    rail('Stitchback' + key, [r[1] for r in rows], 0.0011, m['velour'], base, steps=5)
    rows = []
    for v in steps(29):
      z = -0.231 + 0.477 * v
      h = 0.414 - 0.064 * v + 0.037 * curve(v / 0.15) + 0.013 * curve((v - 0.53) / 0.21)
      rows.append(
        [
          (x + 0.021 * u, h + 0.004 * (1 - u * u) - 0.045 * curve((0.11 - v) / 0.11), z)
          for u in steps(8, -1, 1)
        ]
      )
    sheet('Channel' + key, rows, m['cord'], base, flip=True)
    rail('LineSeat' + key, [r[1] for r in rows], 0.0009, m['velour'], base, steps=5)
  outline(
    'Backboard' + code,
    [
      (-0.147, h, z)
      for h, z in [
        (0.41, 0.194),
        (0.529, 0.219),
        (0.884, 0.297),
        (0.98, 0.313),
        (0.965, 0.404),
        (0.53, 0.313),
        (0.41, 0.312),
      ]
    ],
    (0.294, 0, 0),
    m['foam'],
    base,
    0.021,
  )
  block(
    'Nape' + code,
    (0, 0.953, 0.344),
    (0.288, 0.114, 0.128),
    m['hideWine'],
    base,
    0.033,
    (0.213, 0, 0),
  )
  for k in range(3):
    block(
      'Pleat' + code + str(k),
      (0, 0.916 + 0.011 * k, 0.288),
      (0.243, 0.003, 0.021),
      m['foam'],
      base,
      0.001,
    )
  restraint(code, m, base)
  block(
    'LatchFoot' + code,
    (-s * 0.232, 0.379, 0.139),
    (0.035, 0.122, 0.054),
    m['brow'],
    base,
    0.008,
    (0.112, 0, s * 0.176),
  )
  block(
    'Release' + code,
    (-s * 0.235, 0.438, 0.156),
    (0.024, 0.012, 0.042),
    m['danger'],
    base,
    0.004,
    (0.112, 0, s * 0.176),
  )


def seating(parent, m):
  m.update(
    cord=material('Weave', 0x844646, 0.928, 0.013, 0x160B09),
    hideWine=material('Bolster', 0x432928, 0.534, 0.051, 0x180E0C),
  )
  for key in ['hideWine', 'cord', 'velour']:
    m[key].use_backface_culling = False
  chairs = mount('Seating', parent=parent)
  block('RearShelf', (0, 0.795, 1.518), (1.31, 0.063, 0.757), m['liner'], chairs, 0.019)
  block('BackBox', (0, 0.552, 1.393), (0.996, 0.349, 0.786), m['foam'], chairs, 0.049)
  for s, side in SIDES:
    front(side, s, m, chairs)
    row = mount('Bench' + side, (s * 0.248, 0, 0), chairs)
    block(
      'BaseBench' + side,
      (0, 0.429, 0.879),
      (0.491, 0.155, 0.463),
      m['velour'],
      row,
      0.061,
      (-0.087, 0, 0),
    )
    block(
      'BackBench' + side,
      (0, 0.718, 1.147),
      (0.49, 0.498, 0.164),
      m['hideWine'],
      row,
      0.063,
      (0.308, 0, 0),
    )
    block(
      'LowerTrim' + side,
      (0, 0.55, 1.025),
      (0.489, 0.157, 0.102),
      m['foam'],
      row,
      0.029,
      (0.294, 0, 0),
    )
    for n in range(6):
      x = 0.074 * (n - 2.5)
      block(
        'Pleated' + side + str(n),
        (x, 0.731, 1.063),
        (0.074, 0.209, 0.074),
        m['brick'],
        row,
        0.016,
        (0.308, 0, 0),
      )
      rail(
        'StitchSeat' + side + str(n),
        [(x, 0.477, 1.022), (x, 0.494, 0.793), (x, 0.506, 0.718)],
        0.0018,
        m['foam'],
        row,
      )
    # Belt rests in its guide next to the small side window.
    rail(
      'Web' + side,
      [(s * 0.631, 1.139, 0.683), (s * 0.614, 0.902, 0.717), (s * 0.644, 0.281, 0.623)],
      0.011,
      m['brow'],
      chairs,
    )
    block(
      'AnchorBelt' + side,
      (s * 0.613, 1.136, 0.668),
      (0.061, 0.069, 0.056),
      m['trim'],
      chairs,
      0.015,
    )
