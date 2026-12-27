"""Reusable cockpit hardware. Use the driver's eye coordinates under Cabin."""

from math import pi, cos, sin
from kit import block, lathe, rail
from surface import steps
from arches import HANDS


def sealed(spec, p, m):
  # Inner wheelhouse, behind full lock and 40 mm bump on either side.
  for w in spec['wheels']:
    x, _, z = w['center']
    block(
      'Tub' + w['label'],
      (0.441 if x > 0 else -0.441, 0.452, z),
      (0.021, 0.657, 0.843),
      m['liner'],
      p,
      0.009,
    )
  for h, k in HANDS:
    block('Pan' + k, (h * 0.613, 0.136, 0), (0.414, 0.046, 1.523), m['liner'], p, 0.018)


def watch(p, m, center, y, z):
  lathe(
    'Chronograph',
    [(-0.101, 0.001), (-0.101, 0.033), (-0.037, 0.061), (0.005, 0.063), (0.016, 0.053), (0.016, 0.001)],
    m['fabric'],
    p,
    axis=2,
    center=(center, y, z),
  )
  lathe(
    'Crystal',
    [(0.015, 0.001), (0.015, 0.049), (0.021, 0.048), (0.021, 0.001)],
    m['gloss'],
    p,
    axis=2,
    center=(center, y, z),
  )
  for i, t in enumerate(steps(12, 0, 2 * pi)[:-1]):
    block(
      'Mark' + str(i),
      (center + 0.04 * sin(t), y + 0.04 * cos(t), z + 0.022),
      (0.003, 0.008, 0.003),
      m['reflector'],
      p,
      0.001,
      (0, 0, -t),
    )
  rail(
    'Hand',
    [(center - 0.02, y + 0.022, z + 0.025), (center, y, z + 0.025), (center + 0.027, y + 0.014, z + 0.025)],
    0.0021,
    m['needle'],
    p,
  )


def dial(tag, p, m, x, y, z, r):
  lathe(
    tag + 'Ring',
    [(-0.036, 0.001), (-0.028, r), (0.011, r), (0.015, r - 0.004), (0.008, r - 0.005), (0.007, 0.001)],
    m['dark'],
    p,
    axis=2,
    center=(x, y, z),
  )
  lathe(
    tag + 'Dial',
    [(0.006, 0.001), (0.006, r - 0.004), (0.009, r - 0.005), (0.009, 0.001)],
    m['gloss'],
    p,
    axis=2,
    center=(x, y, z),
  )
  for i, t in enumerate(steps(10, -2.2, 2.2)):
    block(
      tag + 'Tick' + str(i),
      (x + 0.745 * r * sin(t), y + 0.745 * r * cos(t), z + 0.01),
      (0.002, 0.006, 0.002),
      m['detail'],
      p,
      0,
      (0, 0, -t),
    )


def shift(p, m, gauge):
  wheel = p.children_recursive
  hub = next(q for q in wheel if q.name == 'Handwheel')
  for h, k in HANDS:
    block(
      'Shift' + k,
      (h * 0.121, 0.025, -0.049),
      (0.035, 0.151, 0.018),
      m['dark'],
      hub,
      0.008,
      (0, h * 0.178, h * 0.157),
    )
    rail(
      'Stitch' + k,
      [(h * 0.156 * cos(t), 0.156 * sin(t), 0.016) for t in steps(22, -0.458, 0.46)],
      0.002,
      m['needle'],
      hub,
    )
  block('Index', (0, 0.156, 0), (0.013, 0.037, 0.037), m[gauge], hub, 0.005)
  return hub
