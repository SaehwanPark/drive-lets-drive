"""The sealed-beam carrier and lid are one folded sheet-metal box."""

from kit import block, rail, mount
from .duct import line, crown, finish, panel, side, continuous


def device(p, m, t):
  block('Plate' + t, (0, -0.03, -0.185), (0.287, 0.013, 0.359), m['coat'], p, 0.005, (-0.151, 0, 0))
  inset = mount('Carrier' + t, parent=p)
  inset.rotation_euler.x = -0.586
  block('Mask' + t, (0, 0.061, -0.309), (0.274, 0.159, 0.085), m['seal'], inset, 0.013)
  for s in (-1, 1):
    block(
      'Side' + t + str(s),
      (0.138 * s, 0.038, -0.266),
      (0.009, 0.126, 0.165),
      m['gasket'],
      inset,
      0.004,
      (-0.198, 0, 0),
    )
  block('Metal' + t, (0, 0.064, -0.352), (0.252, 0.143, 0.013), m['rim'], inset, 0.006)
  block('Head_' + t, (0, 0.064, -0.36), (0.232, 0.126, 0.012), m['head'], inset, 0.005)
  for j in range(-4, 5):
    rail(
      'Lenticule' + t + str(j),
      [(-0.106, 0.064 + j * 0.013, -0.366), (0.106, 0.064 + j * 0.013, -0.366)],
      0.0012,
      m['lens'],
      inset,
      steps=7,
    )


__all__ = ['line', 'crown', 'finish', 'panel', 'side', 'continuous', 'device']
