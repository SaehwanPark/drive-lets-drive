"""Export pivots in Blender coordinates, without altering any design surface."""

from math import dist

import bpy
import handwheel
import instruments
import numpy as np
from hardware import local
from mathutils import Matrix
from metal import guide
from stations import ROOT, SIDES, SPEC, world

SOURCE = ROOT / "assets/source/skycrest/coupe.blend"
TARGET = ROOT / "assets/normalized/av/cars/r32.glb"


def pivot(name, parent, point=None, tilt=0, angle=0):
  node = guide(name, None, parent, 0.017)
  if point is not None:
    base = (
      Matrix.Translation(world(point))
      @ Matrix.Rotation(tilt, 4, "X")
      @ Matrix.Rotation(-angle, 4, "Y")
    )
    node.matrix_basis = parent.matrix_world.inverted() @ base
  bpy.context.view_layer.update()
  return node


def ride():
  scene = bpy.context.scene
  objects = bpy.data.objects
  root = guide("Coupe", None, None)
  root["model"] = "r32"
  root["build"] = "skycrest-1989"
  for name in ["Body", *("Steer_" + w["label"] for w in SPEC["wheels"])]:
    objects[name].parent = root
  bpy.context.view_layer.update()
  cabin = pivot("Cabin", objects["DriverEye"])
  trim = pivot("InnerTrim", cabin)
  pivot("DialMount", trim, instruments.DIAL(), -0.19)
  column = pivot("Column", cabin, handwheel.BASE(), -0.285)
  wheel = pivot("Handwheel", column)
  needles = {}
  pod = pivot("InstrumentFrame", cabin, instruments.DIAL(), -0.19)
  for name, x, t in [
    ("RoadSpeed", instruments.SPEED, 0),
    ("EngineSpeed", instruments.TACH, 850 / 9000),
  ]:
    blade = objects[name]
    blade.name = name + " blade"
    needle = pivot(
      name, pod, instruments.DIAL(x, 0, 1.53), -0.19, instruments.START - instruments.SWEEP * t
    )
    needle["start"] = instruments.START
    needle["sweep"] = instruments.SWEEP
    needles[blade] = needle
  doors = {}
  for k in SIDES:
    marker = "R" if k > 0 else "L"
    doors[k] = pivot("DoorHinge" + marker, cabin, (k * 804, 635, 1554))
    pivot("PullPoint" + marker, doors[k], local(k, 2685, -5, 17))

  # The game's existing boarding side is +X. A frameless drop glass, mirror,
  # seal, lining and handle all swing with the pressing. The posts stay put.
  for ob in scene.objects:
    if ob.type != "MESH" or ob.parent != objects["Body"]:
      continue
    family = int(ob.users_collection[0].name.split()[0])
    name = ob.name
    if family in (12, 69, 76, 77, 98) or name.startswith(
      (
        "Door.L sill seal",
        "Door.R sill seal",
        "Grip bezel.",
        "Grip well.",
        "Door pull.",
        "Cylinder.",
        "Keyway.",
        "Door bead.",
      )
    ):
      right = np.mean([p[0] for p in ob.bound_box]) > 0
      parent = doors[1 if right else -1]
    elif family == 86:
      parent = wheel
    elif ob in needles:
      parent = needles[ob]
    elif family >= 67 and family != 73 or family in (10, 30, 31, 32, 33, 34):
      parent = cabin
    else:
      continue
    relative = parent.matrix_world.inverted() @ ob.matrix_world
    ob.parent = parent
    ob.matrix_basis = relative
  bpy.context.view_layer.update()


def validate():
  nodes = bpy.data.objects
  if nodes["Coupe"]["model"] != SPEC["id"] or bpy.context.scene.unit_settings.scale_length != 1:
    raise ValueError("Wrong model or units")

  def check(name, parent, expected):
    node = nodes[name]
    p = node.matrix_world.translation
    if node.parent != nodes[parent] or dist((p.x, p.z, -p.y), expected) > 1e-6:
      raise ValueError(f"Incorrect pivot or parent for {name}")

  for item in SPEC["wheels"]:
    key = item["label"]
    check("Steer_" + key, "Coupe", item["center"])
    check("Spin_" + key, "Steer_" + key, item["center"])
  eye = SPEC["cameras"]["Eye"]
  check("DriverEye", "Body", eye)
  check("Cabin", "DriverEye", eye)
  check("Handwheel", "Column", (eye[0], eye[1] - SPEC["drop"], eye[2] - 0.405))
  check("DialMount", "InnerTrim", (eye[0], eye[1] - 0.313, eye[2] - 0.552))
  for side in ("L", "R"):
    for name in ("Door", "Front drop glass", "Door pull", "Mirror face", "Trim board"):
      if nodes[name + "." + side].parent != nodes["DoorHinge" + side]:
        raise ValueError("Disconnected door " + name + "." + side)
