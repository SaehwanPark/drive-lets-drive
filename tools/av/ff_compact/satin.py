"""One continuous reflector, lower lip with horizontal intake fins."""

from street import lens, bumper, stitch
from arches import HANDS
from kit import rail
from surface import steps

shelf = True


def build(p, m, face, panel):
  front = bumper(
    p,
    m,
    -1,
    2.15,
    0.848,
    0.218,
    [
      (0.124, 0.047, 'trim'),
      (0.152, 0.034, 'coat'),
      (0.27, 0.013, 'coat'),
      (0.41, 0, 'coat'),
      (0.469, 0.007, 'coat'),
      (0.526, 0.051, 'seal'),
      (0.536, 0.065, None),
    ],
  )
  rear = bumper(
    p,
    m,
    1,
    2.15,
    0.833,
    0.243,
    [
      (0.18, 0.058, 'dark'),
      (0.206, 0.043, 'coat'),
      (0.32, 0.019, 'coat'),
      (0.451, 0, 'coat'),
      (0.53, 0.011, 'coat'),
      (0.584, 0.084, 'gasket'),
      (0.591, 0.093, None),
    ],
  )
  # The deepest part of the beam owns the length datum. Inset accessories elsewhere.
  lens(
    'Duct', p, front, -1, 0, 0.275, 0.47, 0.08, m['gasket'], exp=0.31, rim=(0.008, m['trim']), bevel=0.004
  )
  for j, y in enumerate([0.253, 0.288]):
    rail('Fin' + str(j), [front(-1, x, y, 0.014) for x in steps(28, -0.45, 0.45)], 0.006, m['trim'], p)
  for h, k in HANDS:
    lens(
      'Head_' + k,
      p,
      face,
      -1,
      0.517 * h,
      0.619,
      0.173,
      0.069,
      m['head'],
      exp=0.59,
      skew=0.009 * h,
      rim=(0.01, m['seal']),
    )
    lens('Signal_F' + k, p, face, -1, 0.726 * h, 0.625, 0.052, 0.061, m['signal'], rim=(0.007, m['dark']))
    lens('Fog' + k, p, front, -1, 0.641 * h, 0.298, 0.103, 0.06, m['seal'], bevel=0.003)
    lens('Frieze' + k, p, face, 1, 0.574 * h, 0.739, 0.218, 0.103, m['lacquer'], rim=(0.007, m['seal']))
    lens('Brake_' + k, p, face, 1, 0.563 * h, 0.701, 0.181, 0.041, m['stop'], lift=0.028, bevel=0.008)
    lens('Reverse' + k, p, face, 1, 0.439 * h, 0.782, 0.064, 0.029, m['reverse'], lift=0.024)
    lens('Signal_R' + k, p, face, 1, 0.655 * h, 0.782, 0.097, 0.034, m['signal'], lift=0.029)
    rail('Gate' + k, [face(1, h * 0.541, y, 0.037) for y in steps(10, 0.59, 0.884)], 0.004, m['gasket'], p)
    stitch('Bumper' + k, panel, p, m, h, [(0.57, 1.598), (0.59, 1.84)], 0.004)
    lens('Red' + k, p, rear, 1, 0.625 * h, 0.266, 0.091, 0.014, m['run'], bevel=0.003)
