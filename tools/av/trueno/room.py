"""Original right-hand cabin of the three-door."""

from kit import mount

from .cluster import binnacle
from .console import cards, transmission
from .fascia import center, shelf
from .glazing import lining, reflections
from .handwheel import column
from .pilot import driver
from .seats import seating


def room(body, spec, doors, m):
  eye = spec['cameras']['Eye']
  cabin = mount('Cabin', eye, body)
  mount('DriverEye', parent=cabin)
  origin = (-eye[0], -eye[1] - spec['ride'], -eye[2])
  trim = mount('InnerTrim', origin, cabin)
  frame = mount('Fittings', origin, cabin)
  binnacle(cabin, m)
  column(cabin, spec, m)
  dash = shelf(m, frame)
  center(m, dash)
  lining(m, trim)
  seating(frame, m)
  driver(cabin, spec, m)
  cards(frame, doors, m)
  transmission(frame, m)
  reflections(cabin, tuple(-k for k in origin), doors, m, trim)
