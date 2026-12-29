"""Swept US projector with C-shaped light guide and a separate side marker."""

from kit import lathe, mount, rail, sheet
from profiles import mix, samples, smooth, stations

# Arc parameter, X, Z of cover, lower edge, upper edge.
path = stations(
  [
    (0, 0.479, -2.159, 0.615, 0.628),
    (0.047, 0.494, -2.157, 0.611, 0.69),
    (0.128, 0.531, -2.153, 0.609, 0.737),
    (0.24, 0.582, -2.142, 0.608, 0.749),
    (0.32, 0.617, -2.132, 0.598, 0.758),
    (0.5, 0.688, -2.105, 0.609, 0.777),
    (0.664, 0.755, -2.057, 0.631, 0.797),
    (0.79, 0.802, -1.994, 0.661, 0.803),
    (0.87, 0.832, -1.931, 0.703, 0.813),
    (0.967, 0.855, -1.855, 0.752, 0.821),
    (1, 0.857, -1.829, 0.794, 0.818),
  ]
)


def optic(s, u, v, d=0):
  x, z, low, high = path(u)
  t = smooth((u - 0.74) / 0.22)
  return (
    s * (x - d * (t + 0.14)),
    mix(low, high, v),
    z + d * (1 - 0.53 * t) + 0.014 * (v - 0.55) ** 2,
  )


def pair(p, m):
  for s, key in ((-1, 'L'), (1, 'R')):

    def strip(name, u0, u1, v0, v1, d, matter, steps=42, s=s, key=key):
      sheet(
        name + key,
        [[optic(s, u, v, d) for u in samples(u0, u1, steps)] for v in samples(v0, v1, 7)],
        m[matter],
        p,
        flip=s > 0,
      )

    strip('Pocket', 0, 1, 0, 1, 0.019, 'gloss')
    strip('Prism', 0, 1, 0, 1, -0.003, 'clear')
    us = samples(0, 1, 45)
    ring = (
      [(u, 0) for u in us]
      + [(1, v) for v in samples(0, 1, 6)[1:]]
      + [(u, 1) for u in us[-2::-1]]
      + [(0, v) for v in samples(1, 0, 6)[1:-1]]
    )
    sheet(
      'LampReturn' + key,
      [[optic(s, u, v, d) for u, v in ring] for d in (-0.001, 0.007, 0.038, 0.078)],
      m['black'],
      p,
      wrap=True,
      flip=s < 0,
    )
    rail('SealLight' + key, [optic(s, u, v) for u, v in ring + [ring[0]]], 0.0041, m['seal'], p)
    strip('SideGlow', 0.814, 0.954, 0.202, 0.798, 0.008, 'gold', 13)
    strip('Reflector', 0.805, 0.96, 0.179, 0.813, 0.005, 'orange', 13)
    # Inner signal chamber and the row of chrome reflector facets.
    for j, y in enumerate((0.198, 0.316, 0.423)):
      rail(
        'Flute' + str(j) + key,
        [optic(s, u, y, 0.011) for u in samples(0.073, 0.332, 10)],
        0.0024,
        m['edge'],
        p,
        steps=7,
      )
    at = optic(s, 0.224, 0.478, 0.015)
    node = mount('Signal_F' + key, at, p)
    lathe(
      'Blink' + key,
      [(-0.004, 0.008), (-0.003, 0.011), (0.003, 0.012), (0.009, 0.002), (-0.005, 0.001)],
      m['signal'],
      node,
      axis=2,
      steps=18,
    )
    strip('TintedSignal', 0.06, 0.339, 0.128, 0.63, 0.002, 'frosted', 19)
    arc = [
      (0.408, 0.142),
      (0.498, 0.111),
      (0.619, 0.125),
      (0.712, 0.168),
      (0.735, 0.252),
      (0.741, 0.693),
      (0.725, 0.806),
      (0.688, 0.834),
      (0.551, 0.843),
      (0.356, 0.825),
      (0.165, 0.751),
    ]
    rail('GuideSeat' + key, [optic(s, u, v, 0.013) for u, v in arc], 0.0081, m['foil'], p)
    rail('Guide' + key, [optic(s, u, v, 0.006) for u, v in arc], 0.0056, m['head'], p)
    # Axis stays forward on the optical centre. Follow the sweep with a
    # tapered carrier and an independent convex projector.
    centre = (s * 0.684, 0.69, -2.094)
    head = mount('Head_' + key, centre, p)
    head.rotation_euler.z = -s * 0.401
    lathe(
      'Iris' + key,
      [
        (-0.009, 0.044),
        (-0.002, 0.052),
        (0.033, 0.054),
        (0.046, 0.049),
        (0.055, 0.024),
        (0.025, 0.018),
        (-0.004, 0.036),
      ],
      m['trim'],
      head,
      axis=2,
      steps=48,
    )
    lathe(
      'Silver' + key,
      [(-0.011, 0.041), (-0.008, 0.044), (-0.006, 0.04), (-0.005, 0.036), (-0.012, 0.038)],
      m['foil'],
      head,
      axis=2,
      steps=52,
    )
    lathe(
      'Bulb' + key,
      [
        (-0.008, 0.013),
        (-0.003, 0.027),
        (0.005, 0.034),
        (0.019, 0.023),
        (0.007, 0.001),
        (-0.01, 0.001),
      ],
      m['head'],
      head,
      axis=2,
      steps=48,
    )
    lathe(
      'Projector' + key,
      [
        (-0.016, 0.003),
        (-0.015, 0.014),
        (-0.012, 0.026),
        (-0.009, 0.035),
        (0.01, 0.037),
        (0.012, 0.03),
        (0.009, 0.001),
      ],
      m['frosted'],
      head,
      axis=2,
      steps=48,
    )
    for i in range(7):
      rail(
        'Reed' + str(i) + key,
        [optic(s, 0.818 + 0.02 * i, v, 0.003) for v in (0.212, 0.466, 0.818)],
        0.0015,
        m['orange'],
        p,
        steps=6,
      )
