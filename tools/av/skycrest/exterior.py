"""Build the launch car's exterior in a new working scene from the saved shell."""

import argparse
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))

import axles
import studio
from metal import finish
from stations import ROOT
from wheel_frame import ALLOY, CENTRE, CLAMP, HUB, ROTOR

RIM = ("FR " + ALLOY, "FR " + HUB)
SHELL = ROOT / "assets/source/skycrest/body.blend"
STUDIES = {
  "brake": (((758, 318, 950), -46, 14, 0.682, 1.15, 0), ("FR " + ROTOR, "FR " + CLAMP)),
  "reardisc": (((750, 318, 3565), -123, 6, 0.682, 1.19, 0), ("RR " + ROTOR, "RR " + CLAMP)),
  "spokes": (((778, 324, 950), -56, 8, 0.845, 1.37, 0), ("FR ",)),
  "rearalloy": (((770, 324, 3565), -128, 8, 0.845, 1.37, 0), ("RR ",)),
  "rim": ((CENTRE, -90, 0, 0.798, 0, 0), RIM),
  "casting": (((786, 326, 950), -56, 7, 0.82, 1.44, 0), RIM),
  "nuts": (((795, 320, 950), -115, 15, 0.339, 0.63, 0), RIM),
}


def build():
  bpy.ops.wm.open_mainfile(filepath=str(SHELL), load_ui=False)
  bpy.context.preferences.filepaths.save_version = 0
  finish("Pewter", (0.285, 0.272, 0.237), 0.71, 0.344, 0.33)
  finish("Bright nickel", (0.496, 0.489, 0.464), 0.946, 0.167, 0.21)
  finish("Zinc", (0.548, 0.521, 0.467), 0.79, 0.294)
  finish("Hub iron", (0.048, 0.044, 0.041), 0.53, 0.521)
  finish("Badge enamel", (0.019, 0.018, 0.016), 0.17, 0.27, 0.65)
  finish("Seal rubber", (0.011, 0.010, 0.010), 0.0, 0.59)
  finish("Rotating steel", (0.193, 0.186, 0.162), 0.79, 0.369)
  finish("Coated alloy", (0.054, 0.049, 0.048), 0.52, 0.391, 0.12)
  finish("Carbon", (0.025, 0.021, 0.019), 0.1, 0.74)
  finish("Passivated", (0.194, 0.152, 0.088), 0.71, 0.446)
  axles.assemble()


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
