"""Ventilated C/SiC discs and fixed calipers. Brake bells turn with the wheels."""

from math import cos, pi, sin, tau

from kit import lathe, mesh
from meuspath.form import boxpath, molded, run, seam, xyz


def brake(axle, spin, side, s, front, j, m):
  radius, thickness = (205, 36) if front else (195, 32)
  h = thickness / 2

  def disk(name, profile, mat, steps=80):
    lathe(
      name + j, [(s * (axle + x) / 1000, y / 1000) for x, y in profile], m[mat], spin, steps=steps
    )

  disk(
    'Rotor',
    [
      (-h, 119),
      (-h, radius - 1),
      (-h + 1, radius),
      (-6, radius),
      (-5, radius - 8),
      (5, radius - 8),
      (6, radius),
      (h - 1, radius),
      (h, radius - 1),
      (h, 119),
    ],
    'carbon',
  )
  disk(
    'HubBell',
    [
      (-h, 113),
      (h - 3, 113),
      (h - 2, 122),
      (h + 1, 122),
      (h + 1, 108),
      (h + 16, 96),
      (h + 20, 63),
      (h + 17, 27),
      (-h, 28),
    ],
    'bell',
  )
  disk('VentZone', [(-5, radius - 9), (-5, radius - 6), (5, radius - 6), (5, radius - 9)], 'deep')
  disk('TurnedLip', [(h + 0.3, 116), (h + 0.3, 118), (h + 1.5, 118), (h + 1.5, 116)], 'cnc')
  pts, faces = [], []

  def at(x, r, a):
    return xyz((s * (axle + x), r * cos(a), r * sin(a)))

  for sector in range(19):
    # Short curved rows in the friction band. Recesses are shallow shaded cups.
    for col in range(2):
      for k in range(4 - col):
        r = 131 + ((radius - 143) / 3) * (k + col * 0.51)
        a = (sector + col * 0.48 + k * 0.047) * tau / 19
        i = len(pts)
        for x, size in [(h + 0.47, 2.82), (h + 0.11, 1.74)]:
          for q in range(8):
            angle = tau * q / 8
            pts.append(
              xyz((s * (axle + x), r * cos(a) + size * cos(angle), r * sin(a) + size * sin(angle)))
            )
        for q in range(8):
          r1 = (q + 1) % 8
          faces.append((i + q, i + r1, i + 8 + r1, i + 8 + q)[::s])
        faces.append(tuple(range(i + 8, i + 16))[::s])
  mesh('Drilling' + j, pts, faces, m['deep'], spin)
  pts, faces = [], []
  for i in range(44):
    a = i * tau / 44
    p = len(pts)
    for x, r in ((-6, radius - 7), (-6, radius - 0.85), (6, radius - 0.85), (6, radius - 7)):
      pts += [at(x, r, a + t) for t in (0, 0.043)]
    for u in range(4):
      k = 2 * u
      faces.append((p + k, p + k + 1, p + (k + 3) % 8, p + (k + 2) % 8))
    faces.extend([(p, p + 2, p + 4, p + 6), (p + 1, p + 3, p + 5, p + 7)])
  mesh('Ribs' + j, pts, faces, m['bell'], spin, closed=True)
  for i in range(10):
    a = tau * i / 10 + 0.09
    lathe(
      f'Rivet{j}_{i}',
      [(-0.005, 0.001), (-0.005, 0.007), (0.005, 0.007), (0.006, 0.004), (0.006, 0.001)],
      m['cnc'],
      spin,
      center=at(h + 3, 109, a),
      steps=10,
    )
  angle = pi / 2 + 0.1 if front else -pi / 2 + 0.042

  def sweep(name, x0, x1, r0, r1, span, mat, offset=0):
    rings = []
    for t in run(-1, 1, 18):
      a = angle + offset + span * t
      c = max(0, abs(t) - 0.72) * 3.1
      d, e, b, g = x0 + c * 5, x1 - c * 9, r0 + c * 7, r1 - c * 13
      if r1 - r0 < 24:
        rings.append(
          [
            (s * (axle + x), r * cos(a), r * sin(a))
            for x, r in boxpath((d + e) / 2, (r0 + r1) / 2, (e - d) / 2, (r1 - r0) / 2, 3)
          ]
        )
        continue
      rings.append(
        [
          (s * (axle + x), r * cos(a), r * sin(a))
          for x, r in (
            (d + 5, b),
            (e - 5, b),
            (e, b + 7),
            (e, g - 11),
            (e - 6, g - 2),
            (e - 9, g),
            (d + 5, g),
            (d, g - 11),
            (d, b + 6),
          )
        ]
      )
    molded(name + j, rings, m[mat], side)

  span = 0.556 if front else 0.474
  sweep('Calliper', h + 2, h + 36, 129, radius + 13, span, 'pad')
  sweep('PistonBank', -h - 35, -h - 3, 131, radius + 13, span, 'pad')
  for i, off in enumerate((-0.72, 0, 0.72)):
    sweep(
      'Crossover' + str(i),
      -h - 19,
      h + 26,
      radius + 4,
      radius + 15,
      span * 0.156,
      'pad',
      span * off,
    )
  for i in range(3 if front else 2):
    a = angle + (i - (1 if front else 0.5)) * 0.297
    lathe(
      f'Piston{j}{i}',
      [(-0.006, 0.004), (-0.006, 0.021), (0.003, 0.021), (0.006, 0.016), (0.006, 0.004)],
      m['pad'],
      side,
      center=at(h + 34, 158, a),
      steps=24,
    )
  seam(
    'Clip' + j,
    [
      (s * (axle + h + 37), 184 * cos(angle + t), 184 * sin(angle + t))
      for t in run(-0.23, 0.23, 12)
    ],
    2,
    m['bell'],
    side,
  )
