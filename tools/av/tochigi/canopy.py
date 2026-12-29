"""Wraparound nose screen, black roof, quarter lights and sloping rear hatch."""

from math import pi, sin

from kit import block, mount, rail, sheet
from profiles import blend, glaze, mix, oval, samples, smooth

from .skin import belt, edge

FOOT = -0.713
TAIL = 1.401


def crown(u, v):
  x = u * (0.608 + 0.008 * sin(pi * v) - 0.006 * v)
  y = 1.17 - 0.013 * (v * 2 - 1) ** 2 - (0.019 + 0.006 * abs(2 * v - 1)) * u**4
  z = mix(-0.203 + 0.158 * u * u, 0.477 - 0.026 * u * u, v)
  return x, y, z


def screen(u, v):
  x, y, z = blend((u * 0.752, 0.791 - 0.021 * u * u, -1.067 + 0.354 * u * u), crown(u, 0), v)
  return x + 0.027 * u * sin(pi * v), y + 0.035 * sin(pi * v), z - 0.062 * sin(pi * v)


def hatch(u, v):
  x, y, z = blend(crown(u, 1), (0.689 * u, 0.878 - 0.018 * u * u, TAIL - 0.08 * u * u), v)
  return x + 0.024 * u * sin(pi * v), y + 0.018 * sin(pi * v), z + 0.019 * sin(pi * v)


def face(s, z):
  x, y = edge(z)
  return s * (x - 0.017), y + 0.0025, z


def glass_set(label, node, f, m, *, depth=0.011):
  across = samples(-1, 1, 50)
  up = samples(0, 1, 25)
  sheet(label + 'Glass', [[f(x, t) for x in across] for t in up], m['glass'], node, flip=True)
  for j, (a, b) in enumerate([(0, 0.045), (0.956, 1)]):
    strip = [[f(x, t) for x in across] for t in samples(a, b, 4)]
    sheet(
      label + 'Band' + str(j),
      [[(x, y + 0.001, z) for x, y, z in row] for row in strip],
      m['gloss'],
      node,
      flip=True,
    )
    rail(label + 'Rubber' + str(j), [f(u, j) for u in across], depth, m['gasket'], node)
  for j, s in enumerate((-1, 1)):
    rail(label + 'Post' + str(j), [f(s, t) for t in up], depth + 0.005, m['gloss'], node)


def roof(waist, trim, m):
  node = mount('Roof', parent=waist)
  skin = mount('Ceiling', parent=trim)
  rows = [[crown(x, t) for x in samples(-1, 1, 40)] for t in samples(0, 1, 24)]
  sheet('Hardtop', rows, m['gloss'], node, flip=True)
  sheet('SuedeHeadliner', [[(x, y - 0.007, z) for x, y, z in row] for row in rows], m['seat'], skin)
  for lab, s in [('L', -1), ('R', 1)]:
    rail('CantRail' + lab, [crown(s, t) for t in samples(0, 1, 23)], 0.0175, m['gloss'], node)
    rail(
      'CantHem' + lab,
      [(x - s * 0.007, y - 0.018, z) for x, y, z in [crown(s, t) for t in samples(0, 1, 23)]],
      0.016,
      m['hide'],
      skin,
    )
    recess = [
      (s * (0.274 + x * 0.209), 1.152 - 0.0035 * t * t, 0.16 + t * 0.194) for x, t in oval(40, 0.31)
    ]
    rail('RoofSew' + lab, recess + recess[:1], 0.0022, m['seal'], skin)
    # The visor follows the roof's swept front header.
    block(
      'Shade' + lab,
      (s * 0.298, 1.136, -0.120),
      (0.359, 0.015, 0.116),
      m['hide'],
      skin,
      0.006,
      (-0.093, 0.214 * s, 0),
    )
    block('Pivot' + lab, (s * 0.112, 1.121, -0.151), (0.043, 0.026, 0.056), m['seal'], skin, 0.006)
  block('Overhead', (0, 1.119, -0.122), (0.152, 0.034, 0.134), m['seat'], skin, 0.013)
  block('MapLight', (0, 1.099, -0.115), (0.119, 0.013, 0.059), m['reflector'], skin, 0.005)
  front = mount('Screen', parent=waist)
  glass_set('Wind', front, screen, m)
  tint = glaze('HalfShade', 0x143441, 0.228)
  sheet(
    'BlueStrip',
    [
      [(x, y + 0.002, z) for x, y, z in [screen(u, t) for u in samples(-1, 1, 49)]]
      for t in samples(0.843, 0.966, 4)
    ],
    tint,
    front,
    flip=True,
  )
  for j, (a, b, c) in enumerate([(-0.928, -0.086, -0.116), (-0.15, 0.916, 0.664)]):
    blade = [
      screen(x, 0.079 + 0.022 * j + 0.021 * ((x - a) / (b - a)) ** 2) for x in samples(a, b, 20)
    ]
    rail(
      'Squeegee' + str(j), [(x, y + 0.004, z - 0.002) for x, y, z in blade], 0.007, m['seal'], front
    )
    rail(
      'Wiper' + str(j),
      [
        (x, y + 0.015, z - 0.005)
        for x, y, z in [screen(c, 0.008), screen(c - 0.067, 0.049), blade[10]]
      ],
      0.006,
      m['iron'],
      front,
    )
  back = mount('HatchGlass', parent=waist)
  glass_set('Fastback', back, hatch, m)
  for j, t in enumerate(samples(0.153, 0.874, 11)):
    rail(
      'Element' + str(j),
      [hatch(u, t) for u in samples(-0.957, 0.957, 36)],
      0.00095,
      m['iron'],
      back,
      steps=5,
    )


