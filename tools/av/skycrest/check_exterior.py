"""Inspect the saved optical volumes, signal attachments and production boundaries."""

from collections import Counter

import bmesh
import bpy
import numpy as np


def volume(ob):
  bm = bmesh.new()
  try:
    bm.from_mesh(ob.data)
    if not all(e.is_manifold and e.is_contiguous for e in bm.edges):
      raise ValueError("open refractor " + ob.name)
    if bm.calc_volume(signed=True) <= 0:
      raise ValueError("inverted refractor " + ob.name)
  finally:
    bm.free()


def check():
  scene = bpy.context.scene
  body = scene.objects["Body"]
  if scene.camera or bpy.data.libraries or any(image.filepath for image in bpy.data.images):
    raise ValueError("unexpected camera or external dependency")
  gauges = {}
  signals = Counter()
  optics = Counter()
  for ob in scene.objects:
    if ob.type == "EMPTY":
      continue
    if ob.type != "MESH" or not ob.active_material or ob.users_collection[0].name == "Studio":
      raise ValueError(ob.name + " missing material or from the inspection booth")
    material = ob.active_material
    name = material.name
    if "transmission" in material:
      volume(ob)
      optics[name] += 1
      assert ob.parent == body
    if "gauge_mm" in ob:
      coords = np.array([v.co for v in ob.data.vertices])
      front, back = np.split(coords, 2)
      distance = np.linalg.norm(front - back, axis=1) * 1000
      np.testing.assert_allclose(distance, ob["gauge_mm"], atol=0.001)
      gauges[ob.name] = ob["gauge_mm"]
    if name in ("Head", "Stop", "Indicator", "Reverse"):
      assert ob.parent == body
      signals[name] += 1
      power = material.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value
      assert power == 0
      if name == "Stop":
        field = ob.data.color_attributes["Flux"]
        brightness = np.array([v.color[0] for v in field.data])
        assert brightness.max() > 0.8 and np.all(brightness > 0)
  assert len(gauges) == 6
  assert signals == {"Head": 4, "Indicator": 4, "Stop": 4, "Reverse": 2}
  assert optics["Ruby"] == 4 and optics["Amber"] == 2 and optics["Projector lens"] == 2
  print("Glazing / mm", gauges)
  print("Closed volumes", dict(optics))
  print("Switchable sources", dict(signals))


if __name__ == "__main__":
  check()
