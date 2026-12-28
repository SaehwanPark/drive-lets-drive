"""Read a saved shell in Blender. Confirm only the geometric handoff to the game."""

import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stations import MID, RIDE, SPEC, direction


def check():
  scene = bpy.context.scene
  body = scene.objects["Body"]
  if body["vehicle_id"] != "r32" or body["designation"] != "Skycrest GT-32":
    raise ValueError("wrong vehicle")
  if scene.camera or any(ob.type in ("LIGHT", "CAMERA") for ob in scene.objects):
    raise ValueError("inspection booth in source file")
  if bpy.data.libraries or any(image.filepath for image in bpy.data.images):
    raise ValueError("unexpected external dependency")
  for wheel in SPEC["wheels"]:
    datum = scene.objects[wheel["label"]]
    np.testing.assert_allclose(datum.location, direction(wheel["center"]), atol=1e-7)
    np.testing.assert_allclose([datum["tyre_radius"], datum["tyre_width"]], [0.3157, 0.225])
    np.testing.assert_allclose(datum.location.z - datum["tyre_radius"], -RIDE / 1000, atol=1e-7)
  np.testing.assert_allclose(
    scene.objects["DriverEye"].location, direction(SPEC["cameras"]["Eye"]), atol=1e-7
  )
  bounds = []
  for ob in scene.objects:
    if ob.type != "MESH":
      continue
    if ob.parent != body:
      raise ValueError(ob.name + " missing from shell")
    bounds.extend([ob.matrix_world @ Vector(p) for p in ob.bound_box])
  xyz = np.array(bounds)[:, [0, 2, 1]] * [1000.0, 1000.0, -1000.0] + [0.0, RIDE, MID]
  lo = xyz.min(axis=0)
  hi = xyz.max(axis=0)
  print("Body bounds / mm (lateral, height, station)", lo.round(4), hi.round(4))
  np.testing.assert_allclose(
    [lo[0], hi[0], hi[1], lo[2], hi[2]], [-877.5, 877.5, 1340, 0, 4545], atol=0.15, rtol=0
  )
  if not np.isfinite(xyz).all() or lo[1] <= 0:
    raise ValueError("invalid shell or ground contact")
  print("Skycrest datum, axle, eye and envelope checks complete")


if __name__ == "__main__":
  check()
