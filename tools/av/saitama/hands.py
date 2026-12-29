"""Hand-sewn driving gloves. Joint coordinates are in the cabin floor frame."""

from math import cos, pi, sin, sqrt

from kit import block, local, mount, rail
from mathutils import Quaternion, Vector
from profiles import closed, mix, oval, samples

from .column import PITCH, RADIUS, REACH, SIDES


def glove(node, k, s, m):
  back = []
  for z, x, y, w, r in [
    (-0.016, 0.024, 0.003, 0.009, 0.033),
    (-0.011, 0.024, 0.001, 0.015, 0.04),
    (0.005, 0.025, 0.002, 0.017, 0.044),
    (0.021, 0.021, 0.002, 0.022, 0.044),
    (0.033, 0.015, 0.004, 0.028, 0.044),
    (0.047, 0.014, 0.001, 0.027, 0.041),
    (0.066, 0.016, -0.004, 0.026, 0.035),
    (0.085, 0.014, -0.007, 0.026, 0.03),
  ]:
    back.append([(s * (x + w * u), y + r * v, z - 0.002 * v) for u, v in oval(32, 0.865)])
  closed('Palm' + k, back, m['nappa'], node)
  for j in [3, 6, 26, 29]:
    rail('Seam' + k + str(j), [row[j] for row in back[1:]], 0.00083, m['strap'], node, steps=6)
  for i in range(3):
    y = (i - 1) * 0.016 + 0.002
    for j in range(4):
      x = back[2 + j][0][0] - 0.0029 * s * abs(i - 1)
      block(
        f'Stitch{k}{i}_{j}',
        (x, y, back[2 + j][0][2]),
        (0.002, 0.003, 0.004),
        m['strap'],
        node,
        0.00081,
      )
  pivot = mount('Knuckles' + k, parent=node)
  for j in range(4):
    y = 0.031 - 0.021 * j
    rings = []
    for t in samples(0, 1, 15):
      a = mix(0.263, (3.084, 3.327, 3.11, 2.717)[j], t)
      base = 0.028 + 0.004 * (1 - t) ** 3
      r = 0.0109 * (0.946 + 0.065 * cos(13 * t)) * (1 - 0.74 * max(0, (t - 0.856) / 0.144) ** 2)
      rings.append(
        [
          (s * ((base + r * u) * cos(a) - y * y * 2.891), y + r * v, -(base + r * u) * sin(a))
          for u, v in oval(16)
        ]
      )
    closed('Finger' + k + str(j), rings, m['nappa'], pivot)
    rail('Understitch' + k + str(j), [row[2] for row in rings], 0.00067, m['strap'], pivot, steps=5)
  thumb = []
  for x, y, z, r, a in [
    (0.011, 0.011, 0.053, 0.017, 0.442),
    (-0.006, 0.021, 0.039, 0.018, 0.934),
    (-0.018, 0.024, 0.026, 0.015, 0.51),
    (-0.024, 0.029, 0.014, 0.013, 0.273),
    (-0.026, 0.037, 0.003, 0.012, 0.026),
    (-0.024, 0.042, -0.006, 0.009, -0.281),
    (-0.023, 0.044, -0.008, 0.004, -0.294),
  ]:
    thumb.append([(s * (x + u * r * cos(a)), y + v * r, z - u * r * sin(a)) for u, v in oval(16)])
  closed('GloveThumb' + k, thumb, m['nappa'], node)
  rail('ThumbSeam' + k, [row[6] for row in thumb], 0.000764, m['strap'], node, steps=6)
  wrist = mount('Cuff' + k, (s * 0.016, -0.008, 0.081), node)
  for i, (z, w, h, col) in enumerate(
    [(-0.014, 0.033, 0.035, 'nappa'), (-0.01, 0.034, 0.009, 'strap'), (0.006, 0.034, 0.003, 'ice')]
  ):
    closed(
      'CuffLink' + k + str(i),
      [[(u * w, v * w * 0.98, t) for u, v in oval(24)] for t in (z, z + h)],
      m[col],
      wrist,
    )
  block(
    'PressStud' + k, (s * 0.032, 0.003, -0.006), (0.006, 0.011, 0.012), m['graphite'], wrist, 0.0028
  )
  return wrist


def sleeve(root, k, tag, start, end, span, m):
  joint = mount(tag + k, parent=root)
  joint.location = start
  joint.rotation_mode = 'QUATERNION'
  joint.rotation_quaternion = Vector((0, -1, 0)).rotation_difference((end - start).normalized())
  joint['span'] = span
  arm = tag == 'Upper'
  rows = []
  for t in samples(-0.08, 1.084 if arm else 1.034, 37):
    w = mix(0.061, 0.047, t) if arm else mix(0.047, 0.0345, t)
    w += 0.0082 * sin(t * pi) + (0.0033 * sin(36 * t) * sin(11 * t) + 0.00191 * cos(43 * t)) * sin(
      t * pi
    )
    if not arm and t > 0.984:
      w -= 0.019 * ((t - 0.984) / 0.05) ** 2
    rows.append([(u * w, v * w * 0.95, span * t + 0.005 * v) for u, v in oval(24)])
  closed('Tailoring' + tag + k, rows, m['suit'], joint)
  for i in [2, 14]:
    rail(
      'Dart' + tag + k + str(i),
      [row[i] for row in rows],
      0.00164,
      m['ice'] if i == 2 else m['strap'],
      joint,
      steps=6,
    )
  if not arm:
    for j, r in enumerate([rows[-8], rows[-6]]):
      rail('Braid' + k + str(j), [*r, r[0]], 0.00165, m['ice'], joint, steps=6)


def build(root, ref, spec, m):
  centre = Vector(local((ref[0], ref[1] - spec['drop'], ref[2] - REACH)))
  pitch = Quaternion((1, 0, 0), PITCH)
  for k, s in SIDES:
    hand = mount('Grip' + k, parent=root)
    hand.rotation_mode = 'QUATERNION'
    hand.rotation_quaternion = pitch @ Quaternion((0, -1, 0), s * 0.351)
    hand.location = centre + hand.rotation_quaternion @ Vector(local((s * RADIUS, 0, 0)))
    cuff = glove(hand, k, s, m)
    target = hand.location + hand.rotation_quaternion @ cuff.location
    origin = Vector(local((-0.391 + s * 0.178, 1.053, 0.257)))
    out = Vector(local((s * 0.224, -1, 0.191)))
    dist = (target - origin).length
    d = (target - origin).normalized()
    a, b = 0.326, 0.282
    z = (dist**2 + a * a - b * b) / (2 * dist)
    mid = origin + z * d + sqrt(a * a - z * z) * (out - out.dot(d) * d).normalized()
    sleeve(root, k, 'Upper', origin, mid, a, m)
    sleeve(root, k, 'Lower', mid, target, b, m)
