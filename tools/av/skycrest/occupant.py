"""Build the removable driver in the saved Skycrest cabin.

The unoccupied showroom, guides and body stay in coupe.blend. The separate
source library carries only the articulated driver and a fastened sash.
"""

import argparse
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import assembly
import driving_fit
import grasp
import handwheel
import mounts
import sleeves
import studio
from metal import group, guide
from stations import ROOT, SIDES

SOURCE = mounts.SOURCE.with_name("driver.blend")
COLLECTION = "Driving pose"


def joint(name, parent, location=None, tilt=0):
  node = mounts.pivot(name, parent, location, tilt)
  collection = group(COLLECTION)
  for previous in list(node.users_collection):
    previous.objects.unlink(node)
  collection.objects.link(node)
  return node


def reparent(ob, parent):
  basis = parent.matrix_world.inverted() @ ob.matrix_world
  ob.parent = parent
  ob.matrix_basis = basis


def build():
  root = guide("Occupant", driving_fit.EYE, None)
  group("00 Datums").objects.unlink(root)
  collection = group(COLLECTION)
  collection.objects.link(root)
  bpy.context.view_layer.update()
  driving_fit.seat()
  helmet = joint("HelmetPivot", root, driving_fit.EYE)
  column = joint("Arms", root, handwheel.BASE(), -0.285)
  parent = {111: root, 112: root, 113: helmet, 114: helmet, 115: root}
  for i, k in enumerate(SIDES):
    suffix = "L" if k < 0 else "R"
    wrist = grasp.glove(k)
    shoulder, elbow = sleeves.bend(k, wrist)
    sleeves.piece(k, str(118 + i) + " Upper arm", shoulder, elbow, True)
    sleeves.piece(k, str(120 + i) + " Lower arm", elbow, wrist, False)
    hand = joint("Grip" + suffix, column)
    joint("Palm" + suffix, hand, wrist)
    upper = joint("Sleeve" + suffix, root, shoulder)
    fore = joint("Forearm" + suffix, root, elbow)
    parent[116 + i] = hand
    parent[118 + i] = upper
    parent[120 + i] = fore
  bpy.context.view_layer.update()
  for sub in list(bpy.context.scene.collection.children):
    if sub.name[:3].isdigit() and int(sub.name[:3]) in parent:
      collection.children.link(sub)
      bpy.context.scene.collection.children.unlink(sub)
      for ob in sub.objects:
        reparent(ob, parent[int(sub.name[:3])])
  bpy.context.view_layer.update()
  return collection


def mount(collection=None):
  if collection is None:
    with bpy.data.libraries.load(str(SOURCE), link=False) as (_, items):
      items.collections = [COLLECTION]
    collection = items.collections[0]
    bpy.context.scene.collection.children.link(collection)
    bpy.context.view_layer.update()
  # The garment library and the cabin share the latch and trim finishes.
  for ob in collection.all_objects:
    if ob.type != "MESH":
      continue
    mat = ob.active_material
    if mat.name.endswith(".001") and mat.name[:-4] in bpy.data.materials:
      ob.data.materials[0] = bpy.data.materials[mat.name[:-4]]
  nodes = bpy.data.objects
  root = nodes["Occupant"]
  cabin = nodes["Cabin"]
  if (root.matrix_world.translation - cabin.matrix_world.translation).length > 1e-6:
    raise ValueError("Driver and cabin must share an eye position")
  reparent(root, cabin)
  stored = mounts.pivot("Stowed", cabin)
  for ob in bpy.data.collections["106 Front seat belts"].objects:
    if (
      ob.name.startswith(("Front sash", "Selvage", "Latch collar", "Tongue", "Slot"))
      and ob.bound_box[0][0] > 0
    ):
      reparent(ob, stored)
  bpy.context.view_layer.update()
  if len(stored.children) != 6:
    raise ValueError("Unexpected retracted sash")
  for k in ("L", "R"):
    a, b, c = [nodes[n + k].matrix_world.translation for n in ("Sleeve", "Forearm", "Palm")]
    np.testing.assert_allclose(
      [(b - a).length, (c - b).length], [sleeves.UPPER / 1000, sleeves.LOWER / 1000], atol=1e-5
    )
  return root, stored


ARMS = ("116 ", "117 ", "118 ", "119 ", "120 ", "121 ")
SUIT = ("111 ", "112 ", "113 ", "114 ", "115 ", *ARMS)
VIEWS = {
  "seated": (
    ((361, 862, 2278), -96, 5, 1.628, 2.5, 0),
    (*SUIT, "80 ", "81 ", "86 ", "87 ", "106 "),
  ),
  "seatbelt": (((338, 838, 2430), 1, 9, 1.262, 2.43, 0), (*SUIT, "80 ", "81 ", "86 ", "106 ")),
  "worn": (((343, 838, 2066.5), 180, 19, 0.842, 0.764, 0), (*ARMS, "86 ", "87 ", "88 ")),
  "grip": (((528, 912, 2040), -141, 24, 0.315, 0.524, 0), ("117 ", "119 ", "121 ", "86 ")),
  "thumb": (((535, 895, 2077), 114, 22, 0.296, 0.457, 0), ("117 ", "119 ", "121 ", "86 ")),
  "backlight": (((285, 1077, 2678), 182, 13.9, 1.892, 5.35, 0), ()),
  "approach": (((0, 1054, 2542), 0, 1.32, 2.47, 8.64, 0), ()),
  "wheel": assembly.STUDIES["eye"],
}


def inspect(name):
  assembly.illumination("eye" if name == "wheel" else name)
  for ob in bpy.data.objects["Stowed"].children:
    ob.hide_render = True
  if name == "seatbelt":
    for ob in bpy.data.collections["86 Handwheel"].objects:
      ob.hide_render = True
  if name == "seated":
    for ob in bpy.data.collections["106 Front seat belts"].objects:
      if ob.bound_box[0][0] < 0:
        ob.hide_render = True
  if name == "wheel":
    for ob in bpy.data.objects["HelmetPivot"].children:
      ob.hide_render = True


def main():
  parser = argparse.ArgumentParser()
  parser.add_argument("--save", action="store_true")
  parser.add_argument("--stored", action="store_true")
  parser.add_argument("--out", type=Path, default=ROOT / "artifacts/av/78h/fit")
  parser.add_argument("views", nargs="*")
  args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
  bpy.ops.wm.open_mainfile(filepath=str(mounts.SOURCE), load_ui=False, use_scripts=False)
  bpy.context.preferences.filepaths.save_version = 0
  collection = None if args.stored else build()
  if args.save and collection:
    pose = bpy.data.scenes.new("GT-32 driving pose")
    pose.collection.children.link(collection)
    bpy.data.libraries.write(str(SOURCE), {pose}, fake_user=True, compress=True)
  mount(collection)
  mounts.validate()
  if args.views:
    studio.STUDIES.update(VIEWS)
    studio.VIEWS.update({name: val[0] for name, val in VIEWS.items()})
    studio.render(args.out.resolve(), args.views, inspect, broad=True)


if __name__ == "__main__":
  main()
