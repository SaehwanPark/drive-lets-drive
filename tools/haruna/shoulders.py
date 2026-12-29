# /// script
# dependencies = ["pillow"]
# ///
"""Resample the numeric GSI elevation layer around the eastern hairpin, offline."""

import hashlib
import json
import math
import sys
from pathlib import Path

from PIL import Image

# D15 in docs/data/av/78a/sources.csv. No orthoimage or road vector is used.
TILE = "2c4b8b61d6d8538ce6fa0883049644fe25766828529bb533bb97ed4be739b505"
TARGET = Path(__file__).resolve().parents[2] / "src/data/generated/haruna-bend.json"


def local_height(tile, x, z):
  lat = math.radians(36.49 - z / 110968)
  lon = 138.9 + x / 89603
  # Heights are on pixel centres. The PNG stores signed centimetres.
  u = ((lon + 180) / 360 * 32768 - 29027) * 256 - 0.5
  v = ((1 - math.asinh(math.tan(lat)) / math.pi) * 16384 - 12811) * 256 - 0.5
  a, b = math.floor(u), math.floor(v)
  if not (0 <= a < 255 and 0 <= b < 255):
    raise ValueError("Outside source tile")

  def height(i, j):
    n = int.from_bytes(bytes(tile.getpixel((i, j))), "big", signed=True)
    if n == -(2**23):
      raise ValueError("Missing elevation")
    return n - 69000

  def row(j):
    return height(a, j) * (a + 1 - u) + height(a + 1, j) * (u - a)

  return round(row(b) * (b + 1 - v) + row(b + 1) * (v - b))


def prepare(path, *, opening=False):
  if hashlib.sha256(path.read_bytes()).hexdigest() != TILE:
    raise ValueError("Expected D15 from the frozen survey")
  with Image.open(path) as source:
    tile = source.convert("RGB")
  # D15 continues below the road to the bottom of the east-facing
  # valley. Keep every existing 4 m knot in the original coordinate frame.
  step = 4
  x0, z0, x1, z1 = (272, -944, 624, -460) if opening else (400, -708, 992, -304)
  samples = [
    [local_height(tile, x, z) for x in range(x0, x1 + 1, step)] for z in range(z0, z1 + 1, step)
  ]
  return {"west": x0, "north": z0, "step": step, "centimetres": samples}


if __name__ == "__main__":
  for opening in (False, True):
    data = prepare(Path(sys.argv[1]), opening=opening)
    target = TARGET.with_name("haruna-opening.json") if opening else TARGET
    target.write_text(json.dumps(data, separators=(",", ":")) + "\n")
