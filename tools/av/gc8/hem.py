"""Continuous glass return tucked under the quarter and rolled A-pillar edges."""

from kit import rail, block, sheet
from surface import mix, steps
from . import jewel
from .saloon import joints
from .ends import nose


def high(p, m):
  jewel.high(p, m, 0.365)
  block('WingBase', (0, 0.934, 1.977), (1.28, 0.081, 0.208), m['coat'], p, 0.031)


def roof(x, u):
  return x + 0.029 - 0.021 * u**4


def pillar(p, m, name, k, screen):
  rail('Post' + name + str(k), [screen(k, t) for t in steps(27, 0, 0.987)], 0.021, m['coat'], p)
  rail(
    'GlassSeal' + name + str(k), [screen(k * 0.959, t) for t in steps(35, 0.012, 1)], 0.007, m['seal'], p
  )


def cluster(add):
  jewel.cluster(add)


def returns(p, m):
  joints(p, m)
  for s in (-1, 1):
    for i, (a, h, material) in enumerate(((0.152, 0.084, 'lacquer'), (0.126, 0.059, 'run'))):

      def wrap(v, t):
        y = 0.681 + 0.016 * i + 0.021 * t + h * v
        x = 0.782 + 0.059 * (1 - (1 - t) ** 2) + 0.003 * i
        z = mix(nose(1, 0.782, y, 0.014 + 0.004 * i), 1.99 - a + 0.057 * v**4, t)
        return (x * s, y, z)

      sheet(
        'Bullnose' + str(s) + str(i),
        [[wrap(v, t) for v in steps(18, -1, 1)] for t in steps(25)],
        m[material],
        p,
        flip=s > 0,
      )
    block('ApronCorner' + str(s), (s * 0.679, 0.218, 1.889), (0.293, 0.115, 0.372), m['coat'], p, 0.044)
    block('Finisher' + str(s), (s * 0.642, 0.211, 2.032), (0.241, 0.097, 0.144), m['coat'], p, 0.042)
    rail(
      'BootCord' + str(s),
      [(s * 0.438, 0.908, 2.033), (s * 0.456, 0.929, 1.941), (s * 0.472, 0.956, 1.671)],
      0.0028,
      m['seal'],
      p,
    )
  block('RubStrip', (0, 0.514, 2.168), (0.699, 0.021, 0.014), m['coat'], p, 0.006)
