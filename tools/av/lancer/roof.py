"""The upper four-door pressing, separate window channels and bonded panes."""

from kit import block, mount, rail, sheet

from .section import SIDES, at, belt, mix, panel, steps


def glass_point(s, z, v, dx=0):
  h, w, _ = belt(z)
  # A rolled roof ditch is a different datum from the shoulder at the sill.
  top, cap = at(
    z,
    [
      (-0.932, 1.32, 0.561),
      (0.088, 1.364, 0.578),
      (0.38, 1.381, 0.594),
      (0.711, 1.378, 0.59),
      (0.904, 1.361, 0.569),
      (1.62, 1.34, 0.55),
    ],
  )
  crown = (0.46 if z < 0.14 else 0.36) * (1 - v) * max(0, (v - 0.7) / 0.3) ** 2
  return (s * (mix(w, cap, v) + 0.021 * 4 * v * (1 - v) + dx), mix(h, top, v + crown), z)


def boundary(v, rear):
  return (
    mix(1.62, 0.904, v) - 0.014 * 4 * v * (1 - v)
    if rear
    else mix(-0.932, 0.088, v) - 0.012 * 4 * v * (1 - v)
  )


def windshield(u, v, rear=False):
  z = boundary(v, rear)
  w, h, _ = glass_point(1, z, v)
  curve = 1 - u * u
  dz = mix(0.081, 0.041, v) if rear else mix(-0.062, -0.052, v)
  return w * u, h + curve * mix(0.017, 0.032 if rear else 0.035, v), z + curve * dz


def screen(waist, m, back):
  name = 'RearScreen' if back else 'Screen'
  root = mount(name, parent=waist)

  def f(u, v):
    return windshield(u, v, back)

  us = steps(-1, 1, 38)
  sheet(
    'Bond' + name, [[f(u, v) for u in us] for v in steps(0, 1, 17)], m['glass'], root, flip=not back
  )
  for n, t in enumerate((0, 1)):
    rail('Glint' + name + str(n), [f(u, t) for u in us], 0.0091, m['dark'], root, steps=7)
  for i, s in SIDES:
    rail('Border' + name + i, [f(s, v) for v in steps(0, 1, 24)], 0.013, m['seal'], root)
    sheet(
      'Frit' + name + i,
      [[f(s * u, v) for u in (1, 0.962)] for v in steps(0, 1, 21)],
      m['gasket'],
      root,
      flip=(s < 0) == back,
    )
  if back:
    for j, v in enumerate(steps(0.158, 0.826, 10)):
      rail(
        'Heater' + str(j),
        [f(u, v) for u in steps(-0.954, 0.954, 22)],
        0.00051,
        m['thread'],
        root,
        steps=5,
      )
  for k, (pivot, tip, blade) in enumerate(
    [(-0.06, 0.758, 0.692)] if back else [(-0.28, -0.837, 0.682), (0.719, -0.071, 0.837)]
  ):

    def point(x, t, extra):
      a, b, c = f(x, t)
      return a, b + extra, c + (0.006 if back else -0.006)

    base = point(pivot, 0.025, 0.009)
    block('Pin' + name + str(k), base, (0.042, 0.033, 0.036), m['trim'], root, 0.011)
    joint = point(mix(pivot, tip, 0.61), 0.078, 0.025)
    rail('Arm' + name + str(k), [base, point(pivot, 0.04, 0.032), joint], 0.007, m['trim'], root)
    path = [
      point(mix(pivot, tip, 0.61) + x, 0.078 + 0.012 * x, 0.012)
      for x in steps(-blade * 0.5, blade * 0.5, 14)
    ]
    rail('Wipe' + name + str(k), path, 0.008, m['seal'], root, steps=7)


