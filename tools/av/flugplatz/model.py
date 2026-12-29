"""Nordschleife record trim. Millimetres from road level except for the car rig."""

from kit import material, mount

from .canopy import enclosure
from .cell import survival
from .cutoff import dashboard
from .haunch import wings
from .nose import nose
from .pilot import pilot
from .running import running
from .tail import rear
from .tunnel import floor
from .wheel import corner
from .wing import main as wing
from .yoke import wheel


def assemble(spec, root, body, waist, m, variant):
  if spec['id'] != 'idr' or variant != 'flugplatz':
    raise ValueError('Flugplatz needs the ID-X contract')
  root['build'] = 'flugplatz-2019'
  m['coat'].name = 'UnusedGuide'
  m.update(
    coat=material('Paint', 0x51BCFF, 0.21, 0.48),
    ink=material('DeepLake', 0x15376C, 0.239, 0.51),
    flake=material('Waterline', 0x226AAB, 0.224, 0.486),
    graphite=material('Graphite', 0x313B4B, 0.268, 0.513),
    carbon=material('FlugplatzCF', 0x464D59, 0.446, 0.402),
    floor=material('Tray', 0x1C2027, 0.38, 0.28),
    sock=material('Tub', 0x131920, 0.89, 0.032),
    void=material('Duct', 0x05070B, 0.845),
    rimedge=material('WheelLip', 0xABB1B8, 0.278, 0.683),
    mg=material('ForgedMetal', 0x666B75, 0.243, 0.774),
    hub=material('ClampingHub', 0x434951, 0.307, 0.61),
    rotor=material('CarbonDisc', 0x625D5C, 0.533, 0.382),
    boot=material('CaliperBody', 0x99908A, 0.402, 0.432),
    heat=material('BraidedBrakeLine', 0x736457, 0.4, 0.364),
    rubber=material('HotSlick', 0x222328, 0.867),
    sidewall=material('SidewallInk', 0xD2CDBB, 0.862),
    stripe=material('Livery', 0xEBF2F9, 0.284, 0.207),
    pull=material('Webbing', 0xBA1424, 0.726),
    hv=material('Insulator', 0xEA681D, 0.598),
    gold=material('Anodised', 0xC79743, 0.316, 0.607),
  )
  for w in spec['wheels']:
    corner(w, root, m)
  eye = spec['cameras']['Eye']
  cabin = mount('Cabin', parent=mount('DriverEye', eye, body))
  offset = (-eye[0], -eye[1] - spec['ride'], -eye[2])
  trim = mount('InnerTrim', offset, cabin)
  sight = mount('DriverSurround', offset, cabin)
  wings(sight, waist, m)
  running(waist, m)
  nose(sight, m)
  enclosure(sight, waist, m)
  floor(waist, m)
  rear(waist, m)
  wing(waist, m)
  survival(trim, m)
  dashboard(trim, m)
  wheel(cabin, m)
  pilot(cabin, offset, m)
  # Paint swaps to the live single-sided body shader. Keep the reference
  # model equally strict so a missing front face is visible in the studio.
  m['coat'].use_backface_culling = True
