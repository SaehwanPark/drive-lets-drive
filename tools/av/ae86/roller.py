"""Dip the reflector behind the crossbar, carrying the front edge round on a cylinder."""

from kit import block, sheet, mount, rail
from surface import steps
from math import sin, cos
from .duct import line, crown, finish, panel, side, continuous


def device(p, m, t):
  top = [
    [(x, 0.156 * z - 0.002 * (x / 0.142) ** 2, z) for x in steps(24, 0.142, -0.142)]
    for z in steps(23, -0.355, -0.009)
  ]
  sheet('BonnetLamp' + t, top, m['coat'], p)
  skirt = [
    [(x, -0.36 * sin(a), -0.36 * cos(a)) for x in steps(28, 0.142, -0.142)] for a in steps(18, 0.308, 0.154)
  ]
  sheet('Roll' + t, skirt, m['seal'], p)
  rail('Leading' + t, skirt[-1], 0.004, m['coat'], p)
  rail('Gutter' + t, skirt[0], 0.003, m['trim'], p)
  for s in [-1, 1]:
    sidewall = [
      [(s * 0.137, -r * sin(a), -r * cos(a)) for r in [0.055, 0.295, 0.333]]
      for a in steps(18, 0.179, 0.878)
    ]
    sheet('Sidewall' + t + str(s), sidewall, m['gasket'], p, flip=s > 0)
  optics = mount('Lamp' + t, parent=p)
  optics.rotation_euler.x = -0.586
  block('Baffle' + t, (0, 0.007, -0.293), (0.269, 0.167, 0.072), m['gasket'], optics, 0.015)
  block('Bezel' + t, (0, 0.009, -0.328), (0.249, 0.145, 0.015), m['rim'], optics, 0.006)
  block('Head_' + t, (0, 0.009, -0.337), (0.23, 0.119, 0.014), m['head'], optics, 0.005)
  for n in range(-7, 8):
    x = n * 0.014
    rail(
      'LensBar' + t + str(n), [(x, -0.042, -0.344), (x, 0.059, -0.344)], 0.0014, m['lens'], optics, steps=8
    )


__all__ = ['line', 'crown', 'finish', 'panel', 'side', 'continuous', 'device']
