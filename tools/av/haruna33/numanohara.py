"""Original Numanohara grass, dwarf bamboo and fractured shoulder stones."""

from math import cos, sin, tau
from random import Random

from forms import Part
from mathutils import Vector


def span(a, length, rise=0):
  return Vector((cos(a) * length, rise, sin(a) * length))


def blade(part, base, angle, length, width, lift, fall, tone, light):
  """The ridge turns as each blade opens and its tip falls under its own weight."""
  first = base + span(angle, 0.21 * length, lift * 0.67)
  fold = base + span(angle + 0.035, 0.53 * length, lift)
  bend = base + span(angle + 0.089, 0.77 * length, lift - 0.24 * fall)
  tip = base + span(angle + 0.18, length, lift - fall)
  for side in (-1, 1):

    def edge(p, turn, scale, side=side):
      return p + span(angle + 0.25 * tau + turn, scale * width * side, -0.31 * width)

    a = edge(first, -0.061, 0.86)
    b = edge(fold, 0.074, 1)
    c = edge(bend, 0.22, 0.61)
    k = light * (0.82 + side * 0.13)
    part.face([base, a, first], tone, shade=[0.32 * light, 0.72 * k, 0.79 * light])
    part.plate(first, a, b, fold, tone, [0.79 * light, 0.72 * k, k, 1.08 * light])
    part.plate(fold, b, c, bend, tone, [1.08 * light, k, 1.13 * k, 1.18 * light])
    part.face([bend, c, tip], tone, shade=[1.18 * light, 1.13 * k, light])


def silver_grass(index):
  """Dry leaves bend out from the crown, silver fan-shaped panicles lean together."""
  part = Part(f'Susuki{index}')
  rng = Random(8309 + index)
  breeze = rng.uniform(-0.34, 0.23)
  for i in range(6):
    base = span(i * 2.4, rng.uniform(0.07, 0.38), -0.126)
    h = rng.uniform(0.89, 1.38)
    for j in range(6):
      turn = (i + j) * 2.4 + rng.uniform(-0.6, 0.6)
      tone = rng.choice((0x91813C, 0xC2964F, 0xAE9148, 0xBBA462, 0x877934, 0x8B823D))
      blade(
        part,
        base,
        turn,
        rng.uniform(0.31, 0.62),
        rng.uniform(0.012, 0.026),
        h * rng.uniform(0.53, 0.91),
        rng.uniform(0.07, 0.31),
        tone,
        rng.uniform(0.81, 1.26),
      )
    a = breeze + rng.uniform(-0.76, 0.76)
    top = base + span(a, rng.uniform(0.11, 0.39), h)
    joint = base.lerp(top, 0.69) - span(a, 0.064)
    part.rod(base, joint, 0.009, 0.0063, 0xC4A858, 3)
    part.rod(joint, top, 0.0063, 0.0052, 0xD3B567, 3)
    for j in range(2):
      spine = base.lerp(joint, 0.59 + j * 0.35)
      blade(part, spine, a + j * 3.13, 0.32, 0.015, 0.19, 0.033, 0xDEC57B, 1.16)
    axis = span(a, 0.195, 0.17)
    # Fine, swept side branches share the same rachis. A dark undersurface
    # sits below the pale hairs and stays legible against the sky.
    part.rod(top, top + axis, 0.0047, 0.0022, 0xC9A768, 3)
    for j in range(9):
      f = j / 9
      root = top + axis * f
      tuft = root + span(a, 0.125, 0.14 - f * 0.11) + span(j * 2.4, (1 - f) * 0.089)
      vane = span(j * 2.17 + a, rng.uniform(0.012, 0.025), 0.006)
      mid = root.lerp(tuft, 0.59)
      part.face(
        [root, mid - vane, tuft, mid + vane],
        rng.choice((0xF0D197, 0xE4CA9E, 0xFFF4D2)),
        shade=[0.64, 0.91, 1.26, 1.06],
      )
  return part


def sasa(index):
  """Short jointed culms with overlapping, broad leaf fans, olive lower tiers."""
  part = Part(f'Sasa{index}')
  rng = Random(94122 + index)
  for j in range(9):
    a = j * 2.4
    base = span(a, rng.uniform(0.12, 0.42), -0.12)
    stem = base + span(a, rng.uniform(0.05, 0.26), rng.uniform(0.42, 0.95))
    part.rod(base, stem, 0.009, 0.0048, 0x7E7736, 3)
    for k in range(2):
      fork = base.lerp(stem, 0.62 + 0.38 * k)
      for i in range(5):
        turn = a + 0.79 * (i - 2) + k * 2.1 + rng.uniform(-0.35, 0.35)
        length = rng.uniform(0.19, 0.34)
        tone = rng.choice((0x878C3A, 0x59682C, 0x727F3D, 0x7C843D, 0x949253))
        blade(
          part,
          fork,
          turn,
          length,
          length * 0.14,
          0.11,
          rng.uniform(0.03, 0.18),
          tone,
          (0.68 + k * 0.45) * rng.uniform(0.8, 1.16),
        )
  return part


def talus(index):
  """Weathered cluster keyed into the bank, local Y follows the face normal."""
  rng = Random(81017 + index)
  part = Part(f'Talus{index}')
  for i in range(9):
    a = i * 2.4
    r = rng.uniform(0.19, 0.44) if i < 3 else rng.uniform(0.045, 0.145)
    h = rng.uniform(0.47, 1.06) * r
    base = span(a, (0.25 if i < 3 else 0.62) * rng.uniform(0.73, 1.15))
    tone = rng.choice((0x766D5F, 0x756F64, 0x595044, 0x67645A, 0x625D53))
    bottom, ledge, cap = [], [], []
    for j in range(6):
      t = a + j * tau / 6 + rng.uniform(-0.25, 0.25)
      arm = span(t, rng.uniform(0.86, 1.18) * r)
      bottom.append(base + arm * 1.17 + span(t, 0, -h * 0.94))
      ledge.append(base + arm + span(t, 0, h * rng.uniform(0.17, 0.56)))
      cap.append(
        base + arm * rng.uniform(0.42, 0.83) + span(a, 0.13 * r, h * rng.uniform(0.67, 1.1))
      )
    for j in range(6):
      part.plate(bottom[j - 1], ledge[j - 1], ledge[j], bottom[j], tone, [0.27, 0.71, 0.81, 0.32])
      part.plate(ledge[j - 1], cap[j - 1], cap[j], ledge[j], tone, [0.71, 1.16, 1.02, 0.88])
    middle = sum(cap, Vector()) / 6
    centre = middle + span(a, 0.11 * r, h * 0.19)
    for j in range(6):
      part.face([cap[j], cap[j - 1], centre], tone, shade=[1.1, 1.04, 1.23])
      if i >= 3 or j % 2:
        continue
      # A few chips breaking off the largest facets. No painted polygons.
      a0 = cap[j].lerp(centre, 0.24)
      a1 = cap[j].lerp(cap[j - 1], 0.51)
      a2 = cap[j - 1].lerp(centre, 0.27)
      tooth = a1.lerp(centre, 0.35) + span(a, 0, h * 0.11)
      part.face([a0, a1, tooth], 0x888373, shade=[0.71, 1.14, 1.08])
      part.face([a1, a2, tooth], 0x817766, shade=[1.1, 0.87, 1.17])
      part.face([a2, a0, tooth], 0x695E52, shade=[0.82, 0.79, 0.91])
  return part
