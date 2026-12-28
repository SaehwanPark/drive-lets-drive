"""Summer broadleaf leaders, scalloped side boughs and the shaded shrub layer."""

import sys
from math import hypot, pi, sin, tau
from pathlib import Path
from random import Random

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import assemble
import cedar
from branch import UP, Branches, vector

SOURCE = assemble.SOURCE.with_name("coppice.blend")
TARGET = assemble.FILE.with_name("coppice.glb")


def envelope(p, radius, low):
  # The existing downhill clearance survey includes the tips of the
  # packed shoots, including the ones hung from the lower side of a bank.
  r = hypot(p.x, p.z) / radius
  if r > 0.83:
    f = (0.83 + 0.17 * (1 - 1 / (1 + (r - 0.83) / 0.17))) / r
    p.x *= f
    p.z *= f
  p.y = max(low, p.y)
  return p


def spray(leaves, rng, p, phi, reach, pitch, limit, low, tile, tint, light):
  # In a broadleaf fork, the midrib arches above the lateral twigs.
  # The two sides hang at different heights and roll towards the ground.
  forward = vector(phi, 1)
  side = vector(phi + pi / 2, 1)
  roll = rng.uniform(-0.42, 0.42)
  width = reach * rng.uniform(0.84, 1.41)
  droop = rng.uniform(0.13, 0.33)
  arch = rng.uniform(0.028, 0.24)
  curve = rng.uniform(-0.31, 0.31)
  previous = None
  for t, spread in [(0, 0.42), (0.42, 0.591), (0.73, 0.573), (1, 0.58)]:
    centre = p + forward * (reach * t) + side * (t * t * curve * reach)
    centre += UP * (reach * (t * pitch + sin(t * pi) * arch - t**3 * droop))
    row = []
    for j in [-1, 0, 1]:
      across = j * width * spread
      tip = 0.153 * t**2 * j * reach * sin(4.05 * phi + 1.13 * j)
      point = centre + forward * tip + side * across + UP * (roll * across - 0.097 * width * j**2)
      # Normals describe the rounded volume of this cluster. A leaf at a
      # curled outer edge receives less skylight than the tuft at its top.
      n = forward * (t - 0.23) + side * (j * 0.72 - roll) + UP * (1 - 0.41 * t)
      shade = light * (0.54 + 0.46 * t - 0.12 * j**2 + 0.27 * roll * j)
      uv = ((tile % 4 + 0.012 + t * 0.976) / 4, 1 - (tile // 4 + 0.5 + 0.488 * j) / 4)
      row.append((envelope(point, limit, low), uv, shade, n.normalized()))
    if previous:
      for k in range(2):
        leaves.skin((previous[k], row[k], row[k + 1], previous[k + 1]), tint)
    previous = row


def tree(index):
  rng = Random(329951 + index * 203)
  wood = Branches("Wood" + str(index))
  leaves = Branches("Leaf" + str(index))
  adult, young = index < 6, 10 <= index < 14
  height, width, limit, low = (
    (15.4, 4.86, 8.58, 5.14)
    if adult
    else (6.3, 2.39, 4.31, 0.61)
    if young
    else (1.55, 0.84, 1.49, 0.074)
  )
  bark = [0x998D78, 0x695646, 0x8B857B, 0x675A4F, 0x9A9586, 0x706753][index % 6]
  tint = rng.choice([0xFFFDDC, 0xE8F8E4, 0xECF3D8, 0xF7EEC7])
  base = height * (rng.uniform(0.013, 0.019) if adult else 0.012)
  az = rng.uniform(0, tau)
  lean = vector(az, width * rng.uniform(0.11, 0.41))
  bend = vector(az + 1.29, width * rng.uniform(0.049, 0.127))
  fork = [0.231, 0.29, 0.135, 0.36, 0.167, 0.337][index % 6] if adult else 0.081 if young else 0.037

  def stem(t):
    return UP * (t * height) + lean * t + bend * (0.59 * sin(11 * t) + 0.24 * sin(25 * t))

  foot = [-0.06, 0, 0.022, 0.057, fork * 0.47, fork * 0.81, fork]
  path = sorted({t for t in foot if t <= fork})
  foot_width = [base * (1.51 if t <= 0 else 1.23 if t < 0.031 else 1 - 0.55 * t) for t in path]
  if adult or young:
    for j in range(8):
      root = vector(tau * j / 8, base * rng.uniform(2.67, 4.31))
      wood.limb(
        [stem(0.047), root * 0.58 + UP * base * 0.28, root - UP * base * 1.38],
        [base * 0.49, base * 0.58, base * 0.073],
        bark,
        5,
        0.71,
      )
  leaders = 3 + index % 2 if adult else 3 if young else 6
  for k in range(leaders):
    phi = az + tau * k / leaders + rng.uniform(-0.34, 0.34)
    high = 1 if k == 0 else rng.uniform(0.69, 0.946)
    spread = width * (rng.uniform(0.14, 0.265) if k == 0 else rng.uniform(0.42, 0.77))
    radius = base * (0.71 if k == 0 else rng.uniform(0.37, 0.57))
    kink = vector(phi + 1.45, rng.uniform(-0.19, 0.19) * spread)

    start_h = fork * (1 - 0.127 * k)

    def leader(t, phi=phi, high=high, spread=spread, kink=kink, h=start_h):
      return stem(h + t * (high - h)) + vector(phi, spread * t**0.7) + kink * sin(t * 7.32)

    n = 8 if adult else 5 if young else 3
    ts = [j / n for j in range(n + 1)]
    # A single bark surface through the main fork. Bury the side stems
    # at different heights within it, never balancing them on an open rim.
    points = [leader(t) for t in ts]
    diameters = [radius * (1 - t * 0.91) for t in ts]
    if k == 0:
      points = [stem(t) for t in path] + points[1:]
      diameters = foot_width + diameters[1:]
    wood.limb(
      points,
      diameters,
      bark,
      12 if adult and k == 0 else 7 if adult else 5,
      value=1.03,
      bark=k == 0,
    )
    for j in range(1, n + 1):
      start = leader(j / n)
      angle = phi + ((-1) ** j) * rng.uniform(0.57, 1.55) + k * 0.31
      # Bare limbs reach up into the crown without filling the air below it.
      if start.y < low + height * 0.043:
        dead = start + vector(angle, width * rng.uniform(0.15, 0.37), height * 0.048)
        tip = dead + vector(angle - 0.45, width * 0.109, rng.uniform(-0.036, 0.041) * height)
        wood.limb([start, dead, tip], [radius * 0.31, radius * 0.12, radius * 0.027], bark, 4)
        continue
      scale = rng.uniform(0.41, 0.71) * (1.13 - 0.43 * (j / n) ** 3)
      reach = width * scale
      lift = height * min((1.047 - start.y / height) * 0.49, rng.uniform(0.05, 0.163))
      elbow = start + vector(angle + 0.21, reach * 0.49, lift * rng.uniform(0.25, 0.77))
      tip = start + vector(angle - 0.067, reach, lift)
      r = radius * (0.56 - 0.377 * j / n)
      wood.limb([start, elbow, tip], [r, r * 0.58, r * 0.16], bark, 5)
      # Alternating laterals make shelves. The upper side carries the
      # pale new leaves. Outer and lower forks trail below the shelf.
      hands = 4 if adult else 3 if young else 2
      for m in range(hands):
        parent = [elbow, tip, start.lerp(elbow, 0.74), elbow.lerp(tip, 0.61)][m]
        yaw = angle + [-0.96, 0.16, 0.98, 0.79][m] + rng.uniform(-0.27, 0.33)
        end = parent + vector(
          yaw, width * rng.uniform(0.18, 0.319), width * rng.uniform(-0.06, 0.21)
        )
        wood.limb([parent, end], [r * 0.281, r * 0.043], bark, 4)
        tile = (4 if index in (1, 3, 11) else 0) + rng.randrange(4)
        value = (0.45 + 0.69 * start.y / height) * rng.uniform(0.83, 1.22)
        for h in range(4 if adult else 3 if young else 2):
          origin = end if h in (1, 3) else parent.lerp(end, 0.41)
          aim = yaw + [-1.04, -0.36, 0.89, 0.596][h] + rng.uniform(-0.26, 0.33)
          length = width * rng.uniform(0.23, 0.47) * (1.2 if not adult else 1)
          pitch = rng.uniform(-0.16, 0.28) + (0.35 if h == 2 else 0)
          spray(leaves, rng, origin, aim, length, pitch, limit, low, tile, tint, value)
  return wood, leaves


def prepare():
  bpy.ops.wm.read_factory_settings(use_empty=True)
  scene = bpy.context.scene
  scene.unit_settings.system = "METRIC"
  scene["site"] = "Route 33, eastern hairpin. Original growth studies, no photographs embedded."
  scene["atlas"] = "Local 4 x 4 shoot atlas with 512 pixel cells and no borrowed foliage."
  for index in range(17):
    parts = cedar.conifer(index) if 6 <= index < 10 else tree(index)
    for part in parts:
      obj = part.finish(((index % 6) * 19, 0, (index // 6) * 23))
      obj["form"] = index
  bpy.context.preferences.filepaths.save_version = 0
  bpy.context.view_layer.update()
  assert "FINISHED" in bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE), compress=True)


if __name__ == "__main__":
  if "--generate" in sys.argv:
    prepare()
  assemble.export(SOURCE, TARGET)
