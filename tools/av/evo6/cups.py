"""Reflector faces and a dished wheelhouse with its own offset back shield."""

from math import pi, cos, sin
from kit import rail, mesh, sheet, block
from surface import steps
from .face import zed


def optic(p, m, s, t, patch):
  patch('Squint' + t, 0.543, 0.685, (0.356, 0.392), (0.833, 0.817), 'dark', 0.012, s)
  patch('Corner' + t, 0.555, 0.678, (0.715, 0.723), (0.824, 0.812), 'reflector', 0.017, s)
  patch('Signal_F' + t, 0.561, 0.598, (0.748, 0.746), (0.826, 0.824), 'signal', 0.022, s)
  for j, (c, r) in enumerate([(0.458, 0.063), (0.609, 0.084)]):
    name = t + str(j)

    def point(k, a, y=0.614):
      h = k * r * cos(a)
      x = c + h
      v = y + 0.054 * k * sin(a)
      z = zed(-1, x, v, 0.019 + 0.008 * k**2)
      return s * x, v, z

    for member, a, b, mat in [
      ('Rim', 0.911, 1.09, 'foil'),
      ('Bowl', 0.547, 0.919, 'reflector'),
      ('Core', 0.01, 0.558, 'head'),
    ]:
      origin = point(0, 0)
      pts = [
        tuple(v - u for v, u in zip(point(k, angle), origin))
        for k in steps(7, a, b)
        for angle in steps(48, 0, 2 * pi)[:-1]
      ]
      faces = []
      for v in range(7):
        for i in range(48):
          q, r2 = 48 * v + i, 48 * v + (i + 1) % 48
          f = (q, r2, r2 + 48, q + 48)
          faces.append(f if s > 0 else f[::-1])
      mesh(
        ('Head_' + t if member == 'Core' and j == 0 else member + name),
        pts,
        faces,
        m[mat],
        p,
        center=origin,
        smooth=True,
      )
    for i in range(12):
      a = i * pi / 6
      rail('Flute' + name + str(i), [point(k, a) for k in [0.57, 0.73, 0.89]], 0.002, m['lens'], p, steps=6)
  for i in range(7):
    y = 0.556 + 0.019 * i
    rail(
      'Prism' + t + str(i),
      [(x * s, y, zed(-1, x, y, 0.026)) for x in steps(36, 0.391, 0.711)],
      0.0011,
      m['foil'],
      p,
      steps=5,
    )
  for i in range(5):
    x = 0.732 + 0.017 * i
    rail(
      'Glass' + t + str(i),
      [(x * s, y, zed(-1, x, y, 0.019)) for y in steps(22, 0.568, 0.672)],
      0.0012,
      m['lens'],
      p,
      steps=6,
    )


def inside(p, m):
  for s, t in [(-1, 'L'), (1, 'R')]:
    for i, c in enumerate([-1.255, 1.255]):

      def dome(x, a, r):
        return (s * x, 0.31715 + r * sin(a), c + r * cos(a))

      shell = [
        (0.44, 0.028),
        (0.445, 0.319),
        (0.472, 0.397),
        (0.538, 0.401),
        (0.681, 0.389),
        (0.786, 0.385),
      ]
      sheet(
        'InnerPan' + t + str(i),
        [[dome(x, a, r) for x, r in shell] for a in steps(48, -0.49, pi + 0.49)],
        m['liner'],
        p,
        flip=s < 0,
      )
      block('Shield' + t + str(i), (s * 0.421, 0.407, c), (0.041, 0.591, 0.755), m['liner'], p, 0.018)
      for j, y in enumerate([0.24, 0.46]):
        block('Strut' + t + str(i) + str(j), (s * 0.469, y, c), (0.039, 0.167, 0.114), m['trim'], p, 0.015)
    block('Cap' + t, (s * 0.731, 0.926, 1.975), (0.091, 0.091, 0.158), m['coat'], p, 0.034)
    for k in range(2):
      block(
        'RedSide' + t + str(k),
        (s * 0.851, 0.629 + 0.042 * k, 1.844),
        (0.013, 0.039, 0.113 - 0.018 * k),
        m['lacquer'],
        p,
        0.005,
      )
    rail(
      'Keyline' + t,
      [(s * x, y, zed(1, x, y, 0.021)) for x, y in [(0.519, 0.583), (0.515, 0.636), (0.489, 0.687)]],
      0.004,
      m['lacquer'],
      p,
    )
