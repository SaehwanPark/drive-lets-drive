"""School sun breaks, enclosed gallery ends, open repair pad and elevated greywater tank."""

from math import cos, sin, tau

from forms import Part

chalk = 0xD7D6C9
steel = 0x6F8183
coal = 0x263940
trim = 0x2A726F
rust = 0xB65E3B
zinc = 0xA5ABA4
pipe = 0x657577


def classroom():
  # One 14 m seminar module. Use the existing spandrel and columns as anchors.
  p = Part('Screen')
  p.cuboid((0, 7.554, 6.69), (13.986, 0.142, 1.659), steel)
  p.cuboid((0, 7.62, 7.51), (13.98, 0.23, 0.106), chalk)
  p.cuboid((0, 7.41, 7.421), (13.974, 0.164, 0.133), coal)
  p.cuboid((0, 8.858, 6.94), (13.985, 0.269, 0.142), trim)
  for i in range(4):
    x = i * 3.5 - 6.867
    p.cuboid((x, 6.373, 6.62), (0.077, 2.229, 0.73), zinc)
    p.rod((x, 8.539, 6.11), (x, 7.62, 7.376), 0.04, 0.047, pipe, 7, caps=True)
    for j in range(3):
      p.cuboid((x + 1.607, 6.93 + 0.156 * j, 6.391), (3.03, 0.058, 0.602), chalk)
    # Downpipe and an offset shoe at each end of the lower gallery.
    if i in (0, 3):
      a = x + 0.219
      p.rod((a, 0.21, 6.52), (a, 4.181, 6.52), 0.082, 0.082, steel, 9)
      p.rod((a, 0.27, 6.52), (a, 0.13, 6.779), 0.085, 0.089, steel, 9, caps=True)
      for y in (0.66, 2.94, 3.927):
        p.cuboid((a, y, 6.456), (0.261, 0.082, 0.338), coal)
  return [p]


def gallery():
  p, g, l = Part('Gallery'), Part('StormGlass'), Part('Downlight')
  # End screens on the existing deck, with an unobstructed stair landing.
  for sign in (-1, 1):
    x = 4.704 * sign
    for z in (5.573, 6.919):
      p.cuboid((x, 6.61, z), (0.104, 3.801, 0.119), coal)
    p.cuboid((x, 6.157, 6.231), (0.128, 0.127, 1.404), zinc)
    g.cuboid((x, 6.603, 6.237), (0.064, 3.64, 1.328), 0x477882)
    a = sign * 3.685
    p.cuboid((a, 7.077, 6.993), (2.135, 0.096, 0.108), steel)
    p.cuboid((sign * 2.66, 6.603, 6.977), (0.089, 3.698, 0.126), chalk)
    for j, y in enumerate((5.89, 7.761)):
      g.cuboid((a, y, 6.961), (2.07, (2.23, 1.209)[j], 0.051), (0x375966, 0x63818A)[j])
    p.cuboid((sign * 5.312, 7.243, 5.977), (1.101, 2.682, 0.206), coal)
    for j in range(9):
      p.cuboid((sign * 5.312, 6.19 + j * 0.274, 6.112), (1.009, 0.121, 0.197), zinc)
    # Narrow strip, shielded from above. No broad emissive front.
    p.cuboid((sign * 1.32, 8.33, 7.063), (2.51, 0.155, 0.461), coal)
    l.cuboid((sign * 1.32, 8.249, 7.163), (2.336, 0.087, 0.283), 0xFFDBA8)
  p.cuboid((0, 8.546, 7.406), (9.829, 0.273, 0.734), chalk)
  p.cuboid((0, 8.479, 7.781), (9.817, 0.091, 0.042), trim)
  for x in (-4.64, -2.66, 0, 2.66, 4.64):
    p.rod((x, 9.148, 6.983), (x, 8.521, 7.636), 0.039, 0.057, zinc, 6)
  return p, g, l


