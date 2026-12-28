"""Run inside a clean Blender process. By default builds only an in-memory scene."""

import argparse
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bonnet
import hardware
import metal
import quarters
import studio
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


def main(argv):
  parser = argparse.ArgumentParser()
  parser.add_argument("--save", action="store_true")
  parser.add_argument("--out", type=Path, default=ROOT / "artifacts/av/78b")
  parser.add_argument("views", nargs="*", choices=studio.VIEWS)
  args = parser.parse_args(argv)
  build()
  if args.save:
    target = ROOT / "assets/source/skycrest/body.blend"
    target.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=True)
  if args.views:
    studio.render(args.out.resolve(), args.views)


if __name__ == "__main__":
  main(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
