"""Assemble the RHD cabin with the saved exterior and inspect its real sight lines."""

import argparse
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bench
import binnacle
import bolsters
import exterior
import handwheel
import instruments
import mirrors
import recliners
import squabs
import studio
import switchgear
import textiles
from stations import ROOT

STUDIES = {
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


def main(argv):
  parser = argparse.ArgumentParser()
  parser.add_argument("--broad", action="store_true")
  parser.add_argument("--out", type=Path, default=ROOT / "artifacts/av/78d")
  parser.add_argument("views", nargs="*", metavar="VIEW")
  args = parser.parse_args(argv)
  studio.STUDIES.update(STUDIES)
  studio.VIEWS.update({k: v[0] for k, v in STUDIES.items()})
  for name in args.views:
    if name not in studio.VIEWS:
      parser.error(f"Unknown view {name}. Choose from {list(studio.VIEWS)}")
  build()
  if args.views:
    studio.render(args.out.resolve(), args.views, exterior.light, broad=args.broad)


if __name__ == "__main__":
  main(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