def side(s, u, t):
  # u=0 is the A post. The shorter upper edge terminates at the
  # backlight. The pillar has two separate reveal strips.
  x0, y0, z0 = screen(s, t)
  xb, yb, zb = face(s, mix(FOOT, 0.774, u))
  xt, yt, zt = crown(s, u)
  x1 = mix(xb, xt, t) + s * 0.031 * sin(pi * t)
  y1 = mix(yb, yt, t) + 0.013 * sin(pi * t)
  z1 = mix(zb, zt, t)
  x = mix(x1, x0, (1 - u) ** 4) + s * 0.019 * sin(pi * u) * sin(pi * t)
  return (
    x,
    y1 + (y0 - mix(0.77, 1.132, t) - 0.013 * sin(pi * t)) * (1 - u) ** 3,
    z1 + (z0 - mix(FOOT, -0.045, t)) * (1 - u) ** 3,
  )


def windows(waist, trim, doors, m):
  fixed = mount('Sidelights', parent=waist)
  for lab, s in [('L', -1), ('R', 1)]:
    door = doors[lab]
    up = samples(0, 1, 23)
    for label, lo, hi, mat, node in [
      ('A', 0, 0.025, 'gloss', fixed),
      ('DoorLight', 0.025, 0.76, 'glass', door),
      ('Latch', 0.76, 0.855, 'gloss', door),
      ('B', 0.855, 0.896, 'gloss', fixed),
      ('Quarter', 0.896, 0.987, 'glass', fixed),
      ('C', 0.987, 1, 'gloss', fixed),
    ]:
      grid = [
        [side(s, u, t) for u in samples(lo, hi, 27 if label == 'DoorLight' else 6)] for t in up
      ]
      sheet(label + 'Plane' + lab, grid, m[mat], node, flip=s > 0)
      for k, row in enumerate((grid[0], grid[-1])):
        rail(f'{label}Grommet{lab}{k}', row, 0.009, m['gloss'], node)
    rail('Apost' + lab, [side(s, 0.019, t) for t in up], 0.018, m['gloss'], fixed)
    rail(
      'InteriorPost' + lab,
      [(x - s * 0.014, y - 0.004, z + 0.009) for x, y, z in [side(s, 0.021, t) for t in up]],
      0.020,
      m['seat'],
      trim,
    )
    rail('RearSash' + lab, [side(s, 0.862, t) for t in up], 0.014, m['gasket'], fixed)
    rail(
      'PillarPad' + lab,
      [(x - s * 0.021, y - 0.007, z) for x, y, z in [side(s, 0.872, t) for t in up]],
      0.029,
      m['hide'],
      trim,
    )
    x, y, z = side(s, 0.813, 0.231)
    block(
      'RecessPull' + lab,
      (x, y, z),
      (0.027, 0.125, 0.051),
      m['black'],
      door,
      0.012,
      (-0.209, 0, s * 0.32),
    )
    rail(
      'Pull' + lab,
      [
        (x + s * 0.019, y, z + 0.012)
        for x, y, z in [side(s, 0.813, t) for t in [0.082, 0.104, 0.23, 0.368, 0.385]]
      ],
      0.0075,
      m['dark'],
      door,
    )
    pillar = []
    for i in samples(0, 1, 22):
      a = side(s, 1, i)
      b = hatch(s, 1 - i)
      pillar.append([blend(a, b, v) for v in samples(0, 1, 10)])
    # The end converges to one post, not a zero-area strip.
    pillar[-1] = [blend(side(s, 1, 0.999), hatch(s, 0.001), v) for v in samples(0, 1, 10)]
    for row in pillar:
      for k, (x, y, z) in enumerate(row):
        t = k / (len(row) - 1)
        row[k] = (x + s * 0.044 * sin(pi * t) * smooth((1.123 - y) * 7), y + 0.009 * sin(pi * t), z)
    sheet('Buttress' + lab, pillar, m['gloss'], fixed, flip=s > 0)
    sill = [face(s, z) for z in samples(0.774, TAIL - 0.08, 10)]
    sheet('RubRail' + lab, [sill, pillar[0]], m['gloss'], fixed, flip=s > 0)
    for tag, a, b, node in [('Door', FOOT, 0.555, door), ('Wing', 0.555, TAIL - 0.08, fixed)]:
      rows = [[belt(s, z), face(s, z)] for z in samples(a, b, 22)]
      sheet('Base' + tag + lab, rows, m['coat'], node, flip=s < 0)
      rail('Sweep' + tag + lab, [r[-1] for r in rows], 0.008, m['gloss'], node)


