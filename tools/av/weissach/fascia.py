"""One continuous dash cap. Cable heater, open slot, lock and fan wheels (B122, B134, B136, B138)."""

from math import cos, pi, sin

from kit import block, lathe, mount, rail, sheet
from profiles import closed, mix, oval, samples, smooth
from stencil import Ink

from .instruments import pin
from .roof import foot, soffit


def cowling(p, m, level):
  front = soffit(level)
  rows = []
  for u in samples(-0.958, 0.956, 127):
    x, y, z = front(u, foot)
    d = abs(x + 0.338)
    rise = 1 - smooth((d - 0.231) / 0.116)
    mid = 1 - min(1, d / 0.276) ** 2
    base = 0.842 - 0.019 * u * u
    top = base + 0.084 * rise + 0.018 * mid + 0.017 * u * u * rise
    lip = -0.429 - 0.007 * rise - 0.014 * u * u
    setback = mix(-0.485, -0.52, rise)
    rows.append(
      [
        (x, a, b)
        for a, b in [
          (y - 0.019, z - 0.001),
          (y - 0.003, z + 0.007),
          (y - 0.002, z + 0.031),
          (mix(y, top, 0.281) - 0.002, mix(z, lip, 0.39)),
          (top - 0.003, mix(z, lip, 0.716)),
          (top, mix(z, lip, 0.864)),
          (top - 0.004, lip - 0.019),
          (top - 0.012, lip - 0.004),
          (top - 0.018, lip),
          (top - 0.024, lip - 0.003),
          (top - 0.028, lip - 0.015),
          (top - 0.028, setback),
          (0.746, setback - 0.008),
          (0.627, -0.591),
          (0.587, -0.655),
          (0.587, z - 0.075),
          (0.755, z - 0.053),
        ]
      ]
    )
  closed('DashTop', rows, m['skin'], p)
  # The black baffle meets the five round cases above the lower shelf.
  for k, s in [('L', -1), ('R', 1)]:
    closed(
      'HoodReturn' + k,
      [
        [(x + u * w, h + v * b, z - 0.068 * v * 0.182) for u, v in oval(40, 0.736)]
        for x, w, h, b, z in [
          (-0.338 + s * 0.285, 0.021, 0.808, 0.071, -0.501),
          (-0.338 + s * 0.29, 0.016, 0.811, 0.076, -0.484),
          (-0.338 + s * 0.29, 0.015, 0.814, 0.073, -0.456),
          (-0.338 + s * 0.292, 0.012, 0.824, 0.054, -0.446),
          (-0.338 + s * 0.292, 0.009, 0.834, 0.034, -0.443),
        ]
      ],
      m['skin'],
      p,
    )
  # Return the upper pad into the passenger face.
  face = []
  for x in samples(-0.058, 0.681, 54):
    h = 0.844 - 0.018 * (x / 0.716) ** 2 + 0.021 * (1 - smooth((x + 0.058) / 0.067))
    face.append(
      [
        (x, y, z)
        for y, z in [
          (0.734, -0.508),
          (0.728, -0.478),
          (0.737, -0.451),
          (0.757, -0.434),
          (h - 0.047, -0.426),
          (h - 0.029, -0.431),
          (h - 0.021, -0.439),
          (h - 0.02, -0.485),
        ]
      ]
    )
  closed('DashBrow', face, m['skin'], p)
  block('DashCore', (0, 0.674, -0.532), (1.359, 0.154, 0.146), m['skin'], p, 0.027)
  block('SwitchPanel', (0, 0.665, -0.462), (1.344, 0.089, 0.023), m['rubber'], p, 0.0082)
  block('HeaterSupport', (0.167, 0.718, -0.457), (0.15, 0.046, 0.032), m['skin'], p, 0.008)
  block('OilShelf', (-0.337, 0.746, -0.466), (0.604, 0.044, 0.048), m['gasket'], p, 0.016)
  for k, a, b in [('L', -0.677, -0.106), ('C', -0.105, 0.115), ('R', 0.116, 0.679)]:
    closed(
      'KneeBar' + k,
      [
        [(x, 0.597 + 0.025 * v * r, -0.462 + 0.026 * u * r) for u, v in oval(24, 0.651)]
        for x, r in [
          (a, 0.868),
          (a + 0.002, 0.982),
          (a + 0.009, 1),
          (b - 0.009, 1),
          (b - 0.002, 0.982),
          (b, 0.868),
        ]
      ],
      m['skin'],
      p,
    )
  block('GloveLid', (0.414, 0.674, -0.454), (0.343, 0.129, 0.032), m['skin'], p, 0.009)
  block('Compartment', (0.414, 0.67, -0.437), (0.333, 0.088, 0.004), m['rubber'], p, 0.0017)
  rail('LidOpening', [(0.25, 0.707, -0.434), (0.574, 0.707, -0.434)], 0.0016, m['seal'], p)
  rail('DashJoint', [r[3] for r in rows], 0.00145, m['rubber'], p)
  for s, k in [(-1, 'L'), (1, 'R')]:
    segment = [r[2] for r in rows if 0.096 < r[2][0] * s < 0.542]
    rail('Demister' + k, [(x, y + 0.002, z + 0.009) for x, y, z in segment], 0.0056, m['gasket'], p)
    for j in (-1, 1):
      rail(
        'DemisterRib' + k + str(j),
        [(x, y + 0.007, z + 0.009 + j * 0.002) for x, y, z in segment],
        0.0008,
        m['thread'],
        p,
        steps=6,
      )


