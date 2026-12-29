"""The upper strut and spring below the recessed crown. B233 and B235."""

from math import cos, sin, tau

from kit import lathe, rail
from profiles import samples


def damper(parent, m, id, s, z):
  front = id[0] == 'F'
  spring = 0.571 if front else 0.614
  axle = 0.557 if front else 0.582

  def stem(n, section, metal):
    lathe(n + id, section, m[metal], parent, axis=1, center=(s * axle, 0, z), steps=42)

  stem(
    'Strut', [(0.256, 0.001), (0.259, 0.036), (0.477, 0.036), (0.489, 0.022), (0.49, 0.001)], 'lug'
  )
  stem('Shaft', [(0.46, 0.004), (0.465, 0.016), (0.674, 0.016), (0.676, 0.004)], 'lip')
  stem(
    'SeatPan',
    [(0.502, 0.015), (0.503, 0.069), (0.513, 0.079), (0.521, 0.077), (0.516, 0.04), (0.515, 0.015)],
    'lug',
  )
  stem(
    'StrutTop',
    [(0.644, 0.016), (0.646, 0.093), (0.673, 0.095), (0.691, 0.082), (0.69, 0.016)],
    'tub',
  )
  coils = 5.04 if front else 4.65
  rail(
    'Coil' + id,
    [
      (
        s * (axle + 0.061 * cos(t * tau * coils)),
        0.52 + t * 0.122,
        z + 0.061 * sin(t * tau * coils),
      )
      for t in samples(0, 1, 118)
    ],
    0.0069,
    m['seal'],
    parent,
    steps=8,
  )
  rail(
    'Hose' + id,
    [
      (s * axle, 0.372, z - 0.02),
      (s * 0.539, 0.416, z - 0.043),
      (s * 0.526, 0.437, z - 0.081),
      (s * 0.518, 0.454, z - 0.115),
      (s * 0.489, 0.482, z - 0.153),
    ],
    0.006,
    m['gasket'],
    parent,
    steps=7,
  )
  for j, n in enumerate((-0.038, -0.006, 0.032)):
    stem(
      'Dust' + str(j),
      [
        (spring + n - 0.006, 0.018),
        (spring + n, 0.033),
        (spring + n + 0.011, 0.033),
        (spring + n + 0.014, 0.018),
      ],
      'seal',
    )
