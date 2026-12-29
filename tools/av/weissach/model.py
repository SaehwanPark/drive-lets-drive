"""911 Heritage on the existing RR contact and driver fixtures."""

from kit import material
from profiles import glaze

from .boot import inner, lid
from .cards import card
from .chin import cover
from .cup import corners
from .deck import tailgate
from .fascia import cowling, switches
from .felt import belt, visor, well
from .four import wheel
from .g50 import console, pedals, selector
from .h4 import lamp
from .hardware import filler, handles, repeater, wipers
from .instruments import cluster
from .m64 import under
from .mounts import damper
from .pilot import person
from .press import carrier, sides
from .quarter import front_window, haunch
from .roof import shell
from .rubies import lenses
from .shells import bucket
from .sill import ledge
from .teardrops import inside, outside
from .valance import cover as bumper


def assemble(spec, root, body, coach, m, variant):
  root['build'] = 'weissach-1992'
  m.update(
    chrome=material('HotLip', 0x6B5948, 0.342, 0.683),
    burnt=material('Stainless', 0x423831, 0.446, 0.694),
    ruby=glaze('GarnetSkin', 0x68091F, 0.741, 0.206, 0.192),
    rose=glaze('RoseTint', 0x5F0314, 0.761, 0.166, 0.208),
    cherry=material('RearMarker', 0x9C0917, 0.284, 0.322),
    claret=material('Claret', 0x5C0920, 0.307, 0.382),
    letter=material('Relief', 0xB94C54, 0.312, 0.44),
    fresnel=material('MiniaturePrisms', 0xBD2729, 0.213, 0.187),
    silver=material('Silvering', 0x859DA8, 0.097, 0.832),
    pane=glaze('Windscreen', 0x58819B, 0.111, 0.084, 0.296),
    window=glaze('LightGlass', 0x235374, 0.327, 0.094, 0.49),
    back=glaze('HeatedGlass', 0x234662, 0.349, 0.104, 0.473),
    copper=material('HeaterTrace', 0x6E4738, 0.471, 0.301),
    clear=glaze('CrownGlass', 0xA3BCCC, 0.16, 0.117, 0.178),
    flute=glaze('Flint', 0xB6AB95, 0.409, 0.159, 0.422),
    warm=glaze('Filament', 0xFFD89C, 0.34, 0.285, 0.22),
    porcelain=material('EnamelWhite', 0xEEE4CF, 0.249, 0.198),
    satin=material('OchrePiping', 0xD89B37, 0.576),
    suit=material('Herringbone', 0x25272D, 0.759),
    suede=material('GloveBack', 0x583621, 0.532, 0.064),
    leather=material('GauntletLeather', 0x361E17, 0.434, 0.111),
    skin=material('Nappa', 0x1D1D23, 0.385, 0.047),
    thread=material('FrenchSeam', 0x37343A, 0.711),
    slate=material('DarkSilver', 0x625F65, 0.539),
    stone=material('GreyLeather', 0x9C9995, 0.585),
    chalk=material('PearlLeather', 0xDACFC3, 0.533),
    ash=material('FlannelGrey', 0x434850, 0.452),
    stitch=material('GreySeam', 0x9A958F, 0.652),
    web=material('Harness', 0xC50922, 0.65),
    pile=material('CharcoalPile', 0x292832, 0.934),
    dial=material('BlackCard', 0x14131A, 0.65),
    ivory=material('LuminousWhite', 0xF7EEE7, 0.56, 0.047, 0xE2D9CB),
    alert=material('RedScale', 0xED4028, 0.387, 0.03, 0xD62616),
    verm=material('Vermilion', 0xFE552F, 0.337, 0.117, 0xFC481C),
    warning=material('DarkLens', 0x3C2025, 0.413, 0.108),
    crystal=glaze('DialGlass', 0x979FAB, 0.081, 0.122, 0.15),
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
  cabin, sight, trim, origin = inner(body, spec)
  shell(sight, trim, m, spec['height'])
  inside(cabin, trim, m, origin, spec['height'])
  lid(sight, m)
  filler(sight, m)
  wipers(sight, m, spec['height'])
  cover(coach, m)
  tailgate(coach, m, spec['height'])
  lenses(coach, m)
  bumper(coach, m)
  under(coach, m)
  well(trim, m)
  cluster(cabin, m)
  wheel(cabin, m, spec)
  cowling(trim, m, spec['height'])
  switches(trim, m)
  console(trim, m)
  selector(trim, m)
  pedals(trim, m)
  person(cabin, m, spec, origin)
  for k, s in [('L', -1), ('R', 1)]:
    bucket(trim, m, k, s)
    visor(trim, m, s, k, spec['height'])
    belt(trim, m, s, k)
    leaf = carrier(cabin, origin, s, k)
    lamp(coach, m, k, s)
    card(leaf, m, k, s)
    sides(coach, leaf, m, k, s)
    front_window(leaf, m, k, s)
    handles(leaf, m, k, s)
    outside(leaf, m, k, s)
    repeater(coach, m, k, s)
    haunch(coach, trim, m, k, s)
    ledge(coach, m, s, k)
    damper(coach, m, 'F' + k, s, -1.30)
    damper(coach, m, 'R' + k, s, 1.24)
