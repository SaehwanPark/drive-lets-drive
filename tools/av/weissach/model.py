"""911 Heritage on the existing RR contact and driver fixtures."""

from kit import material
from profiles import glaze

from .boot import inner, lid
from .chin import cover
from .cup import corners
from .h4 import lamp
from .mounts import damper
from .press import carrier, sides
from .sill import ledge


def assemble(spec, root, body, coach, m, variant):
  root['build'] = 'weissach-1992'
  m.update(
    clear=glaze('CrownGlass', 0xA3BCCC, 0.16, 0.117, 0.178),
    flute=glaze('Flint', 0xB6AB95, 0.409, 0.159, 0.422),
    warm=glaze('Filament', 0xFFD89C, 0.34, 0.285, 0.22),
    brass=material('BackSilver', 0x807A71, 0.233, 0.768),
    optic=material('RibWall', 0x393737, 0.287, 0.653),
    tea=glaze('ProtectiveBlank', 0x686257, 0.437, 0.156, 0.24),
    orange=glaze('Flasher', 0xC43807, 0.637, 0.144, 0.169),
    amber=material('ReededAmber', 0x9C2706, 0.267, 0.069),
    tub=material('WheelEnamel', 0x5A340E, 0.581, 0.16),
    cast=material('CupSilver', 0xB9BABD, 0.315, 0.64),
    lip=material('MachinedLip', 0xB3B6BE, 0.219, 0.708),
    oxide=material('MagnesiumBack', 0x696561, 0.487, 0.493),
    lug=material('OxideBlack', 0x242327, 0.337, 0.555),
    wall=material('Sidewall', 0x25252A, 0.718, 0.011),
    rubber=material('Embossing', 0x353638, 0.655),
    port=material('TreadDepth', 0x131315, 0.921),
    rotor=material('RotorCore', 0x564F48, 0.598, 0.489),
    gold=material('Zinc', 0xA48755, 0.427, 0.661),
  )
  shader = m['coat'].node_tree.nodes.get('Principled BSDF').inputs
  shader['Base Color'].default_value = (1.0, 0.327, 0.0026, 1.0)
  shader['Metallic'].default_value = 0.163
  shader['Roughness'].default_value = 0.222
  brushed = m['disc'].node_tree.nodes.get('Principled BSDF').inputs
  brushed['Base Color'].default_value = (0.175, 0.166, 0.164, 1.0)
  brushed['Metallic'].default_value = 0.648
  brushed['Roughness'].default_value = 0.362
  corners(spec, root, m)
  _, sight, _, _ = inner(body, spec)
  lid(sight, m)
  cover(coach, m)
  for k, s in [('L', -1), ('R', 1)]:
    leaf = carrier(coach, s, k)
    lamp(coach, m, k, s)
    sides(coach, leaf, m, k, s)
    ledge(coach, m, s, k)
    damper(coach, m, 'F' + k, s, -1.30)
    damper(coach, m, 'R' + k, s, 1.24)
