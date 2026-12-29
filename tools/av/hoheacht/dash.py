"""992 cross-car beam, upper pad, centre stack and recessed outlets (B55, B65)."""

from math import cos, pi, sin

from kit import material, mount
from lettering import printline
from meuspath.form import boxpath, ease, molded, run, seam, xyz

from .cell import pad
from .chrono import barrel


def hood(trim, m):
  def eyebrow(x):
    h = ease(249, 58, abs(x + 348))
    end = ease(549, 672, abs(x))
    return 875 + 39 * h - 8 * end, -398 + 8 * h + 28 * end

  rings = []
  for x in run(-669, 669, 82):
    y, z = eyebrow(x)
    rings.append(
      [
        (x, v, w)
        for v, w in (
          (858, -677),
          (872, -669),
          (876, -634),
          (878, -598),
          (y - 7, -516),
          (y - 3, -469),
          (y, z - 39),
          (y, z - 13),
          (y - 1, z - 6),
          (y - 3, z - 2),
          (y - 8, z),
          (y - 13, z - 1),
          (y - 19, z - 5),
          (y - 22, z - 12),
          (y - 24, z - 66),
          (y - 23, -539),
          (813, -588),
          (809, -676),
        )
      ]
    )
  molded('GlarePad', rings, m['velvet'], trim)
  for n in (0, 1):

    def stitch(x, n=n):
      y, z = eyebrow(x)
      return x, y - 1.6, z - 6.1 - n * 4.26

    seam('GlareSeam' + str(n), [stitch(x) for x in run(-655, 655, 111)], 0.81, m['thread'], trim, 5)
  for s in (-1, 1):
    k = 'Left' if s == -1 else 'Right'
    # Vent banks immediately ahead of the stopwatch and beneath the screen.
    for i in range(6):
      z = -604 + 12 * i
      pad(
        'Defog' + k + str(i),
        s * 133,
        876 + i * 0.53,
        z,
        130,
        3.9,
        7,
        1.87,
        m['deep'],
        trim,
        (0, s * 0.131, 0),
      )
    pad('Demister' + k, s * 538, 875, -582, 142, 12, 26, 5.81, m['deep'], trim, (0, -s * 0.253, 0))
    for i in range(9):
      pad(
        'ScreenFin' + k + str(i),
        s * (482 + 14 * i),
        880,
        -582 + i * 3.65 - 14,
        4,
        3,
        22,
        1.24,
        m['gasket'],
        trim,
        (0, -s * 0.253, 0),
      )
    pad('DashCap' + k, s * 649, 702, -499, 45, 305, 220, 19, m['seat'], trim, (-0.11, s * 0.1, 0))
    pad(
      'TrimStop' + k,
      s * 619,
      775,
      -483,
      110,
      147,
      102,
      17,
      m['velvet'],
      trim,
      (-0.112, -s * 0.258, 0),
    )
    pad('DoorSeal' + k, s * 660, 581, -566, 52, 402, 146, 23, m['liner'], trim, (-0.221, 0, 0))
  pad('ClocksCavity', -348, 786, -575, 460, 157, 87, 31, m['deep'], trim)
  pad('ClockPadding', -348, 710, -475, 443, 29, 99, 13, m['face'], trim, (-0.112, 0, 0))
  pad('GloveCavity', 241, 777, -531, 752, 159, 139, 36, m['face'], trim)
  pad('PassengerInsert', 372, 793, -449, 402, 134, 107, 29, m['velvet'], trim, (-0.159, 0, 0))
  pad('LowerDash', 0, 577, -518, 1294, 238, 225, 45, m['hide'], trim, (-0.151, 0, 0))
  pad('CarbonRail', 0, 704, -412, 1307, 24, 28, 10, m['resin'], trim)
  pad('CarbonTongue', 0, 692, -407, 1291, 5, 16, 2.12, m['alloy'], trim)
  pad('GloveGap', 384, 598, -399, 442, 171, 33, 15, m['deep'], trim, (-0.186, 0, 0))
  pad('GloveBox', 384, 598, -397, 434, 163, 39, 16, m['velvet'], trim, (-0.186, 0, 0))
  pad('Recess', 385, 644, -383, 125, 31, 10, 4.85, m['deep'], trim, (-0.186, 0, 0))
  pad('Latch', 385, 646, -377, 85, 15, 9, 3, m['gun'], trim, (-0.186, 0, 0))
  pad('KeyEye', 351, 646, -373, 7, 7, 3, 1.48, m['cnc'], trim)
  pad('Keyway', 351, 646, -371, 4, 1.64, 0.88, 0.31, m['deep'], trim)


