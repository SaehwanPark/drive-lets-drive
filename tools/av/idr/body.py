"""Common hard points, articulated upper element, lower diffuser and undertray."""

from kit import block, mount, lathe
from arches import HANDS, fin
from . import arches, ribs, cockpit, clearance


def aero(p, m, low):
  pivot = mount('DragPivot', (0, 0.895, 2.412), p)
  pivot.rotation_euler.x = -0.37
  pivot['openRadians'] = 0.335
  pivot['closedRadians'] = -0.37
  # Pressure face is below the hinge. Gap at both journals is intentional.
  fin(
    'MainPlane',
    0,
    2.282,
    [
      (0.005, -0.193),
      (0.013, -0.169),
      (0.016, -0.094),
      (0.012, 0.036),
      (0.004, 0.194),
      (-0.004, 0.194),
      (-0.011, 0.042),
      (-0.022, -0.095),
      (-0.021, -0.14),
      (-0.011, -0.181),
    ],
    m['carbon'],
    pivot,
    0.003,
  )
  fin(
    'Lip',
    0,
    2.281,
    [(0.003, 0.172), (0.011, 0.193), (0.01, 0.196), (0.002, 0.188)],
    m['aqua'],
    pivot,
    0.001,
  )
  fin(
    'Venturi',
    0,
    1.352,
    [
      (0.038, -2.238),
      (0.038, 1.275),
      (0.276, 2.405),
      (0.283, 2.406),
      (0.259, 2.19),
      (0.118, 1.266),
      (0.094, -1.807),
    ],
    m['carbon'],
    p,
  )
  for h, k in HANDS:
    fin(
      'Fence' + k,
      h * 1.16,
      0.018,
      [(0.544, 2.393), (0.62, 2.301), (0.806, 2.237), (0.968, 2.227), (0.979, 2.6095), (0.56, 2.6095)],
      m['carbon'],
      p,
      0.003,
    )
    lathe(
      'AxleCap' + k,
      [
        (h * x, r) for x, r in [(1.143, 0.002), (1.171, 0.002), (1.172, 0.014), (1.17, 0.02), (1.144, 0.02)]
      ],
      m['dark'],
      p,
      center=(0, 0.895, 2.412),
      steps=24,
    )
    if low:
      fin(
        'Swan' + k,
        h * 0.337,
        0.027,
        [
          (0.468, 1.581),
          (0.483, 1.737),
          (0.89, 2.178),
          (0.924, 2.193),
          (0.935, 2.318),
          (0.962, 2.311),
          (0.965, 2.153),
          (0.944, 2.108),
        ],
        m['graphite'],
        p,
      )
    else:
      fin(
        'Bow' + k,
        h * 0.398,
        0.036,
        [(0.391, 1.726), (0.435, 1.893), (0.789, 2.302), (0.807, 2.361), (0.824, 2.314), (0.791, 2.231)],
        m['graphite'],
        p,
      )
    for j in range(3):
      fin(
        'Blade' + k + str(j),
        h * (0.168 + 0.246 * j),
        0.015,
        [(0.036, 1.483), (0.045, 2.494), (0.217, 2.512), (0.331, 2.242), (0.22, 1.89)],
        m['graphite'],
        p,
        0.002,
      )
    block('Wick' + k, (h * 0.979, 0.083, 0.046), (0.38, 0.045, 1.986), m['carbon'], p, 0.016)
    for i in range(2):
      block(
        'Pin' + k + str(i),
        (h * 1.171, 0.891 + i * 0.035, 2.342),
        (0.004, 0.012, 0.012),
        m['rim'],
        p,
        0.0008,
      )
  fin(
    'LowerPlane',
    0,
    2.305,
    [(0.655, 2.095), (0.691, 2.244), (0.724, 2.521), (0.699, 2.527), (0.631, 2.274), (0.625, 2.138)],
    m['carbon'],
    p,
  )
  block('FogSeat', (0, 0.299, 2.46), (0.161, 0.085, 0.062), m['gloss'], p, 0.015)
  for i in range(-4, 5):
    block('Rain' + str(i), (i * 0.014, 0.299, 2.492), (0.008, 0.048, 0.005), m['run'], p, 0.002)


def finish(spec, body, p, m, variant):
  if variant not in ('arches', 'ribs', 'spline', 'wrap', 'sill', 'pan'):
    raise ValueError(variant)
  low = variant in ('arches', 'spline', 'sill', 'pan')
  refit = variant in ('spline', 'wrap', 'sill', 'pan')
  surface = (arches if low else ribs).build(p, m, refit)
  aero(p, m, low)
  trim = cockpit.fit(spec, body, m, low, refit)
  if refit:
    clearance.shroud(spec, trim, m, variant, surface)
