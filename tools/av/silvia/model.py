"""Broad St Coupe, S15 aero package and the six-speed interior."""

from kit import material, mount
from profiles import glaze

from . import (
  alloy,
  bolsters,
  cards,
  dials,
  driver,
  finish,
  greenhouse,
  lamps,
  mirrors,
  panel,
  press,
  running,
  stamp,
  steering,
  tunnel,
)


def coatings(m):
  shade = m['coat'].node_tree.nodes['Principled BSDF'].inputs
  shade['Base Color'].default_value = tuple((v / 255) ** 2.2 for v in (239, 68, 68)) + (1,)
  shade['Metallic'].default_value = 0.395
  m.update(
    lcd=material('ClimateDisplay', 0x77856D, 0.31, 0.015, 0x373F30),
    ash=material('Plating', 0x8C9298, 0.342, 0.574),
    shine=material('ColdCast', 0xCCD0D4, 0.211, 0.646),
    channel=material('BrushedPocket', 0xA7B0B5, 0.275, 0.618),
    oxide=material('RotorHat', 0x4B4946, 0.52, 0.444),
    shield=material('BeadedSeal', 0x16161A, 0.908),
    dust=material('CuredRubber', 0x222225, 0.82),
    coal=material('Soot', 0x101012, 0.945),
    face=material('ChromeCup', 0xD2CDC5, 0.168, 0.532),
    needle=material('RedResin', 0xE03925, 0.355, 0.06, 0x7F1207),
    cloth=material('GraphiteWeave', 0x363A40, 0.92),
    side=material('CharcoalTwill', 0x27272C, 0.786),
    thread=material('Cord', 0x606064, 0.67),
    grain=material('SoftTouch', 0x27272C, 0.493),
    alloy=material('TitaniumFinish', 0x858589, 0.397, 0.438),
    hide=material('BlackHide', 0x1B1B1E, 0.423),
    mat=material('SmokeCarpet', 0x191A20, 0.962),
    wind=glaze('OliveGrey', 0x344958, 0.379, 0.075, 0.37),
    smoked=glaze('NeutralFilm', 0x162936, 0.511, 0.083, 0.36),
    clear=glaze('CrystalWrap', 0x9DB2C5, 0.197, 0.063, 0.345),
    candy=glaze('CrimsonWrap', 0xC40619, 0.389, 0.095, 0.182),
    whisky=glaze('MarigoldWrap', 0xFF7105, 0.321, 0.105, 0.127),
  )


def assemble(spec, root, body, waist, m, variant):
  root['build'] = 'silvia-1999'
  coatings(m)
  eye = spec['cameras']['Eye']
  ref = (eye[0], spec['ride'] + eye[1], eye[2])
  cabin = mount('Cabin', parent=mount('DriverEye', eye, body))
  offset = tuple(-v for v in ref)
  trim = mount('InnerTrim', offset, cabin)
  room = mount('Room', offset, cabin)
  doors = {}
  for a, s in [('L', -1), ('R', 1)]:
    pin = (s * 0.857, 0.666, -0.782)
    hinge = mount('DoorHinge' + a, tuple(p - r for p, r in zip(pin, ref, strict=True)), cabin)
    doors[a] = mount('Leaf' + a, tuple(-p for p in pin), hinge)
  alloy.build(spec, root, m)
  press.build(waist, doors, m)
  stamp.build(waist, m)
  lamps.build(waist, m)
  finish.build(waist, m)
  running.build(waist, m)
  greenhouse.build(waist, trim, doors, m)
  mirrors.build(cabin, doors, trim, ref, m)
  bolsters.build(room, m)
  cards.build(room, doors, m)
  tunnel.build(room, m)
  panel.build(room, m)
  dials.build(room, cabin, ref, m)
  steering.build(cabin, spec, m)
  driver.build(cabin, ref, spec, m)