def ducts(tag, p, m, x, y, z, w, twice=False):
  # Thin through slats ahead of the fixed verticals and the ribbed thumbwheel.
  n = mount(tag + 'Housing', (x, y, z), p)
  n.rotation_euler.x = -0.201 if twice else -0.093
  w *= 0.5
  block(tag + 'Trim', (0, 0, -0.015), (2 * w, 0.072, 0.036), m['rubber'], n, 0.0067)
  block(tag + 'Recess', (0, 0, 0.002), (2 * w - 0.008, 0.064, 0.009), m['seal'], n, 0.004)
  wall = 0.003 if twice else 0.009
  for j, h in enumerate([-0.016, 0, 0.016]):
    block(
      tag + 'Slat' + str(j),
      (-wall * 0.5, h, 0.011),
      (w * 2 - 0.012 - wall, 0.0023, 0.011),
      m['thread'],
      n,
      0.00091,
      angles=(0.181, 0, 0),
    )
  for j, a in enumerate(samples(-w + 0.025, w - 0.026, 6 if twice else 2)):
    block(tag + 'Vane' + str(j), (a, 0, 0.008), (0.002, 0.061, 0.003), m['lug'], n, 0.0005)
  for j, a in enumerate([-0.25 * w * 2, 0.25 * w * 2] if twice else [-0.004]):
    block(tag + 'Slide' + str(j), (a, -0.001, 0.016), (0.031, 0.009, 0.012), m['lug'], n, 0.0035)
    for i in range(3):
      block(
        tag + 'SlideRib' + str(j) + str(i),
        (a, (i - 1) * 0.002 - 0.001, 0.022),
        (0.023, 0.00067, 0.001),
        m['thread'],
        n,
        0.00031,
      )
  if twice:
    block('VentSplit', (0, 0, 0.013), (0.005, 0.06, 0.016), m['skin'], n, 0.0023)
  else:
    block(tag + 'Roll', (w - 0.009, 0, 0.011), (0.005, 0.045, 0.01), m['skin'], n, 0.0024)
    for j, v in enumerate([-0.028, 0.028]):
      pin(tag + 'Dot' + str(j), n, m['stitch'], w - 0.009, v, 0.00145, 0.012, 0.004)


def rotor(tag, p, m, x, y, z, r, mark=None):
  lathe(
    tag,
    [
      (-0.008, 0.001),
      (-0.006, r * 0.967),
      (0.001, r * 1.06),
      (0.004, r * 1.03),
      (0.009, r * 0.816),
      (0.018, r * 0.951),
      (0.023, r * 0.858),
      (0.024, 0.00082),
    ],
    m['gasket'],
    p,
    axis=2,
    center=(x, y, z),
    steps=36,
  )
  if mark:
    ink = Ink(z + 0.02417)
    ink.text(mark, x, y, r * 0.71, weight=0.144)
    ink.apply(tag + 'Mark', m['stitch'], p)


