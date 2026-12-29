"""Boot reveal, two-level curved tail lights and number plate pocket."""

from math import cos, pi, sin, sqrt

from kit import block, lathe, mesh, mount, rail, sheet

from .airfoil import boot
from .metal import SIDES, ease, mix, profile, steps


def fascia(x, y, d=0):
  r = abs(x)
  f = ease((r - 0.741) / 0.273)
  w = (
    r
    if r < 0.74
    else profile(r, [(0.74, 0.74), (0.793, 0.793), (0.858, 0.818), (0.943, 0.831), (1.086, 0.831)])
  )
  z = profile(
    r, [(0, 2.175), (0.261, 2.173), (0.664, 2.121), (0.787, 2.062), (0.873, 1.937), (1.086, 1.631)]
  )
  k = profile(
    y,
    [
      (0.185, 0.053),
      (0.228, 0.041),
      (0.275, 0.046),
      (0.313, 0.021),
      (0.395, 0),
      (0.432, 0.0),
      (0.441, 0.002),
      (0.446, 0.006),
      (0.451, 0.003),
      (0.462, 0.002),
      (0.555, 0.021),
      (0.58, 0.069),
    ],
  )
  return (1 if x >= 0 else -1) * (w - f * (d + k)), y, z - (1 - f) * (d + k)


def bumper(node, m):
  # Let the skirt climb above the left tailpipe. All layers share
  # the same stations along the reveal so there is no blue membrane.
  stations = steps(-0.521, -0.371, 34)

  def arch(x, y, d=0):
    r = abs(x + 0.446)
    lift = 0.019 * ease((0.075 - r) / 0.016) + 0.058 * sqrt(max(0, 1 - (r / 0.059) ** 2))
    return fascia(x, y + lift * max(0, (0.367 - y) / 0.154), d)

  def surface(label, a, b, h, material='coat', d=0):
    xs = steps(a, b, 58)
    if a < -0.521 and b > -0.371 and min(h) < 0.367:
      xs = sorted([x for x in xs if abs(x + 0.446) > 0.075] + stations)
    sheet(label, [[arch(x, y, d) for x in xs] for y in h], m[material], node)

  sheet(
    'Outlet lip',
    [[arch(x, 0.213, d) for x in stations] for d in [0, 0.006, 0.026, 0.061]],
    m['sill'],
    node,
    flip=True,
  )

  surface('Top land', -1.086, 1.086, [0.457, 0.476, 0.507, 0.537, 0.551, 0.566, 0.58])
  surface('Number shadow', -0.216, 0.216, [0.218, 0.262, 0.449, 0.467], 'sill', 0.082)
  surface('Skirt lip', -0.855, 0.855, [0.213, 0.229, 0.235, 0.244, 0.252, 0.256])
  surface('Bumper brow', -0.793, 0.793, [0.427, 0.438, 0.444, 0.447, 0.449, 0.452, 0.457])
  for s, k in SIDES:
    surface(
      'Bumper' + k,
      *sorted((s * 0.211, s * 1.086)),
      [0.25, 0.271, 0.283, 0.309, 0.342, 0.39, 0.406, 0.433, 0.441, 0.448, 0.456, 0.465],
    )
    surface(
      'Spat' + k,
      *sorted((s * 0.55, s * 1.086)),
      [0.183, 0.191, 0.206, 0.229, 0.237, 0.249, 0.263, 0.272],
      'coat',
      -0.009,
    )
    sheet(
      'Recess' + k,
      [
        [
          fascia(s * u, y, d)
          for u, d in [(0.213, 0), (0.204, 0.002), (0.194, 0.006), (0.185, 0.04), (0.182, 0.085)]
        ]
        for y in steps(0.249, 0.44, 11)
      ],
      m['coat'],
      node,
      flip=s > 0,
    )
    rail(
      'Bumper hem' + k,
      [fascia(s * u, 0.446) for u in steps(0.21, 1.086, 32)],
      0.0019,
      m['deep'],
      node,
    )
    block('Tab' + k, (s * 0.341, 0.262, 2.115), (0.033, 0.013, 0.011), m['crush'], node, 0.005)
  for j, y in enumerate([0.256, 0.438]):
    sheet(
      'Pocket' + str(j),
      [[fascia(x, y, d) for x in steps(-0.214, 0.214, 28)] for d in (0, 0.003, 0.014, 0.088)],
      m['coat'],
      node,
      flip=j == 0,
    )
  block('Registration', (0, 0.348, 2.106), (0.331, 0.164, 0.009), m['dark'], node, 0.003)
  for s, key in SIDES:
    block(
      'Rear bulb' + key, (s * 0.103, 0.433, 2.12), (0.071, 0.013, 0.025), m['leaf'], node, 0.005
    )