def service():
  p, l = Part('Repair'), Part('BenchLight')
  p.cuboid((0, 0.133, 0), (14.92, 0.266, 10.1), 0x93958C)
  p.cuboid((0, 2.14, -4.622), (14.47, 3.84, 0.17), coal)
  p.cuboid((0, 4.751, -4.633), (14.504, 1.534, 0.17), trim)
  for i in range(32):
    p.cuboid((0.446 * (i - 15.5), 2.89, -4.498), (0.081, 5.3, 0.14), steel)
  # Tie beams, roof purlins and a small cantilever over the hose carts.
  for x in (-7.142, 0, 7.142):
    for z in (-4.51, 4.138):
      p.cuboid((x, 2.863, z), (0.272, 5.668, 0.241), steel)
      p.cuboid((x, 0.74, z), (0.421, 1.48, 0.483), chalk)
      p.cuboid((x, 1.378, z), (0.425, 0.193, 0.487), rust)
      p.rod((x, 3.614, z), (x, 4.907, z * 0.668), 0.081, 0.087, zinc, 6, caps=True)
    for y in (4.894, 5.638):
      p.cuboid((x, y, 0.143), (0.207, 0.184, 10.537), chalk)
    for j in range(9):
      z = j * 1.171 - 5.092
      y = (4.89, 5.64)
      p.rod((x, y[j % 2], z), (x, y[(j + 1) % 2], z + 1.179), 0.077, 0.077, steel, 6)
  for j in range(7):
    p.cuboid((0, 5.787, j * 1.701 - 4.989), (14.89, 0.17, 0.143), zinc)
  p.cuboid((0, 5.921, 0.109), (14.983, 0.157, 10.687), steel)
  p.cuboid((0, 5.765, 5.51), (14.983, 0.537, 0.187), chalk)
  p.cuboid((0, 5.49, 5.522), (14.985, 0.151, 0.196), trim)
  for x in (-3.572, 3.572):
    for z in (-2.212, 2.317):
      for dx in (-1.792, 1.792):
        p.rod((x + dx, 4.849, z), (x + dx, 5.934, z), 0.026, 0.026, coal, 5)
      p.cuboid((x, 4.87, z), (4.03, 0.166, 0.46), pipe)
      l.cuboid((x, 4.78, z), (3.81, 0.094, 0.371), 0xEDE1CB)
    # Tool chest and a pair of hose reels on a stand.
    p.cuboid((x, 1.06, -3.512), (4.84, 1.592, 1.25), trim)
    p.cuboid((x, 1.886, -3.45), (4.93, 0.12, 1.61), zinc)
    for i in range(4):
      p.cuboid((x, 0.655 + i * 0.327, -2.832), (4.32, 0.074, 0.119), steel)
    for k in (-1, 1):
      a = x + k * 0.825
      p.cuboid((a, 1.041, 0.224), (0.231, 1.571, 0.65), rust)
      for z in (0.486, 1.043):
        p.rod((a, 1.307, z), (a, 1.307, z + 0.08), 0.74, 0.74, zinc, 20, caps=True)
      p.rod((a, 1.307, 0.53), (a, 1.307, 1.081), 0.58, 0.58, coal, 18)
      for i in range(6):
        t = i * tau / 6
        p.rod(
          (a, 1.307, 1.121),
          (a + cos(t) * 0.652, 1.307 + sin(t) * 0.652, 1.121),
          0.043,
          0.043,
          pipe,
          6,
        )
      p.rod((a, 1.307, 1.111), (a, 1.307, 1.243), 0.169, 0.18, trim, 12, caps=True)
  return p, l


