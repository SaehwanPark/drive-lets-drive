"""Separate heel caps with an outboard reflector and a sheathed stop slot."""

from kit import block, sheet
from surface import steps
from .saloon import joints


def high(p, m, span=0.338):
  rows = []
  for u in steps(60, -1, 1):
    h = 0.064 * (1 - u**4)
    rows.append(
      [
        (0.273 * u, y + h, z)
        for y, z in [
          (0.934, 1.909),
          (0.996, 1.941),
          (1.019, 2.089),
          (0.997, 2.108),
          (0.94, 2.119),
          (0.911, 2.082),
        ]
      ]
    )
  sheet('LightSaddle', rows, m['coat'], p, wrap=True)
  block('StopReveal', (0, 1.05, 2.112), (span + 0.031, 0.04, 0.024), m['seal'], p, 0.011)
  block('StopGlass', (0, 1.05, 2.124), (span, 0.022, 0.008), m['stop'], p, 0.003)


def cluster(add):
  add('Gasket', 0.544, 0.68, 0.512, 0.213, 0.009, 'gasket', 0.04)
  add('Glass', 0.544, 0.681, 0.5, 0.205, 0.012, 'lacquer', 0.032)
  add('Running', 0.541, 0.712, 0.472, 0.124, 0.017, 'run', 0.025)
  add('Brake_', 0.574, 0.712, 0.383, 0.116, 0.02, 'stop', 0.024)
  add('Silver', 0.519, 0.619, 0.424, 0.064, 0.021, 'foil', 0.016)
  add('Signal_R', 0.629, 0.615, 0.191, 0.053, 0.023, 'signal')
  add('Reverse_', 0.418, 0.619, 0.201, 0.054, 0.023, 'reverse')
  for i in range(6):
    add('Fluting' + str(i), 0.471 + i * 0.029, 0.619, 0.004, 0.053, 0.027, 'reflector', 0.001)


def returns(p, m):
  joints(p, m)
  for s, k in ((-1, 'L'), (1, 'R')):
    block(
      'OuterGlass' + k,
      (s * 0.799, 0.681, 1.874),
      (0.084, 0.174, 0.256),
      m['lacquer'],
      p,
      0.041,
      (0.026, -s * 0.12, 0),
    )
    block(
      'PrismCap' + k,
      (s * 0.816, 0.698, 1.888),
      (0.06, 0.124, 0.223),
      m['run'],
      p,
      0.029,
      (0.026, -s * 0.102, 0),
    )
    block('ApronCorner' + k, (s * 0.688, 0.22, 1.895), (0.279, 0.107, 0.404), m['coat'], p, 0.049)
    block('Shoe' + k, (s * 0.644, 0.21, 2.036), (0.243, 0.085, 0.171), m['coat'], p, 0.041)
