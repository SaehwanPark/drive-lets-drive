"""Press and trim for the 1999 Japanese sedan, in metres."""

from math import cos, pi, sin

from kit import material, mesh, sheet

SIDES = ((-1, 'L'), (1, 'R'))


def colours(m):
  m['coat'].diffuse_color = (0.008, 0.071, 0.52, 1)
  m['coat'].node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = m[
    'coat'
  ].diffuse_color
  m.update(
    deep=material('Blue return', 0x10367C, 0.24, 0.38),
    steel=material('Valve steel', 0x68686A, 0.34, 0.71),
    die=material('Gold web', 0xA6762E, 0.302, 0.74),
    gold=material('Champagne', 0xBE914B, 0.29, 0.76),
    dish=material('Anodized barrel', 0x92723E, 0.42, 0.64),
    iron=material('Hub face', 0x646468, 0.47, 0.57),
    crush=material('Injection', 0x12151C, 0.392),
    pit=material('Grille shadow', 0x06080C, 0.83),
    cord=material('Window rubber', 0x0A0D12, 0.51),
    dot=material('Heel rubber', 0x242429, 0.712),
    reflector2=material('Collimator', 0xDDDFDC, 0.153, 0.67),
    pike=material('Ivory', 0xDEE0D7, 0.48),
    file=material('Drawn steel', 0x929BA1, 0.19, 0.81),
    scar=material('Rear lens', 0x7D0917, 0.208, 0.11),
    drum=material('Lamp cone', 0xF3F3DE, 0.22, 0.53),
    leaf=material('Tungsten', 0xFFF9E6, 0.21, 0.32, 0xF5A534),
    clear=material('Fluted optical cover', 0xBACCDE, 0.162, 0.27),
    garnet=material('Red polycarbonate', 0xC60919, 0.153, 0.2),
    smoked=material('Neutral prisms', 0x989A95, 0.18, 0.34),
    sill=material('Weather strip', 0x222531, 0.54),
    felt=material('Burr', 0x151A21, 0.98),
    vinyl=material('Soft touch', 0x282B30, 0.564),
    weave=material('Dense cloth', 0x35323A, 0.94),
    anthracite=material('Charcoal weave', 0x4B4949, 0.93),
    red=material('Shoulder textile', 0xBF291E, 0.79),
    thread=material('Welt cord', 0xF1463F, 0.78),
    buckle=material('Quick release', 0xC0231B, 0.37),
    blue=material('Climate', 0x3F6CA5, 0.52),
    light=material('Printed dials', 0xE6E1D0, 0.435, 0.03, 0x847663),
    orange=material('Radiant needle', 0xD72412, 0.36, 0.12, 0xF22011),
    panel=material('Lime dots', 0x98C5A7, 0.33, 0.14, 0x6B9875),
    handle=material('Overmould', 0x222124, 0.562),
    argent=material('Silvering', 0x748A9E, 0.12, 0.61),
  )
  for key, name, color, opacity in [
    ('windscreen', 'Clear laminated', 0x98B1B2, 0.105),
    ('side', 'Green safety', 0x577777, 0.151),
    ('back', 'Heated safety', 0x466770, 0.199),
    ('neutral', 'Fog band', 0x353F4B, 0.448),
  ]:
    m[key] = material(name, color, 0.096, 0.26)
    film(m[key], opacity)
  for key, a in [('clear', 0.304), ('garnet', 0.39), ('smoked', 0.562)]:
    film(m[key], a)


def film(mat, alpha):
  mat.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value = alpha
  mat.diffuse_color = (*mat.diffuse_color[:3], alpha)
  mat.surface_render_method = 'DITHERED'


def mix(lo, hi, t):
  return lo + (hi - lo) * t


def steps(a, b, n):
  return [mix(a, b, k / n) for k in range(n + 1)]


def ease(x):
  t = min(1, max(x, 0))
  return t * t * (3 - 2 * t)


def profile(x, curve):
  """Shape-preserving interpolation at the actual press stations."""

  def slope(i):
    if i < 0 or i + 1 >= len(curve):
      return 0
    a, b = curve[i : i + 2]
    return (b[1] - a[1]) / (b[0] - a[0])

  def tangent(i):
    a, b = slope(i - 1), slope(i)
    return 2 * a * b / (a + b) if a * b > 0 else 0

  for i, (right, height) in enumerate(curve[1:]):
    if x <= right:
      z, h = curve[i]
      t = max(0, (x - z) / (right - z))
      return mix(h, height, ease(t)) + t * (1 - t) * (right - z) * (
        (1 - t) * tangent(i) - t * tangent(i + 1)
      )
  return curve[-1][1]


def roll(w, h, r, n=5):
  ring = []
  x, y = w / 2 - r, h / 2 - r
  for i, (dx, dy) in enumerate(((x, y), (-x, y), (-x, -y), (x, -y))):
    for a in steps(i * pi / 2, (i + 1) * pi / 2, n):
      ring.append((dx + r * cos(a), dy + r * sin(a)))
  return ring


def press(name, rings, mat, parent, smooth=True):
  n = len(rings[0])
  end = n * (len(rings) - 1)
  faces = [tuple(reversed(range(n))), tuple(range(end, end + n))]
  for j in range(0, end, n):
    for i in range(n):
      a, b = i + j, (i + 1) % n + j
      faces.append((a, b, b + n, a + n))
  return mesh(
    name, [p for ring in rings for p in ring], faces, mat, parent, closed=True, smooth=smooth
  )


def skin(name, rows, mat, parent, flip=False):
  return sheet(name, rows, mat, parent, flip=flip, smooth=True)