def reservoir():
  p = Part('Reservoir')

  def pipework(a, b, r=0.058, color=steel):
    p.rod(a, b, r, r, color, 7, caps=True)

  def radial(j, n, r, y):
    t = (j + 0.5) * tau / n
    return cos(t) * r, y, sin(t) * r

  # A low vessel on a six-legged truss. Inspection rail follows the platform.
  for j in range(6):
    a, b = radial(j, 6, 3.755, 0), radial(j, 6, 3.03, 10.224)
    p.cuboid((a[0], 0.46, a[2]), (1.116, 0.921, 1.212), 0x999883)
    p.rod(a, b, 0.239, 0.183, coal, 9)
    for k in range(2):
      y, r = 1.079 + k * 4.44, 3.679 - k * 0.316
      near = radial(j, 6, r, y)
      pipework(near, radial(j + 1, 6, r, y), 0.093, coal)
      for s in (-1, 1):
        pipework(near, radial(j + s, 6, r - 0.316, y + 4.44), 0.065, steel)
  for j in range(24):

    def at(h, index=j):
      return radial(index, 24, 3.902, h)

    pipework(at(10.228), at(11.301), 0.039)
    if j == 5:
      continue  # open at the ladder head
    for h in (10.758, 11.277):
      pipework(at(h), radial(j + 1, 24, 3.902, h), 0.036, zinc)
  for y, v, r, s, c in [
    (9.92, 10.237, 4.025, 4.026, steel),
    (10.21, 10.62, 3.007, 3.33, coal),
    (10.62, 14.44, 3.33, 3.33, 0x92978D),
    (14.44, 15.083, 3.33, 3.284, trim),
    (15.032, 15.91, 3.51, 0.583, steel),
    (15.89, 16.072, 0.607, 0.611, coal),
  ]:
    p.rod((0, y, 0), (0, v, 0), r, s, c, 36, caps=True)
  for h in [10.641, 11.683, 12.731, 13.829, 14.997]:
    p.rod((0, h, 0), (0, h + 0.074, 0), 3.39, 3.39, pipe, 36, caps=True)
  for x in (-0.317, 0.317):
    pipework((x, 0.064, 4.098), (x, 11.29, 4.098), 0.061)
    for h in (1.08, 5.52, 10.05):
      pipework((x, h, 4.098), (x, h, (2.59 if h > 2 else 3.14)))
  for j in range(28):
    h = j * 0.351 + 0.22
    pipework((-0.317, h, 4.098), (0.317, h, 4.098), 0.033, zinc)
  # Safety hoops stop below the walk and remain open on the tank side.
  for h in (2.79, 4.42, 6.07, 7.72, 9.37, 10.933):

    def point(t, y=h):
      return cos(t) * 0.389, y, 4.091 + sin(t) * 0.687

    for i in range(8):
      pipework(point(i * tau / 16), point((i + 1) * tau / 16), 0.027, zinc)
  for i in range(1, 4):
    t = i * tau / 8
    pipework(point(t, 2.79), point(t, 10.934), 0.023, steel)
  # Supply standpipe enters a sheltered manifold at the foot.
  pipework((0, 0.31, 0), (0, 9.961, 0), 0.318, trim)
  pipework((0, 0.788, 0), (2.181, 0.788, 0), 0.197, steel)
  p.cuboid((1.813, 0.97, 0), (1.917, 1.939, 2.206), 0x536565)
  for y in range(6):
    p.cuboid((1.93, 0.318 + y * 0.243, 1.114), (1.281, 0.094, 0.095), zinc)
  p.cuboid((1.813, 1.94, 0), (2.216, 0.132, 2.542), chalk)
  return [p]


def components():
  yield classroom(), (-13, 0, 0)
  yield gallery(), (0, 0, 0)
  yield service(), (14, 0, 0)
  yield reservoir(), (24, 0, -4)


def exhibit(place):
  # Draw the existing supports only for the study. The previous file still
  # owns those meshes at runtime and the export contains no repeated walls.
  import skills

  for part in skills.wing():
    part.finish((-13, 0, 0))
  for part in skills.gallery():
    part.finish((0, 0, 0))
  place('Screen', -13)
  place('Gallery StormGlass Downlight', 0)
  place('Repair BenchLight', 14)
  place('Reservoir', 23, 0, -9)
  return (24, -71, 20), (3.01, 0.16, 6.623)
