"""Four-door Executive with 2.4-litre and manual interior, model year 2003."""

from kit import material, mount
from profiles import glaze

from . import (
  alloy,
  canopy,
  cards,
  column,
  console,
  dash,
  deck,
  flanks,
  floor,
  hands,
  lounge,
  meters,
  mirrors,
  occupant,
  optics,
  prow,
  stack,
)


def assemble(spec, root, body, waist, m, variant):
  root['build'] = 'saitama-2003'
  lacquer = m['coat'].node_tree.nodes['Principled BSDF'].inputs
  lacquer['Base Color'].default_value = tuple((x / 255) ** 2.2 for x in (30, 41, 59)) + (1,)
  lacquer['Metallic'].default_value = 0.44
  m.update(
    stopRed=material('LatchRed', 0xA72432, 0.316),
    soot=material('DrySoot', 0x0E1012, 0.93),
    graphite=material('NickelSteel', 0x5C6263, 0.38, 0.63),
    rotor=material('Gunmetal', 0x383937, 0.58, 0.51),
    cast=material('SilverFlake', 0xB5BDC6, 0.253, 0.665),
    lip=material('MachinedEdge', 0xDBDFE2, 0.179, 0.72),
    grain=material('DoorTop', 0x23242B, 0.54),
    seat=material('FullGrain', 0x303136, 0.421),
    mat=material('Pile', 0x1F2026, 0.905),
    cord=material('TwinNeedle', 0x646571, 0.67),
    timber=material('DarkBurr', 0x403531, 0.247, 0.21),
    shroud=material('LampMask', 0x1C1F25, 0.584, 0.105),
    pearl=material('DoveGrey', 0xB1ABA1, 0.707),
    well=material('Underseal', 0x141419, 0.86),
    glass=glaze('BlueLaminated', 0x283E54, 0.416, 0.072, 0.416),
    sash=glaze('GreenTint', 0x213744, 0.493, 0.086, 0.38),
    ruby=glaze('Garnet', 0xAF0015, 0.36, 0.102, 0.21),
    prism=glaze('Quartz', 0x8296AC, 0.176, 0.071, 0.235),
  )
  eye = spec['cameras']['Eye']
  ref = (eye[0], eye[1] + spec['ride'], eye[2])
  cabin = mount('Cabin', parent=mount('DriverEye', eye, body))
  offset = tuple(-a for a in ref)
  trim = mount('InnerTrim', offset, cabin)
  room = mount('Room', offset, cabin)
  leaves = {}
  for idx, s in [('L', -1), ('R', 1)]:
    pin = (s * 0.873, 0.673, -0.945)
    arm = mount('DoorHinge' + idx, tuple(a - b for a, b in zip(pin, ref, strict=True)), cabin)
    leaves[idx] = mount('Leaf' + idx, tuple(-a for a in pin), arm)
  alloy.build(spec, root, m)
  flanks.build(waist, leaves, m)
  prow.build(waist, m)
  optics.build(waist, m)
  deck.build(waist, m)
  floor.build(waist, m)
  canopy.build(waist, trim, leaves, m)
  mirrors.build(cabin, ref, leaves, trim, m)
  lounge.build(room, m)
  lounge.rear(room, m)
  cards.build(room, leaves, m)
  console.build(room, m)
  panel = mount('InstrumentPanel', parent=room)
  stack.build(panel, m)
  dash.build(panel, m)
  meters.build(cabin, ref, m)
  column.build(cabin, spec, m)
  driver = occupant.build(cabin, ref, m)
  hands.build(driver, ref, spec, m)
