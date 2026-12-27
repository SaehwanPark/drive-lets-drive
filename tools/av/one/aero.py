"""Hinge bases stay in the coach frame. An opening DRS closes both banks."""

from arches import HANDS, fin
from kit import mount, rail, sheet
from surface import steps
from .skin import patch, crown


def rear(p, m):
  for s, k in HANDS:
    fin(
      'Pylon' + k,
      s * 0.368,
      0.043,
      [(0.662, 1.966), (0.691, 2.183), (0.925, 2.133), (0.93, 2.054), (0.785, 2.081)],
      m['carbon'],
      p,
      0.006,
    )
    fin(
      'Upright' + k,
      s * 0.361,
      0.017,
      [(0.749, 1.996), (0.923, 2.082), (0.909, 2.104), (0.738, 2.03)],
      m['alloy'],
      p,
    )

  def wing(x):
    a = (x / 0.91) ** 2
    return [
      (x, y - 0.052 * a, z + 0.041 * a)
      for y, z in [
        (0.917, 2.015),
        (0.929, 1.965),
        (0.942, 1.962),
        (0.948, 2.077),
        (0.952, 2.156),
        (0.942, 2.159),
        (0.922, 2.091),
      ]
    ]

  sheet('Wing', [wing(x) for x in steps(60, -0.914, 0.914)], m['coat'], p, wrap=True)
  for h, k in HANDS:
    fin(
      'WingCap' + k,
      h * 0.913,
      0.014,
      [(0.866, 2.055), (0.879, 2.007), (0.898, 2.009), (0.904, 2.18), (0.887, 2.199)],
      m['carbon'],
      p,
      0.005,
    )
  hinge = mount('DragPivot', (0, 0.961, 2.211), p)
  fin(
    'MainPlane',
    0,
    1.263,
    [
      (-0.005, -0.009),
      (0.011, -0.012),
      (0.018, 0.033),
      (0.016, 0.134),
      (0.012, 0.156),
      (0.002, 0.157),
      (-0.009, 0.07),
    ],
    m['coat'],
    hinge,
    0.003,
  )
  rail('Trailing', [(-0.619, 0.015, 0.153), (0.619, 0.015, 0.153)], 0.004, m['carbon'], hinge)
  for s, k in HANDS:
    fin(
      'Stay' + k,
      s * 0.513,
      0.021,
      [(0.91, 2.092), (0.926, 2.107), (0.938, 2.199), (0.94, 2.228), (0.911, 2.22)],
      m['carbon'],
      p,
      0.004,
    )
    fin(
      'Boss' + k,
      s * 0.513,
      0.019,
      [(0.933, 2.194), (0.947, 2.201), (0.946, 2.22), (0.933, 2.229)],
      m['alloy'],
      p,
      0.003,
    )


def louvres(p, m, top):
  for s, k in HANDS:
    at = crown(top, s)
    patch(
      'Duct' + k,
      p,
      at,
      [(0.674, -1.56), (0.983, -1.574), (0.978, -1.006), (0.697, -1.026)],
      m['gasket'],
      (0, 1, 0),
      m['carbon'],
      0.007,
    )
    for j in range(5):
      z = -1.541 + j * 0.104
      y = [0.809, 0.819, 0.821, 0.82, 0.814][j]
      base = mount('Vent' + k + str(j), (s * 0.782, y, z), p)
      fin(
        'Vane' + k + str(j),
        0,
        0.248,
        [(-0.003, 0.001), (0.004, 0.002), (0.009, 0.031), (0.006, 0.093), (-0.001, 0.093), (-0.004, 0.029)],
        m['coat'],
        base,
        0.0017,
      )
      rail(
        'Lip' + k + str(j), [(-0.116, 0.005, 0.09), (0.116, 0.005, 0.09)], 0.0022, m['blade'], base, steps=6
      )
