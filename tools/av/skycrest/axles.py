"""Keep a fixed bearing frame and separate rotating sets around local X."""

from math import pi

import bpy
import callipers
import forging
import insignia
import mould
import nuts
import rotors
import tyre_load
import tyres
from mathutils import Matrix
from metal import group, guide
from stations import SPEC, world
from wheel_frame import ALLOY, CENTRE, CLAMP, HUB, ROTOR, RUBBER


def mount(label):
  steer = bpy.data.objects[label]
  steer.name = "Steer_" + label
  spin = guide("Spin_" + label, None, steer, 0.029)
  return steer, spin


def install(name, holders, phase=None, load=None):
  # Each master pressing keeps one unscaled mesh. The left rim turns around
  # local Z before it spins, while the fixed calliper keeps its fore/aft position.
  template = group(name)
  offset = Matrix.Translation(-world(CENTRE))
  for part in list(template.objects):
    template.objects.unlink(part)
    part.data.transform(offset)
    for i, (label, (steer, spin)) in enumerate(holders.items()):
      ob = part.copy() if i < len(holders) - 1 else part
      ob.name = part.name + "." + label
      group(label + " " + name).objects.link(ob)
      ob.parent = steer if phase is None else spin
      left = label.endswith("L")
      if phase is None:
        ob.scale.x = -1 if left else 1
      else:
        m = Matrix.Rotation(phase[label], 4, "X")
        if left:
          m = m @ Matrix.Rotation(pi, 4, "Z")
        ob.matrix_basis = m
        if load:
          tyre_load.attach(steer, ob, load)
  bpy.data.collections.remove(template)


def assemble():
  holders = {w["label"]: mount(w["label"]) for w in SPEC["wheels"]}
  phase = {"FR": 0, "FL": -0.426, "RR": 0.377, "RL": -0.667}
  forging.assemble()
  nuts.assemble()
  insignia.medallion()
  for name in (ALLOY, HUB):
    install(name, holders, phase)
  tyres.assemble()
  mould.Marks().build()
  install(RUBBER, holders, phase, tyre_load.deform())
  for front in (True, False):
    pair = {k: v for k, v in holders.items() if k.startswith("F" if front else "R")}
    rotors.assemble(front)
    callipers.assemble(front)
    install(ROTOR, pair, phase)
    install(CLAMP, pair)
