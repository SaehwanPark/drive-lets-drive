"""Südschleife pit wall and timing tower, local X into the buildings, Z forwards."""

from math import cos, sin, tau

from forms import Part

ivory = 0xE7DFC6
soot = 0x302E29
pine = 0x25544B
oxide = 0xA23828
ochre = 0xD19B3E
cement = 0x817C71
zinc = 0x64655F
steel = 0x353C3C
deck = 0x614732
ink = 0x202623
light = 0xFFE2AE


def bay():
  p, glow = Part('Garage'), Part('Bulb')
  # Two openings, one enamel number. Back wall behind the depth of a car.
  p.cuboid((5.38, -1.9, 0), (10.62, 3.96, 6.4), cement)
  p.cuboid((7.9, 1.74, 0), (5.47, 3.32, 6.4), 0x433E36)
  for z in (-3.102, 0):
    p.cuboid((2.88, 1.59, z), (4.66, 3.18, 0.152), 0x786855)
    p.cuboid((0.33, 1.64, z), (0.35, 3.43, 0.18), ivory)
    p.cuboid((0.33, 0.41, z), (0.37, 0.86, 0.195), pine)
    # Sliding shutter raised to the lintel, low recessed cupboards.
    p.cuboid((1.27, 2.9, z + 1.55), (1.68, 0.119, 2.98), zinc)
    for k in range(4):
      p.cuboid((0.492, 3.04 - 0.082 * k, z + 1.55), (0.21, 0.064, 2.92), 0x998D79)
    p.cuboid((4.96, 0.49, z + 1.44), (0.43, 0.88, 1.98), 0x363833)
    p.cuboid((4.91, 0.95, z + 1.44), (0.67, 0.068, 2.19), deck)
    for k in range(3):
      p.cuboid((4.997, 1.88, z + 0.55 + k * 1.02), (0.127, 1.064, 0.904), 0x1B292F)
    p.cuboid((2.47, 3, z + 1.51), (0.33, 0.13, 1.07), zinc)
    glow.cuboid((2.47, 2.923, z + 1.51), (0.28, 0.056, 0.96), light)
  p.cuboid((5.26, 3.23, 0), (10.73, 0.31, 6.405), cement)
  p.cuboid((0.012, 3.702, 0), (0.167, 0.93, 6.401), ivory)
  p.cuboid((0, 3.221, 0), (0.206, 0.065, 6.403), soot)
  p.cuboid((0.026, 4.19, 0), (0.26, 0.081, 6.41), zinc)
  for z in (-3.16, 0):
    p.cuboid((8.77, 3.98, z), (0.098, 1.28, 0.09), pine)
  for h in (3.86, 4.51):
    p.cuboid((8.77, h, 0), (0.113, 0.083, 6.412), pine)
  return p, glow


def number():
  p = Part('Bracket')
  # The canvas is at x = -14.89. Its hanging board stays behind it.
  p.cuboid((0.065, 2.715, -2.42), (0.21, 1.014, 0.97), soot)
  p.cuboid((0.16, 3.19, -2.42), (0.264, 0.33, 0.073), zinc)
  return (p,)


def livery(name, tone):
  p = Part(name)
  # Original painted shapes. The pale opening is the board below.
  for sign in (-1, 1):
    for h in (3.402, 4.011):
      p.cuboid((-0.078, h, sign * 2.01), (0.024, 0.039, 2.38), tone)
    for j in range(3):
      z = sign * (0.98 + 0.495 * j)
      p.plate(
        (-0.084, 3.535, z),
        (-0.084, 3.535, z + 0.19 * sign),
        (-0.084, 3.873, z + 0.46 * sign),
        (-0.084, 3.873, z + 0.27 * sign),
        tone,
      )
  p.rod((-0.1, 3.711, 0), (-0.081, 3.711, 0), 0.369, 0.369, tone, 22, caps=True)
  p.rod((-0.11, 3.711, 0), (-0.096, 3.711, 0), 0.268, 0.268, ivory, 20, caps=True)
  p.cuboid((-0.116, 3.72, 0), (0.031, 0.081, 0.421), tone)
  return (p,)


