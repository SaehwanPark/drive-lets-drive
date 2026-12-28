"""Build the launch car's exterior in a new working scene from the saved shell."""

import argparse
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))

import axles
import diffusers
import finishes
import headlights
import optics
import studio
import tail_lights
from stations import ROOT, SIDES
from wheel_frame import ALLOY, CENTRE, CLAMP, HUB, ROTOR, RUBBER

RIM = ("FR " + ALLOY, "FR " + HUB)
SHELL = ROOT / "assets/source/skycrest/body.blend"
BEAM = ((-544, 655, 201), 3.2, 2.2, 0.653, 2.6, 0)
LENSES = ("60 ", "61 ", "62 ", "63 ")
TAIL = ((551, 756, 4450), 180, 1.6, 0.57, 2.58, 0)
REAR = ("64 ", "65 ")
STUDIES = {
  "tailoff": (TAIL, REAR),
  "tailon": (TAIL, REAR),
  "smoke": (((551, 756, 4450), 205, 4, 0.578, 1.74, 0), REAR),
  "back": (((214, 501, 4467), 182, -3, 0.275, 1.57, 0), ("66 ",)),
  "backing": (((308, 496, 4467), 196, -2, 0.785, 2.7, 0), ()),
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
  axles.assemble()
  optics.finishes()
  for side in SIDES:
    headlights.assemble(side)
    diffusers.assemble(side)
  tail_lights.assemble()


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
