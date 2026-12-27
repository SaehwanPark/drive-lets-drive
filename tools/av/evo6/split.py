"""Recessed bolted lamp rack over a separate, deeper bumper."""

from kit import block, rail, mesh
from surface import steps


def rear(p, m):
  def box(name, point, size, key='coat', r=0.012, a=0):
    block(name, point, size, m[key], p, r, (a, 0, 0))

  box('Pad', (0, 0.339, 1.918), (1.718, 0.382, 0.514), 'coat', 0.083)
  box('Crossmember', (0, 0.471, 1.956), (1.693, 0.194, 0.38), 'coat', 0.053)
  box('Recess', (0, 0.706, 1.954), (1.58, 0.37, 0.35), 'coat', 0.036)
  box('Flange', (0, 0.872, 1.945), (1.557, 0.056, 0.38), 'coat', 0.024)
  box('Seam', (0, 0.552, 2.125), (1.583, 0.011, 0.019), 'seal', 0.004)
  box('NumberWell', (0, 0.689, 2.13), (0.581, 0.215, 0.006), 'dark', 0.002)
  box('Registration', (0, 0.684, 2.137), (0.33, 0.165, 0.008), 'disc', 0.003)
  box('Grip', (0, 0.795, 2.145), (0.588, 0.03, 0.037), 'coat', 0.012)
  box('Upper', (0, 1.121, 2.038), (1.435, 0.041, 0.195), 'coat', 0.015, -0.052)
  box('Base', (0, 0.965, 1.948), (1.377, 0.026, 0.15), 'coat', 0.012, -0.148)
  box('StopBar', (0, 0.979, 2.023), (0.441, 0.024, 0.014), 'stop', 0.005)
  for s, t in [(-1, 'L'), (1, 'R')]:
    box('Tower' + t, (s * 0.682, 1.013, 1.966), (0.078, 0.263, 0.256), 'coat', 0.031, -0.23)

    def lens(n, outline, key, z):
      x, y = sum(u for u, v in outline) / len(outline), sum(v for u, v in outline) / len(outline)
      pts = [(s * (u - x), v - y, d) for d in [-0.13, 0] for u, v in outline]
      k = len(outline)
      faces = [tuple(range(k)), tuple(range(k, 2 * k))] + [
        (j, (j + 1) % k, (j + 1) % k + k, j + k) for j in range(k)
      ]
      mesh(n + t, pts, faces, m[key], p, center=(s * x, y, z), closed=True, bevel=0.009)

    lens(
      'Case',
      [(0.491, 0.562), (0.798, 0.562), (0.842, 0.624), (0.82, 0.787), (0.727, 0.871), (0.395, 0.855)],
      'seal',
      2.131,
    )
    lens(
      'Brake_',
      [(0.494, 0.572), (0.795, 0.576), (0.835, 0.62), (0.829, 0.724), (0.444, 0.718)],
      'stop',
      2.142,
    )
    lens(
      'Signal_R',
      [(0.445, 0.721), (0.816, 0.729), (0.802, 0.783), (0.722, 0.858), (0.405, 0.846)],
      'signal',
      2.139,
    )
    lens('Clear', [(0.456, 0.731), (0.618, 0.731), (0.538, 0.792), (0.432, 0.797)], 'reverse', 2.148)
    box('Step' + t, (s * 0.844, 0.198, 0), (0.072, 0.111, 1.663), 'coat', 0.021)
    rail('Bead' + t, [(s * 0.831, 0.45 + 0.02 * z, z) for z in steps(41, -0.82, 0.83)], 0.014, m['coat'], p)
