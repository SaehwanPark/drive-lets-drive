"""A real hole in the pressing and two rising rectangular lamps.

The lower face is modelled upright in its lit position. A counter-rotated
carrier puts the glass and the reflector back under the flush covers.
"""

from math import cos, sin

from kit import block, material, mount, rail, sheet

from .flanks import cant, shoulder
from .sections import SIDES, curve, loop, outline, smoke, softened, steps

BEAK = -1.984
HINGE = -1.641
OPEN = 0.669


def skin(x, z):
  height = cant(z)
  end = shoulder(z) - 0.009
  u = abs(x) / end
  tool = curve((u - 0.59) / 0.057) * (1 - curve((u - 0.653) / 0.096))
  return height + 0.028 * (1 - u * u) + 0.0045 * tool + 0.008 * curve((z + 1.66) / 0.9) * (1 - u)


def bonnet(m, fixed):
  top = mount('Bonnet', parent=fixed)

  def press(name, a, b, x0, x1):
    rows = []
    for i in steps(32):
      line = []
      for q in steps(31, x0, x1):
        z = a + (b - a) * i
        x = (
          q
          if abs(q) <= 0.692
          else (1 if q > 0 else -1) * (0.692 + (abs(q) - 0.692) * (shoulder(z) - 0.701) / 0.308)
        )
        line.append((x, skin(x, z), z))
      rows.append(line)
    sheet(name, rows, m['coat'], top, flip=True)

  press('Hood', HINGE + 0.003, -0.769, -0.692, 0.692)
  press('Bridge', BEAK, HINGE + 0.003, -0.381, 0.381)
  for s, side in SIDES:
    line = []
    for z in steps(69, BEAK, -0.755):
      edge = shoulder(z) - 0.009
      line.append([(s * x, skin(x, z), z) for x in steps(6, 0.692, edge)])
    sheet('Welt' + side, line, m['coat'], top, flip=s > 0)
    rail(
      'ShutHood' + side,
      [(s * 0.691, skin(0.691, z), z) for z in steps(44, BEAK, -0.779)],
      0.0027,
      m['gasket'],
      top,
    )
    block(
      'Box' + side,
      (s * 0.536, 0.51, -1.794),
      (0.327, 0.097, 0.477),
      m['cove'],
      top,
      0.013,
    )
    for k, x in enumerate((0.383, 0.689)):
      sheet(
        'Recess' + str(k) + side,
        [[(s * x, y, z) for z in steps(6, BEAK, HINGE)] for y in (0.521, 0.646)],
        m['cove'],
        top,
        flip=(k == 1) != (s == 1),
      )
    rail(
      'InnerLip' + side,
      [(s * 0.381, skin(0.381, z), z) for z in steps(20, BEAK, HINGE)],
      0.003,
      m['gasket'],
      top,
    )
    rail(
      'HingeLine' + side,
      [(s * x, skin(x, HINGE), HINGE) for x in steps(18, 0.379, 0.691)],
      0.0034,
      m['gasket'],
      top,
    )
  sheet(
    'Slam',
    [
      [(x, skin(x, BEAK) - gap, BEAK + corner) for x in steps(35, -0.381, 0.381)]
      for gap, corner in [(0, 0), (0.006, -0.003), (0.014, 0.001)]
    ],
    m['coat'],
    top,
  )
  # A broad black plenum runs under the wipers from edge to edge.
  sheet(
    'AirTray',
    [
      [(x, skin(x, z) - 0.003, z) for x in steps(41, -0.742, 0.742)]
      for z in (-0.865, -0.778, -0.739)
    ],
    m['belt'],
    top,
    flip=True,
  )
  for i, x in enumerate(steps(48, -0.68, 0.68)):
    block(
      'VentSlot' + str(i),
      (x, skin(x, -0.84) + 0.001, -0.84),
      (0.009, 0.003, 0.035),
      m['cover'],
      top,
      0.0014,
      (-0.118, 0, 0),
    )
  for i, x in enumerate((-0.364, 0.364)):
    block(
      'Washer' + str(i),
      (x, skin(x, -1.022) + 0.003, -1.022),
      (0.028, 0.012, 0.023),
      m['belt'],
      top,
      0.004,
    )
  m['rib'] = material('Lens rib', 0xDEDAC4, 0.164, 0.36)
  m['optic'] = smoke('Old glass', 0xD5D9CC, 0.334, 0.138, 0.096)
  for s, side in SIDES:
    pop(s, side, m, fixed)


