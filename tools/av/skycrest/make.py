"""Run inside a clean Blender process. By default builds only an in-memory scene."""

import argparse
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))

import apertures
import bonnet
import closures
import deck
import front_openings
import greenhouse
import hardware
import intakes
import lower_tail
import metal
import nose
import quarters
import rear_cover
import spoiler
import studio
import tail
import tubs
from stations import MID, RIDE, ROOT, SPEC


def build():
  bpy.ops.wm.read_factory_settings(use_empty=True)
  bpy.context.preferences.filepaths.save_version = 0
  metal.swatches()
  metal.reference_frame(SPEC, MID, RIDE)
  bonnet.assemble()
  quarters.assemble()
  hardware.assemble()
  tubs.assemble()
  closures.assemble()
  nose.assemble()
  intakes.assemble()
  front_openings.assemble()
  greenhouse.assemble()
  apertures.assemble()
  deck.assemble()
  tail.assemble()
  rear_cover.assemble()
  lower_tail.assemble()
  spoiler.assemble()


def main(argv):
  parser = argparse.ArgumentParser()
  source = parser.add_mutually_exclusive_group()
  source.add_argument("--save", action="store_true")
  source.add_argument("--stored", action="store_true", help="inspect the committed Blender scene")
  parser.add_argument("--out", type=Path, default=ROOT / "artifacts/av/78b")
  parser.add_argument("views", nargs="*", metavar="VIEW")
  args = parser.parse_args(argv)
  for view in args.views:
    if view not in studio.VIEWS:
      parser.error(f"Unknown view {view}. Choose from {list(studio.VIEWS)}")
  target = ROOT / "assets/source/skycrest/body.blend"
  if args.stored:
    bpy.ops.wm.open_mainfile(filepath=str(target), load_ui=False)
  else:
    build()
  if args.save:
    target.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=True)
  if args.views:
    studio.render(args.out.resolve(), args.views)


if __name__ == "__main__":
  main(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
