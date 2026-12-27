"""Front pressure path study. Build the radiator and vents first."""

from math import exp
from kit import block, lathe, rail, sheet
from surface import curve, steps, well, arc


def build(p, m, revised=False):
  def box(n, v, d, c='coat', r=0.012, a=0):
    block(n, v, d, m[c], p, r, (a, 0, 0))

  box('Beam', (0, 0.590, -1.963), (1.694, 0.295, 0.38), 'coat', 0.081)
  box('Core', (0, 0.328, -2.024), (0.803, 0.286, 0.083), 'gasket')
  for j in range(13):
    box('Tube' + str(j), (0, 0.206 + j * 0.019, -2.069), (0.782, 0.008, 0.008), 'trim', 0.002)
  box('Cap', (0, 0.487, -2.079), (1.47, 0.060, 0.183), 'coat', 0.028)
  box('Lip', (0, 0.161, -1.973), (1.719, 0.113, 0.404), 'coat', 0.047)
  box('Grille', (0, 0.609, -2.15), (0.781, 0.126, 0.026), 'gasket', 0.012)
  box('Register', (-0.505, 0.329, -2.091), (0.335, 0.253, 0.135), 'coat', 0.018)
  box('Plate', (-0.505, 0.332, -2.163), (0.327, 0.16, 0.009), 'disc', 0.004)
  box('Air', (0.522, 0.332, -2.019), (0.27, 0.247, 0.062), 'gasket')
  box('Guard', (0.419, 0.329, -2.093), (0.06, 0.257, 0.127), 'coat', 0.018, 0.13)
  if not revised:
    box('Rear', (0, 0.517, 1.936), (1.683, 0.754, 0.478), 'coat', 0.075)
  if not revised:
    box('Wing', (0, 1.105, 1.988), (1.494, 0.052, 0.259), 'coat', 0.018)
  if not revised:
    box('Bridge', (0, 0.931, 1.965), (1.331, 0.039, 0.189), 'coat', 0.014)
  if not revised:
    box('StopBar', (0, 0.952, 2.057), (0.478, 0.023, 0.012), 'stop', 0.004)
  if not revised:
    box('Registration', (0, 0.675, 2.173), (0.33, 0.16, 0.004), 'disc', 0.001)
  ax = (-1.255, 1.255)
  hood = curve(
    [
      (-2.096, 0.724),
      (-1.31, 0.797),
      (-0.958, 0.861),
      (-0.312, 1.325),
      (-0.127, 1.391),
      (0.381, 1.415),
      (0.777, 1.371),
      (1.547, 0.927),
      (2.091, 0.869),
    ]
  )

  def belt(z):
    return min(0.812 + 0.032 * z, hood(z)[0] - 0.02)

  def width(y, z):
    thigh = max(exp(-(((z - u) / 0.54) ** 4)) for u in ax)
    return 0.83 + 0.055 * thigh - 0.3 * max(0, y - belt(z)) - 0.056 * max(0, (abs(z) - 1.801) / 0.31)

  for s, t in [(-1, 'L'), (1, 'R')]:
    box('Bumper' + t, (s * 0.753, 0.324, -1.933), (0.245, 0.387, 0.392), 'coat', 0.075)
    lathe(
      'Ring' + t,
      [(-0.018, 0.106), (-0.016, 0.082), (0.052, 0.067), (0.054, 0.103)],
      m['foil'],
      p,
      axis=2,
      center=(s * 0.726, 0.333, -2.116),
    )
    box('Fog' + t, (s * 0.726, 0.333, -2.128), (0.144, 0.145, 0.021), 'lens', 0.01)
    box('Head_' + t, (s * 0.555, 0.602, -2.141), (0.329, 0.138, 0.044), 'head', 0.018)
    box('Signal_F' + t, (s * 0.757, 0.610, -2.103), (0.108, 0.131, 0.073), 'signal', 0.025)
    if not revised:
      box('Brake_' + t, (s * 0.662, 0.679, 2.125), (0.354, 0.131, 0.084), 'stop', 0.028)
    if not revised:
      box('Signal_R' + t, (s * 0.661, 0.807, 2.119), (0.287, 0.104, 0.079), 'signal', 0.025)
    if not revised:
      box('Fin' + t, (s * 0.721, 1.013, 1.996), (0.041, 0.261, 0.253), 'coat', 0.016, -0.26)
    box('HoodVent' + t, (s * 0.172, 0.815, -1.406), (0.277, 0.018, 0.319), 'gasket', 0.008, -0.107)

    def point(y, z):
      return (s * width(y, z), y, z)

    sheet(
      'Side' + t,
      [
        [point(y, z) for y in steps(7, well(z, ax, 0.382, 0.153, 0.31715), belt(z))]
        for z in steps(279, -2.052, 2.055)
      ],
      m['coat'],
      p,
      flip=s < 0,
    )
    for i, z in enumerate(ax):
      arc(z, s, 0.382, 0.31715, width, m['liner'], p, t + str(i))
    for i, (a, b, mat) in enumerate(
      [
        (-2.052, -0.888, 'coat'),
        (-0.888, 0.275, 'glass'),
        (0.275, 0.345, 'seal'),
        (0.345, 1.319, 'glass'),
        (1.319, 2.055, 'coat'),
      ]
    ):
      sheet(
        'Upper' + t + str(i),
        [[point(y, z) for y in steps(4, belt(z), hood(z)[0] - 0.014)] for z in steps(44, a, b)],
        m[mat],
        p,
        flip=s < 0,
      )
    rail('Shoulder' + t, [point(belt(z), z) for z in steps(45, -0.887, 1.331)], 0.014, m['seal'], p)
    for i, z in enumerate([-0.799, 0.256, 1.073]):
      rail(
        'Cut' + str(i) + t,
        [point(y, z) for y in steps(19, well(z, ax, 0.384, 0.163, 0.31715), belt(z))],
        0.003,
        m['seal'],
        p,
      )
  for i, (a, b, mat) in enumerate(
    [
      (-2.052, -0.957, 'coat'),
      (-0.957, -0.264, 'glass'),
      (-0.264, 0.878, 'coat'),
      (0.878, 1.517, 'glass'),
      (1.517, 2.055, 'coat'),
    ]
  ):
    sheet(
      'Crown' + str(i),
      [
        [(x * width(hood(z)[0] - 0.014, z), hood(z)[0] - 0.014 * x * x, z) for x in steps(24, -1, 1)]
        for z in steps(42, a, b)
      ],
      m[mat],
      p,
      flip=True,
    )
  if revised:
    from .split import rear

    rear(p, m)
