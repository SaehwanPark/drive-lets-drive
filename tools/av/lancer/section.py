"""Cross-sections in ground metres. +X right, +Z towards the boot."""

from math import cos, sin, tau

from kit import material, mesh, sheet

SIDES = (('L', -1), ('R', 1))


def steps(a, b, n):
  return [a + (b - a) * j / n for j in range(n + 1)]


def mix(a, b, t):
  return a + t * (b - a)


def lerp(a, b, t):
  return tuple(mix(x, y, t) for x, y in zip(a, b))


def smooth(t):
  t = max(0, min(1, t))
  return t * t * (3 - 2 * t)


def at(t, table):
  """Slope-limited piecewise cubic through measured stations."""
  if t <= table[0][0]:
    return table[0][1:]
  if t >= table[-1][0]:
    return table[-1][1:]
  i = next(i for i, r in enumerate(table) if r[0] >= t)
  a, b = table[i - 1 : i + 1]
  dt = b[0] - a[0]
  u = (t - a[0]) / dt

  def slope(idx, k):
    def sec(p, q):
      f, g = table[p], table[q]
      return (g[k] - f[k]) / (g[0] - f[0])

    if idx == 0:
      return sec(0, 1)
    if idx == len(table) - 1:
      return sec(idx - 1, idx)
    l, r = sec(idx - 1, idx), sec(idx, idx + 1)
    return 2 * l * r / (l + r) if l * r > 0 else 0

  return tuple(
    mix(a[k], b[k], smooth(u)) + dt * u * (1 - u) * ((1 - u) * slope(i - 1, k) - u * slope(i, k))
    for k in range(1, len(a))
  )


def section(name, rows, mat, parent, *, bevel=0, soft=False):
  """Closed pressing. End loops are planar or near planar."""
  n = len(rows[0])
  assert all(len(row) == n for row in rows)
  faces = [tuple(range(n))]
  for i in range(1, len(rows)):
    for j in range(n):
      a = i * n + j
      b = i * n + (j + 1) % n
      faces.append((a - n, b - n, b, a))
  faces.append(tuple(range((len(rows) - 1) * n, len(rows) * n)))
  return mesh(
    name,
    [p for row in rows for p in row],
    faces,
    mat,
    parent,
    closed=True,
    smooth=soft,
    bevel=bevel,
  )


def panel(name, path, offset, mat, parent, bevel=0):
  return section(
    name,
    [path, [tuple(i + j for i, j in zip(point, offset)) for point in path]],
    mat,
    parent,
    bevel=bevel,
  )


def ring(a, b, r, n=5):
  """Flat rounded rectangle perimeter in counter-clockwise order."""
  return [
    (u * (a - r) + r * cos(t), v * (b - r) + r * sin(t))
    for k, (u, v) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1)))
    for t in steps(k * tau / 4, (k + 1) * tau / 4, n)
  ]


def glaze(name, rgb, amount, rough=0.085, metal=0.27):
  mat = material(name, rgb, rough, metal)
  mat.use_backface_culling = False
  shader = mat.node_tree.nodes.get('Principled BSDF')
  shader.inputs['Alpha'].default_value = amount
  mat.surface_render_method = 'BLENDED'
  return mat


# The large radius is interrupted by a small turned lip above each wheel.
# Width changes further inboard at the level of the side glass.
# station, corner at top of pressing, half width there, width at spear
BELT = (
  (-1.951, 0.710, 0.771, 0.801),
  (-1.846, 0.751, 0.758, 0.833),
  (-1.58, 0.811, 0.745, 0.853),
  (-1.262, 0.858, 0.741, 0.855),
  (-1.015, 0.885, 0.737, 0.837),
  (-0.81, 0.898, 0.735, 0.830),
  (-0.32, 0.915, 0.755, 0.833),
  (0.238, 0.939, 0.763, 0.834),
  (0.753, 0.961, 0.752, 0.830),
  (1.12, 0.979, 0.737, 0.826),
  (1.367, 0.993, 0.714, 0.826),
  (1.67, 1.008, 0.679, 0.821),
  (1.86, 1.022, 0.652, 0.805),
  (2.027, 1.017, 0.612, 0.767),
)


def belt(z):
  return at(z, BELT)


def spine(z):
  return 0.651 + 0.015 * z


def skin(y, z):
  h, x, b = belt(z)
  dy = y - spine(z)
  if dy < 0:
    return (
      b
      + at(
        dy,
        (
          (-0.48, -0.063),
          (-0.40, -0.042),
          (-0.34, -0.021),
          (-0.21, -0.006),
          (-0.032, -0.001),
          (-0.009, -0.004),
          (0, 0),
        ),
      )[0]
    )
  t = dy / (h - spine(z))
  return (
    b
    + at(
      t,
      (
        (0, 0),
        (0.064, -0.001),
        (0.49, -0.006),
        (0.76, -0.014),
        (0.824, -0.019),
        (0.93, -0.042),
        (1, x - b),
      ),
    )[0]
  )


def on_side(s, y, z, off=0):
  return (s * (skin(y, z) + off), y, z)


def flank(label, s, zpath, low, paint, parent):
  def line(z):
    h = belt(z)[0]
    lo = low(z) if callable(low) else low
    k = spine(z)
    ys = [
      0.22,
      0.232,
      0.258,
      0.297,
      0.344,
      0.398,
      0.472,
      0.52,
      0.57,
      k - 0.044,
      k - 0.025,
      k - 0.012,
      k - 0.007,
      k - 0.004,
      k,
    ]
    ys.extend(
      mix(k, h, t)
      for t in [
        0.027,
        0.064,
        0.121,
        0.19,
        0.28,
        0.38,
        0.49,
        0.59,
        0.68,
        0.76,
        0.794,
        0.824,
        0.87,
        0.9,
        0.93,
        0.956,
        0.978,
        1,
      ]
    )
    # Resample the same grain of sheet metal above the curved cut line.
    return (
      [on_side(s, mix(lo, h, i / 38), z) for i in range(39)]
      if callable(low)
      else [on_side(s, y, z) for y in [lo] + [v for v in ys if v > lo + 0.0001]]
    )

  return sheet(label, [line(z) for z in zpath], paint, parent, flip=s < 0)
