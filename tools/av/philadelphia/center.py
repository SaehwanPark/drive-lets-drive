"""Two glazed streets of the market district. Local X runs along the wall."""

from math import cos, pi, sin, tau

from forms import Part

stone = 0xBE8367
cap = 0xDFAC82
terra = 0xA8553B
iron = 0x30393E
bronze = 0xAF8B56
light = 0xFFE0A7


def arch():
  # One bay is 3.5 by 4.6 m. The spring runs from the impost to a
  # half round. Light and dark returns are actual faces into the wall.
  p = Part('Archivolt')

  def point(a, r, z):
    return (cos(a) * r, r * sin(a), z)

  def band(a, b, r, s, z, d, tint):
    u, v, w, h = point(a, r, d), point(a, s, d), point(b, s, d), point(b, r, d)
    p.plate(u, v, w, h, tint)
    p.plate(h, point(b, r, z), point(a, r, z), u, tint, 0.55)
    p.plate(v, point(a, s, z), point(b, s, z), w, tint, 0.84)
    p.plate(u, point(a, r, z), point(a, s, z), v, tint, 0.81)
    p.plate(w, point(b, s, z), point(b, r, z), h, tint, 0.68)

  for i in range(19):
    a, b = i * pi / 19, (i + 1) * pi / 19
    band(a, b, 1.046, 1.375, -0.01, 0.174, 0x684134)
    band(a + 0.004, b - 0.004, 1.064, 1.319, 0.169, 0.246, stone if i % 2 else 0xC79070)
    band(a, b, 1.019, 1.084, 0.016, 0.272, 0x9A553E)
    band(a, b, 1.309, 1.386, 0.159, 0.292, cap)
    if i % 2 == 1:
      u, v, _ = point((a + b) / 2, 1.193, 0)
      p.rod((u, v, 0.239), (u, v, 0.281), 0.095, 0.071, terra, 8, caps=True)
      p.rod((u, v, 0.279), (u, v, 0.321), 0.034, 0.018, cap, 6, caps=True)
  for sign in [-1, 1]:
    x = sign * 1.186
    p.cuboid((x, -0.881, 0.075), (0.307, 1.766, 0.171), terra)
    p.cuboid((x, -0.879, 0.161), (0.224, 1.761, 0.124), stone)
    for y, w, h, d, t in [
      (0, 0.51, 0.111, 0.317, cap),
      (-0.118, 0.444, 0.14, 0.292, terra),
      (-0.212, 0.413, 0.065, 0.312, cap),
      (-1.693, 0.43, 0.163, 0.294, stone),
    ]:
      p.cuboid((x, y, d * 0.5), (w, h, d), t)
    for a in [-1, 1]:
      p.cuboid((x + a * 0.113, -0.923, 0.243), (0.037, 1.377, 0.027), cap)
  p.cuboid((0, -1.77, 0.175), (2.95, 0.155, 0.35), cap)
  p.cuboid((0, -1.887, 0.126), (2.838, 0.109, 0.252), terra)
  return [p]


def railing():
  p = Part('Baluster')
  for y, w, h, d, col in [
    (0, 3.49, 0.115, 0.8, 0x573324),
    (0.117, 3.5, 0.175, 0.861, terra),
    (0.216, 3.49, 0.063, 0.91, cap),
    (0.868, 3.5, 0.105, 0.278, stone),
    (0.949, 3.495, 0.075, 0.331, cap),
  ]:
    p.cuboid((0, y, 0.58 if y > 0.6 else d * 0.47), (w, h, d), col)
  for i in range(11):
    x = 0.308 * (i - 5)
    for a, b, r, s in [
      (0.225, 0.322, 0.103, 0.073),
      (0.317, 0.565, 0.072, 0.112),
      (0.559, 0.687, 0.112, 0.061),
      (0.68, 0.829, 0.061, 0.093),
    ]:
      p.rod((x, a, 0.58), (x, b, 0.58), r, s, stone if i % 2 else 0xD19B78, 8)
  for sign in [-1, 1]:
    x = 1.28 * sign
    for j in range(6):
      depth = 0.723 - 0.091 * j
      p.cuboid(
        (x, -0.066 - j * 0.077, depth * 0.469),
        (0.322 - 0.014 * j, 0.088, depth),
        stone if j % 2 else terra,
      )
  return [p]


def overhang():
  p = Part('Fascia')
  q = Part('Frost')
  for d, y, h, col in [
    (2.684, 0, 0.168, iron),
    (2.724, 0.133, 0.086, 0xB1B4AE),
    (2.686, 0.271, 0.242, 0x4D5F68),
    (2.736, 0.403, 0.063, 0xD4CEC0),
  ]:
    p.cuboid((0, y, d * 0.5 - 0.03), (3.5, h, d), col)
  for j in range(3):
    x = (j - 1) * 1.161
    for k in range(3):
      z = (k + 1) * 0.699 - 0.014
      p.cuboid((x, -0.093, z), (1.137, 0.057, 0.68), 0x525454)
      q.cuboid((x, -0.132, z), (1.061, 0.038, 0.596), 0xFFE7C8, 0.62)
    p.rod((x, 1.652, -0.022), (x, 0.429, 2.453), 0.034, 0.031, 0x858C90, 8)
    p.cuboid((x, 1.633, 0.037), (0.187, 0.247, 0.122), iron)
  for y in [0.169, 0.253, 0.34]:
    p.cuboid((0, y, 2.662), (3.5, 0.032, 0.078), 0xACB4B2)
  return [p, q]


