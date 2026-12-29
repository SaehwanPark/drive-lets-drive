"""The bonnet and hatch are separate continuations of the shoulder crease."""

from kit import rail, sheet
from profiles import mix, samples, smooth, stations

from .shoulders import FORE, HIGH, TAIL, point
from .tooling import face

COWL = -0.744
END = 1.715
RIM = 0.9
# Roof rail, rise over rail and longitudinal bow of the middle of the glass.
spine = stations(
  [
    (COWL, 0.9, 0.038, -0.136),
    (-0.612, 0.966, 0.04, -0.127),
    (-0.275, 1.149, 0.044, -0.103),
    (-0.095, 1.215, 0.044, -0.065),
    (0.008, 1.239, 0.036, -0.045),
    (0.162, 1.25, 0.034, -0.019),
    (0.288, 1.25294943181818, 0.034, 0),
    (0.48, 1.244, 0.033, 0.016),
    (0.639, 1.22, 0.031, 0.028),
    (0.85, 1.17, 0.027, 0.047),
    (1.106, 1.102, 0.024, 0.067),
    (1.42, 1.019, 0.026, 0.071),
    (1.647, 0.961, 0.026, 0.059),
    (END, 0.948, 0.022, 0.055),
  ]
)


def belt(s, z):
  x, h, _ = point(s, z, RIM)
  t = smooth((z - COWL) / 0.126) * smooth((END - z) / 0.237)
  return x - s * t * (0.021 + 0.034 * smooth((z - 0.782) / 0.565)), h + 0.007 * t, z


def side(s, z, t, inner=0):
  x, h, _ = belt(s, z)
  top = spine(z)[0]
  lift = (top - h) * t
  return x - s * (0.186 * lift + 1.274 * lift * lift + inner), h + lift, z


def surface(u, z, inside=0):
  h, rise, dz = spine(z)
  x = side(1, z, 1)[0]
  return x * u, h + rise * (1 - abs(u) ** 3.59) - inside, z + dz * (1 - u * u)


def deck(front, u, t):
  a, b = (FORE, COWL) if front else (TAIL, END)
  z = mix(a, b, t)
  w, h, _ = point(1, z, HIGH)
  low = face(front, u, HIGH)
  high = surface(u, b)
  y = h + (low[1] - point(1, a, HIGH)[1]) * (1 - t) + (high[1] - point(1, b, HIGH)[1]) * t
  crown = 1 - u * u
  bulge = t * (1 - t) * 4
  if front:
    ridge = 0.022 * smooth((abs(u) - 0.505) / 0.238) * smooth((0.975 - abs(u)) / 0.27)
    y += (0.023 * crown + ridge + 0.067 * crown * (1 - t) ** 5) * bulge
  else:
    y += (
      0.017 * crown - 0.016 * smooth((abs(u) - 0.735) / 0.168) * smooth((1 - abs(u)) / 0.079)
    ) * bulge
  return w * u, y, mix(low[2], high[2], t)


def top(frame, m):
  for front, label in [(True, 'Hood'), (False, 'Stern')]:
    seq = samples(0, 1, 46 if front else 24)
    sheet(
      label,
      [[deck(front, u, t) for u in samples(-1, 1, 108)] for t in seq],
      m['coat'],
      frame,
      flip=front,
    )
    for s, key in [(-1, 'L'), (1, 'R')]:
      rail(
        label + 'Shut' + key,
        [
          (x, y + 0.0013, z)
          for t in seq
          for x, y, z in [
            deck(front, s * (mix(0.818, 0.957, smooth(t)) if front else mix(0.935, 0.859, t)), t)
          ]
        ],
        0.00271,
        m['gasket'],
        frame,
      )
  # Leading edge across the nose and a slender shut line above the bumper.
  rail(
    'BonnetEdge',
    [deck(True, u, 0.013) for u in samples(-0.818, 0.818, 72)],
    0.0022,
    m['seal'],
    frame,
  )
  rail(
    'FrontFold',
    [face(True, u, 0.519) for u in samples(-0.992, 0.992, 96)],
    0.00166,
    m['temper'],
    frame,
  )
  rail(
    'TailReturn',
    [face(False, u, 0.687) for u in samples(-0.259, 0.259, 19)],
    0.0024,
    m['gasket'],
    frame,
  )
  for sideKey, s in [('L', -1), ('R', 1)]:
    rail(
      'ApronShut' + sideKey,
      [face(False, s * u, 0.685) for u in samples(0.938, 0.999, 16)],
      0.00189,
      m['gasket'],
      frame,
    )


def glass(name, frame, trim, m, a, b, front):
  # A border printed under the glass. Only the painted surround is thick.
  columns = samples(-1, 1, 64)

  def edge(z):
    return 0.97 - 0.025 * (1 - smooth((z - a) / 0.095)) - 0.028 * smooth(1 - (b - z) / 0.116)

  rows = samples(a, b, 41)
  sheet(
    name,
    [[surface(u * edge(z), z) for u in columns] for z in rows],
    m['wind' if front else 'film'],
    frame,
    flip=True,
  )
  for s, key in [(-1, 'L'), (1, 'R')]:
    for j, (l, h, mat) in enumerate([(0, 0.031, 'gasket'), (0.031, 1, 'coat')]):
      pos = [[surface(s * mix(edge(z), 1, mix(l, h, k)), z) for k in [0, 0.5, 1]] for z in rows]
      sheet(f'{name}Post{j}' + key, pos, m[mat], frame, flip=s > 0)
    rail(name + 'Seal' + key, [surface(s * edge(z), z) for z in rows], 0.005, m['gasket'], frame)
    rail(
      name + 'Reveal' + key,
      [surface(s * (edge(z) - 0.012), z, 0.005) for z in rows],
      0.012,
      m['black'],
      trim,
    )
  for k, z in enumerate((a, b)):
    rail(name + 'Strip' + str(k), [surface(u, z) for u in columns], 0.006, m['seal'], frame)


def cap(frame, trim, m):
  top(frame, m)
  glass('Windshield', frame, trim, m, COWL, -0.062, True)
  glass('HatchLight', frame, trim, m, 0.641, END, False)
  spans = sorted(set(samples(-0.062, 0.641, 32) + [0.288]))
  sheet(
    'Roof',
    [[surface(u, z) for u in samples(-1, 1, 60)] for z in spans],
    m['coat'],
    frame,
    flip=True,
  )
  sheet(
    'RoofFelt',
    [[surface(u, z, 0.008) for u in samples(-1, 1, 40)] for z in spans],
    m['piping'],
    trim,
  )
  for key, s in [('L', -1), ('R', 1)]:
    rail('Gutter' + key, [surface(s * 0.953, z) for z in spans], 0.0023, m['seal'], frame)
