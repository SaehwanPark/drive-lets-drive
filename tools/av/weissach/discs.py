"""C table 5, B233 and B235. The opposed calipers stay on the carrier."""

from math import cos, sin, tau

from kit import block, lathe, mesh

from .drill import lattice


def brakes(spin, carrier, m, side, id):
  front = id[0] == 'F'
  radius, width, bell = (0.161, 0.032, 0.091) if front else (0.1495, 0.024, 0.089)
  # Align both disc faces with the hat. The front vanes are longer.
  center = -0.001 if front else -0.0135
  left, right = center - width / 2, center + width / 2
  for k, (x, back) in enumerate(((right, right - 0.0064), (left + 0.0064, left))):
    for row in range(3):
      a = bell + (radius - bell) * row / 3
      b = bell + (radius - bell) * (row + 1) / 3
      bore = (a + b) * 0.5
      lattice(
        f'Drill{k}{row}' + id,
        spin,
        m['disc'],
        side,
        22,
        a,
        b,
        side * (row * 0.043 + 0.01),
        lambda t, r=bore: (r + 0.0022 * cos(t), 0.0022 * sin(t)),
        lambda r, p=x: p,
        back,
        divisions=3,
      )
  # In the vent, the bores are kept dark by the two iron faces and
  # the fins, including when the wheel is inspected in isolation.
  tunnels, walls = [], []
  for row in range(3):
    r = bell + (radius - bell) * (row + 0.5) / 3
    for n in range(22):
      a = n * tau / 22 + side * (row * 0.043 + 0.01)
      i = len(tunnels)
      for z in (left + 0.00036, right - 0.00036):
        for k in range(12):
          t = tau * (k / 12 - 0.125)
          u, v = r + 0.00211 * cos(t), 0.00211 * sin(t)
          tunnels.append((side * z, u * cos(a) - v * sin(a), u * sin(a) + v * cos(a)))
      for k in range(12):
        j = (k + 1) % 12
        q = (i + k, i + k + 12, i + j + 12, i + j)
        walls.append(q if side > 0 else q[::-1])
  mesh('BoreShade' + id, tunnels, walls, m['port'], spin, smooth=True)
  points, loops = [], []
  for i in range(44):
    ang = tau * i / 44
    j = len(points)
    for p in (left + 0.005, right - 0.005):
      for u in range(5):
        r = bell + 0.001 + (radius - bell - 0.003) * u / 4
        t = ang + side * 0.136 * (u / 4) ** 1.63
        for sign in (-1, 1):
          a = t + sign * 0.0017 / r
          points.append((side * p, r * cos(a), r * sin(a)))
    for q in range(4):
      t = j + 2 * q
      for f in ((0, 2, 3, 1), (10, 11, 13, 12), (0, 10, 12, 2), (1, 3, 13, 11)):
        loops.append(tuple(t + a for a in f))
    loops.extend([(j, j + 1, j + 11, j + 10), (j + 8, j + 18, j + 19, j + 9)])
  mesh('AirVanes' + id, points, loops, m['rotor'], spin, closed=True)

  def turn(name, section, tint):
    lathe(name + id, [(side * x, r) for x, r in section], m[tint], spin, steps=88)

  turn(
    'Bell',
    [
      (left, 0.076),
      (left, 0.0911),
      (right, 0.0911),
      (right, 0.084),
      (0.028, 0.082),
      (0.036, 0.076),
      (0.036, 0.03),
      (0.017, 0.03),
      (0.017, 0.071),
    ],
    'rotor',
  )
  turn(
    'Axle',
    [
      (left - 0.029, 0.022),
      (left - 0.025, 0.029),
      (0.018, 0.032),
      (0.021, 0.028),
      (0.023, 0.0001),
      (left - 0.032, 0.0001),
    ],
    'oxide',
  )
  turn(
    'Bearing',
    [(0.028, 0.035), (0.029, 0.041), (0.05, 0.043), (0.059, 0.037), (0.055, 0.031), (0.032, 0.031)],
    'oxide',
  )
  turn(
    'OuterEdge',
    [
      (right - 0.0018, radius - 0.003),
      (right - 0.0017, radius + 0.0001),
      (right + 0.0004, radius + 0.0001),
      (right + 0.0004, radius - 0.003),
    ],
    'oxide',
  )
  # The front clamp leads the axle on B233. The rear trails it on B235.
  x = side * center
  angle = 0.417 if front else -0.079
  pose = (angle, 0, 0)

  def pad(name, offset, dy, z, dims, tint, bevel):
    z *= -1 if front else 1
    block(
      name + id,
      (x + side * offset, dy * cos(angle) - z * sin(angle), z * cos(angle) + dy * sin(angle)),
      dims,
      m[tint],
      carrier,
      bevel,
      pose,
    )

  length = 0.138 if front else 0.121
  for k, sign in enumerate((-1, 1)):
    pad(
      'PistonBlock' + str(k),
      sign * (width / 2 + 0.016),
      -0.009,
      radius - 0.029,
      (0.027, length, 0.064),
      'lug',
      0.0134,
    )
  pad('Bridge', 0, -0.01, radius + 0.009, (width + 0.043, length - 0.039, 0.014), 'lug', 0.006)
  for i in range(2):
    y = (-0.038 if i == 0 else 0.038) - 0.009
    pad('Spine' + str(i), width / 2 + 0.027, y, radius - 0.026, (0.009, 0.048, 0.06), 'lug', 0.0044)
  for j in (-1, 1):
    pad(
      'PadEar' + ('Up' if j > 0 else 'Down'),
      0,
      j * length * 0.482 - 0.009,
      radius - 0.04,
      (width + 0.021, 0.023, 0.034),
      'lug',
      0.011,
    )
  for i, offset in enumerate((-0.024, 0.024)):
    pad(
      'Flute' + str(i),
      width / 2 + 0.0302,
      -0.009 + offset,
      radius - 0.031,
      (0.003, 0.008, 0.058),
      'trim',
      0.001,
    )
  pad(
    'CaliperInlay',
    width / 2 + 0.0311,
    -0.009,
    radius - 0.026,
    (0.0016, 0.039, 0.008),
    'oxide',
    0.0006,
  )
