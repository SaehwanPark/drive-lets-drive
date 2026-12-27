"""Circular cheeks flank a recessed, vertical rectangular reflector."""

from math import sin, cos
from kit import block, rail, mount, sheet
from surface import steps
from .duct import line, crown, finish, panel, side, continuous


def device(p, m, t):
  skin = [
    [(x, 0.146 * z - 0.003 * (x / 0.143) ** 2, z) for x in steps(22, 0.143, -0.143)]
    for z in steps(28, -0.365, -0.008)
  ]
  sheet('Cover' + t, skin, m['coat'], p)
  rail('Fold' + t, skin[0], 0.004, m['coat'], p)
  rail('SealBeam' + t, [(x, y - 0.006, z + 0.003) for x, y, z in skin[0]], 0.003, m['gasket'], p)
  for s in (-1, 1):
    panels = [
      [
        (s * w, -r * sin(theta), -r * cos(theta))
        for w, r in [(0.134, 0.044), (0.141, 0.326), (0.138, 0.338), (0.127, 0.338)]
      ]
      for theta in steps(31, 0.163, 0.721)
    ]
    sheet('CheekLamp' + t + str(s), panels, m['gasket'], p, flip=s > 0)
    rail('EdgeLamp' + t + str(s), [r[-1] for r in panels], 0.003, m['trim'], p)
  glass = mount('Optic' + t, parent=p)
  glass.rotation_euler.x = -0.586
  block('Reflector' + t, (0, 0.065, -0.288), (0.269, 0.161, 0.059), m['seal'], glass, 0.014)
  block('Fitting' + t, (0, 0.065, -0.317), (0.242, 0.139, 0.015), m['reflector'], glass, 0.005)
  block('Head_' + t, (0, 0.065, -0.326), (0.226, 0.12, 0.013), m['head'], glass, 0.006)
  for j in range(-8, 9):
    x = 0.0126 * j
    rail(
      'Flute' + t + str(j),
      [(x, 0.011, -0.333), (x, 0.066, -0.334), (x, 0.118, -0.333)],
      0.0012,
      m['lens'],
      glass,
      steps=8,
    )


__all__ = ['line', 'crown', 'finish', 'panel', 'side', 'continuous', 'device']
