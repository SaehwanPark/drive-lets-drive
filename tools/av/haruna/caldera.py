"""Two landscape grammars. A cut terrace versus branching forms in volcanic rock."""

from math import sin, cos, tau
from random import Random
from forms import Part
from mathutils import Vector


def skyline(shelf):
  # A broken crater rim: short channels in the flanks end in darker toes.
  p = Part('Summit')
  rng = Random(93)
  prev = []
  for n in range(23):
    t = n / 23
    row = []
    for i in range(85):
      a = tau * i / 85
      channel = sin(15 * a + t * 2.3) * 0.052 + sin(32 * a - t) * 0.023
      radius = (1.13 - t) * (1 + 0.12 * cos(4 * a) + 0.15 * sin(7 * a) + channel)
      h = -36 * (n == 0) + 114 * t**1.48 + (8 * sin(3 * a) + 7 * cos(5 * a) + rng.uniform(-2, 2)) * t
      if shelf:
        radius *= 1 - 0.1 * sin(t * 7) ** 2
        h = round(h / 5) * 5 + sin(6 * a) + t
      row.append((134 * radius * cos(a) + 35 * t, h, 113 * radius * sin(a) - 31 * t))
    if n:
      for i in range(len(row)):
        hue = 0x556246 if n < 15 else (0x7A7965 if n < 19 else 0x827768)
        scale = (0.77 + 0.22 * cos(15 * tau * i / 85 + t * 2.3)) * rng.uniform(0.82, 1.13)
        p.face([prev[i - 1], prev[i], row[i]], hue, shade=scale)
        p.face([row[i], row[i - 1], prev[i - 1]], hue, shade=scale * 1.04)
    prev = row
  for i in range(len(prev)):
    p.face([prev[i - 1], prev[i], (33, 107, -32)], 0x716951, shade=rng.uniform(0.75, 1))
  return p


def plume(index, shelf):
  p = Part('Grass' + str(index))
  rng = Random(733 + index)
  for i in range(78):
    a = rng.uniform(-0.71, 0.71)
    z = rng.uniform(-1.7, 1.7)
    t = rng.uniform(0.41, 1.16)
    sway = 0.21 * sin(1.8 * z) + rng.uniform(-0.19, 0.19)
    lean = rng.uniform(0.04, 0.28)
    w = rng.uniform(0.021, 0.061)
    knee = Vector((a + lean * 0.42, t * 0.65, z + sway * 0.33))
    width = Vector((w, -w * 0.1, w * 0.47)) if i % 2 else Vector((0.3 * w, -w * 0.1, -w))
    base = Vector((a, -0.6, z))
    ear = i % 5 == 0 if shelf else i % 3 == 0
    tint = rng.choice([0x8C8235, 0x8A943A, 0x998F41, 0xB6A748, 0xADA048])
    end = Vector((a + lean, t if ear else t * 0.81, z + sway))
    p.plate(
      base - width, base + width, knee + width * 0.64, knee - width * 0.64, tint, [0.34, 0.38, 0.85, 0.97]
    )
    p.face([knee - width * 0.64, knee + width * 0.64, end], tint, shade=[0.85, 0.96, 1.22])
    if ear:
      brush = Vector((lean * 0.6, rng.uniform(0.18, 0.49), sway * 0.6))
      for side in (width, Vector((width.z, 0, -width.x))):
        p.plate(
          end,
          end + brush * 0.32 + side,
          end + brush,
          end + brush * 0.64 - side,
          0xFFE4A4,
          [0.65, 1, 1.37, 1.15],
        )
  return p


