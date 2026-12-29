"""Parkway GT. Early A80, fixed roof and an optional driver's airbag."""

from kit import material, mount
from profiles import glaze

from . import (
  bolsters,
  cast,
  controls,
  dash,
  ducts,
  greenhouse,
  hardware,
  mirrors,
  optical,
  pilot,
  salon,
  scales,
  shoulders,
  spoiler,
  tooling,
  transaxial,
)


def finish(m):
  paint = m['coat'].node_tree.nodes['Principled BSDF'].inputs
  paint['Base Color'].default_value = tuple((q / 255) ** 2.2 for q in (99, 102, 241)) + (1,)
  paint['Metallic'].default_value = 0.43
  paint['Roughness'].default_value = 0.195
  rotor = m['disc'].node_tree.nodes['Principled BSDF'].inputs
  rotor['Base Color'].default_value = (0.138, 0.123, 0.106, 1)
  rotor['Metallic'].default_value = 0.39
  rotor['Roughness'].default_value = 0.47
  m.update(
    pearl=material('SilverPowder', 0xABA9A7, 0.312, 0.595),
    titanium=material('CastInner', 0x76767A, 0.471, 0.465),
    lip=material('DiamondEdge', 0xC7CBD0, 0.206, 0.608),
    steel=material('TailPipe', 0x928E87, 0.32, 0.582),
    aged=material('HeatTint', 0x4B443F, 0.563, 0.461),
    rubber=material('Radial', 0x19191B, 0.854),
    ash=material('ExhaustCarbon', 0x0B0B0E, 0.964),
    foil=material('VacuumMetal', 0xCECDCC, 0.197, 0.58),
    temper=material('MatteGraphite', 0x22232A, 0.534),
    nylon=material('Herringbone', 0x4C4B53, 0.927),
    piping=material('BlueCharcoal', 0x2C2B31, 0.819),
    cord=material('BlackStitch', 0x626269, 0.637),
    satin=material('Leatherette', 0x242228, 0.47),
    leather=material('Hide', 0x17171B, 0.408),
    dash=material('InstrumentShield', 0x1F1E24, 0.625),
    legend=material('ScaleInk', 0xE3E3D4, 0.64, 0, 0x9A9B81),
    sweep=material('NeedleRed', 0xF77342, 0.33, 0, 0xE4411B),
    wind=glaze('ClearGreen', 0x364B51, 0.348, 0.08, 0.341),
    film=glaze('HeatGlass', 0x27424C, 0.443, 0.094, 0.365),
    watch=glaze('GaugeGlass', 0x374148, 0.052, 0.327, 0.048),
    crystal=glaze('Polycarbonate', 0xB7CAD0, 0.189, 0.072, 0.354),
    cherry=material('RubyBed', 0x750514, 0.251, 0.345),
    honey=material('AmberBed', 0x9A4109, 0.302, 0.358),
    prism=glaze('RearPrism', 0x42545C, 0.553, 0.132, 0.298),
    garnet=glaze('SignalRuby', 0x920212, 0.581, 0.109, 0.197),
    saffron=glaze('FlutedAmber', 0xBD4807, 0.511, 0.103, 0.193),
  )


def assemble(spec, root, body, waist, m, variant):
  root['build'] = 'motomachi-1993'
  finish(m)
  view = spec['cameras']['Eye']
  eye = (view[0], view[1] + spec['ride'], view[2])
  cabin = mount('Cabin', parent=mount('DriverEye', view, body))
  shift = tuple(-i for i in eye)
  room = mount('Room', shift, cabin)
  trim = mount('InnerTrim', shift, cabin)
  doors = {}
  for key, s in [('L', -1), ('R', 1)]:
    axle = (s * 0.849, 0.617, -0.709)
    pin = mount('DoorHinge' + key, tuple(p - q for p, q in zip(axle, eye, strict=True)), cabin)
    doors[key] = mount('DoorFrame' + key, tuple(-p for p in axle), pin)
  cast.build(spec, root, m)
  shoulders.build(waist, doors, m)
  dies = tooling.build(waist, m)
  optical.build(waist, m, dies)
  ducts.build(waist, m, dies)
  greenhouse.build(waist, trim, doors, m)
  spoiler.build(waist, m)
  transaxial.build(waist, m)
  hardware.build(waist, doors, m)
  mirrors.build(cabin, doors, trim, eye, m)
  salon.build(room, trim, doors, m)
  bolsters.build(room, m)
  scales.build(cabin, eye, m)
  dash.build(room, m)
  controls.build(cabin, room, spec, m)
  pilot.build(cabin, eye, spec, m)
