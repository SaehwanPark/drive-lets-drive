"""Assemble the RHD cabin with the saved exterior and inspect its real sight lines."""

import argparse
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bench
import binnacle
import bolsters
import cards
import exterior
import fascia
import footwell
import handwheel
import headliner
import instruments
import lever
import mirrors
import mounts
import recliners
import squabs
import stack
import studio
import switchgear
import textiles
from stations import ROOT

STUDIES = {
  "header": (((0, 1191, 2248), 180, -24, 1.441, 1.192, 0), ("102 ", "103 ", "105 ", "78 ")),
  "sash": (
    ((532, 1077, 2720), 56, 6, 0.814, 0.825, 0),
    ("102 ", "103 ", "106 ", "98 ", "99 ", "69 ", "70 ", "33 "),
  ),
  "back": (
    ((0, 748, 3133), -14, 19, 1.902, 1.328, 0),
    ("83 ", "84 ", "98 ", "99 ", "100 ", "102 ", "103 ", "104 ", "106 ", "70 ", "68 "),
  ),
  "eye": (((343, 1055.31, 1479.05), 180, 7.04738, 1.99958, 1, 0), ()),
  "y34": (((0, 819, 1811), 180, 16.35, 1.228, 0.784, 0), ()),
  "pedals": (((385, 337, 1708), 209, 16, 0.757, 0.913, -0.6), ("100 ", "101 ", "95 ")),
  "y46": (((398, 264, 1832), 202, 47, 0.918, 1.076, 0), ("100 ", "101 ", "95 ")),
  "y45": (((90, 431, 2744), 48, 39, 0.791, 0.934, 0), ("83 ", "84 ", "95 ", "100 ")),
  "open": (((122, 736, 2128), -114, 20, 1.792, 1.643, 0), ()),
  "lining": (((670, 641, 2236), 84, 19, 1.606, 1.348, 0), ("98 ", "99 ")),
  "pull": (((646, 647, 2106), 114, 24, 0.584, 0.631, 0), ("98 ", "99 ")),
  "y49": (((650, 463, 1860), 89, 9, 0.418, 0.613, 0), ("98 ",)),
  "left": (((-649, 649, 2248), -111, 10, 1.491, 1.42, 0), ("98 ", "99 ")),
  "lever": (
    ((21, 496, 2208), 141, 34, 0.648, 0.883, 2),
    tuple(str(i) + " " for i in range(93, 98)),
  ),
  "y41": (
    ((19, 519, 2117), 151, 25, 0.949, 1.027, 4),
    tuple(str(i) + " " for i in range(80, 98) if i not in [80, 83, 84]),
  ),
  "arm": (((29, 440, 2355), 253, 21, 0.937, 1.255, 0), tuple(str(i) + " " for i in range(93, 98))),
  "y40": (((0, 664, 1959), 178, 15, 0.482, 0.747, 0), ("91 ", "92 ", "93 ", "94 ")),
  "mm10": (((202, 760, 1902), 180, 8, 1.201, 1.238, 0), tuple(str(i) + " " for i in range(86, 95))),
  "dash": (((0, 812, 1821), 181, 12, 1.832, 1.713, 0), tuple(str(i) + " " for i in range(86, 93))),
  "dash_side": (
    ((296, 843, 1829), 251, 20, 0.902, 1.271, 0),
    tuple(str(i) + " " for i in range(86, 93)),
  ),
  "ducts": (((-310, 858, 1797), 152, 27, 0.938, 0.821, 0), ("91 ", "92 ")),
  "column": (((351, 801, 1968), 206, 13, 0.852, 1.086, 0), ("86 ", "87 ", "88 ", "89 ", "90 ")),
  "wash": (((131, 862, 1934), 157, 9, 0.308, 0.558, 0), ("87 ", "88 ", "89 ", "90 ")),
  "cowl": (((343, 831, 1894), 193, 16, 0.799, 1.029, 0), ("87 ", "88 ", "89 ")),
  "y33": (((343, 866, 1919.5), 180, 29.55, 0.553, 0.63448, 0), ("86 ", "87 ", "88 ", "89 ")),
  "cards": (((343, 866, 1919.5), 180, 11, 0.494, 0.857, 0), ("87 ",)),
  "eye_cluster": (((343, 865, 1919.5), 180, 29.55, 0.665, 0.63448, 0), ("86 ", "87 ")),
  "rim": (((343, 834, 2066.5), 180, 6, 0.721, 0.95, 0), ("86 ",)),
  "hub": (((343, 836, 2066.5), 207, 19, 0.331, 0.619, 0), ("86 ",)),
  "y38": (((27, 606, 3078), -28, 18, 1.812, 1.921, 0), ("83 ", "84 ")),
  "sight": (((24, 1045, 2623), 42.849, 2.568, 2.356, 14.566, -0.354), ()),
  "adjuster": (((545, 345, 2328), -79, 33, 0.561, 0.799, 3), ("80 ", "81 ", "82 ")),
  "seatbacks": (((124, 752, 2500), -33, 6, 1.667, 2.712, 0), ("80 ",)),
  "headrest": (((343, 958, 2623), -23, 4, 0.719, 1.37, 0), ("80 ",)),
  "y36": (((266, 619, 2363), -52, 16, 1.964, 1.649, 0), ("80 ", "81 ", "82 ")),
  "y48": (((303, 670, 2400), -88, 1.8, 1.796, 1.253, 0), ("80 ", "81 ", "82 ")),
  "centre": (
    ((0, 1186, 2028), 217.72, -0.818, 0.423, 0.56069, 0),
    ("78 ", "67 ", "30 ", "68 ", "46 "),
  ),
  "housing": (((-839, 971, 1845), 42.849, 2.568, 0.48, 14.566, -0.354), ("76 ", "77 ")),
  "mirror": (((-839, 971, 1845), 42.849, 2.568, 0.688, 14.566, -0.354), ()),
  "mirror_side": (((839, 961, 1817), -90.66, 1.49, 0.551, 8.15, 0.52), ()),
  "silver": (((856, 960, 1872), 180.5, 8, 0.586, 1.55, 0), ()),
}