def supplies():
  p = Part('Workbench')
  p.cuboid((0.86, 0.48, 1.45), (0.66, 0.83, 1.28), oxide)
  p.cuboid((0.86, 0.904, 1.45), (0.713, 0.05, 1.36), ivory)
  for h in (0.41, 0.62, 0.82):
    p.cuboid((0.527, h, 1.45), (0.033, 0.044, 1.13), zinc)
  for k, h in enumerate((0.17, 0.364, 0.559)):
    z = -0.65 - 0.025 * k
    p.rod((0.81, h - 0.095, z), (0.81, h + 0.095, z), 0.348, 0.348, ink, 12, caps=True)
    p.rod((0.81, h - 0.036, z), (0.81, h + 0.017, z), 0.35, 0.35, 0x3C3C36, 12)
  for x in (0.552, 0.796):
    p.rod((x, 0.927, 1.22), (x, 1.264, 1.22), 0.096, 0.096, ochre, 7, caps=True)
    p.rod((x, 1.264, 1.22), (x, 1.3, 1.22), 0.057, 0.057, soot, 7, caps=True)
  return (p,)


def room():
  p, glass = Part('Direction'), Part('Clerestory')
  # Four numbered grid bays under a recessed middle storey and a glazed gallery.
  p.cuboid((5.614, -1.98, 0), (10.84, 4.03, 25.59), cement)
  p.cuboid((5.41, 3.37, 0), (8.96, 6.69, 23.97), 0xC7B794)
  p.cuboid((5.31, 7.95, 0), (7.96, 2.64, 22.97), 0x594F43)
  for base in (0, 3.18):
    p.cuboid((5.32, base + 0.62, 0), (10.06, 1.19, 25.45), ivory)
    p.cuboid((0.29, base + 1.166, 0), (0.34, 0.117, 25.49), cement)
    for k in range(16):
      z0 = k * 1.59 - 12.72
      p.cuboid((0.432, base + 1.984, z0), (0.42, 1.69, 0.131), ivory)
      glass.cuboid(
        (0.602, base + 2, z0 + 0.795), (0.106, 1.57, 1.569), 0x29434A if k % 3 else 0x4F6872
      )
    p.cuboid((0.432, base + 1.984, 12.72), (0.42, 1.69, 0.133), ivory)
    p.cuboid((0.426, base + 2.181, 0), (0.149, 0.081, 25.48), soot)
    for s in (-1, 1):
      for k in range(6):
        x = 0.36 + 1.68 * k
        p.cuboid((x, base + 1.97, s * 12.52), (0.117, 1.69, 0.4), ivory)
        glass.cuboid((x + 0.84, base + 2, 12.34 * s), (1.65, 1.59, 0.11), 0x2C474C)
    p.cuboid((5.35, base + 3.001, 0), (10.88, 0.408, 25.85), cement)
    p.cuboid((5.36, base + 3.557, 0), (10.74, 0.88, 25.74), ivory)
    p.cuboid((0.047, base + 3.565, 0), (0.151, 0.659, 25.66), pine if base else oxide)
    for s in (-1, 1):
      p.cuboid((5.399, base + 3.56, s * 12.894), (10.7, 0.637, 0.11), pine if base else oxide)
    for i in range(8):
      z = -11.28 + 3.22 * i
      p.cuboid((-0.063, base + 3.534, z), (0.084, 0.38, 0.39), ivory)
      p.cuboid((-0.055, base + 3.526, z + 1.53), (0.082, 0.083, 2.21), ivory)
  # Recessed ground entrance and roof gallery with negative rake.
  p.cuboid((0.133, 1.34, 0), (0.33, 2.64, 2.82), pine)
  for s in (-1, 1):
    glass.cuboid((-0.058, 1.718, s * 0.633), (0.063, 1.56, 1.13), 0x314347)
    p.cuboid((-0.06, 0.64, s * 0.127), (0.072, 0.641, 0.04), ivory)
  p.cuboid((5.42, 6.91, 0), (10.36, 1.41, 25.19), 0xC6B798)
  front, top, low, high = 0.609, 0.124, 7.51, 9.78
  for j in range(15):
    a = (j / 14 - 0.5) * 24.7
    b = (j / 14 - 0.5) * 25.54
    p.rod((front, low, a), (top, high, b), 0.096, 0.126, ivory, 6)
    if j < 14:
      glass.plate(
        (front + 0.049, low, a),
        (top + 0.049, high, b),
        (top + 0.049, high, b + 25.54 / 14),
        (front + 0.049, low, a + 24.7 / 14),
        0x415968 if j % 4 else 0x304553,
        [0.48, 1, 1, 0.52],
      )
  p.cuboid((0.348, 8.469, 0), (0.184, 0.104, 25.23), ivory)
  for s in (-1, 1):
    for j in range(6):
      a = front + 1.61 * j
      b = top + 1.75 * j
      glass.plate(
        (a, low, 12.312 * s),
        (b, high, 12.72 * s),
        (b + 1.75, high, 12.72 * s),
        (a + 1.61, low, 12.312 * s),
        0x2C424E,
      )
      p.rod((a, low, 12.35 * s), (b, high, 12.77 * s), 0.108, 0.124, ivory, 6)
    p.cuboid((5.33, 8.48, s * 12.557), (10.28, 0.107, 0.189), ivory)
  p.cuboid((5.494, 9.798, 0), (12.31, 0.17, 27.18), ivory)
  p.cuboid((5.494, 9.949, 0), (12.43, 0.146, 27.26), soot)
  for z in (-11, 10.51):
    p.rod((4, 9.89, z), (4, 13.76, z), 0.066, 0.043, zinc, 6)
    for y in (12.17, 12.73, 13.36):
      p.cuboid((4, y, z), (1.31, 0.042, 0.04), steel)
  return p, glass


