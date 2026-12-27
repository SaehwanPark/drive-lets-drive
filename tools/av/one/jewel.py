"""Optics follow the upper-skin projection. Each reflector has its own light bar."""

from arches import HANDS
from kit import rail
from surface import steps
from .skin import patch, crown, face
from .ends import tunnel


def build(p, m, top):
  tunnel(p, m)
  for h, k in HANDS:
    up = (0, 1, 0)
    at = crown(top, h)
    patch(
      'Housing' + k,
      p,
      at,
      [(0.41, -2.167), (0.513, -2.205), (0.83, -2.111), (0.948, -1.859), (0.809, -1.899), (0.53, -2.027)],
      m['gloss'],
      up,
      m['seal'],
      0.007,
      0.243,
      0.009,
    )
    for j in range(3):
      x = 0.515 + j * 0.121
      z = -2.145 + j * 0.054
      lens = [(x, z), (x + 0.108, z + 0.019), (x + 0.132, z + 0.13), (x + 0.02, z + 0.093)]
      patch('Bowl' + k + str(j), p, at, lens, m['lens'], up, m['rim'], 0.003, 0.291, 0.017)
      path = [
        at(x + dx, z + dz, 0.022)
        for dx, dz in [(0.019, 0.073), (0.016, 0.025), (0.051, 0.023), (0.092, 0.04), (0.11, 0.089)]
      ]
      rail(('Head_' if j == 1 else 'Light' + str(j)) + k, path, 0.011, m['head'], p)
    rail(
      'Eyeline' + k,
      [at(0.455 + 0.443 * t, -2.091 + 0.216 * t, 0.026) for t in steps(20)],
      0.008,
      m['line'],
      p,
    )
    rail(
      'Signal_F' + k,
      [at(0.826 + 0.069 * t, -1.983 + 0.067 * t, 0.022) for t in steps(6)],
      0.009,
      m['signal'],
      p,
    )
    front = face(top, h, -2.318 if p.get('finish') else -2.345, lambda x: 0.226 * (x / 0.824) ** 4)
    patch(
      'Ram' + k,
      p,
      front,
      [
        (0.014, 0.155),
        (0.014, 0.316),
        (0.288, 0.33),
        (0.434, 0.428),
        (0.659, 0.419),
        (0.818, 0.363),
        (0.84, 0.197),
        (0.813, 0.129),
        (0.44, 0.109),
      ],
      m['liner'],
      (0, 0, -1),
      m['carbon'],
      0.019,
      0.207,
      0.023,
    )
    rail(
      'Bow' + k,
      [
        front(x, y, 0.042)
        for x, y in [
          (0.271, 0.211),
          (0.392, 0.332),
          (0.574, 0.371),
          (0.741, 0.343),
          (0.811, 0.255),
          (0.777, 0.145),
        ]
      ],
      0.021,
      m['blade'],
      p,
    )
    for i in range(3):
      rail(
        'Ventral' + k + str(i),
        [front(0.402 + 0.342 * t, 0.197 + 0.051 * i + 0.012 * t, 0.031) for t in steps(11)],
        0.008,
        m['dark'],
        p,
      )
    back = face(top, h, 2.3, lambda x: -0.153 * (x / 0.829) ** 4)
    rear = (0, 0, 1)
    patch(
      'DarkValance' + k,
      p,
      back,
      [
        (0.0001, 0.104),
        (0.0001, 0.595),
        (0.26, 0.634),
        (0.791, 0.589),
        (0.853, 0.54),
        (0.847, 0.229),
        (0.713, 0.126),
      ],
      m['carbon'],
      rear,
      m['blade'],
      0.009,
      0.171,
      0.018,
    )
    patch(
      'Glass' + k,
      p,
      back,
      [(0.269, 0.593), (0.841, 0.587), (0.81, 0.519), (0.428, 0.488)],
      m['lacquer'],
      rear,
      m['gloss'],
      0.009,
      0.214,
      0.034,
    )
    for j in range(3):
      x = 0.369 + 0.147 * j
      y = 0.522 + 0.009 * j
      patch(
        ('Brake_' if j == 0 else 'Tail' + str(j)) + k,
        p,
        back,
        [(x - 0.037, y + 0.039), (x + 0.106, y + 0.04), (x + 0.144, y + 0.012), (x + 0.029, y)],
        m['stop'],
        rear,
        m['run'],
        0.003,
        0.14,
        0.044,
      )
    rail(
      'Signal_R' + k,
      [back(0.548 + 0.222 * t, 0.497 + 0.016 * t, 0.039) for t in steps(14)],
      0.008,
      m['signal'],
      p,
    )
    rail(
      'WingLine' + k, [back(x, 0.623 - 0.054 * x, 0.029) for x in steps(32, 0, 0.806)], 0.012, m['gloss'], p
    )
    rail(
      'Rail' + k,
      [
        back(x, y, 0.032)
        for x, y in [
          (0.032, 0.408),
          (0.231, 0.429),
          (0.338, 0.344),
          (0.483, 0.311),
          (0.714, 0.319),
          (0.823, 0.41),
        ]
      ],
      0.019,
      m['blade'],
      p,
    )
    patch(
      'Reverser' + k,
      p,
      back,
      [(0.257, 0.414), (0.332, 0.399), (0.36, 0.424), (0.268, 0.438)],
      m['reverse'],
      rear,
      height=0.048,
    )
