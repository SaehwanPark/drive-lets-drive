"""GP start. Two glazed ends, pit gallery, main roof and the turn-one fan of seats."""

from math import cos, sin, tau

import arena
from forms import Part

ivory = 0xDCDDD5
enamel = 0xABB6BB
zinc = 0x697881
dark = 0x23323C
rail = 0x515B60
sash = 0xA7B6B6


def control():
  # A short blind base rises from the garage. Each successive window band
  # leans out, reflecting a progressively lighter strip of sky.
  shell, lite, lamp = Part('Turret'), Part('DrumGlass'), Part('Watch')
  n = 32

  def ring(j, r, h):
    t = tau * j / n
    return (sin(t) * r, h, cos(t) * r)

  def wrap(r, y, s, h, tint, shade=1):
    for j in range(n):
      shell.plate(ring(j, r, y), ring(j + 1, r, y), ring(j + 1, s, h), ring(j, s, h), tint, shade)

  shell.rod((0, -0.28, 0), (0, 2.43, 0), 5.78, 6.03, rail, n, caps=True)
  for level in range(3):
    y = 2.18 + level * 3.63
    wrap(6.03, y, 8.38, y + 0.32, 0x929EA1)
    wrap(8.38, y + 0.32, 8.38, y + 0.86, ivory, [0.76, 0.76, 1, 1])
    wrap(8.38, y + 0.86, 7.04, y + 0.92, zinc)
    wrap(7.26, y + 3.62, 6.03, y + 3.63, dark)
    for j in range(n):
      a, b, c, d = (
        ring(j, 7.04, y + 0.92),
        ring(j + 1, 7.04, y + 0.92),
        ring(j + 1, 7.26, y + 3.62),
        ring(j, 7.26, y + 3.62),
      )
      pane = [0x466773, 0x365864, 0x4A6A75, 0x5A7982, 0x36535E][(j // 3 + level) % 5]
      lite.plate(a, b, c, d, pane, [0.52, 0.53, 1.29, 1.37])
      shell.rod(a, d, 0.054, 0.062, sash, 5)
      shell.rod(ring(j, 7.23, y + 2.95), ring(j + 1, 7.23, y + 2.95), 0.055, 0.055, dark, 5)
      shell.rod(ring(j, 8.21, y + 0.86), ring(j, 8.21, y + 1.95), 0.04, 0.044, zinc, 5)
      for h in (1.21, 1.93):
        shell.rod(ring(j, 8.21, y + h), ring(j + 1, 8.21, y + h), 0.041, 0.041, enamel, 5)
      if (j + level * 3) % 8 in (0, 1, 2):
        lamp.plate(
          ring(j + 0.06, 7.32, y + 3.18),
          ring(j + 0.94, 7.32, y + 3.18),
          ring(j + 0.94, 7.34, y + 3.33),
          ring(j + 0.06, 7.34, y + 3.33),
          0xFFE2A8,
        )
  wrap(6.03, 13.07, 8.04, 13.37, rail)
  shell.rod((0, 13.37, 0), (0, 14.15, 0), 8.04, 8.04, ivory, n, caps=True)
  wrap(8.07, 13.49, 8.07, 13.63, zinc)
  shell.cuboid((-3.9, 7.94, 0), (3.74, 16.1, 4.96), enamel)
  for x, z, h in ((-3.2, -1, 6.64), (-3.1, 1.2, 4.42), (0.34, 2.22, 3.13)):
    shell.rod((x, 14, z), (x, 14 + h, z), 0.114, 0.048, zinc, 8, caps=True)
    shell.cuboid((x, 13.66 + h, z), (0.28, 1.23, 0.19), ivory)
  for j in range(0, n, 8):
    x, _, z = ring(j, 5.3, 0)
    shell.cuboid((x, 14.72, z), (2.97, 1.19, 1.27), zinc)
    for i in range(5):
      shell.cuboid((x, 14.35 + 0.19 * i, z), (3.08, 0.071, 1.31), ivory)
  return shell, lite, lamp


def gallery():
  deck, lite, office = Part('Suite'), Part('Boxes'), Part('Strip')
  # Brushed aluminium undercut, reeds in front of the lower glass, a
  # recessed strip of offices above only the pits closest to the grid.
  deck.cuboid((-34.14, 1.36, 0), (7.25, 3.1, 6.5), rail)
  deck.cuboid((-34.97, 3.39, 0), (12.78, 0.52, 6.49), ivory)
  deck.cuboid((-28.62, 3.03, 0), (0.16, 0.16, 6.47), zinc)
  deck.cuboid((-29.81, 0.19, 0), (1.42, 0.38, 6.49), dark)
  for j in range(4):
    a = -3.217 + 1.609 * j
    b = a + 1.609
    lite.plate(
      (-30.47, 0.37, a),
      (-30.47, 3.1, a),
      (-30.47, 3.1, b),
      (-30.47, 0.37, b),
      0x45616A if j != 1 else 0x64858C,
      [0.64, 1.32, 1.23, 0.62],
    )
    deck.cuboid((-30.41, 1.69, a), (0.22, 3, 0.079), sash)
    deck.rod((-29.29, 0.23, a), (-29.29, 1.43, a), 0.037, 0.037, zinc, 5)
  deck.cuboid((-29.29, 1.44, 0), (0.088, 0.082, 6.48), enamel)
  office.cuboid((-30.34, 2.69, 0), (0.053, 0.082, 4.99), 0xFFE4BF)
  return deck, lite, office


def canopy():
  p, light = Part('Cantilever'), Part('Underlight')
  # The front 11.5 m project beyond the support. I-girders deepen at
  # their root. No column on the track side of the occupied seats.
  p.cuboid((0.25, 15.81, 0), (23.5, 0.262, 6.46), 0x929D9F)
  p.cuboid((-11.41, 15.59, 0), (0.18, 0.81, 6.49), ivory)
  p.cuboid((-11.51, 15.31, 0), (0.034, 0.136, 6.48), zinc)
  p.cuboid((11.71, 12.41, 0), (0.51, 6.67, 6.53), enamel)
  p.cuboid((6.82, 10.07, 0), (10.23, 0.57, 6.45), rail)
  p.cuboid((1.92, 11.38, 0), (0.24, 2.15, 6.46), 0x355766)
  p.cuboid((1.72, 12.45, 0), (0.65, 0.12, 6.44), sash)
  for z in (-2.73, 0.51):
    p.cuboid((0, 12.42, z), (0.41, 5.27, 0.38), ivory)
    for end, height in [(-11.4, 15.25), (11.61, 15.16)]:
      for side in (-0.046, 0.046):
        p.plate(
          (0, 14.19, z + side),
          (end, height, z + side),
          (end, 15.72, z + side),
          (0, 15.72, z + side),
          zinc,
        )
      p.plate(
        (0, 14.19, z - 0.212),
        (end, height, z - 0.154),
        (end, height, z + 0.154),
        (0, 14.19, z + 0.212),
        enamel,
      )
    p.rod((0.02, 10.56, z), (6.39, 14.9, z), 0.155, 0.116, enamel, 6)
  for i in range(14):
    p.cuboid((-10.72 + 1.63 * i, 15.53, 0), (0.117, 0.33, 6.44), 0x737E81)
  for x, y in [(-9, 14.89), (-3.6, 14.35)]:
    p.cuboid((x, y, 0), (0.32, 0.176, 6.46), rail)
    light.cuboid((x, y - 0.081, -1.12), (0.28, 0.059, 2.52), 0xFAF8EF)
  return p, light


def components():
  yield control(), (-25, 0, 0)
  yield gallery(), (22, 0, 0)
  yield canopy(), (9, 0, 0)
  yield from arena.components()


def exhibit(place):
  place('Turret DrumGlass Watch', -26, 0, 3)
  for i in range(-2, 3):
    place('Suite Boxes Strip', 22, 0, 6.43 * i)
    place('Cantilever Underlight', 8, 0, 6.43 * i)
  arena.exhibit(place)
  return (-81, -94, 42), (-1, 0, 7)
