"""Continuous shoulder highlights, folded returns and a cut louvre bed."""

from flugplatz.form import pair
from meuspath.form import run, seam, skin

from .section import ARCHES, CUT, END, TIP, centre, crown, shoulders, station, steps


def wheelhouses(s, k, zs, front, rear, m):
  for i, (z, r, base, _) in enumerate(ARCHES):
    a, b = z - r, z + r
    par = rear if i else front
    tag = ('R' if i else 'F') + k
    section = [shoulders(s, t) for t in zs if a <= t <= b]
    border = [row[-1] for row in section]
    skin(
      'Opening' + tag,
      [
        [(x - s * d, y - e, v) for d, e in [(0, 0), (0.8, 3), (4.9, 5.3), (12.3, 6), (20, 6.4)]]
        for x, y, v in border
      ],
      m['tray'],
      par,
      both=True,
    )
    seam('ArchCord' + tag, [(x - s * 16, y - 5.6, v) for x, y, v in border], 1.98, m['under'], par)
    for j, (t, sign) in enumerate([(a, -1), (b, 1)]):
      x = station(t)[0]
      skin(
        'StopEnd' + tag + str(j),
        [
          [(s * (x + w + o), h, t + sign * shift) for o in (0, -9, -28, -64, -154, -263, -377)]
          for h, w, shift in [(base, 0, 0), (260, 1, 0), (201, 0, 1), (155, -4, 0), (77, -9, -16)]
        ],
        m['under'],
        par,
        both=True,
      )
    # Air exits through the forward cut. The inboard wall, which clears
    # the wheel at full lock, keeps the footwell out of sight.
    wall = 469 if i == 0 else 625
    skin(
      'TubWall' + tag,
      [
        [(s * wall, y, t) for y in (85, 264, 372, station(t)[2] - (36 if i else 129))]
        for t in zs
        if a <= t <= b
      ],
      m['under'],
      par,
      both=True,
    )
    skin(
      'TubCap' + tag,
      [
        [
          (s * wall, station(t)[2] - (36 if i else 129), t),
          (s * (646 if i else 529), station(t)[2] - (30 if i else 82), t),
          (s * (676 if i else station(t)[1]), station(t)[2] - (23 if i else 12), t),
        ]
        for t in zs
        if a <= t <= b
      ],
      m['under'],
      par,
      both=True,
    )
    for j, (lo, hi) in enumerate([(a, b)] if i else [(a, CUT[0]), (CUT[1], b)]):
      skin(
        'Return' + tag + str(j),
        [[(x, y - 7, v) for x, y, v in row[1:-1]] for row in section if lo <= row[-1][2] <= hi],
        m['under'],
        par,
        both=True,
      )


def exterior(front, rear, m):
  zs = steps(-1980, -1684, -1268, -1068, -1020, -830, -481, 515, 743, 969, 1584, 1964, 2088)
  for s, k in pair():
    for i, (a, b, lo, hi, par) in enumerate(
      [
        (TIP, CUT[0], 0, 16, front),
        (CUT[0], CUT[1], 0, 4, front),
        (CUT[0], CUT[1], 9, 16, front),
        (CUT[1], -908, 0, 16, front),
        (-908, END, 0, 16, rear),
      ]
    ):
      skin(
        'Shoulder' + k + str(i),
        [shoulders(s, z)[lo:hi] for z in zs if a <= z <= b],
        m['coat'],
        par,
        flip=s > 0,
      )
    wheelhouses(s, k, zs, front, rear, m)
    # The bridge across the nose and the upturned ledge below the wing
    # share a boundary with the shoulders. Reserve the two exhaust beds.
    for j, (lo, hi, par) in enumerate([(TIP, -1840, front), (2020, END, rear)]):
      skin(
        'Bridge' + k + str(j),
        [[centre(s, z, t) for t in run(0, 1, 16)] for z in zs if lo <= z <= hi],
        m['coat'],
        par,
        flip=s > 0,
      )
    skin(
      'Roof' + k,
      [[crown(s, z, t) for t in run(0, 1, 22)] for z in sorted({*run(-326, 969, 48), 35})],
      m['coat'],
      rear,
      flip=s > 0,
    )