def light(s, u, t, d=0):
  # Narrow tip wraps forward on the quarter.
  v = abs(t * 2 - 1)
  a = u * (1 - 0.114 * v**3)
  arc = ease((a - 0.436) / 0.562)
  hi = 0.445 - 0.058 * t
  x = profile(a, [(0, hi), (0.39, 0.64), (0.612, 0.75), (0.786, 0.813), (0.93, 0.835), (1, 0.836)])
  z = profile(
    a, [(0, 2.115), (0.39, 2.099), (0.612, 2.073), (0.786, 2.00), (0.93, 1.855), (1, 1.771)]
  )
  y = 0.603 + 0.19 * t + 0.012 * (a**3)
  return s * (x - 0.72 * arc * d), y, z - d * (1 - 0.73 * arc)


def louvre(s, key, node, m):
  zone = mount('Banks' + key, parent=node)
  for i, (a, b, mat) in enumerate([(0.016, 0.377, 'smoked'), (0.399, 0.99, 'garnet')]):
    sheet(
      'Tail lens' + key + str(i),
      [[light(s, u, t, -0.003) for u in steps(0, 1, 32)] for t in steps(a, b, 10)],
      m[mat],
      zone,
      flip=s < 0,
    )
  for idx, t in enumerate((0, 0.386, 1)):
    rail(
      'Tail seam' + key + str(idx),
      [light(s, u, t, -0.004) for u in steps(0, 1, 33)],
      0.004,
      m['cord' if idx != 1 else 'scar'],
      zone,
    )
  for j, u in enumerate((0, 1)):
    rail(
      'End seal' + key + str(j),
      [light(s, u, t, -0.003) for t in steps(0, 1, 25)],
      0.004,
      m['cord'],
      zone,
    )
    sheet(
      'Tip' + key + str(j),
      [[light(s, u, t, d) for d in [0.0, 0.007, 0.056]] for t in steps(0, 1, 21)],
      m['scar'],
      zone,
      flip=(s > 0) == bool(j),
    )
  for i, t in enumerate(steps(0.043, 0.947, 13)):
    rail(
      'Diffuse' + key + str(i),
      [light(s, u, t, 0.002) for u in steps(0.021, 0.991, 21)],
      0.0028,
      m['scar' if t > 0.386 else 'smoked'],
      zone,
      steps=5,
    )
  for i, u in enumerate(steps(0.02, 0.983, 24)):
    rail(
      'Channel' + key + str(i),
      [light(s, u, t, 0.004) for t in steps(0.413, 0.97, 9)],
      0.0013,
      m['lacquer'],
      zone,
      steps=5,
    )
  for n, (kind, a, b, y0, y1, mat) in enumerate(
    [
      ('Reverse_', 0, 0.35, 0, 0.388, 'reverse'),
      ('Signal_R', 0.365, 1, 0, 0.388, 'signal'),
      ('Brake_', 0, 0.592, 0.395, 1, 'stop'),
      ('Marker_', 0.601, 1, 0.397, 1, 'run'),
    ]
  ):
    center = light(s, (a + b) / 2, (y0 + y1) / 2, 0.013)
    points = [
      tuple(w - x for w, x in zip(light(s, u, t, 0.013), center))
      for t in steps(y0, y1, 7)
      for u in steps(a, b, 21)
    ]
    faces = [(i, i + 1, i + 23, i + 22)[::s] for j in range(7) for i in range(j * 22, j * 22 + 21)]
    mesh(kind + key, points, faces, m[mat], zone, center=center, smooth=True)
    for j, u in enumerate(steps(a, b, 7)):
      rail(
        'Foil' + key + str(n) + '_' + str(j),
        [light(s, u, t, 0.006) for t in steps(y0, y1, 8)],
        0.0016,
        m['garnet' if n >= 2 else 'smoked'],
        zone,
        steps=5,
      )
  sheet(
    'Barrel' + key,
    [[light(s, u, t, 0.026) for u in steps(0, 1, 18)] for t in steps(0, 1, 10)],
    m['lacquer'],
    zone,
    flip=s < 0,
  )


