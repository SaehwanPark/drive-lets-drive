"""Pushrods and transverse spring packs under the two detachable covers."""

from math import cos, sin, tau

from flugplatz.form import billet, pair, path
from galgenkopf.drive import can
from meuspath.form import molded, run, seam


def suspension(p, m):
  for fore, z in ((True, -1440), (False, 1500)):
    axle = 'F' if fore else 'R'
    lower = 164 if fore else 154
    upper = 441 if fore else 401
    for i, h in enumerate((lower, upper)):
      seam('Bridge' + axle + str(i), [(-391, h, z), (391, h, z)], 19, m['tray'], p)
    for s, k in pair():
      a = axle + k
      # The moving knuckle carries the outboard half of the CV. Keep
      # the inboard boots behind the wheel's swept steering envelope.
      seam('Shaft' + a, [(s * 204, 312, z), (s * 384, 332, z), (s * 676, 355, z)], 15, m['lip'], p)
      for i, w in enumerate((323, 566)):
        can(
          'Bellows' + a + str(i),
          (s * w, 330 + i * 18, z),
          [
            (d, r)
            for d, r in (
              (-39, 9),
              (-39, 23),
              (-36, 29),
              (-29, 22),
              (-24, 32),
              (-19, 23),
              (-12, 34),
              (-4, 27),
              (6, 37),
              (14, 28),
              (23, 36),
              (30, 25),
              (30, 9),
            )
          ],
          m['seal'],
          p,
          0,
        )
      for j, h in enumerate((lower, upper)):
        y = 271 if j == 0 else 419
        for i, d in enumerate((-1, 1)):
          seam(
            'Clevis' + a + str(j) + str(i),
            [
              (s * 321, h, z + d * 177),
              (s * 423, h + 8, z + d * 159),
              (s * 507, y, z + d * 70),
              (s * 658, y, z + d * 19),
            ],
            11.7,
            m['carbon'],
            p,
            9,
          )
          can(
            'Ball' + a + str(j) + str(i),
            (s * 664, y, z + 23 * d),
            [(-16, 3), (-14, 15), (15, 15), (16, 3)],
            m['nut'],
            p,
            1,
          )
      seam(
        'ToeLink' + a,
        [(s * 263, 351, z - 146), (s * 493, 331, z - 82), (s * 648, 336, z - 41)],
        7.8,
        m['mg'],
        p,
      )
      anchor = upper + 26
      seam(
        'Pushrod' + a,
        [(s * 645, 266, z + 27), (s * 428, 375, z + 65), (s * 280, anchor, z + 87)],
        12,
        m['carbon'],
        p,
      )
      molded(
        'Rocker' + a,
        [
          [
            (s * x, h, z + dz)
            for x, h in ((212, anchor - 3), (226, anchor + 28), (293, anchor), (277, anchor - 24))
          ]
          for dz in (67, 99)
        ],
        m['clamp'],
        p,
        4,
      )
      seam('Damper' + a, [(s * 42, anchor, z + 85), (s * 251, anchor, z + 85)], 12, m['lip'], p)
      can(
        'ShockBody' + a,
        (s * 125, anchor, z + 85),
        [(-77, 9), (-77, 23), (-67, 25), (68, 25), (74, 21), (74, 8)],
        m['blue'],
        p,
        0,
      )
      for j in range(2):
        can(
          'Collar' + a + str(j),
          (s * (61 + j * 133), anchor, z + 85),
          [(-6, 20), (-6, 36), (5, 36), (5, 20)],
          m['gold'],
          p,
          0,
        )
      seam(
        'Spring' + a,
        [
          (s * (67 + t * 3.29), anchor + 31 * cos(t), z + 85 + 31 * sin(t))
          for t in run(0, tau * 5.9, 109)
        ],
        5.16,
        m['crayon'],
        p,
        7,
      )
      seam(
        'ReservoirHose' + a,
        path(
          [
            (s * 75, anchor - 13, z + 60),
            (s * 120, anchor + 14, z + 40),
            (s * 315, anchor - 12, z + 17),
            (s * 325, anchor - 40, z + 26),
          ]
        ),
        4.51,
        m['dark'],
        p,
        6,
      )
      billet(
        'FrontBulk' + a,
        (s * 341, (lower + upper) * 0.5, z),
        (42, upper - lower, 288),
        m['tray'],
        p,
        6,
      )
  # Lockable longitudinal pitch links lead forward from the rear rockers.
  for s, k in pair():
    seam('PitchLink' + k, [(s * 360, 303, z) for z in (-1240, -985, 690, 1215)], 13, m['mg'], p)
    can(
      'PitchValve' + k,
      (s * 360, 303, 661),
      [(-108, 7), (-108, 19), (91, 19), (101, 23), (109, 16), (109, 8)],
      m['lip'],
      p,
    )