def wall(index, shelf):
  p = Part('Crag' + str(index))
  rng = Random(134 + index)

  def at(u, h, r=0):
    return (1.24 + h * 0.32 + r, h, u)

  # Shared border profiles for the affine map between adjacent stations.
  for j in range(10):

    def point(i, k):
      h = k * 0.69 - 0.55
      u = i * 0.5
      if i == 0 or i == 6:
        return at(u, h)
      if shelf:
        return at(u, h, 0.06 * sin(i + 3 * k))
      return at(
        u + 0.13 * sin(i + k),
        h + 0.14 * cos(k * 2 + i),
        0.23 * sin(2 * i + k * 0.5 + index) + 0.09 * cos(i - 2 * k),
      )

    for i in range(6):
      q = [point(i, j), point(i + 1, j), point(i + 1, j + 1), point(i, j + 1)]
      moss = sin(i * 1.38 + j * 0.79 + index) + sin(j * 1.73) > 1.17 or j > 7
      color = rng.choice(
        [0x52602A, 0x6C7535, 0x62693C] if moss else [0x695E54, 0x746D62, 0x5C564F, 0x80786B]
      )
      if shelf:
        p.face(q, 0x383330)
        mid = sum((Vector(v) for v in q), Vector()) / 4
        face = [mid + (Vector(v) - mid) * 0.943 - Vector((rng.uniform(0.07, 0.12), 0, 0)) for v in q]
        p.face(face, color)
        for k in range(4):
          p.plate(q[k - 1], q[k], face[k], face[k - 1], 0x534B43)
      else:
        p.face(q[:3], color, shade=0.86)
        p.face([q[0], q[2], q[3]], color, shade=1.03)
  if not shelf:
    # Diagonal steel mesh anchored with stone bolts.
    for j in range(4):
      for i in range(2):
        u = i * 1.5
        h = j * 1.48
        for k in [0, 1]:
          p.rod(
            at(u, h + 1.48 * k, -0.34), at(u + 1.5, h + 1.48 * (1 - k), -0.34), 0.019, 0.019, 0x989690, 4
          )
        p.cuboid(at(u + 0.75, h + 0.74, -0.38), (0.16, 0.195, 0.195), 0xB7B5A0)
  for j in range(10):
    z = rng.uniform(0.1, 2.9)
    top = rng.uniform(4.8, 6.1)
    bottom = top - rng.uniform(0.28, 2.15)
    for n in range(4):
      h = bottom + (top - bottom) * n / 4
      p.face(
        [at(z - 0.12, h, -0.43), at(z + 0.18, h + 0.16, -0.45), at(z + 0.03, h + 0.57, -0.43)],
        rng.choice([0x808E34, 0x81914A, 0x506334]),
      )
  p.plate(at(0, 6.35), at(3, 6.35), at(3, 5, 2.9), at(0, 5, 2.9), 0x615E34)
  p.plate(at(0, 5, 2.9), at(3, 5, 2.9), at(3, -2, 4), at(0, -2, 4), 0x534D36)
  p.cuboid((0.79, -0.045, 1.5), (0.63, 0.46, 3), 0x777773)
  return p


def maple(index, shelf):
  p = Part('Bole' + str(index))
  leaves = Part('Spray' + str(index))
  rng = Random(713 + index)

  def stem(k):
    return Vector((0.24 * sin(k * 1.83), k * 2.17, 0.18 * k - 0.3 * index * k))

  p.rod((0, -2, 0), stem(1), 0.31, 0.2, 0x483731)
  for k in range(1, 4):
    p.rod(stem(k), stem(k + 1), 0.24 - 0.056 * k, 0.23 - 0.056 * (k + 1), 0x513A30, 6)
  for i in range(19):
    a = i * 2.4
    j = 1 + i // 7
    reach = (3.36 - 0.49 * j) * rng.uniform(0.68, 1.34)
    root = stem(j) + Vector((0, (i % 7) * 0.245, 0))
    axis = Vector((sin(a), 0, cos(a)))
    top = root + axis * reach
    top.y += rng.uniform(2, 3.15) if not shelf else 1.44
    mid = (root + top) / 2 + Vector((0, 0.47, 0))
    p.rod(root, mid, 0.102, 0.063, 0x503D33, 5)
    p.rod(mid, top, 0.063, 0.024, 0x48392F, 4)
    for n in range(9):
      v = a + rng.uniform(-2.25, 2.25)
      end = top + Vector(
        (cos(v), rng.uniform(-0.18, 0.58) if shelf else rng.uniform(-0.66, 1.3), sin(v))
      ) * rng.uniform(0.82, 1.75)
      leaves.spray(
        top - axis * 0.53,
        end,
        rng.uniform(1.06, 1.87),
        0xFFF6D8,
        rng.uniform(0, 3.14),
        (0.42 + 0.11 * j) * rng.uniform(0.78, 1.38),
      )
  return [p, leaves]
