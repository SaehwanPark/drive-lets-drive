"""2021 Nordschleife kit on the 991.2 GT2 RS, in the existing game frame."""

from kit import material, mount

from .airfoil import aero
from .bonnet import hood
from .bucket import bucket
from .canopy import glasshouse
from .cell import cage, carpet, visors
from .dashboard import dashboard
from .deck import lid
from .doors import card, jamb
from .exhaust import exhaust
from .grip import grips
from .instruments import instruments
from .magnesium import corners
from .occupant import occupant
from .optics import optics
from .quarters import quarters
from .sight import rearview, wipers
from .snout import cooling
from .tail import tail
from .tunnel import pedals, tunnel
from .wheel import steering


def assemble(spec, root, body, waist, m, variant):
  if variant != 'meuspath' or spec['id'] != 'gt2':
    raise ValueError('Meuspath master requires the GT2 track contract')
  root['build'] = 'meuspath-2021'
  # The runtime replaces exactly 'Paint' with its active paint and reflection shader.
  m['coat'].name = 'GuidePaint'
  m.update(
    coat=material('Paint', 0xFFBB23, 0.189, 0.49),
    glass=material('LightPanes', 0x203441, 0.125, 0.367),
    silver=material('Silvering', 0x97A6AA, 0.137, 0.823),
    rim=material('GraphiteMg', 0x4B505B, 0.275, 0.66),
    forged=material('TurnedSeat', 0x858686, 0.24, 0.71),
    fast=material('Blued', 0x23242C, 0.248, 0.75),
    paper=material('CeramicRotor', 0x645E5A, 0.64, 0.30),
    pad=material('PCCB', 0xFFB800, 0.31, 0.244),
    weave=material('MeuspathTwill', 0x414349, 0.432, 0.425),
    dry=material('CompressionMoulded', 0x303239, 0.51, 0.346),
    throat=material('BrakeDuct', 0x090B0E, 0.863),
    blanket=material('ArchLining', 0x27282C, 0.84),
    stone=material('RaisedLetter', 0x3F4043, 0.678),
    channel=material('CupGroove', 0x101116, 0.902),
    apex=material('RubberCrown', 0x232227, 0.824),
    ti=material('Titanium', 0x93867B, 0.375, 0.79),
    acid=material('Coil', 0x71AE12, 0.337, 0.404),
  )
  corners(spec, root, m)
  eye = spec['cameras']['Eye']
  cabin = mount('Cabin', parent=mount('DriverEye', eye, body))
  origin = (eye[0], eye[1] + spec['ride'], eye[2])
  offset = tuple(-c for c in origin)
  trim = mount('InnerTrim', offset, cabin)
  sight = mount('DriverSurround', offset, cabin)
  doors = {}
  rearview(cabin, m, origin, 0, 'Centre')
  for s, k in ((-1, 'L'), (1, 'R')):
    pin = (s * 0.789, 0.548, -0.740)
    hinge = mount('DoorHinge' + k, tuple(a - b for a, b in zip(pin, origin)), cabin)
    doors[k] = mount('Panel' + k, tuple(-c for c in pin), hinge)
    rearview(hinge, m, pin, s, k)
  quarters(sight, m, doors)
  optics(waist, m)
  hood(sight, m)
  cooling(waist, m)
  glasshouse(sight, trim, doors, m)
  wipers(sight, m)
  tail(waist, m)
  exhaust(waist, m)
  lid(waist, m)
  aero(waist, m)
  carpet(trim, m)
  cage(trim, m)
  visors(trim, m)
  instruments(cabin, m)
  dashboard(trim, m)
  steering(spec, cabin, m)
  pedals(trim, m)
  tunnel(trim, m)
  pilot = occupant(cabin, m, origin)
  grips(pilot, m, origin, spec)
  for s, k in ((-1, 'L'), (1, 'R')):
    card(doors[k], m, s, k)
    jamb(trim, m, s, k)
    bucket(trim, m, s, k)
