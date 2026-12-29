"""992.1, 15 April 2026. Coordinates are millimetres from the ground datum."""

from kit import material, mount

from .bridge import tail
from .bucket import bucket, cage
from .canopy import superstructure
from .cell import interior
from .chin import nose
from .chrono import instruments
from .console import console
from .dash import dash
from .deck import deck
from .diffuser import underbody
from .extractor import extractors
from .flap import flaps
from .matrix import headlights
from .mirrors import mirrors
from .outlets import outlets
from .panels import pressings
from .pilot import driver
from .skin import doorskin, hinges
from .splitrim import wheel
from .steering import steering
from .surface import sides
from .suspension import suspension
from .valance import fascia


def assemble(spec, root, body, waist, m, variant):
  if spec['id'] != 'gt3' or variant != 'hoheacht':
    raise ValueError('Hohe Acht shell needs the GT3 legend contract')
  root['build'] = 'hoheacht-2026'
  m['coat'].name = 'UnusedGuide'
  m.update(
    coat=material('Paint', 0x36D9BC, 0.19, 0.475),
    resin=material('RoofTwill', 0x44464B, 0.43, 0.41),
    cf=material('CarbonEdge', 0x1D242C, 0.314, 0.38),
    lip=material('AeroLip', 0x34343B, 0.349, 0.321),
    floor=material('Diffuser', 0x1F2126, 0.774, 0.102),
    lining=material('WheelWell', 0x17191E, 0.952),
    deep=material('Hollow', 0x080A0D, 0.824),
    alloy=material('SatinMagnesium', 0x646B73, 0.298, 0.729),
    cnc=material('MachineCut', 0xACADB0, 0.218, 0.799),
    gun=material('BlackOxide', 0x2A3037, 0.237, 0.745),
    carbon=material('SiliconCarbide', 0x686566, 0.62, 0.315),
    pad=material('YellowCaliper', 0xF5BD0F, 0.298, 0.132),
    bell=material('Hat', 0x494649, 0.447, 0.62),
    line=material('WearBand', 0x414045, 0.72, 0.031),
    rubber=material('Cup2R', 0x232328, 0.814),
    spring=material('CoilGreen', 0x438E25, 0.39, 0.209),
    inox=material('Stainless', 0x8C867E, 0.346, 0.703),
  )
  for w in spec['wheels']:
    wheel(w, root, m)
  suspension(waist, m)
  eye = spec['cameras']['Eye']
  cabin = mount('Cabin', parent=mount('DriverEye', eye, body))
  offset = (-eye[0], -eye[1] - spec['ride'], -eye[2])
  trim = mount('InnerTrim', offset, cabin)
  interior(trim, m)
  cage(trim, m)
  instruments(cabin, trim, m)
  dash(trim, m)
  console(trim, m)
  steering(cabin, m)
  driver(cabin, offset, m)
  sight = mount('DriverSurround', offset, cabin)
  doors = hinges(cabin, offset)
  apertures = pressings(sight, m)
  headlights(apertures, sight, m)
  extractors(sight, m)
  nose(waist, m)
  deck(waist, m)
  flaps(waist, m)
  tail(waist, m)
  fascia(waist, m)
  outlets(waist, m)
  underbody(waist, m)
  superstructure(sight, waist, doors, m)
  mirrors(offset, cabin, doors, sight, m)
  for s, k in sides():
    doorskin(s, k, sight, doors[k], m)
    bucket(s, k, trim, m)
