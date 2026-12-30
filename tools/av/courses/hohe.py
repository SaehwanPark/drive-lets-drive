"""Südschleife, 1968. Clipped hornbeam, outfield, hay barn and joined farm gate."""

from math import cos, sin
from random import Random

from forms import Part
from hohe_farm import cock, gate, shed, strand


def clipped(late):
  # Three metres between surveyed stations, X outward. A dark, raised
  # armature shows through backlit twigs. Leave bare stems at ankle level.
  p = Part('Renewal' if late else 'Stool')
  top = Part('HoheBud' if late else 'HoheLeaf')
  rng = Random(1359 if late else 72)
  last = None
  for i in range(14):
    z = -0.026 + 3.05 * i / 13
    h = rng.uniform(0.708, 0.849) if i not in (0, 13) else 0.806
    root = rng.uniform(0.126, 0.338)
    ring = [
      (0.264, root, z),
      (0.226, h - 0.168, z),
      (0.327, h, z),
      (0.659, h - 0.012, z),
      (0.764, h - 0.16, z),
      (0.719, root, z),
    ]
    if last:
      for j in range(-1, 5):
        k = rng.uniform(0.57, 0.83)
        p.plate(last[j], last[j + 1], ring[j + 1], ring[j], 0x4A5529 if j == 2 else 0x3C4527, k)
    last = ring
  for i in range(6):
    z = 0.232 + 0.502 * i
    v = rng.uniform(0.351, 0.567)
    foot = (v, -0.374, z)
    crotch = (v + 0.028, 0.322, z + 0.034)
    p.rod(foot, crotch, 0.068, 0.044, 0x584234, 5)
    for side in (-1, 1):
      end = (v + side * 0.173, rng.uniform(0.754, 0.929), z + side * 0.206)
      p.rod(crotch, end, 0.041, 0.016, 0x735840, 4)
    # Broken edges along the shears. Young leaves on top, shadows under the skirt.
    for j in range(10):
      a = -1 if j % 3 else 1
      line = z + rng.uniform(-0.291, 0.271)
      low = j in (0, 3)
      up = j in (1, 4, 7, 9)
      u = rng.uniform(0.39, 0.67) if low else rng.uniform(0.46, 0.77)
      start = (0.454 + 0.16 * a, u, line)
      x = 0.491 + a * (rng.uniform(0.083, 0.323) if up else rng.uniform(0.328, 0.479))
      height = (
        rng.uniform(0.112, 0.352)
        if low
        else rng.uniform(0.881, 1.126)
        if up
        else rng.uniform(0.38, 0.818)
      )
      tip = (x, height, line + rng.uniform(-0.346, 0.324))
      colour = rng.choice([0x7D9346, 0x83994D, 0xA5A354, 0x71834A, 0x6C823C])
      if late and i in (1, 2, 5) and j in (1, 2, 3, 9):
        colour = rng.choice([0xAC7D41, 0xAE8D55])
      top.spray(
        start,
        tip,
        0.388 if low else 0.492,
        colour,
        rng.uniform(-1.248, 1.052),
        0.65 + 0.692 * height,
      )
      if j == 1 or j == 7:
        p.rod(crotch, tip, 0.023, 0.006, 0x8A6542, 4)
  return p, top


def bank(seed):
  p = Part('Yarrow' if seed else 'Bent')
  rng = Random(296 if seed else 5061)
  # Flowering wiry tufts in rough grass, shorter splayed blades in scythed hay.
  for j in range(28 if seed else 39):
    theta = j * 2.379
    u, v = cos(theta), sin(theta)
    x, z = u * 0.396 * rng.random(), v * 0.461 * rng.random()
    h = rng.uniform(0.137, 0.486) if seed else rng.uniform(0.074, 0.186)
    base = (x, -0.117, z)
    w = rng.uniform(0.013, 0.033)
    mid = (x + u * h * 0.16, h * 0.62, z + v * h * 0.12)
    tip = (x + u * h * 0.46, h, z + v * h * 0.362)

    def across(q, k, w=w, v=v, u=u):
      return q[0] + w * v * k, q[1], q[2] - w * u * k

    col = (
      rng.choice([0xA1A35D, 0x919847, 0xA8AE5B, 0x858E43])
      if seed
      else rng.choice([0xB5AD62, 0xD8BD6B, 0xBAB06B])
    )
    p.plate(across(base, 1), base, mid, across(mid, 0.68), col, [0.321, 0.42, 0.89, 0.74])
    p.face([mid, tip, across(mid, 0.68)], col, shade=[0.806, 1.17, 0.869])
    if seed and j % 6 == 1:
      head = (x + u * 0.146, h + 0.127, z + v * 0.161)
      p.rod(mid, head, 0.008, 0.005, 0x88904D, 4)
      for a in (0, 2, 4):
        px, py, pz = head
        pos = (px + 0.033 * cos(a), py + 0.062, pz + 0.034 * sin(a))
        p.rod(head, pos, 0.006, 0.036, 0xE0D3AB, 5, 1, True)
  return (p,)


def components():
  yield shed(), (10, 0, 0)
  yield gate(), (-3, 0, 0)
  yield strand(), (-3, 0, -4)
  yield cock(), (0, 0, -4)
  yield bank(True), (0, 0, 0)
  yield bank(False), (0, 0, 1.3)
  yield clipped(False), (2, 0, 0)
  yield clipped(True), (2, 0, -4)


def exhibit(place):
  place('Hayloft Ironwork', 3.57, 0.117, -2.211, (0.69, 0.69, 0.69))
  place('FiveBar Hinges', -1.52, 0, 0.27)
  place('SplitPost Tension', -1.52, 0, -3.23)
  place('Windrow', 0.968, 0, 2.949)
  place('Windrow', 1.796, 0, 5.025, (0.78, 0.83, 0.7))
  place('Stool HoheLeaf', -4.39, 0, -2.86)
  place('Renewal HoheBud', -4.39, 0, 0.14)
  for i in range(6):
    place('Bent', -2.747, 0, 1 + i * 0.681)
    place('Yarrow', -4.484, 0, -2.8 + i * 0.638)
  return (-16.46, 10.176, 10.484), (0.494, 0.943, 0.052)
