"""Outer fairings, rolled arch edges and shadow returns."""

from meuspath.form import run, seam, skin

from .form import pair
from .stations import ARCHES, outline, rail, spine, steps


def wings(front, rear, m):
  zs = list(steps([-940, -855, -756, -707, -520, 330, 435, 632, 785, 930]))
  for s, k in pair():
    # Divide by the same section at each change in material so the
    # highlight can be read right through the two arch crowns.
    for i, (start, end, mat, parent) in enumerate(
      [
        (-2300, -2130, 'coat', front),
        (-2130, -940, 'carbon', front),
        (-940, 435, 'coat', front),
        (435, 2160, 'carbon', rear),
      ]
    ):
      rows = [rail(s, z) for z in zs if start <= z <= end]
      if i == 1:
        skin('Peak' + k, [row[:6] for row in rows], m['coat'], parent, flip=s > 0, both=True)
        rows = [row[5:] for row in rows]
      skin('Arch' + k + str(i), rows, m[mat], parent, flip=s > 0, both=True)

    for i, (centre, r, y, _) in enumerate(ARCHES):
      par = front if i == 0 else rear
      tag = ('F' if i == 0 else 'R') + k
      a, b = centre - r, centre + r
      arch = [rail(s, z) for z in zs if a <= z <= b]
      skin(
        'Return' + tag,
        [
          [
            (x + dx * s, h + dy, z)
            for dx, dy in [(0, 0), (-0.7, -3), (-3, -5), (-8, -6), (-18, -7)]
          ]
          for x, h, z in (row[-1] for row in arch)
        ],
        m['graphite'],
        par,
        both=True,
      )
      seam(
        'Edge' + tag,
        [(x - 14 * s, h - 6, z) for x, h, z in (row[-1] for row in arch)],
        1.74,
        m['sock'],
        par,
      )
      # Real gap to the tyres with a dark carbon inner face. Keep the
      # sweep cavity open, including through the large steering angle.
      skin(
        'Vault' + tag,
        [[(x, h - 7.2, z) for x, h, z in row[:-1]] for row in arch],
        m['sock'],
        par,
        both=True,
      )
      wall = []
      for z in [z for z in zs if a <= z <= b]:
        x, h, wz = rail(s, z)[0]
        wall.append([(x, h, wz), (x, 259, wz), (x, 85, wz)])
      skin('Underwing' + tag, wall, m['floor'], par, both=True)
      for j, t in enumerate([a, b]):
        w = outline(t)[3]
        d = 1 if j == 0 else -1
        arch_end = [
          (s * (w - p), level, t + d * dz)
          for p, level, dz in [
            (0, y, 0),
            (0, 324, -4),
            (-1, 255, 0),
            (-0.5, 193, 7),
            (1, 139, 18),
            (6, 95, 24),
            (8, 80, 25),
          ]
        ]
        rim = rail(s, t)
        skin(
          'Gusset' + tag + str(j),
          [rim, [(x, y - 9, z) for x, _, z in rim]],
          m['sock'],
          par,
          both=True,
        )
        seam('Lip' + tag + str(j), arch_end, 3, m['graphite'], par)
        skin(
          'Bulkhead' + tag + str(j),
          [
            [(x, h, z), (s * (w - 37), h, z), (s * 755, h, z), (s * 570, h, z)]
            for x, h, z in arch_end
          ],
          m['sock'],
          par,
          both=True,
        )
    for label, a, b, mat, par in [
      ('N', -2300, -940, 'coat', front),
      ('R', 785, 2160, 'graphite', rear),
    ]:
      skin(
        'Deck' + label + k,
        [[spine(s, x, z) for x in run(0, 570, 22)] for z in zs if a <= z <= b],
        m[mat],
        par,
        flip=s > 0,
        both=True,
      )