def stairs():
  p = Part('Stair')
  p.cuboid((5.41, -1.548, 0), (10.79, 3.16, 6.41), cement)
  p.cuboid((6.971, 1.72, 0), (6.97, 3.39, 6.403), ivory)
  p.cuboid((5.19, 3.33, 0), (10.28, 0.233, 6.41), zinc)
  p.cuboid((0.227, 1.416, -3.06), (0.198, 2.86, 0.15), pine)
  for s in (-1, 1):
    z = s * 1.52
    p.rod((0.191, 3.416, z - 0.763), (4.416, 6.459, z - 0.763), 0.139, 0.136, cement, 5)
    p.rod((0.191, 4.468, z - 0.763), (4.416, 7.51, z - 0.763), 0.043, 0.042, zinc, 6)
    for i in range(17):
      x = 0.319 + i * 0.24
      h = 3.5 + i * 0.179
      p.cuboid((x, h, z), (0.256, 0.158, 1.61), ivory)
      if i % 4 == 0:
        p.cuboid((x, h + 0.56, z - 0.763), (0.046, 1.13, 0.039), zinc)
  p.cuboid((4.716, 6.398, 0), (1.32, 0.183, 6.43), ivory)
  for x in (4.37, 5.076):
    for z in (-2.28, 1.23):
      p.cuboid((x, 4.9, z), (0.18, 3.081, 0.166), cement)
  return (p,)


