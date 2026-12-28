"""Verify axle, nominal size, bearing attachments and the loaded section in Blender."""

import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from stations import SPEC, direction
from wheel_frame import CLAMP, ROTOR, RUBBER


def local(ob, steer, depsgraph=None):
  ev = ob.evaluated_get(depsgraph) if depsgraph is not None else ob
  data = ev.data
  points = np.empty((len(data.vertices), 3), dtype=np.float32)
  data.vertices.foreach_get("co", points.ravel())
  m = np.array(steer.matrix_world.inverted() @ ev.matrix_world)
  return 1000 * (points @ m[:3, :3].T + m[:3, 3])


def check():
  bpy.context.view_layer.update()
  objects = bpy.context.scene.objects
  for w in SPEC["wheels"]:
    label = w["label"]
    steer = objects["Steer_" + label]
    spin = objects["Spin_" + label]
    assert spin.parent == steer
    np.testing.assert_allclose(steer.location, direction(w["center"]), atol=1e-7)
    np.testing.assert_allclose(spin.matrix_world, steer.matrix_world, atol=1e-7)

    def parts(name, label=label):
      return list(bpy.data.collections[label + " " + name].objects)

    rubber, rotors, clamps = map(parts, (RUBBER, ROTOR, CLAMP))
    assert all(part.parent == steer for part in clamps)
    assert all(part.parent == spin for part in rubber + rotors)
    front = label.startswith("F")
    yoke = next(c for c in clamps if c.name.startswith("Outer yoke"))
    assert (local(yoke, steer)[:, 1].mean() > 0) == front
    tyres = np.concatenate([local(ob, steer) for ob in rubber])
    np.testing.assert_allclose(np.hypot(tyres[:, 1], tyres[:, 2]).max(), 315.7, atol=0.01)
    np.testing.assert_allclose(np.ptp(tyres[:, 0]), 225, atol=0.65)
    discs = np.concatenate([local(ob, steer) for ob in rotors if ob.name.startswith("Disc ")])
    np.testing.assert_allclose(
      [np.hypot(discs[:, 1], discs[:, 2]).max() * 2, np.ptp(discs[:, 0])],
      [296, 32] if front else [297, 18],
      atol=0.015,
    )
    if label == "FR":
      fixed = yoke.matrix_world.copy()
      spin.rotation_euler.x = 0.813
      bpy.context.view_layer.update()
      np.testing.assert_allclose(yoke.matrix_world, fixed, atol=1e-7)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    loaded = np.concatenate([local(ob, steer, depsgraph) for ob in rubber])
    gap = loaded[:, 2] + w["radius"] * 1000
    bottom = loaded[gap < 0.05]
    print(
      label,
      "spin",
      round(spin.rotation_euler.x, 3),
      "minimum clearance",
      round(gap.min(), 4),
      "mm; near-contact bounds",
      np.ptp(bottom[:, :2], axis=0).round(2),
    )
    np.testing.assert_allclose(gap.min(), 0, atol=0.001)
    assert np.ptp(bottom[:, 1]) > 55 and np.ptp(bottom[:, 0]) > 70
    if label == "FR":
      spin.rotation_euler.x = 0
      bpy.context.view_layer.update()


if __name__ == "__main__":
  check()
