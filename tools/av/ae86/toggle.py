"""Flatten the front shoulders. Twin shallow round direction controls."""

from kit import block, rail, lathe
from surface import steps
from .press import shoulder
from .dash import side, continuous
from . import dash


def line(z):
  y, w = shoulder(z)
  return y - 0.011 * max(0, 1 - ((z + 0.905) / 0.52) ** 2) ** 2, w


def crown(z):
  return 0.014


def finish(p, m, at, t, s):
  rail(
    'HoodCut' + t,
    [at(line(z)[0] + 0.002, z, 0.001) for z in steps(78, -1.624, -0.728)],
    0.0024,
    m['gasket'],
    p,
  )
  rail(
    'QuarterCut' + t,
    [at(0.829 + v * 0.46, 0.567 - v * 0.053, 0.003) for v in steps(42)],
    0.003,
    m['seal'],
    p,
  )
  rail('BrowEdge' + t, [at(0.835, z, 0.008) for z in steps(55, -0.621, 0.465)], 0.005, m['rim'], p)


def panel(spec, p, m, c, half):
  dash.panel(spec, p, m, c, half, True)
  block('VentPanel', (0.241, -0.298, -0.584), (0.097, 0.178, 0.062), m['seat'], p, 0.012)
  for i in range(2):
    y = -0.255 - i * 0.083
    lathe(
      'Air' + str(i),
      [(-0.035, 0.001), (-0.034, 0.039), (0.012, 0.038), (0.013, 0.031), (0.003, 0.001)],
      m['gasket'],
      p,
      center=(0.243, y, -0.563),
      axis=2,
      steps=36,
    )
    for j in range(-2, 3):
      block(
        'Baffle' + str(i) + str(j),
        (0.243, y + j * 0.01, -0.55),
        (0.058 - 0.007 * abs(j), 0.002, 0.009),
        m['stitch'],
        p,
        0.0007,
      )
  for j in range(3):
    block(
      'Knurl' + str(j), (-0.208 - j * 0.027, -0.301, -0.581), (0.019, 0.026, 0.026), m['seal'], p, 0.004
    )
    block(
      'Dot' + str(j), (-0.208 - j * 0.027, -0.297, -0.567), (0.009, 0.003, 0.002), m['detail'], p, 0.0006
    )
  for s in [-1, 1]:
    rail(
      'Lip' + str(s),
      [(s * 0.186, -0.218, -0.543), (s * 0.196, -0.229, -0.544), (s * 0.197, -0.337, -0.562)],
      0.003,
      m['cloth'],
      p,
    )


__all__ = ['line', 'crown', 'finish', 'panel', 'side', 'continuous']
