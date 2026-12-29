"""Turn and reversing cells above a broad red stop and reflector."""

from kit import material, mount, rail, sheet

from .headlamps import pivot
from .section import SIDES, at, glaze, mix, skin, steps

# Effective lens heights are in MT 8-3. The shell extends around the
# corner of the steel quarter outside those photometric boundaries.
TIER = [
  (0.709, 0.49, 2.113, 1.949),
  (0.735, 0.5, 2.115, 1.908),
  (0.783, 0.518, 2.112, 1.885),
  (0.843, 0.542, 2.105, 1.89),
  (0.911, 0.571, 2.085, 1.928),
  (0.964, 0.593, 2.068, 1.96),
  (1, 0.607, 2.046, 2.002),
  (1.013, 0.611, 2.034, 2.024),
]


def corner(s, t, h, d=0):
  left, z, edge = at(h, TIER)
  right = skin(h, edge) + 0.003
  # Sweep to a tangent on the return face, with a broad flat portion
  # shared with the trunk pressing.
  x = mix(left, right, 1 - (1 - t) ** 1.8)
  depth = mix(z, edge, 0.18 * t + 0.58 * t**3 + 0.24 * t**6)
  return s * (x + d * t**3), h, depth + d * (1 - t * t)


def lamp(root, m, s, key):
  vs = sorted(set(steps(0.709, 1.013, 27) + [0.733, 0.74, 0.845, 0.85, 0.891, 0.975]))
  us = steps(0, 1, 29)

  def band(name, start, end, a, b, d, mat):
    rows = [[corner(s, t, h, d) for t in steps(a, b, 24)] for h in steps(start, end, 12)]
    obj = sheet(name + key, rows, m[mat], root, flip=s < 0)
    pivot(obj, corner(s, (a + b) / 2, (start + end) / 2, d))

  sheet('Garnet' + key, [[corner(s, t, h) for t in us] for h in vs], m['lacquer'], root, flip=s < 0)
  for j, edge in enumerate(
    (
      [corner(s, t, vs[0]) for t in us],
      [corner(s, 0, h) for h in vs],
      [corner(s, 1, h) for h in vs],
      [corner(s, t, vs[-1]) for t in us],
    )
  ):
    rail('BodySeal' + key + str(j), edge, 0.003, m['seal'], root, steps=7)
    sheet(
      'WrapSeal' + key + str(j),
      [[p, (p[0] - s * 0.009, p[1], p[2] - (0.12 if j == 1 else 0.021))] for p in edge],
      m['dark'] if j == 1 else m['lacquer'],
      root,
      flip=(s > 0) != (j in (0, 2)),
    )
  # Two nested cell widths. An external narrow running-light strip
  # leaves the stop mesh exposed to live brake power.
  band('MarkerStrip', 0.727, 0.739, 0.027, 0.937, 0.003, 'run')
  band('Brake_', 0.74, 0.845, 0.026, 0.596, 0.004, 'stop')
  band('Reflecting', 0.745, 0.833, 0.048, 0.208, 0.006, 'reflecting')
  band('Signal_R', 0.85, 0.975, 0.034, 0.548, 0.004, 'signal')
  band('Backup', 0.853, 0.898, 0.044, 0.337, 0.007, 'reverse')
  for i in range(13):
    y = 0.735 + i * 0.0102
    rail(
      'Spread' + key + str(i),
      [corner(s, u, y, 0.008) for u in steps(0.02, 0.93, 23)],
      0.00135,
      m['garnet'],
      root,
      steps=5,
    )
  for i in range(17):
    u = 0.055 + i * 0.029
    rail(
      'Clarity' + key + str(i),
      [corner(s, u, y, 0.01) for y in steps(0.855, 0.961, 13)],
      0.0016,
      m['prism'],
      root,
      steps=5,
    )
  rail('DividerRear' + key, [corner(s, u, 0.847, 0.009) for u in us], 0.002, m['lacquer'], root)
  sheet(
    'Lens' + key, [[corner(s, t, h, 0.012) for t in us] for h in vs], m['shade'], root, flip=s < 0
  )


def build(waist, m):
  m.update(
    garnet=glaze('Diffusion', 0xB51222, 0.58, 0.171, 0.24),
    shade=glaze('LensReturn', 0x702632, 0.175, 0.136, 0.38),
    reflecting=material('PassiveRed', 0x8E0611, 0.177, 0.32),
  )
  root = mount('RearOptics', parent=waist)
  for key, s in SIDES:
    lamp(root, m, s, key)
