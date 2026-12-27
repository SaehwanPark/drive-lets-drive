"""Early car. The lamp openings and folded rail belong to the chassis."""

from kit import block, rail, lathe, sheet, mount
from surface import steps


def build(p, m, device):
  def b(n, x, y, z, w, h, d, mat='coat', r=0.006, angles=(0, 0, 0)):
    return block(n, (x, y, z), (w, h, d), m[mat], p, min(r, w * 0.43, h * 0.43, d * 0.43), angles)

  # Recessed centre channel and the two protruding bumper sections.
  b('Apron', 0, 0.262, -1.84, 1.503, 0.202, 0.38, 'coat', 0.027)
  b('Chin', 0, 0.181, -1.86, 1.548, 0.061, 0.433, 'seal', 0.019)
  b('Strike', 0, 0.389, -1.898, 1.578, 0.09, 0.409, 'trim', 0.027)
  b('Pinstripe', 0, 0.398, -2.101, 1.499, 0.014, 0.003, 'coat')
  b('Core', 0, 0.47, -2.044, 1.478, 0.171, 0.036, 'gasket')
  b('RubberEdge', 0, 0.534, -2.068, 1.513, 0.018, 0.042, 'seal')
  b('GrilleTop', 0, 0.552, -2.031, 1.532, 0.025, 0.111, 'coat')
  b('LowerMouth', 0, 0.277, -2.026, 1.237, 0.113, 0.037, 'gasket')
  b('BadgeMount', 0, 0.302, -2.06, 0.337, 0.182, 0.038, 'dark')
  b('FrontPlate', 0, 0.302, -2.08, 0.323, 0.159, 0.009, 'disc')
  for j in range(-5, 6):
    b('CoolRib' + str(j), 0.072 * j, 0.474, -2.067, 0.008, 0.081, 0.012, 'trim')
  for i in [-1, 0, 1]:
    b('Radiator' + str(i), 0, 0.474 + 0.026 * i, -2.067, 0.831, 0.006, 0.011, 'trim')
    b('Cutaway' + str(i), 0, 0.279 + 0.035 * i, -2.049, 1.179, 0.008, 0.014, 'trim')
  b('Shut', 0, 0.591, -2.017, 0.773, 0.054, 0.034, 'seal')
  b('Snout', 0, 0.613, -1.939, 0.763, 0.024, 0.207, 'coat', 0.009, (-0.133, 0, 0))
  for j in range(3):
    b('Return' + str(j), 0, 0.583 + j * 0.009, -2.034, 0.676, 0.003, 0.006, 'trim')
  sheet(
    'CentreBonnet',
    [
      [(u * 0.386, 0.688 - 0.009 * u * u + 0.157 * (z + 1.628), z) for u in steps(20, 1, -1)]
      for z in steps(18, -2.043, -1.628)
    ],
    m['coat'],
    p,
  )
  # Short steplip above the horizontal tail panel, no high-mounted stop.
  b('Trunk', 0, 0.642, 1.888, 1.497, 0.393, 0.313, 'coat', 0.037)
  b('RearSill', 0, 0.312, 1.91, 1.472, 0.218, 0.259, 'coat', 0.061)
  b('RubStrip', 0, 0.422, 1.9, 1.558, 0.154, 0.405, 'trim', 0.034)
  b('LowerLip', 0, 0.355, 2.004, 1.502, 0.043, 0.154, 'seal', 0.015)
  b('Cutline', 0, 0.446, 2.097, 1.503, 0.016, 0.009, 'coat')
  b('Frame', 0, 0.636, 2.032, 1.5, 0.241, 0.092, 'gasket', 0.017)
  b('Script', 0, 0.794, 2.037, 1.439, 0.098, 0.039, 'coat')
  b('Lock', 0, 0.763, 2.061, 0.017, 0.017, 0.018, 'dark')
  b('LowerSeam', 0, 0.743, 2.075, 1.437, 0.005, 0.007, 'seal')
  b('Registration', 0, 0.604, 2.071, 0.334, 0.164, 0.024, 'disc')
  b('Grip', 0, 0.704, 2.082, 0.132, 0.016, 0.018, 'trim')
  b('WiperHub', -0.048, 0.91, 1.82, 0.066, 0.035, 0.061, 'seal')
  rail(
    'WiperArm', [(-0.051, 0.918, 1.814), (0.183, 0.944, 1.733), (0.38, 0.99, 1.611)], 0.009, m['trim'], p
  )
  rail(
    'BladeRear',
    [(0.148, 0.951, 1.716), (0.396, 0.985, 1.632), (0.612, 1.025, 1.529)],
    0.009,
    m['gasket'],
    p,
  )
  for j in range(3):
    b('SlotRear' + str(j), -0.039, 0.317 + j * 0.019, 2.043, 0.687, 0.005, 0.009, 'seal')
  for n, mat in enumerate(['dark', 'gasket']):
    lathe(
      'Pipe' + str(n),
      [(-0.126, 0.03), (-0.126, 0.036), (0.11, 0.039), (0.117, 0.035), (0.114, 0.029), (-0.108, 0.03)]
      if n == 0
      else [(-0.063, 0.001), (-0.061, 0.032), (0.078, 0.032), (0.078, 0.001)],
      m[mat],
      p,
      axis=2,
      center=(-0.512, 0.204, 1.984),
      steps=48,
    )
  for s, t in [(-1, 'L'), (1, 'R')]:
    b('Quarter' + t, s * 0.738, 0.519, -1.802, 0.105, 0.141, 0.438, 'seal', 0.026)
    b('Cheek' + t, s * 0.741, 0.587, -1.817, 0.082, 0.093, 0.398, 'coat', 0.016, (-0.141, 0, 0))
    b('Marker' + t, s * 0.736, 0.587, -1.971, 0.078, 0.045, 0.12, 'signal')
    b('Signal_F' + t, s * 0.555, 0.481, -2.065, 0.224, 0.078, 0.035, 'signal')
    b('Glass_F' + t, s * 0.694, 0.481, -2.062, 0.064, 0.079, 0.034, 'reverse')
    b('SideApron' + t, s * 0.713, 0.282, -1.875, 0.109, 0.121, 0.341, 'coat', 0.019)
    for i in range(9):
      b('FrontRib' + t + str(i), s * (0.465 + i * 0.022), 0.48, -2.083, 0.003, 0.06, 0.004, 'pin')
    b('BootSide' + t, s * 0.734, 0.697, 1.89, 0.046, 0.318, 0.27, 'coat', 0.016)
    b('RearWrap' + t, s * 0.75, 0.633, 1.989, 0.046, 0.164, 0.141, 'lacquer', 0.012, (0, s * 0.204, 0))
    b('RedBand' + t, s * 0.39, 0.712, 2.076, 0.706, 0.047, 0.021, 'lacquer')
    b('RedLine' + t, s * 0.39, 0.714, 2.086, 0.696, 0.016, 0.007, 'run')
    b('Brake_' + t, s * 0.483, 0.615, 2.076, 0.336, 0.109, 0.028, 'stop', 0.009)
    b('Signal_R' + t, s * 0.695, 0.616, 2.065, 0.079, 0.116, 0.035, 'signal', 0.009)
    b('BackUp' + t, s * 0.267, 0.615, 2.078, 0.079, 0.103, 0.024, 'reverse')
    for j in [-1, 0, 1]:
      b('Fillet' + t + str(j), s * 0.487, 0.614 + j * 0.025, 2.091, 0.32, 0.003, 0.003, 'lacquer')
    rail(
      'HatchShut' + t,
      [(s * 0.674, 0.817, 2.024), (s * 0.666, 0.785, 2.059), (s * 0.66, 0.744, 2.079)],
      0.003,
      m['seal'],
      p,
    )
    # Thin walls enclose the swept volume all the way down into the bumper.
    for side in (-1, 1):
      b(
        'Fin' + t + str(side),
        s * 0.54 + side * 0.154,
        0.534,
        -1.829,
        0.006,
        0.211,
        0.39,
        'liner',
        0.002,
        (-0.144, 0, 0),
      )
      b(
        'WingTop' + t + str(side),
        s * 0.54 + side * 0.154,
        0.652,
        -1.826,
        0.014,
        0.012,
        0.394,
        'coat',
        0.004,
        (-0.152, 0, 0),
      )
    b('Well' + t, s * 0.54, 0.391, -1.833, 0.322, 0.044, 0.393, 'liner')
    if device:
      pivot = mount('Lift_' + t, (s * 0.54, 0.684, -1.64), p)
      pivot['openRadians'] = 0.586
      device(pivot, m, t)
    else:
      b('Head_' + t, s * 0.54, 0.536, -1.906, 0.237, 0.107, 0.055, 'head')
      b('Lid' + t, s * 0.54, 0.646, -1.829, 0.291, 0.016, 0.365, 'coat', 0.007, (-0.153, 0, 0))
  sheet(
    'WingLip',
    [
      [
        (u * 0.699, 0.879 - 0.016 * u**4 + 0.022 * t - 0.048 * t * t, 1.825 + 0.154 * t - 0.034 * u**4)
        for u in steps(34, 1, -1)
      ]
      for t in steps(12)
    ],
    m['seal'],
    p,
  )