def build():
  bpy.ops.wm.open_mainfile(filepath=str(exterior.EXTERIOR), load_ui=False)
  bpy.context.preferences.filepaths.save_version = 0
  mirrors.assemble()
  textiles.assemble()
  bolsters.assemble()
  squabs.assemble()
  recliners.assemble()
  bench.assemble()
  handwheel.assemble()
  instruments.assemble()
  binnacle.assemble()
  switchgear.assemble()

  fascia.assemble()

  stack.assemble()

  lever.assemble()

  cards.assemble()

  footwell.assemble()

  headliner.assemble()
  mounts.ride()


def illumination(name):
  exterior.light(name)
  bpy.data.objects["DoorHingeR"].rotation_euler.z = 1.186 if name == "open" else 0
  # A neutral interior fill for cuts otherwise shaded by the roof and seats.
  # Isolated part views and complete exteriors keep the regular booth lights.
  if name in ("y34", "eye", "header", "sash", "back", "open"):
    if "Cabin bounce" not in bpy.data.objects:
      studio.softbox(
        "Cabin bounce", (-0.14, -0.216, 0.02), (0.15, 0.37, -0.205), 6.6, (0.689, 0.197)
      )
    bpy.data.objects["Cabin bounce"].hide_render = False
  elif "Cabin bounce" in bpy.data.objects:
    bpy.data.objects["Cabin bounce"].hide_render = True


def main(argv):
  parser = argparse.ArgumentParser()
  source = parser.add_mutually_exclusive_group()
  source.add_argument("--save", action="store_true")
  source.add_argument("--stored", action="store_true")
  parser.add_argument("--broad", action="store_true")
  parser.add_argument("--out", type=Path, default=ROOT / "artifacts/av/78d")
  parser.add_argument("views", nargs="*", metavar="VIEW")
  args = parser.parse_args(argv)
  studio.STUDIES.update(STUDIES)
  studio.VIEWS.update({k: v[0] for k, v in STUDIES.items()})
  for name in args.views:
    if name not in studio.VIEWS:
      parser.error(f"Unknown view {name}. Choose from {list(studio.VIEWS)}")
  if args.stored:
    bpy.ops.wm.open_mainfile(filepath=str(mounts.SOURCE), load_ui=False, use_scripts=False)
  else:
    build()
  mounts.validate()
  if args.save:
    bpy.ops.wm.save_as_mainfile(filepath=str(mounts.SOURCE), compress=True)
  if args.views:
    studio.render(args.out.resolve(), args.views, illumination, broad=args.broad)


if __name__ == "__main__":
  main(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
