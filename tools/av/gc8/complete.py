"""Boot, scoop, cockpit and datum points shared by the panel studies."""

from importlib import import_module
from math import sin, pi, cos
from kit import block, rail, sheet, mesh
from surface import mix, steps
from interior import vent
from .ends import cap, front, rear


def blade(p, m):
  # The upper foil has a slight crown, a broad front radius and a thin trailing edge.
  rows = []
  for t in steps(60, -1, 1):
    dz = 0.035 * t * t
    y = 1.186 - 0.011 * t * t
    rows.append(
      [
        (0.679 * t, y + h, z + dz)
        for z, h in [
          (1.851, -0.006),
          (1.853, 0.009),
          (1.87, 0.018),
          (1.91, 0.022),
          (2.041, 0.025),
          (2.123, 0.018),
          (2.132, 0.014),
          (2.128, -0.008),
          (2.084, -0.018),
          (1.898, -0.019),
          (1.862, -0.015),
        ]
      ]
    )
  sheet('Blade', rows, m['coat'], p, wrap=True)
  for s, t in ((-1, 'L'), (1, 'R')):
    path = [
      (1.752, 0.912, 0.571, 0.134),
      (1.808, 0.958, 0.59, 0.109),
      (1.871, 1.124, 0.623, 0.081),
      (1.871, 1.207, 0.638, 0.09),
      (1.941, 1.225, 0.641, 0.089),
      (2.137, 1.215, 0.641, 0.091),
      (2.161, 1.157, 0.638, 0.086),
      (2.116, 1.131, 0.633, 0.081),
      (2.007, 1.077, 0.613, 0.066),
      (2.063, 0.909, 0.586, 0.132),
    ]
    vertices = [(s * (x + i * w / 2), y, z) for i in (-1, 1) for z, y, x, w in path]
    n = len(path)
    faces = [list(range(n)), list(range(2 * n - 1, n - 1, -1))] + [
      (i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)
    ]
    mesh('Stanchion' + t, vertices, faces, m['coat'], p, closed=True, bevel=0.009)
    block('Foot' + t, (s * 0.58, 0.93, 1.901), (0.159, 0.059, 0.357), m['coat'], p, 0.026, (0.067, 0, 0))
  block('BarGasket', (0, 1.192, 2.13), (0.424, 0.036, 0.014), m['lacquer'], p, 0.006)
  block('HighStop', (0, 1.192, 2.136), (0.397, 0.021, 0.009), m['stop'], p, 0.0038)


def details(p, m):
  for s, name in ((-1, 'L'), (1, 'R')):
    # Short mirror arm and painted cap abutting a separate reflecting face.
    rail(
      'Stem' + name,
      [(s * 0.742, 0.912, -0.65), (s * 0.787, 0.894, -0.61), (s * 0.863, 0.924, -0.609)],
      0.031,
      m['seal'],
      p,
      steps=18,
    )
    block(
      'Mirror' + name,
      (s * 0.888, 0.955, -0.594),
      (0.203, 0.119, 0.132),
      m['coat'],
      p,
      0.049,
      (0, -s * 0.259, 0),
    )
    block(
      'MirrorRim' + name,
      (s * 0.879, 0.951, -0.55),
      (0.199, 0.114, 0.059),
      m['seal'],
      p,
      0.028,
      (0, -s * 0.259, 0),
    )
    block(
      'MirrorGlass' + name,
      (s * 0.874, 0.955, -0.524),
      (0.167, 0.088, 0.016),
      m['lens'],
      p,
      0.007,
      (0, -s * 0.259, 0),
    )
    block('Repeat' + name, (s * 0.838, 0.718, -0.942), (0.017, 0.039, 0.094), m['signal'], p, 0.008)
    block('Rocker' + name, (s * 0.806, 0.182, -0.003), (0.095, 0.104, 1.729), m['coat'], p, 0.028)
    block('Heel' + name, (s * 0.815, 0.142, -0.003), (0.089, 0.034, 1.758), m['dark'], p, 0.015)
    for i, z in enumerate((0.099, 0.987)):
      x = 0.816 if i == 0 else 0.835
      y = 0.768 + 0.042 * z
      block(
        'Finger' + name + str(i), (s * x, y, z), (0.021, 0.059, 0.174), m['dark'], p, 0.01, (-0.044, 0, 0)
      )
      block(
        'Grip' + name + str(i),
        (s * (x + 0.011), y + 0.014, z),
        (0.023, 0.027, 0.15),
        m['coat'],
        p,
        0.01,
        (-0.044, 0, 0),
      )
  block('FloorPan', (0, 0.244, 0), (1.568, 0.123, 1.741), m['liner'], p, 0.049)
  block('Spine', (0, 0.298, 0), (0.845, 0.189, 3.933), m['liner'], p, 0.05)