def closure(chassis, m):
  node = mount('Tail', parent=chassis)
  bumper(node, m)
  panel = []

  def belt(t):
    x, y, z = light(1, 0, t, 0.005)
    return [(u * x, y, z + 0.018 * (1 - u * u)) for u in steps(-1, 1, 32)]

  for t in steps(0, 1, 12):
    panel.append(belt(t))
  sheet('Transom', panel, m['coat'], node)
  for a, k in [(0, 'Bottom'), (1, 'Top')]:
    here = belt(a)
    x1 = 0.428 if not a else 0.387
    there = [boot(u * x1 / 0.729, 1) if a else fascia(u * x1, 0.559) for u in steps(-1, 1, 32)]
    sheet(
      'Set' + k,
      [
        [
          tuple(
            mix(v, w, f) + (0.0038 * sin(pi * f) if i == 2 else 0)
            for i, (v, w) in enumerate(zip(lo, hi))
          )
          for lo, hi in zip(here, there)
        ]
        for f in [0, 0.12, 0.46, 0.82, 1]
      ],
      m['coat'],
      node,
      flip=not a,
    )
  rail('Lock lip', [boot(u, 1) for u in steps(-0.996, 0.996, 42)], 0.0021, m['deep'], node)
  rail('Trunk gap', [(x, 0.588, z + 0.001) for x, y, z in belt(0.01)], 0.0026, m['cord'], node)
  for s, key in SIDES:
    for a, k, x0 in [(0, 'Foot', 0.428), (1, 'Rim', 0.387)]:
      rows = []
      for u in steps(0, 1, 36):
        p = light(s, u, a, 0.003)
        if a:
          q = (
            boot(s * mix(x0 / 0.729, 1, u / 0.724), 1)
            if u <= 0.724
            else boot(s, mix(1, 0.688, (u - 0.724) / 0.276))
          )
        else:
          q = fascia(s * mix(x0, 0.95, u), 0.559)
        rows.append(
          [
            tuple(
              mix(v, w, f) + (0.0038 * sin(pi * f) if i == 2 else 0)
              for i, (v, w) in enumerate(zip(p, q))
            )
            for f in [0, 0.12, 0.46, 0.82, 1]
          ]
        )
      sheet('Bridge' + k + key, rows, m['coat'], node, flip=(s > 0) == bool(a))
    louvre(s, key, node, m)
  lathe(
    'Lock barrel',
    [(0, 0.004), (0, 0.017), (0.008, 0.014), (0.008, 0.004)],
    m['steel'],
    node,
    2,
    (0.199, 0.675, 2.123),
    32,
  )
  block('Trunk catch', (0, 0.694, 2.12), (0.098, 0.039, 0.023), m['dark'], node, 0.008)
  rail(
    'Catch edge',
    [(0.044 * cos(a), 0.695 + 0.015 * sin(a), 2.132) for a in steps(0, 2 * pi, 28)],
    0.0018,
    m['foil'],
    node,
    steps=5,
  )
