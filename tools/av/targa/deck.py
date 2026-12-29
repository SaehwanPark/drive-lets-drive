"""Opening engine cover louvres, dark well and telescoping spoiler rails."""

from kit import block, mount, rail, sheet
from profiles import closed, samples, smooth

from .cap import skin
from .flank import BACK
from .hoop import seat


def vent(u, z, depth=0):
  # Blend onto the deck both sides of its junction with the rear glass surround.
  x = (0.391 - 0.124 * (z - 1.76)) * u
  if z < BACK:
    width = seat(1, 1, z)[0]
    y = seat(1, x / width, z)[1]
  else:
    a, b = 0.746, 0.82
    for _ in range(15):
      h = (a + b) * 0.5
      q = x / skin(1, h, fixed=False)[0]
      p = skin(q, h, fixed=False)
      if p[2] > z:
        a = h
      else:
        b = h
    y = p[1]
  return x, y + depth, z


def intakes(p, m):
  us = samples(-1, 1, 56)
  # Three convex slats. The dark recess remains visible even with the
  # spoiler raised. Small webs divide the air in the centre of each slot.
  for j, leading in enumerate((1.759, 1.835, 1.911)):
    lid = []
    for u in us:
      height = 0.002 + 0.021 * smooth((1 - abs(u)) / 0.106)
      radius = 1 - 0.079 * u**8
      lid.append(
        [
          vent(u, leading + t * radius, h * height + 0.002)
          for t, h in [
            (0, 0.028),
            (0.003, 0.24),
            (0.014, 0.57),
            (0.044, 1),
            (0.062, 0.947),
            (0.067, 0.884),
            (0.067, 0.728),
            (0.06, 0.651),
            (0.017, 0.227),
            (0.004, -0.07),
          ]
        ]
      )
    closed('Louvre' + str(j), lid, m['coat'], p)
    throat = [
      [vent(u, leading + t * (1 - 0.077 * u**8), d) for u in us]
      for t, d in [(0.006, 0.002), (0.034, 0.003), (0.069, 0.0032), (0.074, 0.0027)]
    ]
    sheet('VentBand' + str(j), throat, m['gloss'], p, flip=True)
    for i, q in enumerate([-0.848, -0.421, 0, 0.421, 0.848]):
      x, y, z = vent(q, leading + 0.046, 0.002)
      block(
        f'SplitAir{j}x{i}',
        (x, y, z),
        (0.007, 0.021, 0.039),
        m['seat'],
        p,
        0.0028,
        angles=(0.361, 0, 0),
      )
  for s, k in [(-1, 'L'), (1, 'R')]:
    rail(
      'VentSeam' + k,
      [vent(s, z, 0.0018) for z in samples(1.759, 1.983, 24)],
      0.00215,
      m['gasket'],
      p,
    )


def wing(p, m):
  pivot = (0, 0.759, 1.991)
  pin = mount('Tailplane', pivot, p)
  pin['raiseMetres'] = 0.061
  pin['travelRadians'] = 0.292
  tip = mount('WingRoot', [-v for v in pivot], pin)
  # Tucked shelf and scissor covers left behind as the carrier rises.
  arc = samples(-1, 1, 80)
  for s, k in [(-1, 'L'), (1, 'R')]:
    x, y, z = skin(0.351 * s, 0.745, fixed=False)
    block(
      'WingShoe' + k,
      (x, y - 0.043, z - 0.022),
      (0.103, 0.062, 0.059),
      m['gasket'],
      p,
      0.013,
      angles=(0.129, -s * 0.13, 0),
    )
    block(
      'WingTravel' + k,
      (x, y - 0.06, z - 0.013),
      (0.073, 0.119, 0.033),
      m['jacket'],
      tip,
      0.01,
      angles=(0.13, -s * 0.149, 0),
    )
    block(
      'WingClamp' + k,
      (x, y - 0.017, z - 0.014),
      (0.101, 0.035, 0.074),
      m['seat'],
      tip,
      0.011,
      angles=(0.249, -s * 0.152, -0.075 * s),
    )
    rail(
      'SplitCap' + k,
      [
        skin(s * (0.685 + 0.136 * t), 0.764 + 0.053 * t, 0.0008, fixed=False)
        for t in samples(0, 1, 21)
      ],
      0.0022,
      m['gasket'],
      p,
    )
  dark = [[skin(0.685 * u, h, 0.0016) for u in arc] for h in samples(0.699, 0.762, 22)]
  sheet('Well', dark, m['gasket'], p)
  top = []
  bottom = []
  for u in arc:
    q = u * 0.686

    # Narrow edge with a distinct kick up above the continuous lamp.
    def edge(h, dy, dz, q=q, u=u):
      x, y, z = skin(q, h, fixed=False)
      return x, y + dy, z + dz - 0.009 * u**8

    top.append(
      [
        edge(h, y, z)
        for h, y, z in [
          (0.764, 0.0015, -0.003),
          (0.76, 0.0035, 0.001),
          (0.749, 0.0055, 0.003),
          (0.737, 0.008, 0.004),
          (0.719, 0.015, 0.012),
          (0.713, 0.013, 0.016),
          (0.707, 0.008, 0.017),
          (0.702, 0, 0.015),
        ]
      ]
    )
    bottom.append(
      [
        top[-1][0],
        edge(0.756, -0.009, -0.009),
        edge(0.745, -0.014, -0.005),
        edge(0.72, -0.006, 0),
        edge(0.704, -0.003, 0.01),
        top[-1][-1],
      ]
    )
  sheet('RearWing', top, m['coat'], tip)
  sheet('WingUnderside', bottom, m['gloss'], tip, flip=True)
  for j, k in [(0, 'L'), (-1, 'R')]:
    cap = top[j] + bottom[j][-2:0:-1]
    closed('FoilEnd' + k, [cap, [(x * 0.996, y, z) for x, y, z in cap]], m['coat'], tip)
    rail('WingEndShut' + k, top[j], 0.00173, m['gasket'], tip)
  rail('WingRubber', [r[0] for r in top], 0.0018, m['seal'], tip)
  rail('AerodynamicLip', [r[-1] for r in top], 0.0016, m['seal'], tip)
