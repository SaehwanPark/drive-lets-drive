"""GF-GC8G four-door with the standard STi equipment, September 1999."""

from kit import mount

from .airfoil import lid, wing
from .backsight import backsight
from .belly import underside
from .bonnet import hood
from .boot import closure
from .buckets import front, rear
from .chin import apron
from .crew import crew
from .fascia import fascia
from .handwheel import wheel
from .lining import trim as line
from .linkage import linkage
from .metal import colours
from .optics import grille
from .quarters import quarters
from .speedline import axles
from .teardrop import canopy
from .whiteface import cluster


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
  origin = tuple(-p for p in reference)
  trim = mount('InnerTrim', origin, cabin)
  room = mount('Furniture', origin, cabin)
  front(room, m)
  rear(room, m)
  linkage(trim, m)
  line(trim, doors, m)
  fascia(trim, m)
  cluster(cabin, reference, m)
  wheel(cabin, m)
  crew(cabin, reference, m)
  backsight(cabin, doors, reference, m)
