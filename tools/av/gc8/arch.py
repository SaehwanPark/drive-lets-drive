"""A continuous pressed base, swept cheek pieces and a single thin foil."""

from kit import sheet, block, mesh
from surface import steps


def opening(u, t):
  rear = max(0, 1 - abs(u - 0.747) / 0.253)
  front = max(0, 1 - abs(u - 0.046) / 0.046)
  return u + rear * (0.163 - 0.068 * t**6 - 0.038 * max(0, 1 - t * 6) ** 2) - 0.027 * front


def wing(p, m, optics=None):
  rows = []
  for u in steps(74, -1, 1):
    offset = -0.035 * u * u
    rows.append(
      [
        (0.686 * u, y + offset, z - 0.046 * u * u)
        for y, z in [
          (0.956, 1.754),
          (1.004, 1.793),
          (1.037, 1.956),
          (1.049, 2.042),
          (1.035, 2.085),
          (0.956, 2.093),
          (0.925, 2.037),
          (0.925, 1.821),
        ]
      ]
    )
  sheet('Plinth', rows, m['coat'], p, wrap=True)
  for s in [-1, 1]:
    profile = [
      (0.91, 1.738, 0.624),
      (0.995, 1.743, 0.641),
      (1.244, 1.873, 0.711),
      (1.271, 1.913, 0.718),
      (1.26, 2.103, 0.716),
      (1.187, 2.093, 0.699),
      (0.991, 2.05, 0.663),
      (0.911, 2.056, 0.637),
    ]
    points = [
      (s * (x - i * (0.183 if y < 1.154 else 0.128)), y, z) for i in range(2) for y, z, x in profile
    ]
    n = len(profile)
    mesh(
      'Cheek' + str(s),
      points,
      [list(range(n)), list(range(n, 2 * n))]
      + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)],
      m['coat'],
      p,
      closed=True,
      bevel=0.013,
    )
  sheet(
    'Spoiler',
    [
      [
        (u * 0.652, y - 0.012 * u * u, z + 0.021 * u * u)
        for y, z in [
          (1.235, 1.876),
          (1.255, 1.897),
          (1.268, 1.966),
          (1.268, 2.064),
          (1.257, 2.087),
          (1.231, 2.059),
          (1.226, 1.936),
        ]
      ]
      for u in steps(52, -1, 1)
    ],
    m['coat'],
    p,
    wrap=True,
  )
  if optics:
    optics.high(p, m)
    return
  block('StopRim', (0, 1.005, 2.09), (0.35, 0.044, 0.025), m['lacquer'], p, 0.009)
  block('CenterStop', (0, 1.005, 2.1), (0.325, 0.025, 0.012), m['stop'], p, 0.005)
