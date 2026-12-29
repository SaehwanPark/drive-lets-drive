"""Curved quarter lights with a fixed bridge behind the frameless doors."""

from kit import rail, sheet
from profiles import closed, oval, samples, stations

from .crown import COWL, END, belt, cap, side, surface
from .shoulders import HIGH, point

window = stations(
  [
    (-0.559, 0.08, 0.104),
    (-0.532, 0.074, 0.236),
    (-0.446, 0.066, 0.457),
    (-0.267, 0.046, 0.627),
    (-0.072, 0.039, 0.767),
    (0.096, 0.038, 0.862),
    (0.214, 0.038, 0.892),
    (0.475, 0.046, 0.903),
    (0.59, 0.044, 0.878),
    (0.645, 0.041, 0.85),
  ]
)
quarter = stations(
  [
    (0.739, 0.055, 0.851),
    (0.841, 0.068, 0.817),
    (0.968, 0.099, 0.756),
    (1.035, 0.14, 0.685),
    (1.087, 0.259, 0.502),
    (1.094, 0.352, 0.401),
  ]
)


def wing(key, s, frame, trim, door, m):
  for i, (start, end, node) in enumerate(
    [(COWL + 0.001, -0.574, frame), (-0.574, 0.689, door), (0.689, END - 0.001, frame)]
  ):
    zz = samples(start, end, 46)
    sheet(
      f'BeltTurn{i}' + key,
      [[point(s, z, HIGH) for z in zz], [belt(s, z) for z in zz]],
      m['coat'],
      node,
      flip=s > 0,
    )
  for i, (a, b) in enumerate([(COWL, -0.559), (0.645, 0.739), (1.094, END)]):
    zz = samples(a, b, 38)
    plane = [[side(s, z, t) for z in zz] for t in samples(0, 1, 14)]
    mat = 'gloss' if i == 1 else 'coat'
    sheet(f'Upright{i}' + key, plane, m[mat], frame, flip=s > 0)
    sheet(
      f'InsidePost{i}' + key,
      [[side(s, z, t, 0.019) for z in zz] for t in samples(0, 1, 12)],
      m['temper'],
      trim,
      flip=s < 0,
    )
  for j, (a, b, cut) in enumerate([(-0.559, 0.645, window), (0.739, 1.094, quarter)]):
    zz = samples(a, b, 62)
    pane = 'Fixed' if j else 'DoorGlass'
    panel = frame if j else door
    for i, mat in enumerate(['coat', 'film' if j else 'wind', 'coat']):
      lines = []
      for t in samples(0, 1, 10):
        row = []
        for z in zz:
          lo, hi = cut(z)
          bounds = [0, lo, hi, 1]
          q = bounds[i] * (1 - t) + bounds[i + 1] * t
          row.append(side(s, z, q))
        lines.append(row)
      sheet(f'{pane}{i}' + key, lines, m[mat], panel if i == 1 or i == 0 else frame, flip=s > 0)
      if i != 1:
        sheet(
          f'{pane}Lining{i}' + key,
          [[(x - s * 0.013, y, z) for x, y, z in row] for row in lines],
          m['dash'],
          trim if i == 2 else panel,
          flip=s < 0,
        )
    lo = [side(s, z, cut(z)[0]) for z in zz]
    hi = [side(s, z, cut(z)[1]) for z in zz]
    rail(pane + 'Runner' + key, lo, 0.007, m['seal'], panel)
    rail(pane + 'Upper' + key, hi, 0.009, m['gasket'], frame)
    rail(
      pane + 'Lining' + key,
      [(x - 0.006 * s, y - 0.002, z) for x, y, z in hi],
      0.0105,
      m['temper'],
      trim,
    )
    for k, t in [(0, 0), (1, -1)]:
      rail(pane + 'Riser' + key + str(k), [lo[t], hi[t]], 0.009, m['gasket'], frame)
  closed(
    'AFrame' + key,
    [
      [
        side(s, z, 0.97, 0.012),
        surface(s * 0.966, z, 0.023),
        surface(s * 0.942, z, 0.019),
        surface(s * 0.935, z, 0.007),
        surface(s * 0.979, z, 0.004),
      ]
      for z in samples(COWL, -0.062, 40)
    ],
    m['piping'],
    trim,
  )
  closed(
    'APlug' + key,
    [
      [(s * (x + w * u), y + 0.021 * v, z) for u, v in oval(26, 0.397)]
      for z, x, y, w in [
        (-0.759, 0.803, 0.875, 0.033),
        (-0.681, 0.787, 0.908, 0.039),
        (-0.597, 0.771, 0.93, 0.036),
        (-0.556, 0.776, 0.944, 0.021),
      ]
    ],
    m['temper'],
    trim,
  )
  rail(
    'TrimOverlap' + key,
    [side(s, z, 0.976, 0.021) for z in samples(COWL, -0.506, 23)],
    0.024,
    m['dash'],
    trim,
  )
  rail('PillarCap' + key, [side(s, z, 1) for z in samples(COWL, END, 116)], 0.005, m['coat'], frame)
  rail(
    'BPost' + key, [side(s, 0.692, t, 0.018) for t in samples(0, 1, 21)], 0.035, m['temper'], trim
  )


def build(frame, trim, doors, m):
  cap(frame, trim, m)
  for key, s in [('L', -1), ('R', 1)]:
    wing(key, s, frame, trim, doors[key], m)
