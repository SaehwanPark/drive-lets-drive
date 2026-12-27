"""Jet pipe, waste gates, diffuser fences and the swept leading tray."""

from kit import lathe, rail, block, sheet
from arches import HANDS, fin
from surface import steps


def tunnel(p, m):
  for tag, x, y, r in [
    ('Main', 0, 0.297, 0.088),
    ('Port', -0.058, 0.183, 0.025),
    ('Starboard', 0.058, 0.183, 0.025),
  ]:
    lathe(
      'Port' + tag,
      [(-0.016, 0.89 * r), (0.041, 0.89 * r), (0.043, r), (0.035, 1.04 * r), (-0.008, 1.028 * r)],
      m['warm'],
      p,
      2,
      (x, y, 2.33),
    )
    lathe(
      'Return' + tag,
      [(0.028, 0.88 * r), (0.041, 0.868 * r), (0.042, 0.935 * r), (0.032, 0.959 * r)],
      m['alloy'],
      p,
      2,
      (x, y, 2.33),
    )
    block('Black' + tag, (x, y, 2.328), (2 * r, 2 * r, 0.008), m['gasket'], p, 0.003)
  block('Grate', (0, 0.309, 2.317), (0.255, 0.311, 0.016), m['carbon'], p, 0.007)
  for h, k in HANDS:
    for i, x in enumerate([0.141, 0.32, 0.493, 0.674]):
      z = (2.3826 if p.get('finish') else 2.378) - 0.223 * x * x
      fin(
        'Split' + k + str(i),
        h * x,
        0.017,
        [(0.069, 1.901), (0.253, z - 0.043), (0.284, z), (0.123, z - 0.012), (0.067, z - 0.081)],
        m['carbon'],
        p,
        0.003,
      )
    rail(
      'TailPipe' + k,
      [
        (h * x, y, 2.362 - 0.219 * x * x)
        for x, y in [(0.128, 0.277), (0.236, 0.288), (0.569, 0.28), (0.698, 0.238), (0.763, 0.115)]
      ],
      0.014,
      m['blade'],
      p,
    )
    rail(
      'Chin' + k,
      [(h * x, 0.095 + 0.033 * x, -2.361 + 0.242 * x**3) for x in steps(21, 0, 0.918)],
      0.017,
      m['carbon'],
      p,
    )
    sheet(
      'Undertray' + k,
      [
        [(h * x, 0.097 + 0.033 * x, -2.361 + 0.242 * x**3), (h * x, 0.131, -1.899)]
        for x in steps(28, 0, 0.917)
      ],
      m['carbon'],
      p,
      flip=h < 0,
    )
    rail(
      'End' + k,
      [
        (h * 0.917, 0.128, -2.172),
        (h * 0.931, 0.131, -2.085),
        (h * 0.945, 0.136, -1.935),
        (h * 0.946, 0.142, -1.769),
      ],
      0.016,
      m['carbon'],
      p,
    )
