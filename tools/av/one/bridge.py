"""A bank of controls mechanically seated in the fascia, facing the driver's eye."""

from kit import mount, block, lathe, rail
from surface import steps
from math import cos, sin


def grip(wheel, m, s, k, path, style):
  from mathutils import Vector

  pts = [Vector(p) for p in path]
  for _ in range(3):
    pts = [pts[0]] + [u.lerp(v, q) for u, v in zip(pts, pts[1:]) for q in (0.25, 0.75)] + [pts[-1]]
  # Keep the inside bend radius greater than the grip section.
  if style == 'saddle':
    pts = [(s * (0.081 + 0.064 * cos(a)), 0.088 * sin(a), 0.007) for a in steps(32, -1.6, 1.6)]
  if style == 'podium':
    from surface import cubic

    pts = [
      cubic(
        [
          (s * 0.081, -0.066, 0.006),
          (s * 0.168, -0.132, 0.006),
          (s * 0.156, 0.131, 0.008),
          (s * 0.081, 0.075, 0.008),
        ],
        t,
      )
      for t in steps(32)
    ]
  rail('Grip' + k, pts, 0.019, m['seat'], wheel, steps=18)
  rail(
    'Lace' + k,
    [(x - s * 0.002, y, z + 0.0185) for x, y, z in pts[4:-4]],
    0.00125,
    m['copper'],
    wheel,
    steps=8,
  )


def panel(p, m, layout, c):
  rise = 0.037 if layout == 'podium' else 0
  if layout == 'podium':
    block('Base', (0, -0.235, -0.59), (0.359, 0.093, 0.075), m['carbon'], p, 0.016)
  block('Collar', (0, -0.206 + rise, -0.592), (0.374, 0.152, 0.042), m['trim'], p, 0.013, (-0.19, 0, 0))
  block('DialFace', (0, -0.206 + rise, -0.57), (0.357, 0.136, 0.009), m['gasket'], p, 0.003, (-0.19, 0, 0))
  block('Cap', (0, -0.133 + rise, -0.624), (0.415, 0.02, 0.122), m['seat'], p, 0.009)
  if layout == 'saddle':
    block('Dash', (c, -0.389, -0.578), (1.43, 0.217, 0.252), m['fabric'], p, 0.029)
    block('Deck', (0.425, -0.293, -0.575), (0.413, 0.104, 0.192), m['seat'], p, 0.032)
    block('LeftDeck', (-0.3, -0.297, -0.575), (0.158, 0.107, 0.192), m['seat'], p, 0.028)
  else:
    block('Dash', (c, -0.364, -0.578), (1.43, 0.253, 0.252), m['fabric'], p, 0.047)
  rail(
    'Seam',
    [
      (c + x, (-0.296 if layout == 'saddle' else -0.26) - 0.032 * x * x, -0.461 - 0.024 * x * x)
      for x in steps(28, -0.696, 0.696)
    ],
    0.002,
    m['copper'],
    p,
  )
  for j, x in enumerate([-0.32, 0.659, 0.881]):
    block('Vent' + str(j), (x, -0.299, -0.451), (0.132, 0.044, 0.032), m['gasket'], p, 0.014)
    for i in range(3):
      rail(
        'Blade' + str(j) + '_' + str(i),
        [(x + dx, -0.31 + 0.011 * i, -0.434) for dx in (-0.052, 0.052)],
        0.002,
        m['dark'],
        p,
        steps=8,
      )
    rail('Bar' + str(j), [(x - 0.012, -0.299, -0.433), (x + 0.011, -0.299, -0.433)], 0.003, m['alloy'], p)
  panel = mount('SwitchPanel', (0.373, -0.245, -0.473), p)
  panel.rotation_euler.z = -0.186
  panel.rotation_euler.x = -0.229
  if layout in ('halo', 'saddle', 'podium'):
    block('Surround', (0, 0, 0), (0.277, 0.122, 0.094), m['carbon'], panel, 0.027)
    block('Plinth', (0, 0, 0.045), (0.244, 0.086, 0.015), m['gloss'], panel, 0.006)
    for j in range(3):
      axis = ((j - 1) * 0.075, 0, 0.05)
      base = mount('Control' + str(j), axis, panel)
      lathe(
        'EdgeKnob' + str(j),
        [(0.002, 0.015), (0.003, 0.029), (0.011, 0.029), (0.011, 0.018)],
        m['rim'],
        base,
        2,
        steps=48,
      )
      lathe(
        'Knob' + str(j),
        [(0, 0.003), (0.009, 0.022), (0.021, 0.022), (0.023, 0.003)],
        m['trim'],
        base,
        2,
        steps=40,
      )
      rail(
        'ArcKnob' + str(j),
        [(0.026 * cos(a), 0.026 * sin(a), 0.012) for a in steps(15, 0.87, 2.42)],
        0.0014,
        m['copper'],
        base,
      )
      rail('Pointer' + str(j), [(0, 0.013, 0.023), (0, 0.019, 0.023)], 0.0014, m['foil'], base)
  else:
    block('Housing', (0, -0.012, -0.019), (0.243, 0.212, 0.125), m['seat'], panel, 0.033)
    block('Face', (0, -0.012, 0.04), (0.206, 0.17, 0.018), m['carbon'], panel, 0.007)
    for j in range(2):
      x = (j - 0.5) * 0.092
      lathe(
        'VentWell' + str(j),
        [(0.045, 0.005), (0.047, 0.039), (0.058, 0.04), (0.059, 0.031), (0.052, 0.029)],
        m['rim'],
        panel,
        2,
        (x, 0.019, 0),
      )
      block('Plug' + str(j), (x, 0.019, 0.051), (0.057, 0.059, 0.008), m['gasket'], panel, 0.003)
      for k in range(3):
        rail(
          'Air' + str(j) + str(k),
          [(x + dx, 0.004 + 0.015 * k, 0.058) for dx in [-0.025, 0.025]],
          0.003,
          m['dark'],
          panel,
        )
    for j in range(4):
      x = (j - 1.5) * 0.042
      block('Key' + str(j), (x, -0.061, 0.053), (0.031, 0.036, 0.018), m['trim'], panel, 0.005)
      block(
        'Label' + str(j),
        (x, -0.053, 0.063),
        (0.017, 0.003, 0.003),
        m['copper'] if j == 1 else m['alloy'],
        panel,
        0.001,
      )