def midship(waist, m):
  bay = mount('Bay', parent=waist)
  # Vertical double-glazed cabin partition. Under the rear glass sits
  # the insulated cover, not an exposed engine.
  block('Firewall', (0, 0.513, 0.568), (1.419, 0.621, 0.051), m['soot'], bay, 0.021)
  block('Divider', (0, 0.613, 0.63), (1.415, 0.376, 0.096), m['hide'], bay, 0.024)
  sheet(
    'Backlite',
    [[(-0.65, y, z), (0.65, y, z)] for y, z in [(0.801, 0.568), (1.087, 0.529)]],
    m['glass'],
    bay,
    flip=True,
  )
  for k, y in enumerate((0.803, 1.089)):
    block(
      'FrameBar' + str(k), (0, y, 0.559 - 0.032 * k), (1.32, 0.036, 0.054), m['seal'], bay, 0.014
    )
  for lab, s in [('L', -1), ('R', 1)]:
    block(
      'BayPillar' + lab,
      (s * 0.580, 0.944, 0.552),
      (0.066, 0.315, 0.061),
      m['seat'],
      bay,
      0.024,
      (-0.144, 0, 0),
    )
    block('SideTube' + lab, (s * 0.648, 0.758, 1.013), (0.114, 0.174, 0.795), m['seal'], bay, 0.04)
    rail(
      'Release' + lab,
      [(s * 0.619, 0.85, 1.262), (s * 0.61, 0.926, 0.966), (s * 0.536, 1.036, 0.69)],
      0.012,
      m['dark'],
      bay,
    )
  block('Plenum', (0, 0.521, 0.941), (1.221, 0.602, 0.679), m['soot'], bay, 0.038)
  block('EngineCover', (0, 0.804, 1.014), (1.24, 0.096, 0.797), m['seat'], bay, 0.042)
  block('LinerMat', (0, 0.846, 0.989), (1.106, 0.021, 0.673), m['liner'], bay, 0.008)
  for i in range(3):
    block(
      'HeatReturn' + str(i),
      (0, 0.837, 1.339 + 0.016 * i),
      (1.148, 0.028, 0.009),
      m['seal'],
      bay,
      0.003,
    )
  block('ParcelBin', (0, 0.52, 1.728), (1.246, 0.538, 0.674), m['soot'], bay, 0.055)


def build(waist, trim, doors, m):
  roof(waist, trim, m)
  windows(waist, trim, doors, m)
  midship(waist, m)
