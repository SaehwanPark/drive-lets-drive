"""Build the launch car's exterior in a new working scene from the saved shell."""

import argparse
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))

import forging
import studio
from metal import finish
from stations import ROOT
from wheel_frame import ALLOY, CENTRE, HUB

SHELL = ROOT / "assets/source/skycrest/body.blend"
STUDIES = {
  "rim": ((CENTRE, -90, 0, 0.798, 0, 0), (ALLOY, HUB)),
  "casting": (((786, 326, 950), -56, 7, 0.82, 1.44, 0), (ALLOY, HUB)),
  "nuts": (((795, 320, 950), -115, 15, 0.339, 0.63, 0), (ALLOY, HUB)),
}


def build():
  bpy.ops.wm.open_mainfile(filepath=str(SHELL), load_ui=False)
  bpy.context.preferences.filepaths.save_version = 0
  finish("Pewter", (0.285, 0.272, 0.237), 0.71, 0.344, 0.33)
  forging.assemble()


def main(argv):
  parser = argparse.ArgumentParser()
  parser.add_argument("--out", type=Path, default=ROOT / "artifacts/av/78c")
  parser.add_argument("views", nargs="*", metavar="VIEW")
  args = parser.parse_args(argv)
  studio.STUDIES.update(STUDIES)
  studio.VIEWS.update({k: v[0] for k, v in STUDIES.items()})
  for view in args.views:
    if view not in studio.VIEWS:
      parser.error(f"Unknown view {view}. Choose from {list(studio.VIEWS)}")
  build()
  if args.views:
    studio.render(args.out.resolve(), args.views)


if __name__ == "__main__":
  main(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
