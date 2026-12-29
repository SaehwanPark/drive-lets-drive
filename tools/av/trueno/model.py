"""Early E-AE86-FCMVF. Keep the published eye, chassis and pivots."""

from kit import mount

from .belly import pans
from .bonnet import bonnet
from .flanks import flanks
from .pavilion import pavilion
from .room import room
from .sections import finishes
from .stern import tail
from .valance import front
from .wheels import rolling


def assemble(spec, root, body, waist, m, variant):
  if spec['id'] != 'ae86' or variant != 'trueno':
    raise ValueError('Expected the early Thunder Apex')
  root['build'] = 'trueno-1983'
  finishes(m)
  fixed = mount('LowerShell', parent=waist)
  doors = flanks(fixed, m)
  hatch = pavilion(waist, m, doors)
  bonnet(m, fixed)
  front(m, fixed)
  tail(m, hatch, waist)
  pans(fixed, m)
  rolling(spec, root, m)
  room(body, spec, doors, m)