def crown(waist, trim, m):
  top = mount('CabTop', parent=waist)

  def row(t, dy):
    z = mix(0.088, 0.904, t)
    x, h, _ = glass_point(1, z, 1)
    dz = mix(-0.052, 0.041, t)
    high = at(t, [(0, 1.399), (0.139, 1.411), (0.49, 1.415), (0.722, 1.411), (1, 1.393)])[0]
    return [(x * u, mix(h, high, 1 - u * u) + dy, z + dz * (1 - u * u)) for u in steps(-1, 1, 36)]

  sheet('Roof', [row(t, 0) for t in steps(0, 1, 24)], m['coat'], top, flip=True)
  sheet('Ceiling', [row(t, -0.012) for t in steps(0, 1, 24)], m['cloth'], trim)
  for side, s in SIDES:
    path = [glass_point(s, z, 1) for z in steps(0.088, 0.904, 30)]
    rail('Ditch' + side, path, 0.006, m['seal'], top)
    rail(
      'Headrail' + side,
      [(x - s * 0.006, h - 0.021, z) for x, h, z in path],
      0.023,
      m['cloth'],
      trim,
    )
    for back in (False, True):
      post = 'C' if back else 'A'
      outer = []
      for v in steps(0, 1, 33):
        a = boundary(v, back)
        b = rear_edge(v) if back else front_edge(v)
        outer.append([glass_point(s, z, v) for z in steps(a, b, 18 if back else 6)])
      sheet(post + 'Steel' + side, outer, m['coat'], top, flip=(s > 0) != back)
      lining = [[(x - s * 0.021, y - 0.011, z) for x, y, z in row] for row in outer]
      sheet(post + 'Lining' + side, lining, m['cloth'], trim, flip=(s < 0) != back)
      sheet(
        post + 'Inner' + side,
        [[row[0], inside[0]] for row, inside in zip(outer, lining)],
        m['cloth'],
        trim,
        flip=(s > 0) == back,
      )
      rail(post + 'Return' + side, [row[-1] for row in outer], 0.013, m['gasket'], top)
      rail(
        post + 'Pillar' + side,
        [
          (
            (row[0][0] + row[1][0]) * 0.5 - s * 0.016,
            row[0][1] - 0.01,
            row[0][2] + (-0.009 if back else 0.009),
          )
          for row in outer
        ],
        0.021,
        m['cloth'],
        trim,
      )
    rail(
      'BPost' + side,
      [glass_point(s, mid(v), v, -0.032) for v in steps(0, 1, 21)],
      0.026,
      m['trim'],
      trim,
    )


def front_edge(t):
  return mix(-0.81, 0.146, t) - 0.012 * 4 * t * (1 - t)


def mid(t):
  return mix(0.229, 0.307, t)


def rear_edge(t):
  return at(
    t, [(0, 1.064), (0.214, 1.082), (0.416, 1.058), (0.628, 1.012), (0.83, 0.934), (1, 0.792)]
  )[0]


def casement(node, m, side, s, front):
  key = ('Main' if front else 'Back') + side
  a, b = (front_edge, mid) if front else (mid, rear_edge)

  def edge(t):
    # Radius down from the roof wheel into the leading triangular light.
    if front:
      u = a(t) + 0.025 + max(0, (t - 0.78) * 0.33)
      v = b(t) - 0.021
    else:
      u = a(t) + 0.031
      v = b(t) - 0.021 - max(0, (t - 0.811) * 0.21)
    return u, v

  def ribbon(title, lo, hi, line, mat, offset=0):
    rows = [[glass_point(s, z, t, offset) for z in steps(*line(t), 14)] for t in steps(lo, hi, 16)]
    sheet(title + key, rows, mat, node, flip=s > 0)
    return rows

  pane = ribbon('Slide', 0.034, 0.919, edge, m['glass'], -0.005)
  for j, line in enumerate((lambda t: (a(t), edge(t)[0]), lambda t: (edge(t)[1], b(t)))):
    ribbon('Post' + str(j), 0.034, 0.919, line, m['trim'])
  ribbon('DoorRail', 0.919, 1, lambda t: (a(t), b(t)), m['coat'])
  ribbon('RubberStrip', 0.919, 0.934, lambda t: (a(t) + 0.006, b(t) - 0.006), m['gasket'], 0.002)
  ribbon('SillSeal', 0, 0.034, lambda t: (a(t), b(t)), m['gasket'])
  for j, path in enumerate((pane[0], pane[-1], [r[0] for r in pane], [r[-1] for r in pane])):
    rail('Weather' + key + str(j), path, 0.008 if j == 1 else 0.0069, m['seal'], node)
  rail(
    'Rail' + key,
    [glass_point(s, z, 0.976, 0.001) for z in steps(a(0.976), b(0.976), 18)],
    0.0067,
    m['coat'],
    node,
  )
  rail(
    'Foot' + key,
    [glass_point(s, z, 0.009, 0.005) for z in steps(a(0), b(0), 26)],
    0.006,
    m['dark'],
    node,
  )
  if not front:
    rail(
      'Division' + side,
      [glass_point(s, 0.874 - 0.076 * t, t) for t in steps(0.033, 0.907, 20)],
      0.009,
      m['seal'],
      node,
    )
  else:
    rail(
      'Middle' + side,
      [glass_point(s, mid(v), v, 0.001) for v in steps(0.02, 1, 22)],
      0.003,
      m['gasket'],
      node,
    )
    panel(
      'Sail' + side,
      [
        glass_point(s, z, t, 0.002)
        for z, t in [(-0.788, 0.008), (-0.599, 0.008), (-0.592, 0.183), (-0.642, 0.174)]
      ],
      (-s * 0.022, 0, 0),
      m['seal'],
      node,
      0.004,
    )


def build(waist, trim, doors, m):
  crown(waist, trim, m)
  screen(waist, m, False)
  screen(waist, m, True)
  for side, s in SIDES:
    casement(doors[side], m, side, s, True)
    casement(mount('Sash' + side, parent=waist), m, side, s, False)
