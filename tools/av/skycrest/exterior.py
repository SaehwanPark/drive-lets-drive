"""Build the launch car's exterior in a new working scene from the saved shell."""

import argparse
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))

import axles
import diffusers
import finishes
import glazing
import headlights
import insignia
import optics
import paint
import studio
import tail_lights
import wipers
from stations import ROOT, SIDES
from wheel_frame import ALLOY, CENTRE, CLAMP, HUB, ROTOR, RUBBER

RIM = ("FR " + ALLOY, "FR " + HUB)
SHELL = ROOT / "assets/source/skycrest/body.blend"
BEAM = ((-544, 655, 201), 3.2, 2.2, 0.653, 2.6, 0)
LENSES = ("60 ", "61 ", "62 ", "63 ")
TAIL = ((551, 756, 4450), 180, 1.6, 0.57, 2.58, 0)
REAR = ("64 ", "65 ")
STUDIES = {
  "script": (((126, 742, 4482), 196, 2, 0.896, 3.12, 0), ()),
  "proud": (((-763, 589, 1246), 64, 4, 0.853, 2.44, 0), ()),
  "plate": (((-73, 561, 192), 26.5, 10, 1.342, 3.71, 0), ()),
  "recess": (((0, 496, 4521), 211, 1.6, 1.081, 4.88, 0), ()),
  "corner": (((-538, 620, 171), 40.8, 4.1, 0.934, 3.49, 0), ()),
  "lacquer": (
    ((-702, 736, 1803), 56, 7, 1.987, 4.15, 0),
    ("10 ", "11 ", "12 ", "13 ", "14 ", "15 ", "16 "),
  ),
  "lower": (((-448, 385, 228), 22, 8, 1.107, 2.86, 0), ("20 ", "21 ", "22 ")),
  "parked": (
    ((-81, 951, 1490), 24, 18, 1.643, 3.76, 0),
    ("10 ", "30 ", "31 ", "32 ", "34 ", "67 ", "71 "),
  ),
  "blade": (((267, 1033, 3828), 183, 2.6, 0.721, 2.96, 0), ("68 ", "72 ")),
  "wind": (((0, 1106, 1774), 29, 24, 1.982, 4.2, 0), ("67 ",)),
  "heated": (((145, 1128, 3544), 209, 27, 1.677, 3.29, 0), ("68 ",)),
  "panes": (((630, 1089, 2504), -104, 15, 2.186, 3.66, 0), ("69 ", "70 ")),
  "sideglass": (
    ((677, 1091, 2553), -90, 2.1, 1.971, 5.76, 0),
    ("30 ", "31 ", "32 ", "33 ", "67 ", "68 ", "69 ", "70 "),
  ),
  "tailoff": (TAIL, REAR),
  "tailon": (TAIL, REAR),
  "smoke": (((551, 756, 4450), 205, 4, 0.578, 1.74, 0), REAR),
  "back": (((214, 501, 4516), 182, -3, 0.275, 1.57, 0), ("66 ",)),
  "backing": (((308, 496, 4516), 196, -2, 0.785, 2.7, 0), ()),
  "projectors": (BEAM, ("62 ", "63 ")),
  "dipped": (BEAM, LENSES),
  "lit": (BEAM, LENSES),
  "sidelight": (((-544, 655, 213), 42.849, 3.8, 0.723, 3.41, 0), LENSES),
  "lettering": (((850, 575, 930), -90, 9, 0.327, 0.782, 0), ("FR " + RUBBER,)),
  "section": (((740, 315.7, 950), -90, 0, 1.09, 0, 0), ("FR " + RUBBER,)),
  "tread": (((740, 315.7, 950), -22, 17, 1.215, 1.86, 0), ("FR " + RUBBER,)),
  "print": (((788, 105, 950), -57, 5, 0.59, 0.87, 0), ("FR " + RUBBER,)),
  "whole": (((740, 315.7, 950), -90, 0, 1.16, 1.79, 0), ("FR ",)),
  "leftfront": (((-740, 315.7, 950), 42.849, 2.568, 1.16, 14.566, -0.354), ("FL ",)),
  "brake": (((758, 318, 950), -46, 14, 0.682, 1.15, 0), ("FR " + ROTOR, "FR " + CLAMP)),
  "reardisc": (((750, 318, 3565), -123, 6, 0.682, 1.19, 0), ("RR " + ROTOR, "RR " + CLAMP)),
  "spokes": (((778, 324, 950), -56, 8, 0.845, 1.37, 0), ("FR 50", "FR 51", "FR 53", "FR 54")),
  "rearalloy": (((770, 324, 3565), -128, 8, 0.845, 1.37, 0), ("RR 50", "RR 51", "RR 53", "RR 54")),
  "rim": ((CENTRE, -90, 0, 0.798, 0, 0), RIM),
  "casting": (((786, 326, 950), -56, 7, 0.82, 1.44, 0), RIM),
  "nuts": (((795, 320, 950), -115, 15, 0.339, 0.63, 0), RIM),
}


def build():
  bpy.ops.wm.open_mainfile(filepath=str(SHELL), load_ui=False)
  bpy.context.preferences.filepaths.save_version = 0
  finishes.running_gear()
  insignia.finishes()
  axles.assemble()
  optics.finishes()
  for side in SIDES:
    headlights.assemble(side)
    diffusers.assemble(side)
  tail_lights.assemble()
  glazing.assemble()
  wipers.assemble()
  paint.apply()
  insignia.assemble()


def light(name):
  scene = bpy.context.scene
  scene.cycles.max_bounces = 12
  scene.cycles.transmission_bounces = 10
  scene.cycles.glossy_bounces = 7
  optics.switch_on(
    {
      "Head": 48 if name == "lit" else 0,
      "Stop": 14.6 if name == "tailon" else 0,
      "Reverse": 27 if name == "backing" else 0,
      "Indicator": 34 if name in ("smoke", "backing") else 0,
    }
  )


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
    studio.render(args.out.resolve(), args.views, light)


if __name__ == "__main__":
  main(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