def blade():
  frame = Part('Blade')
  glyph = Part('Tea')
  for y in [0.455, 3.474]:
    frame.cuboid((0, y, 0.096), (0.391, 0.368, 0.222), iron)
    frame.cuboid((0, y, 0.808), (0.117, 0.118, 1.423), 0x394557)
  frame.cuboid((0, 1.97, 1.16), (0.35, 3.953, 1.094), 0x432526)
  for sign in [-1, 1]:
    for off in [-1, 1]:
      z = 1.16 + 0.498 * off
      frame.cuboid((0.18 * sign, 1.971, z), (0.093, 3.953, 0.076), bronze)
      glyph.cuboid((0.231 * sign, 1.972, z), (0.027, 3.882, 0.031), 0xE09F5A)
    for y in [0.061, 3.88]:
      frame.cuboid((0.18 * sign, y, 1.16), (0.098, 0.086, 1.03), bronze)
    frame.cuboid((0.184 * sign, 1.97, 1.16), (0.044, 3.74, 0.874), 0x194749)

    def stroke(y, a, b, c, d, sign=sign):
      def at(u, v):
        return (0.247 * sign, y + v, 1.16 - sign * u)

      glyph.rod(at(a, b), at(c, d), 0.038, 0.038, light, 8, caps=True)

    stroke(3.045, -0.297, 0.413, 0.297, 0.413)
    stroke(3.045, 0, 0.413, 0, -0.415)
    stroke(1.956, -0.255, 0.41, -0.255, -0.41)
    for h in [-0.41, 0, 0.41]:
      stroke(1.956, -0.255, h, 0.238 if h == 0 else 0.283, h)
    for i in [-1, 1]:
      stroke(0.886, 0, 0.427, 0.307 * i, -0.41)
    stroke(0.886, -0.198, -0.147, 0.204, -0.147)
  return [frame, glyph]


def timepiece():
  frame = Part('Bracket')
  dial = Part('Dial')
  frame.cuboid((0, 0, 0.088), (0.443, 2.65, 0.244), iron)
  for y in [-0.92, 0.92]:
    frame.cuboid((0, y, 0.935), (0.158, 0.113, 1.784), iron)
    frame.rod((0, y * 1.4, 0.055), (0, y, 0.886), 0.041, 0.051, bronze, 8)

  def disk(p, x, z, r, tint):
    p.rod((x, 0, 1.538), (z, 0, 1.538), r, r, tint, 48, caps=True)

  disk(frame, -0.242, 0.242, 0.936, iron)
  for sign in [-1, 1]:
    disk(frame, 0.236 * sign, 0.268 * sign, 0.876, bronze)
    disk(frame, 0.267 * sign, 0.281 * sign, 0.822, iron)
    disk(dial, 0.279 * sign, 0.291 * sign, 0.763, 0xFFE9C6)

    def dot(a, r, x, sign=sign):
      return (x * sign, r * cos(a), 1.538 - r * sign * sin(a))

    for i in range(12):
      frame.rod(
        dot(i * tau / 12, 0.564 if i % 3 == 0 else 0.631, 0.311),
        dot(i * tau / 12, 0.728, 0.311),
        0.022,
        0.023,
        iron,
        6,
        caps=True,
      )
    disk(frame, 0.309 * sign, 0.354 * sign, 0.079, bronze)
  # Separate local pivots. Both sides read the same in-game clock.
  hour, minute = Part('Hour'), Part('Minute')
  for hand, length, radius in [(hour, 0.437, 0.056), (minute, 0.607, 0.037)]:
    hand.rod((0, -0.108, 0), (0, length, 0), radius, radius * 0.5, iron, 8, caps=True)
  return [frame, dial, hour, minute]


def components():
  return [arch(), railing(), overhang(), blade(), timepiece()]


def exhibit(place):
  place('Archivolt', -3.5, 3.73)
  place('Archivolt', 0, 3.73)
  for x in [-3.5, 0]:
    place('Baluster', x, 1.711)
  place('Fascia Frost', -1.75, 1.187, scale=(2, 1, 1))
  place('Blade Tea', 2.78, 1.26)
  place('Bracket Dial', 5.44, 3.1)
  for side in [-1, 1]:
    place('Minute', 5.44 + 0.343 * side, 3.1, 1.538, angle=-1.047 * side)
    place('Hour', 5.44 + 0.314 * side, 3.1, 1.538, angle=0.956 * side)
  return (9.84, -16, 5.71), (0.244, -0.768, 2.843)
