"""Low raked screen and the front receiver of the removable roof (B42, B84, B114)."""

from math import pi, sin

from kit import block, rail, sheet
from profiles import blend, closed, oval, samples, smooth

from .boot import point


def pane(u, t):
  s = -1 if u < 0 else 1
  f = abs(u)
  low = point(s, f * 0.975, -0.948 + 0.247 * f * f)
  high = (0.611 * u, 1.216 - 0.021 * u * u - 0.03 * f**9, -0.176 + 0.084 * u * u)
  x, y, z = blend(low, high, t)
  return x + 0.019 * u * sin(pi * t), y + 0.021 * sin(pi * t), z - 0.016 * sin(pi * t)


def adjusted(u, t, d):
  x, y, z = pane(u, t)
  return x + 0.288 * u * d, y + 0.861 * d, z - 0.459 * d


def receiver(sight, trim, m):
  rows = [[pane(u, t) for t in samples(0, 1, 27)] for u in samples(-1, 1, 56)]
  sheet('Laminated', rows, m['frost'], sight)
  sheet('LaminatedInner', rows, m['frost'], sight, flip=True)
  for tag, start, end in [('Header', 0.933, 1), ('Plinth', 0.001, 0.069)]:
    seal = [[adjusted(u, t, -0.002) for t in samples(start, end, 4)] for u in samples(-1, 1, 56)]
    sheet(tag + 'Edge', seal, m['gloss'], sight)
    sheet(tag + 'Blackout', seal, m['gasket'], trim, flip=True)
  rail('Moulding', [row[0] for row in rows], 0.009, m['seal'], sight)
  out = []
  inner = []
  joint = []
  for u in samples(-1, 1, 68):
    x, y, z = pane(u, 1)
    out.append(
      [
        (x, y + h, z + k)
        for h, k in [
          (-0.012, -0.026),
          (0.003, -0.024),
          (0.022, 0.007),
          (0.024, 0.038),
          (0.019, 0.053),
          (0.01, 0.066),
        ]
      ]
    )
    inner.append(
      [
        (x, y + h, z + k)
        for h, k in [
          (-0.012, -0.026),
          (-0.024, -0.006),
          (-0.035, 0.013),
          (-0.033, 0.046),
          (-0.02, 0.072),
          (-0.007, 0.078),
          (0.01, 0.066),
        ]
      ]
    )
    joint.append((x, y + 0.013, z + 0.066))
  sheet('HeaderCap', out, m['coat'], sight)
  sheet('HeaderTrim', inner, m['hide'], trim, flip=True)
  rail('Draught', joint, 0.008, m['gasket'], sight)
  for s, k in ((-1, 'L'), (1, 'R')):
    film = [[adjusted(s * i, t, -0.0016) for t in samples(0, 1, 26)] for i in samples(0.932, 1, 4)]
    sheet('Ceramic' + k, film, m['gloss'], sight, flip=s < 0)
    sheet('PillarTrim' + k, film, m['gasket'], trim, flip=s > 0)
    cap = []
    core = []
    for t in samples(0, 1, 36):
      x, y, z = pane(s, t)
      # The flange rolls in to meet the lower cowl and the rounded header.
      delta = 0.023 * smooth((t - 0.838) / 0.162)

      def pt(a, b, d, x=x, y=y, z=z, delta=delta, s=s):
        return x + s * (a - delta), y + b, z + d

      cap.append(
        [
          pt(-0.018, 0.002, -0.01),
          pt(0.007, 0.016, -0.009),
          pt(0.028, 0.025, 0.005),
          pt(0.037, 0.019, 0.029),
          pt(0.04, 0.011, 0.051),
        ]
      )
      core.append(
        [
          pt(-0.018, 0.002, -0.01),
          pt(-0.044, -0.02, 0.017),
          pt(-0.052, -0.034, 0.041),
          pt(-0.049, -0.048, 0.069),
          pt(-0.024, -0.05, 0.093),
          pt(0.02, -0.031, 0.074),
          pt(0.04, 0.011, 0.051),
        ]
      )
    sheet('Apost' + k, cap, m['coat'], sight, flip=s < 0)
    sheet('LatchPost' + k, core, m['hide'], trim, flip=s > 0)
    rail('Channel' + k, [row[-1] for row in core], 0.009, m['seal'], sight)
    rail('WindowReturn' + k, [row[-2] for row in core], 0.007, m['gloss'], sight)
    rail('TopClip' + k, [pane(s * 0.962, t) for t in samples(0, 1, 24)], 0.004, m['gloss'], sight)
    x, y, z = pane(s, 1)
    closed(
      'Strike' + k,
      [
        [(x + s * (d + u * 0.048), y + h + v * 0.034, z + w) for u, v in oval(20, 0.63)]
        for d, h, w in [
          (-0.017, -0.006, -0.033),
          (-0.006, -0.004, 0.018),
          (-0.014, -0.006, 0.069),
          (-0.028, -0.004, 0.093),
        ]
      ],
      m['seat'],
      trim,
    )
    block(
      'Shade' + k,
      (s * 0.341, 1.173, -0.136),
      (0.366, 0.032, 0.075),
      m['hide'],
      trim,
      0.017,
      angles=(-0.24, 0.109 * s, -0.035 * s),
    )
    block(
      'ShadePin' + k, (s * 0.487, 1.173, -0.114), (0.043, 0.02, 0.035), m['neutral'], trim, 0.009
    )
    shift = -0.01 if s > 0 else -0.034
    left, right = (-0.827, -0.009) if s < 0 else (0.018, 0.87)
    path = [
      adjusted(u, 0.059 + 0.063 * (u - left) + shift, 0.006) for u in samples(left, right, 31)
    ]
    rail('RubberWipe' + k, path, 0.0059, m['gasket'], sight)
    rail(
      'WiperArm' + k,
      [
        adjusted(u, 0.035 + (u - left) * 0.022, 0.013)
        for u in samples(left + 0.068, right - 0.36, 8)
      ]
      + [path[19]],
      0.008,
      m['seat'],
      sight,
    )