def pop(s, tag, m, fixed):
  axis = (s * 0.536, 0.722, HINGE)
  lift = mount('Lift_' + tag, axis, fixed)
  lift['openRadians'] = OPEN
  rows = []
  for z in steps(16, BEAK + 0.002, HINGE - 0.003):
    rows.append([(s * (x - 0.536), skin(x, z) - 0.722, z - HINGE) for x in steps(18, 0.384, 0.688)])
  sheet('Lid' + tag, rows, m['coat'], lift, flip=s > 0)
  leading = [(x, y - 0.001, z) for x, y, z in rows[0]]
  fold = [(x, y - 0.014, z + 0.004) for x, y, z in leading]
  sheet('LowerEdge' + tag, [leading, fold], m['coat'], lift, flip=s < 0)
  sheet(
    'Wrapped' + tag,
    [fold, [(x, y - 0.013, z) for x, y, z in rows[-1]]],
    m['belt'],
    lift,
    flip=s < 0,
  )
  for j, idx in enumerate((0, -1)):
    outer = [row[idx] for row in rows]
    down = [(x, y - 0.012, z) for x, y, z in outer]
    sheet(
      'Rolled' + str(j) + tag,
      [outer, down],
      m['coat'],
      lift,
      flip=(s < 0) == (j == 1),
    )
    x = outer[0][0]
    outline(
      'Cheek' + tag + str(j),
      [
        (x, y, z)
        for y, z in [
          (-0.029, -0.012),
          (-0.080, -0.31),
          (-0.095, -0.306),
          (-0.204, -0.211),
          (-0.217, -0.096),
          (-0.101, -0.011),
        ]
      ],
      (-x * 0.048, 0, 0),
      m['cover'],
      lift,
      0.0023,
    )
  # A local X rotation is also a rotation about Blender X.
  y, z = 0.759 - axis[1], -1.928 - axis[2]
  frame = mount(
    'Sealed' + tag,
    (0, y * cos(OPEN) + z * sin(OPEN), -y * sin(OPEN) + z * cos(OPEN)),
    lift,
  )
  frame.rotation_euler[0] = -OPEN
  # The rear corner of a cuboid would pierce the flush lid as it
  # parks. Follow the tilted return back into the well instead.
  outline(
    'BoxFrame' + tag,
    [
      (-0.146, y, z)
      for y, z in [
        (-0.09, -0.01),
        (0.081, -0.01),
        (0.08, 0.011),
        (-0.01, 0.127),
        (-0.083, 0.12),
      ]
    ],
    (0.292, 0, 0),
    m['belt'],
    frame,
    0.006,
  )
  block(
    'EyebrowSeal' + tag,
    (0, 0.079, -0.014),
    (0.296, 0.009, 0.017),
    m['gasket'],
    frame,
    0.004,
  )
  block(
    'Nickel' + tag,
    (0, 0.001, -0.012),
    (0.235, 0.149, 0.021),
    m['reveal'],
    frame,
    0.009,
  )
  block(
    'Foil' + tag,
    (0, 0.001, -0.019),
    (0.226, 0.139, 0.017),
    m['reflector'],
    frame,
    0.0079,
  )
  lamp = block(
    'Head_' + tag,
    (0, 0.001, -0.026),
    (0.202, 0.117, 0.014),
    m['head'],
    frame,
    0.006,
  )
  lamp['size'] = 'rectangular'
  for i, x in enumerate(steps(21, -0.099, 0.099)):
    block(
      'Flute' + tag + str(i),
      (x, 0.001, -0.034),
      (0.0021, 0.112, 0.0025),
      m['rib'],
      frame,
      0.0009,
    )
  for i, h in enumerate((-0.037, -0.025, 0.029)):
    block(
      'Cross' + tag + str(i),
      (0, h, -0.035),
      (0.20, 0.0024, 0.0034),
      m['lens'],
      frame,
      0.0009,
    )
  block(
    'SealedBeam' + tag,
    (0, 0.001, -0.039),
    (0.222, 0.136, 0.016),
    m['optic'],
    frame,
    0.007,
  )
  for k, x in enumerate((-0.13, 0.13)):
    block(
      'Adjust' + tag + str(k),
      (x, -0.063, -0.012),
      (0.013, 0.013, 0.007),
      m['trim'],
      frame,
      0.003,
    )
  loop(
    'LampGum' + tag,
    [
      (x, y, -0.019)
      for x, y in softened(
        [(-0.121, -0.077), (0.121, -0.077), (0.121, 0.077), (-0.121, 0.077)],
        0.013,
      )
    ],
    0.0033,
    m['gasket'],
    frame,
  )
