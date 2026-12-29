"""Three faceted emitters in each smoked lens, separate signal and reverse."""

from flugplatz.form import pair
from kit import material, mesh
from meuspath.form import centre, curve, run, seam, skin, tint, xyz

from .transom import rear


def lamp(s, u, v, d):
  # Both ends are clipped, with a broad diagonal at the inboard corner.
  x1 = 343 + 146 * (1 - v) ** 1.31
  x2 = 834 - 12 * v * v - 8 * (1 - v) ** 2
  x = x1 + (x2 - x1) * u
  lo, hi = curve(
    [
      (0, 526, 622),
      (0.132, 510, 627),
      (0.415, 514, 632),
      (0.74, 528, 636),
      (0.951, 555, 625),
      (1, 573, 606),
    ],
    u,
  )
  y = lo + v * (hi - lo)
  return s * x, y, rear(x, y) + d + 3.85 * (1 - u) * u


def diamonds(s, k, par, m):
  vertices = []
  faces = []
  for n, (a, b) in enumerate([(0.092, 0.347), (0.382, 0.65), (0.689, 0.928)]):
    # Narrow metallised divider and a red reflecting floor between pixels.
    us = run(0, 1, 19)

    def piece(p, q, d, a=a, b=b):
      x = a + (b - a) * p
      h = 0.27 - 0.044 * x
      v = 0.35 + 0.106 * x + 0.069 * p + q * h
      return lamp(s, x + 0.045 * q, v, d)

    skin(
      'Jewel' + k + str(n),
      [[piece(p, q, -8.1) for p in us] for q in run(-0.071, 1.089, 3)],
      m['prism'],
      par,
      flip=s < 0,
    )
    seam('TailFlute' + k + str(n), [piece(p, -0.136, -6.9) for p in us], 2, m['mg'], par)
    for row in range(3):
      for col in range(12 - row % 2):
        u = (col + 0.5 + 0.5 * (row % 2)) / 12
        v = (row + 0.5) / 3
        i = len(vertices)
        pts = [
          (u - 0.053, v, -6.3),
          (u, v - 0.205, -6.3),
          (u + 0.053, v, -6.3),
          (u, v + 0.205, -6.3),
          (u, v, -3.7),
        ]
        vertices.extend(xyz(piece(*p)) for p in pts)
        for j in range(4):
          tri = [i + j, i + (j + 1) % 4, i + 4]
          faces.append(tri if s > 0 else tri[::-1])
  # One stop node per side gives the night solver one scattering source.
  centre(mesh('Brake_' + k, vertices, faces, m['stop'], par))


def lamps(par, m):
  m.update(
    prism=material('RedCrystal', 0x831D13, 0.197, 0.439),
    greyLens=tint(material('LampSmoke', 0x475563, 0.121, 0.289), 0.172),
  )
  for s, k in pair():
    xs = run(0, 1, 36)
    ys = run(0, 1, 12)
    edge = (
      [(u, 0) for u in xs[:-1]]
      + [(1, v) for v in ys[:-1]]
      + [(u, 1) for u in reversed(xs[1:])]
      + [(0, v) for v in reversed(ys[1:])]
    )
    for i, (d, mat) in enumerate([(-14, 'wax'), (1.94, 'greyLens')]):
      skin(
        'TailLight' + k + str(i),
        [[lamp(s, u, v, d) for u in xs] for v in ys],
        m[mat],
        par,
        flip=s < 0,
      )
    skin(
      'RearLensSeat' + k,
      [[lamp(s, u, v, d) for u, v in edge] for d in [1, 0, -4, -18, -28]],
      m['under'],
      par,
      wrap=True,
      both=True,
    )
    seam('LensReveal' + k, [lamp(s, u, v, 1.7) for u, v in [*edge, edge[0]]], 3.14, m['tray'], par)
    diamonds(s, k, par, m)
    for name, a, b, v, r, color in [
      ('Signal_R', 0.604, 0.894, 0.831, 4.42, 'signal'),
      ('Reverse_', 0.1, 0.398, 0.187, 3.24, 'reverse'),
      ('RoofRed', 0.109, 0.556, 0.857, 3.79, 'prism'),
    ]:
      centre(seam(name + k, [lamp(s, u, v, -6.8) for u in run(a, b, 16)], r, m[color], par))
