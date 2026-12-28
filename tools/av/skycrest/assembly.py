"""Assemble the RHD cabin with the saved exterior and inspect its real sight lines."""

import argparse
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))

import exterior
import mirrors
import studio
from stations import ROOT

STUDIES = {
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
