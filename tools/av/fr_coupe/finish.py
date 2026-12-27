from math import pi
from arches import HANDS
from interior import cabin
from kit import block, rail, mount
from street import Surround, column, stitch
from fourdoor import console, dial
from twodoor import chassis, jet, lower
from .sickle import shape


def dash(spec, p, m, c, w, cluster):
  console(p, m, c, w, False, m['rim'] if cluster else m['trim'])
  block('Stack', (c, -0.467, -0.683), (0.284, 0.334, 0.193), m['rim'] if cluster else m['trim'], p, 0.04)
  for i in range(3):
    jet('Pod' + str(i), p, m, c + 0.089 * (i - 1), -0.346, -0.571, 0.037 if cluster else 0.029)
    dial(p, m, c + 0.073 * (i - 1), -0.505, -0.566, 0.029, i)
  block('Radio', (c, -0.435, -0.572), (0.219, 0.071, 0.028), m['gasket'], p, 0.011)
  block('Display', (c - 0.017, -0.425, -0.553), (0.117, 0.017, 0.007), m['lens'], p, 0.003)
  for i in [-1, 1]:
    dial(p, m, c + i * 0.086, -0.44, -0.549, 0.015, i + 7)
  if cluster:
    rail(
      'BoostArm',
      [(-0.372, -0.197, -0.637), (-0.351, -0.212, -0.607), (-0.332, -0.212, -0.601)],
      0.016,
      m['seal'],
      p,
    )
    jet('Auxiliary', p, m, -0.322, -0.196, -0.562, 0.046, False)
    pointer = mount('LoadPointer', (-0.322, -0.196, -0.552), p)
    block('Marker', (0.015, 0, 0), (0.037, 0.0029, 0.0019), m['needle'], pointer, 0.0008)
  else:
    rail(
      'StackBead',
      [
        (c - 0.139, -0.573, -0.571),
        (c - 0.141, -0.331, -0.593),
        (c, -0.286, -0.608),
        (c + 0.141, -0.331, -0.593),
        (c + 0.14, -0.573, -0.571),
      ],
      0.009,
      m['rim'],
      p,
    )


def complete(spec, body, p, m, variant):
  turned = variant == 'knife'
  skin = shape(spec, p, m)
  panel, deck, f = skin
  front, rear = chassis(p, m, skin, False)
  lower(p, m, front, False)
  for h, k in HANDS:
    stitch(
      'Style' + k,
      panel,
      p,
      m,
      h,
      [
        (0.629, -1.982),
        (0.752, -1.59),
        (0.792, -1.029),
        (0.779, -0.491),
        (0.814, 0.456),
        (0.893, 1.224),
        (0.852, 1.979),
      ],
      0.0037,
      'dark',
      0.002,
    )
    stitch(
      'Sill' + k,
      panel,
      p,
      m,
      h,
      [(0.238, -0.927), (0.199, -0.74), (0.194, 0.722), (0.254, 0.899)],
      0.014,
      'coat',
      0.013,
    )
  from .knife import layered
  from .oval import smoked

  (layered if turned else smoked)(p, m, panel, f, front, rear)
  block('Middle', (0, 0.953, 1.676), (0.273, 0.027, 0.027), m['stop'], p, 0.009, (-0.27, 0, 0))
  spokes = (-0.622, pi + 0.622, 1.5 * pi) if turned else (-0.515, pi + 0.515, 1.389 * pi, 1.611 * pi)
  group = cabin(spec, body, m, lambda *a: dash(*a, turned), 'reach', spokes, Surround(1.04, 'trim'))
  column(group, 0.439, 0.334)
