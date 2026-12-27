"""Flush lamp bowls and deeply separated smoked light chambers at the rear."""

from kit import rail
from street import lens, bumper, registration
from arches import HANDS
from surface import steps

ring = False


def build(p, m, face, skin):
  front = bumper(
    p,
    m,
    -1,
    2.16,
    0.841,
    0.232,
    [
      (0.128, 0.01, 'seal'),
      (0.165, 0, 'coat'),
      (0.206, 0.032, 'coat'),
      (0.29, 0.022, 'coat'),
      (0.373, 0.026, 'coat'),
      (0.45, 0.059, 'gasket'),
      (0.466, 0.081, None),
    ],
  )
  bumper(
    p,
    m,
    1,
    2.16,
    0.849,
    0.224,
    [
      (0.184, 0.067, 'dark'),
      (0.268, 0.038, 'coat'),
      (0.395, 0, 'coat'),
      (0.446, 0.008, 'coat'),
      (0.514, 0.03, 'seal'),
      (0.564, 0.064, None),
    ],
  )
  lens('Central', p, front, -1, 0, 0.244, 0.484, 0.042, m['seal'], exp=0.24)
  for h, k in HANDS:
    lens('Socket' + k, p, face, -1, h * 0.642, 0.684, 0.139, 0.136, m['seal'], exp=1, lift=0.021)
    lens('Rim' + k, p, face, -1, h * 0.642, 0.684, 0.123, 0.125, m['foil'], exp=1, lift=0.043)
    lens(
      'Head_' + k, p, face, -1, h * 0.642, 0.684, 0.112, 0.106, m['head'], exp=1, lift=0.061, bevel=0.033
    )
    lens('FrontTray' + k, p, front, -1, h * 0.586, 0.358, 0.208, 0.05, m['gasket'])
    lens('Signal_F' + k, p, front, -1, h * 0.709, 0.356, 0.074, 0.04, m['signal'], lift=0.026)
    lens('Fog' + k, p, front, -1, h * 0.536, 0.355, 0.083, 0.031, m['reflector'], lift=0.026)
    lens('Haze' + k, p, face, 1, h * 0.614, 0.658, 0.183, 0.073, m['gasket'])
    lens('Brake_' + k, p, face, 1, h * 0.553, 0.65, 0.106, 0.056, m['stop'], lift=0.029)
    lens('Signal_R' + k, p, face, 1, h * 0.724, 0.668, 0.062, 0.043, m['signal'], lift=0.026)
    lens('Reverse' + k, p, face, 1, h * 0.736, 0.609, 0.047, 0.016, m['reverse'], lift=0.025)
  lens('Bridge', p, face, 1, 0, 0.655, 0.428, 0.071, m['lacquer'], rim=(0.007, m['gasket']))
  for y in [0.616, 0.66, 0.684]:
    rail('Reed' + str(y), [face(1, x, y, 0.021) for x in steps(42, -0.388, 0.388)], 0.005, m['run'], p)
  registration(p, m, 2.149, 0.392)