def air(key, anchor, w, h, angles, trim, m):
  mouth = mount('Vent' + key, xyz(anchor), trim)
  mouth.rotation_euler = (angles[0], -angles[2], angles[1])

  def outline(a, b, z):
    return [(x, y, z) for x, y in boxpath(0, 0, w / 2 + a, h / 2 + b, 9)]

  molded(
    'Binnacle' + key,
    [
      outline(11, 10, -106),
      outline(11, 10, -2),
      outline(8, 8, 2),
      outline(4, 5, 2),
      outline(0, 0, -2),
      outline(0, 0, -33),
    ],
    m['gasket'],
    mouth,
  )
  pad('Throat' + key, 0, 0, -28, w + 1, h + 1, 3, 1.4, m['deep'], mouth)
  border = outline(4, 4, 2)
  seam('FrameVent' + key, border + [border[0]], 1.42, m['bell'], mouth)
  for n in range(1, 4):
    y = (n - 2) * h / 4
    pad(key + 'Blade' + str(n), 0, y, -10, w, 4, 18, 1.8, m['lip'], mouth, (0.112, 0, 0))
  divider = w > 140
  if divider:
    pad('StackDivider', 0, 0, -9, 7, h, 21, 3, m['bell'], mouth)
  for i in (-1, 1) if divider else (0,):
    x = w * 0.25 * i
    pad(key + 'Tab' + str(i), x, 0, -2, 23, 7, 17, 2.78, m['gun'], mouth)
    pad(key + 'Stripe' + str(i), x, 0, 6, 18, 1.8, 2, 0.61, m['alloy'], mouth)


def stack(trim, m):
  air('Middle', (0, 581, -371), 208, 57, (-0.138, 0, 0), trim, m)
  for s, k in ((-1, 'Driver'), (1, 'Side')):
    air(k, (s * 608, 782, -389), 78, 103, (-0.12, -s * 0.297, -s * 0.095), trim, m)
  # Motorway screen off, with only two engraved legends on the lower edge.
  screen = mount('ScreenBase', xyz((16, 786, -412)), trim)
  screen.rotation_euler.x = -0.146
  pad('ScreenBody', 0, 0, -28, 302, 138, 62, 14, m['lip'], screen)
  pad('ScreenGloss', 0, 0, 2, 290, 134, 7, 3.42, m['piano'], screen)
  pad('ScreenFilm', -2, 0, 6, 252, 103, 1, 0.46, m['darkglass'], screen)
  for k, x in enumerate((-136, 135)):
    pad('PowerDot' + str(k), x, -43, 6, 4.2, 1.6, 1.45, 0.47, m['cnc'], screen)
  bank = mount('SwitchBank', xyz((0, 654, -388)), trim)
  bank.rotation_euler.x = -0.219
  pad('Gallery', 0, 0, -20, 239, 45, 58, 19, m['deep'], bank)
  for n in range(5):
    x = (n - 2) * 43
    pad('Toggle' + str(n), x, 0, 12, 34, 19, 24, 5, m['gun'], bank, (0.172, 0, 0))
    pad('Tip' + str(n), x, 3, 22, 32, 5, 8, 2.05, m['cnc'], bank, (0.172, 0, 0))
    if n == 2:
      seam(
        'Hazards',
        [(0, 4, 24.5), (-6, -5, 24.5), (6, -5, 24.5), (0, 4, 24.5)],
        1.04,
        m['belt'],
        bank,
      )
    else:
      pad('Notch' + str(n), x, -3, 24, 8, 1.8, 2, 0.67, m['dull'], bank)
  lights = mount('HeadSwitch', xyz((-565, 637, -401)), trim)
  barrel('Rotary', 0, 0, [(-45, 1), (-45, 38), (12, 38), (18, 34), (19, 2)], m['gun'], lights)
  barrel(
    'LampSelector', 0, 0, [(17, 0.3), (17, 24), (26, 24), (28, 21), (28, 0.3)], m['lip'], lights
  )
  pad('LampKnob', 0, 0, 34, 13, 43, 15, 5, m['face'], lights, (0, 0, 0.74))
  pad('MarkerWhite', -11, 12, 42, 3, 6, 1.6, 0.46, m['dull'], lights, (0, 0, 0.74))
  for i in range(6):
    t = pi * i * 0.19
    pad(
      'ModeStop' + str(i), 31 * cos(t), 31 * sin(t), 19.1, 3.71, 2.62, 1.33, 0.61, m['dull'], lights
    )
  ignition = mount('Ignition', xyz((-207, 652, -411)), trim)
  barrel(
    'PushStart', 0, 0, [(-28, 0.2), (-28, 27), (12, 26), (15, 19), (15, 0.2)], m['bell'], ignition
  )
  pad('IgnitionToggle', 0, 0, 22, 34, 13, 21, 6, m['deep'], ignition, (0, 0, -0.712))
  printline('IgnitionText', 'START', 0, 14, 16, 3, m['cnc'], ignition)


def dash(trim, m):
  m.update(
    piano=material('Piano', 0x111116, 0.159, 0.31),
    darkglass=material('TintedFilm', 0x19191F, 0.136, 0.445),
  )
  hood(trim, m)
  stack(trim, m)