def scoop(p, m):
  def shell(v, t):
    return v * (0.286 - 0.069 * t), 0.929 + 0.024 * t - 0.102 * t**3 - 0.119 * v**8, mix(-1.537, -1.046, t)

  sheet('Scoop', [[shell(v, t) for v in steps(46, -1, 1)] for t in steps(25)], m['coat'], p, flip=True)
  rail('ScoopBead', [shell(v, 0) for v in steps(46, -1, 1)], 0.009, m['coat'], p)
  sheet(
    'Plenum',
    [[shell(v, 0), (v * 0.284, 0.795, -1.524)] for v in steps(46, -1, 1)],
    m['gasket'],
    p,
    flip=True,
  )
  for i in range(-7, 8):
    block('ScoopFin' + str(i), (i * 0.028, 0.875, -1.537), (0.003, 0.066, 0.008), m['trim'], p, 0.001)
  block('ScoopStay', (0, 0.861, -1.542), (0.014, 0.135, 0.031), m['coat'], p, 0.006)
  for s in (-1, 1):
    for n in (0, 1):
      x = s * (0.423 + 0.114 * n)
      k = str(s) + str(n)
      angle = -0.096
      y = 0.857 - n * 0.006
      block('Breather' + k, (x, y, -1.349), (0.099, 0.029, 0.257), m['gasket'], p, 0.014, (angle, 0, 0))
      for j in range(-3, 4):
        block(
          'Grating' + k + str(j),
          (x, y + 0.014 + 0.003 * j, -1.349 + j * 0.031),
          (0.079, 0.007, 0.011),
          m['trim'],
          p,
          0.003,
          (angle, 0, 0),
        )


def dash(spec, p, m, c, half):
  pad = []
  for v in steps(80, -1, 1):
    x = c + half * v
    z = 0.066 * v * v
    pad.append(
      [
        (x, h, z + d)
        for h, d in [
          (-0.573, -0.596),
          (-0.393, -0.573),
          (-0.332, -0.606),
          (-0.306, -0.647),
          (-0.296, -0.781),
          (-0.339, -1.084),
        ]
      ]
    )
  sheet('DashTop', pad, m['seat'], p, flip=True)
  rail('DashPiping', [r[2] for r in pad], 0.004, m['trim'], p)
  lid = []
  for a in steps(64, 0, pi):
    h = 0.152 * sin(a) ** 0.56
    lid.append([(0.219 * cos(a), -0.371 + h - 0.041 * u * u, -0.481 - 0.277 * u) for u in steps(18)])
  sheet('Dome', lid, m['trim'], p)
  rail('DomeLip', [r[0] for r in lid], 0.009, m['seal'], p, steps=16)
  block('GaugeBoard', (0, -0.316, -0.595), (0.433, 0.181, 0.055), m['liner'], p, 0.024, (-0.141, 0, 0))
  block('KneePad', (0, -0.446, -0.598), (0.449, 0.091, 0.096), m['seat'], p, 0.028)
  block('DashTray', (c, -0.282, -0.74), (0.261, 0.071, 0.27), m['trim'], p, 0.034)
  block('Lid', (c, -0.246, -0.752), (0.234, 0.013, 0.206), m['seat'], p, 0.006)
  block('Stack', (c, -0.482, -0.577), (0.247, 0.354, 0.161), m['trim'], p, 0.03, (-0.159, 0, 0))
  for s in (-1, 1):
    vent('Middle' + str(s), p, m, c + 0.056 * s, -0.343, -0.512, 0.092, 0.049)
    vent('Outer' + str(s), p, m, c + s * (half - 0.123), -0.351, -0.511, 0.099, 0.055)
  block('Hazard', (c, -0.345, -0.485), (0.015, 0.038, 0.026), m['lacquer'], p, 0.004)
  block('Heater', (c, -0.436, -0.491), (0.206, 0.085, 0.031), m['gasket'], p, 0.009)
  block('Temperature', (c - 0.033, -0.432, -0.472), (0.09, 0.028, 0.007), m['display'], p, 0.003)
  block('HeadUnit', (c, -0.535, -0.48), (0.209, 0.086, 0.032), m['seat'], p, 0.013)
  for i in range(6):
    block(
      'Switch' + str(i), (c - 0.082 + i * 0.033, -0.551, -0.459), (0.027, 0.017, 0.012), m['trim'], p, 0.004
    )


def finish(p, m, variant):
  trim = import_module('gc8.' + variant) if variant in ('press', 'frame') else None
  optics = import_module('gc8.' + variant) if variant in ('cove', 'jewel', 'hem', 'inlay') else None
  revision = optics or variant in ('arch', 'saddle')
  if revision:
    from . import press

    trim = import_module('gc8.arch' if optics else 'gc8.' + variant)
  for s in (-1, 1):
    cap(p, m, s, press if revision else trim)
  front(p, m, bool(trim))
  rear(p, m, press if revision else trim, revision)
  details(p, m)
  if revision:
    if optics:
      trim.wing(p, m, optics)
    else:
      trim.wing(p, m)
    if optics:
      optics.returns(p, m)
    else:
      from .saloon import returns

      returns(p, m)
  else:
    blade(p, m)
  scoop(p, m)
  if trim:
    from .panels import build

    build(p, m, trim, optics)
    if revision:
      press.seams(p, m, False)
    else:
      trim.seams(p, m)
  else:
    import_module('gc8.' + variant).build(p, m)
  if revision:
    from .saloon import instrument

    return instrument
  return dash
