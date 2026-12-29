"""E-NA1. A low fixed canopy ahead of a transverse engine."""

from kit import material, mount
from profiles import glaze

from . import (
  canopy,
  chin,
  console,
  lower,
  meters,
  mirrors,
  panel,
  pilot,
  projectors,
  quarter,
  steering,
  tail,
  upholstery,
  wheels,
)

SIDES = (('L', -1), ('R', 1))


def assemble(spec, root, body, waist, m, variant):
  root['build'] = 'tochigi-1990'
  m['coat'].node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = (
    0.905,
    0.518,
    0.005,
    1,
  )
  m.update(
    glass=glaze('SeaSmoke', 0x20354A, 0.535, 0.081, 0.41),
    soot=material('OilBlack', 0x111515, 0.76),
    iron=material('Phosphate', 0x53514E, 0.414, 0.67),
    lustre=material('PearlSilver', 0xACB4BC, 0.279, 0.67),
    hide=material('CharcoalHide', 0x363638, 0.435),
    line=material('SeamCord', 0x5E5A57, 0.62),
    marker=material('Butterscotch', 0xF57C19, 0.304, 0.16),
  )
  eye = spec['cameras']['Eye']
  ref = (eye[0], eye[1] + spec['ride'], eye[2])
  base = mount('DriverEye', eye, body)
  cabin = mount('Cabin', parent=base)
  offset = tuple(-v for v in ref)
  room = mount('Furniture', offset, cabin)
  trim = mount('InnerTrim', offset, cabin)
  doors = {}
  for name, s in SIDES:
    pin = (s * 0.794, 0.54, -0.779)
    hinge = mount('DoorHinge' + name, tuple(v - u for v, u in zip(pin, ref)), cabin)
    doors[name] = mount('Shell' + name, tuple(-v for v in pin), hinge)
  quarter.build(waist, doors, m)
  canopy.build(waist, trim, doors, m)
  projectors.build(waist, m)
  chin.build(waist, m)
  tail.build(waist, m)
  lower.build(waist, m)
  mirrors.build(cabin, ref, trim, doors, m)
  wheels.build(spec, root, m)
  upholstery.build(room, doors, m)
  console.build(room, m)
  panel.build(room, m)
  meters.build(cabin, ref, m)
  steering.build(cabin, spec, m)
  pilot.build(cabin, ref, spec, m)