def heat(p, m):
  h = mount('Heat', (-0.006, 0.661, -0.446), p)
  block('SlideBezel', (0, 0, -0.003), (0.204, 0.073, 0.01), m['skin'], h, 0.004)
  block('HeaterPlate', (0, 0, 0.001), (0.198, 0.067, 0.007), m['gasket'], h, 0.0027)
  ink = Ink(0.005)
  for j in range(4):
    block(
      'HeaterSlit' + str(j),
      (-0.089 + 0.0038 * j, 0, 0.005),
      (0.0016, 0.028, 0.002),
      m['liner'],
      h,
      0.0006,
    )
  for s, k, x in [(-1, 'Fan', -0.037), (1, 'Heat', 0.052)]:
    rotor(k + 'Knob', h, m, x, 0, 0.007, 0.0129)
    for j, t in enumerate(samples(pi * 1.21, -0.622, 4)):
      ink.text(str(j) if s < 0 else str(16 + j * 3), x + 0.019 * cos(t), 0.019 * sin(t), 0.00305)
    rail(
      k + 'Notch', [(x - 0.009, -0.007, 0.031), (x - 0.006, -0.004, 0.031)], 0.00087, m['stitch'], h
    )
    x = 0.086 if s > 0 else -0.063
    block(k + 'Switch', (x, 0, 0.008), (0.015, 0.027, 0.011), m['rubber'], h, 0.0021)
    line = Ink(0.01366)
    line.text('W' if s > 0 else 'O', x, 0, 0.006)
    line.apply(k + 'Symbol', m['stitch'], h)
    block(k + 'Track', (0.009, s * 0.009, 0.005), (0.055, 0.008, 0.004), m['liner'], h, 0.0018)
    block(k + 'Lever', (-0.012, s * 0.009, 0.011), (0.018, 0.011, 0.016), m['rubber'], h, 0.0021)
    for sign in (-1, 1):
      rail(
        k + 'Triangle' + str(sign),
        [
          (-0.012, s * 0.012, 0.019),
          (-0.012 + 0.003 * sign, s * 0.006, 0.019),
          (-0.012, s * 0.006, 0.019),
        ],
        0.00051,
        m['stitch'],
        h,
        steps=5,
      )
  for j in range(12):
    ink.line((-0.012 + j * 0.0038, -0.002), (-0.012 + j * 0.0038, 0.002), 0.0016)
  ink.apply('HeaterScales', m['stitch'], h)


def switches(p, m):
  for k, x in [('Left', -0.617), ('Right', 0.629)]:
    ducts(k, p, m, x, 0.665, -0.448, 0.093)
  ducts('Central', p, m, 0.101, 0.782, -0.422, 0.194, True)
  for tag, x, d in [('Glove', 0.264, -0.428), ('Ignition', -0.459, -0.438)]:
    r = 0.013 if x > 0 else 0.031
    pin(tag + 'Surround', p, m['rubber'], x, 0.72 if x > 0 else 0.674, r, d, 0.022)
    lathe(
      tag + 'Bezel',
      [(-0.009, 0.004), (-0.009, 0.009), (0.004, 0.0081), (0.005, 0.0056), (0.002, 0.004)],
      m['lug'],
      p,
      axis=2,
      center=(x, 0.72 if x > 0 else 0.674, d),
      steps=32,
    )
    block(
      tag + 'Keyhole',
      (x, 0.72 if x > 0 else 0.674, d + 0.002),
      (0.0019, 0.01, 0.0031),
      m['liner'],
      p,
      0.00081,
      angles=(0, 0, 0.131),
    )
  rotor('Lamps', p, m, -0.517, 0.674, -0.449, 0.014, 'O')
  rotor('CableLeft', p, m, -0.623, 0.738, -0.444, 0.011)
  for i, x in enumerate([0.124, 0.155, 0.187, 0.219]):
    if i < 2:
      pin('Blank' + str(i), p, m['rubber'], x, 0.716, 0.011, -0.437, 0.024)
    else:
      rotor('Fog' if i == 2 else 'Power', p, m, x, 0.716, -0.447, 0.011, 'F' if i == 2 else None)
  # Unoccupied 1-DIN pocket, with a distinct rear panel and rolled opening.
  block('PocketEnd', (0.17, 0.661, -0.447), (0.137, 0.064, 0.006), m['liner'], p, 0.002)
  sheet(
    'OpenBin',
    [
      [(0.17 + 0.072 * u * r, 0.661 + 0.034 * v * r, z) for u, v in oval(40, 0.204)]
      for r, z in [
        (0.892, -0.449),
        (0.929, -0.421),
        (0.95, -0.417),
        (0.987, -0.416),
        (1, -0.421),
        (1, -0.451),
      ]
    ],
    m['gasket'],
    p,
    wrap=True,
    flip=True,
  )
  rail(
    'PocketEdge',
    [(0.17 + 0.07 * u, 0.661 + 0.033 * v, -0.417) for u, v in oval(40, 0.209)],
    0.0016,
    m['thread'],
    p,
    steps=6,
  )
  heat(p, m)
