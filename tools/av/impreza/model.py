"""GF-GC8G four-door with the standard STi equipment, September 1999."""

from kit import mount

from .airfoil import lid, wing
from .backsight import backsight
from .belly import underside
from .bonnet import hood
from .boot import closure
from .chin import apron
from .metal import colours
from .optics import grille
from .quarters import quarters
from .speedline import axles
from .teardrop import canopy


def assemble(spec, root, body, waist, m, variant):
  if spec['id'] != 'gc8' or variant != 'impreza':
    raise ValueError('Version VI sedan')
  root['build'] = 'impreza-1999'
  colours(m)
  eye = spec['cameras']['Eye']
  reference = (eye[0], eye[1] + spec['ride'], eye[2])
  bracket = mount('DriverEye', eye, body)
  cabin = mount('Cabin', parent=bracket)
  doors = quarters(waist, cabin, reference, m)
  canopy(waist, doors, m)
  hood(waist, m)
  nose = mount('Nose', parent=waist)
  apron(nose, m)
  grille(nose, m)
  lid(waist, m)
  wing(waist, m)
  closure(waist, m)
  axles(spec, root, m)
  underside(waist, m)
  trim = mount('InnerTrim', parent=cabin)
  backsight(cabin, doors, reference, m)
