"""Draped fender lenses and a continuous channel between the two outlets."""

from kit import rail, block, lathe, sheet
from arches import HANDS, fin, optic, door, inset
from surface import steps
from tunnel import mouth
from .roof import shell


def channel(p, m, panel, at):
  for h, k in HANDS:
    optic(p, m, at, h, k, 0.625, -1.879, 0.122, 0.204, 0.093)
    door(p, m, panel, h, k, -0.649, 0.389, 0.761, 0.756)
    inset(
      'Intake' + k,
      p,
      m,
      lambda y, z: panel(h, y, z, 0.021),
      [(0.672, 0.557), (0.42, 0.491), (0.447, 0.651), (0.711, 0.774)],
      m['gloss'],
      0.012,
      'carbon',
    )
    rail('Hem' + k, [panel(h, 0.16, z, 0.009) for z in steps(44, -0.72, 0.747)], 0.033, m['carbon'], p)
    sheet(
      'Hood' + k,
      [
        [(x * h, y + 0.005, z1) for x, y, z1 in (at(u, z) for u in steps(24, 0, 0.446))]
        for z in steps(56, -2.166, -0.767)
      ],
      m['carbon'],
      p,
      flip=h > 0,
    )
    for j in range(3):
      rail(
        'Gills' + k + str(j),
        [
          (h * x, y + 0.01, z1) for x, y, z1 in (at(u, -1.234 + j * 0.077) for u in steps(20, 0.711, 0.952))
        ],
        0.018,
        m['gloss'],
        p,
      )


def front(p, m):
  def face(x, y, d):
    return x, y, -2.238 + 0.227 * (x / 0.725) ** 4 - d

  mouth('Middle', p, m, face, 0, 0.303, 0.788, 0.262, 0.051, lip='carbon', depth=0.028)
  for h, k in HANDS:
    mouth('Cooler' + k, p, m, face, h * 0.585, 0.296, 0.329, 0.258, 0.049, lip='gloss', slant=0.1 * h)
    rail(
      'Signal_F' + k, [face(x * h, 0.449, 0.032) for x in steps(28, 0.481, 0.708)], 0.012, m['signal'], p
    )
    for j in range(2):
      rail(
        'Cheek' + k + str(j),
        [
          (h * 0.792, 0.228 + j * 0.074, -2.055),
          (h * 0.85, 0.231 + j * 0.079, -1.947),
          (h * 0.892, 0.27 + j * 0.082, -1.844),
        ],
        0.016,
        m['carbon'],
        p,
      )
    for j in range(2):
      rail(
        'Bar' + k + str(j),
        [face(h * (0.19 + 0.137 * j), y, 0.026) for y in steps(5, 0.18, 0.425)],
        0.012,
        m['trim'],
        p,
      )
  rail('Chin', [face(x, 0.134, 0.016) for x in steps(74, -0.8, 0.8)], 0.021, m['carbon'], p)


def back(p, m, lens=None):
  def rear(x, y, d):
    return x, y, 2.244 - 0.179 * (x / 0.727) ** 4 + d

  def lamps(x, y, d):
    return x, y, 2.247 - 0.219 * (x / 0.805) ** 4 + d

  mouth('Tag', p, m, rear, 0, 0.42, 0.671, 0.165, 0.052, depth=0.017, lip='carbon', front=False)
  block('Registration', (0, 0.421, 2.257), (0.454, 0.123, 0.016), m['disc'], p, 0.005)
  fin(
    'Airfoil',
    0,
    1.681,
    [(1.203, 1.832), (1.231, 1.831), (1.277, 2.168), (1.258, 2.181), (1.206, 1.981)],
    m['carbon'],
    p,
  )
  for h, k in HANDS:
    fin(
      'Strut' + k,
      h * 0.477,
      0.033,
      [(0.785, 1.762), (0.811, 1.91), (1.24, 2.144), (1.21, 2.016)],
      m['carbon'],
      p,
    )
    fin(
      'End' + k,
      h * 0.845,
      0.021,
      [(1.243, 1.823), (1.301, 2.186), (1.158, 2.213), (1.131, 2.031)],
      m['carbon'],
      p,
    )
    mouth(
      'Pipe' + k,
      p,
      m,
      rear,
      h * 0.525,
      0.297,
      0.223,
      0.181,
      0.083,
      depth=0.021,
      lip='carbon',
      front=False,
      back='gloss',
    )
    lathe(
      'Tip' + k,
      [(2.16, 0.06), (2.251, 0.059), (2.26, 0.065), (2.169, 0.071)],
      m['rim'],
      p,
      axis=2,
      center=(h * 0.525, 0.296, 0),
    )
    lathe(
      'Core' + k,
      [(2.18, 0.003), (2.239, 0.002), (2.248, 0.058), (2.169, 0.059)],
      m['gasket'],
      p,
      axis=2,
      center=(h * 0.525, 0.296, 0),
    )
    if lens:
      lens(p, m, h, k)
    else:
      for n, y, d, r, a, b, mat in [
        ('Lens', 0.697, 0.007, 0.047, 0.288, 0.772, 'gloss'),
        ('Brake_', 0.715, 0.048, 0.014, 0.287, 0.784, 'stop'),
        ('Signal_R', 0.686, 0.052, 0.008, 0.545, 0.733, 'signal'),
      ]:
        rail(n + k, [lamps(h * x, y + 0.043 * (x - 0.32), d) for x in steps(40, a, b)], r, m[mat], p)
    rail('Marker' + k, [rear(h * x, 0.463, 0.026) for x in steps(32, 0.524, 0.689)], 0.011, m['run'], p)
    for j in range(3):
      fin(
        'Strake' + k + str(j),
        h * (0.08 + 0.125 * j),
        0.012,
        [
          (0.22, 2.037),
          (0.227, 2.2746 if lens else 2.268),
          (0.102, 2.2746 if lens else 2.264),
          (0.088, 1.889),
        ],
        m['trim'],
        p,
      )
  block('Floor', (0, 0.169, 2.151), (1.31, 0.116, 0.198), m['carbon'], p, 0.035)


def build(p, m):
  panel, at = shell(p, m)
  channel(p, m, panel, at)
  front(p, m)
  back(p, m)
