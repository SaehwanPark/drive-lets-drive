"""Japanese GF-CP9A GSR with the twin spoiler and round optional fog lamps."""

from kit import material, mount

from . import (
  bonnet,
  cards,
  dam,
  fascia,
  flanks,
  floor,
  headlamps,
  manual,
  meters,
  mirrors,
  occupant,
  rear_lamps,
  recaro,
  rolling,
  roof,
  tail,
  wicker,
)
from .section import SIDES, glaze


def assemble(spec, root, body, waist, m, variant):
  root['build'] = 'lancer-1999'
  m['coat'].node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = (
    0.787,
    0.804,
    0.811,
    1,
  )
  m.update(
    glass=glaze('GreenGlass', 0x254153, 0.48, 0.07, 0.41),
    cloth=material('Tricot', 0x85888D, 0.89),
    thread=material('CopperTape', 0x695447, 0.45, 0.14),
  )
  m['glass'].use_backface_culling = True
  m.update(cooler=material('BrushedTubes', 0xB5ABA1, 0.384, 0.754))
  eye = spec['cameras']['Eye']
  ref = (eye[0], eye[1] + spec['ride'], eye[2])
  bracket = mount('DriverEye', eye, body)
  cabin = mount('Cabin', parent=bracket)
  offset = tuple(-x for x in ref)
  room = mount('Furniture', offset, cabin)
  trim = mount('InnerTrim', offset, cabin)
  doors = {}
  hinges = {}
  for name, s in SIDES:
    pin = (s * 0.785, 0.635, -0.81)
    hinge = mount('DoorHinge' + name, tuple(v - u for v, u in zip(pin, ref)), cabin)
    hinges[name] = hinge
    doors[name] = mount('Frame' + name, tuple(-v for v in pin), hinge)
  flanks.pressings(waist, doors, m)
  roof.build(waist, trim, doors, m)
  bonnet.build(waist, m)
  wicker.build(waist, m)
  dam.build(waist, m)
  tail.build(waist, m)
  floor.build(waist, m)
  rolling.build(spec, root, m)
  headlamps.build(waist, m)
  rear_lamps.build(waist, m)
  mirrors.build(cabin, trim, ref, hinges, doors, m)
  recaro.build(room, m)
  cards.build(room, doors, m)
  fascia.build(room, m)
  meters.build(cabin, ref, m)
  manual.build(spec, cabin, room, m)
  occupant.build(cabin, ref, m, spec['rim'])