def tower():
  p, dial = Part('Scoreboard'), Part('Dial')
  p.cuboid((0, 1.1, 0), (3.77, 5.84, 3.31), cement)
  p.cuboid((0, 6.48, 0), (2.78, 10.37, 2.47), 0xB8AC8A)
  p.cuboid((0, 12.14, 0), (4.71, 9.34, 4.32), ivory)
  p.cuboid((0, 16.848, 0), (4.84, 0.106, 4.41), pine)
  for side in (-1, 1):
    z = side * 2.183
    p.cuboid((0, 11.42, z), (4.54, 4.86, 0.144), ink)
    for k in range(5):
      y = 9.47 + k * 0.96
      p.cuboid((0, y + 0.462, z * 1.035), (4.47, 0.046, 0.071), 0x60645B)
      for j in range(6):
        x = -1.88 + j * 0.742
        # Flap cards at rest, vary alignment and avoid implying a lap time.
        p.cuboid((x, y, z * 1.048), (0.619, 0.711, 0.103), 0x3E4343 if (k + j) % 3 else 0x313836)
        p.cuboid((x, y + 0.044, z * 1.076), (0.358, 0.078, 0.049), ivory if j < 2 else zinc)
        if j == 0:
          p.cuboid((x, y + 0.044, z * 1.077), (0.102, 0.33, 0.053), ivory)
    for y in (8.724, 14.019):
      p.cuboid((0, y, z), (4.71, 0.219, 0.106), oxide)
    p.rod((0, 15.366, side * 2.122), (0, 15.366, side * 2.322), 1.036, 1.036, pine, 32, caps=True)
    dial.rod(
      (0, 15.366, side * 2.318), (0, 15.366, side * 2.361), 0.941, 0.941, ivory, 32, caps=True
    )

    def pos(a, r, d=2.383, face=side):
      return (sin(a) * r, 15.366 + cos(a) * r, face * d)

    for k in range(12):
      a = k * tau / 12

      p.rod(pos(a, 0.69 if k % 3 == 0 else 0.781), pos(a, 0.87), 0.038, 0.037, ink, 5)
    for i, (a, r) in enumerate(((tau * 10.17 / 12, 0.503), (tau / 6, 0.671))):
      p.rod(
        pos(a, -0.096, 2.4 + i * 0.038), pos(a, r, 2.4 + i * 0.038), 0.05, 0.041, ink, 7, caps=True
      )
    p.cuboid((2.362 * side, 11.69, 0), (0.095, 7.54, 3.56), pine)
    for k in range(3):
      y = 8.867 + k * 2.37
      p.plate(
        (2.43 * side, y - 0.49, 0),
        (2.43 * side, y + 0.43, 1.27),
        (2.43 * side, y + 1.16, 0),
        (2.43 * side, y + 0.43, -1.27),
        ivory,
      )
  for x in (-1.87, 1.87):
    p.rod((x, 16.89, 0), (x, 18.18, 0), 0.067, 0.053, zinc, 6)
  return p, dial


def stand():
  p = Part('Cantilever')

  # Front faces toward the pits. Slope drains away from the track.
  def roof(x):
    return 10.178 - 0.108 * (x - 14.5)

  a, b = 14.59, 26.41
  for h, tint in ((0, 0x4E4132), (0.26, 0x4D5250)):
    p.plate(
      (a, roof(a) + h, -3.201),
      (b, roof(b) + h, -3.201),
      (b, roof(b) + h, 3.201),
      (a, roof(a) + h, 3.201),
      tint,
    )
  p.cuboid((a, roof(a) - 0.013, 0), (0.147, 0.57, 6.405), ivory)
  p.cuboid((a - 0.09, roof(a) - 0.032, 0), (0.067, 0.203, 6.405), oxide)
  p.cuboid((b, roof(b) + 0.05, 0), (0.18, 0.456, 6.402), pine)
  for x in (15.66, 18.11, 20.55, 22.88, 25.61):
    p.cuboid((x, roof(x) - 0.068, 0), (0.279, 0.163, 6.406), deck)
  p.cuboid((24.76, 6.947, 0), (0.153, 3.22, 6.412), 0x34463C)
  cover, p = p, Part('Truss')
  for x in (16.9, 24.94):
    p.cuboid((x, roof(x) - 0.761, -3.003), (0.23, 0.225, 0.293), ivory)
  for x, h in ((15.28, -2.15), (24.77, -3.55)):
    p.cuboid((x, (h + roof(x)) / 2, -3), (0.185, roof(x) - h, 0.191), pine)
    p.cuboid((x, h + 0.17, -3), (0.267, 0.51, 0.252), cement)
    p.rod(
      (x, roof(x) - 2.286, -3),
      (x + 1.61 * (1 if x < 20 else -1), roof(x) - 0.39, -3),
      0.075,
      0.072,
      pine,
      5,
    )
  p.cuboid((20.543, 8.417, -3), (11.779, 0.111, 0.118), pine)
  p.rod((a, roof(a) - 0.123, -3), (b, roof(b) - 0.123, -3), 0.123, 0.121, pine, 5)
  for i in range(8):
    x = 14.735 + i * 1.414
    p.rod((x, 8.43, -3), (x + 0.7, roof(x + 0.7) - 0.12, -3), 0.051, 0.052, steel, 5)
    p.rod((x + 0.7, roof(x + 0.7) - 0.12, -3), (x + 1.414, 8.43, -3), 0.051, 0.052, steel, 5)
  return cover, p
