"""Apex One Hybrid, Race Plus track form. Chassis references in metres.
Body, engine and cabin sections are in millimetres above the front contact plane.
"""

from kit import material, mount

from .bonnet import bonnet
from .bridge import tunnel
from .canopy import glazing
from .cell import cockpit
from .coach import exterior
from .cover import cover
from .crew import arms
from .dash import fascia
from .diffuser import tailtray
from .drive import hybrid
from .headlamp import bonnet_lamps
from .links import corners
from .optical import mirrors
from .panel import monitors
from .pilot import pilot
from .seat import seats
from .shield import pack
from .side import channels
from .snorkel import spine
from .splitter import nose
from .steering import steering
from .tail import lamps
from .transom import transom
from .vent import vent
from .wheel import corner
from .wing import aerofoil


def assemble(spec, root, body, waist, m, variant):
  if (spec['id'], variant) != ('one', 'galgenkopf'):
    raise ValueError('Apex One needs the Race Plus package')
  root['build'] = 'galgenkopf-2024'
  m['coat'].name = 'GuideFinish'
  m.update(
    coat=material('Paint', 0xEF5638, 0.226, 0.48),
    silver=material('LightChannel', 0x999FA8, 0.197, 0.629),
    accent=material('SealRed', 0xD93423, 0.272, 0.398),
    carbon=material('GalgenkopfCF', 0x434854, 0.415, 0.346),
    tray=material('DryCarbon', 0x242934, 0.453, 0.298),
    under=material('Undertray', 0x131923, 0.825),
    velour=material('Alcantara', 0x282A30, 0.973),
    wax=material('SatinBlack', 0x11141C, 0.29, 0.185),
    darken=material('Cavity', 0x040508, 0.9),
    pipe=material('Inconel', 0x858789, 0.3, 0.713),
    mg=material('BlastedMagnesium', 0x484F59, 0.307, 0.691),
    mach=material('MachinedEdge', 0x9EA7B0, 0.285, 0.737),
    core=material('GreenAnodizing', 0x17778A, 0.344, 0.577),
    hub=material('CentreNut', 0xBDB6A8, 0.307, 0.793),
    rubber=material('TrackCompound', 0x212229, 0.817),
    letters=material('RaisedRubber', 0x3C3D44, 0.739),
    rotor=material('CeramicDisc', 0x797371, 0.448, 0.381),
    clamp=material('CeramicGold', 0xD28838, 0.297, 0.568),
    frost=material('Inlay', 0xC3D4DB, 0.426, 0.179),
    line=material('Hydraulic', 0x28639C, 0.329, 0.441),
    hi=material('Insulation', 0xE86C29, 0.626),
    gold=material('HeatShield', 0xBD9248, 0.474, 0.674),
  )
  for w in spec['wheels']:
    corner(w, root, m)
  eye = spec['cameras']['Eye']
  cabin = mount('Cabin', parent=mount('DriverEye', eye, body))
  offset = (-eye[0], -eye[1] - spec['ride'], -eye[2])
  trim = mount('InnerTrim', offset, cabin)
  front = mount('DriverSurround', offset, cabin)
  exterior(front, waist, m)
  bonnet(front, m)
  vent(front, m)
  bonnet_lamps(front, m)
  nose(front, m)
  channels(waist, m)
  glazing(front, waist, m)
  cover(waist, m)
  spine(waist, m)
  aerofoil(waist, m)
  transom(waist, m)
  lamps(waist, m)
  tailtray(waist, m)
  corners(waist, m)
  hybrid(waist, m)
  pack(waist, m)
  seats(trim, m)
  cockpit(trim, m)
  tunnel(trim, m)
  monitors(spec, cabin, fascia(trim, m), m)
  steering(cabin, m)
  arms(pilot(spec, cabin, m), m)
  mirrors(offset, cabin, front, m)
  m['coat'].use_backface_culling = True
