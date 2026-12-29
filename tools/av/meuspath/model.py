"""2021 Nordschleife kit on the 991.2 GT2 RS, in the existing game frame."""

from kit import material, mount

from .bonnet import hood
from .magnesium import corners
from .optics import optics
from .quarters import quarters
from .snout import cooling


def assemble(spec, root, body, waist, m, variant):
  if variant != 'meuspath' or spec['id'] != 'gt2':
    raise ValueError('Meuspath master requires the GT2 track contract')
  root['build'] = 'meuspath-2021'
  # The runtime replaces exactly 'Paint' with its active paint and reflection shader.
  m['coat'].name = 'GuidePaint'
  m.update(
    coat=material('Paint', 0xFFBB23, 0.189, 0.49),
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
  quarters(waist, m)
  optics(waist, m)
  hood(waist, m)
  cooling(waist, m)
  eye = spec['cameras']['Eye']
  cabin = mount('Cabin', eye, body)
  mount('DriverEye', parent=cabin)
  mount('InnerTrim', (-eye[0], -eye[1] - spec['ride'], -eye[2]), cabin)
