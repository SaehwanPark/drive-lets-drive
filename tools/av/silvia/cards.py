"""Long front pads, inside pulls, rocker switches and the fixed side panels."""

from kit import block, lathe, rail
from profiles import closed, oval, samples

from .press import line


def build(room, doors, m):
  for a, s in [('L', -1), ('R', 1)]:
    parent = doors[a]

    def pad(key, x, z0, z1, offset, h, depth, mat, door=parent, side=s, letter=a):
      rows = []
      for z, w in [
        (z0, 0.66),
        (z0 + 0.024, 0.894),
        (z0 + 0.082, 1),
        (z1 - 0.071, 0.991),
        (z1 - 0.025, 0.932),
        (z1, 0.703),
      ]:
        y = line(z)[0] + offset
        rows.append([(side * (x + u * depth * w), y + v * h * w, z) for u, v in oval(32, 0.544)])
      closed(key + letter, rows, m[mat], door)

    pad('Panel', 0.795, -0.751, 0.576, -0.306, 0.301, 0.061, 'grain')
    pad('ClothPad', 0.748, -0.622, 0.471, -0.221, 0.126, 0.041, 'side')
    pad('ElbowRest', 0.703, -0.579, 0.391, -0.348, 0.049, 0.065, 'hide')
    pad('Bin', 0.765, -0.634, 0.155, -0.492, 0.083, 0.036, 'seal')
    rail(
      'Pocket' + a,
      [(s * 0.71, 0.405 + 0.018 * t, t) for t in samples(-0.538, 0.135, 19)],
      0.014,
      m['grain'],
      parent,
    )
    rail(
      'PinStitch' + a,
      [(s * 0.689, 0.561 + 0.058 * t, t) for t in samples(-0.518, 0.339, 20)],
      0.0017,
      m['thread'],
      parent,
      steps=6,
    )
    block(
      'LatchPocket' + a,
      (s * 0.723, 0.736, -0.274),
      (0.043, 0.076, 0.162),
      m['gasket'],
      parent,
      0.02,
    )
    rail(
      'InsidePull' + a,
      [
        (s * x, 0.731, z)
        for x, z in [(0.71, -0.32), (0.697, -0.309), (0.686, -0.28), (0.691, -0.218)]
      ],
      0.01,
      m['ash'],
      parent,
    )
    block(
      'LockFlag' + a, (s * 0.697, 0.755, -0.315), (0.008, 0.009, 0.022), m['needle'], parent, 0.003
    )
    block(
      'SwitchBed' + a, (s * 0.682, 0.567, -0.249), (0.07, 0.027, 0.206), m['gloss'], parent, 0.009
    )
    for i in range(2 if s < 0 else 1):
      block(
        f'Rocker{a}{i}',
        (s * (0.664 + 0.029 * i), 0.582, -0.207),
        (0.023, 0.018, 0.05),
        m['trim'],
        parent,
        0.004,
        (-0.086, 0, 0),
      )
    if s < 0:
      block(
        'MirrorRocker', (-0.684, 0.582, -0.307), (0.04, 0.021, 0.039), m['grain'], parent, 0.009
      )
      for i in [-1, 1]:
        block(
          'WindowIsolate' + str(i),
          (-0.679 + 0.013 * i, 0.583, -0.263),
          (0.021, 0.016, 0.022),
          m['trim'],
          parent,
          0.004,
        )
    lathe(
      'KickCone' + a,
      [
        (s * d, r)
        for d, r in [
          (-0.01, 0.001),
          (-0.008, 0.089),
          (0.003, 0.093),
          (0.006, 0.073),
          (0.003, 0.001),
        ]
      ],
      m['gasket'],
      parent,
      center=(s * 0.733, 0.414, -0.563),
      steps=38,
    )
    # The belt rail bridges the wheelhouse above the full bump envelope.
    pad('RearPanel', 0.738, 0.585, 1.391, -0.105, 0.104, 0.074, 'grain', room)
    pad('PostBase', 0.738, 0.585, 0.943, -0.369, 0.267, 0.072, 'grain', room)
    pad('RearPad', 0.668, 0.592, 1.072, -0.211, 0.113, 0.036, 'cloth', room)
    rail(
      'RoofGrip' + a,
      [
        (s * 0.59, 1.187, -0.034),
        (s * 0.562, 1.186, -0.019),
        (s * 0.562, 1.19, 0.129),
        (s * 0.596, 1.197, 0.161),
      ],
      0.009,
      m['side'],
      room,
    )
    block(
      'Visor' + a,
      (s * 0.343, 1.237, -0.058),
      (0.346, 0.017, 0.11),
      m['grain'],
      room,
      0.008,
      (0.197, 0, 0),
    )
    block(
      'VisorSlip' + a,
      (s * 0.344, 1.228, -0.056),
      (0.166, 0.004, 0.067),
      m['side'],
      room,
      0.0018,
      (0.197, 0, 0),
    )
  block('Dome', (0, 1.255, -0.061), (0.217, 0.048, 0.131), m['grain'], room, 0.019)
  block('DomeLight', (0, 1.229, -0.052), (0.087, 0.011, 0.056), m['face'], room, 0.005)
  for i in [-1, 1]:
    block(
      'DomeKey' + str(i), (0.064 * i, 1.227, -0.053), (0.023, 0.009, 0.037), m['trim'], room, 0.004
    )
