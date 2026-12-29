"""Single-stroke writing for etched and printed legends in local millimetres."""

from itertools import pairwise

from kit import mesh
from meuspath.form import xyz

# Hand drawn centre-line type, 6 by 10 grid, one stroke per string.
GLYPHS = {
  '0': ['105061695a1a090110'],
  '1': ['0330606a', '1a6a'],
  '2': ['0210506163450a6a'],
  '3': ['021050616354255567695a1a09'],
  '4': ['500767', '505a'],
  '5': ['600004445566695a1a09'],
  '6': ['60501001091a5a6966541405'],
  '7': ['00602a'],
  '8': ['105061635415030110', '145465695a1a090514'],
  '9': ['6455140301105061695a1a'],
  'K': ['000a', '60046a'],
  'M': ['0a0035606a'],
  'H': ['000a', '606a', '0565'],
  'P': ['0a00506164552505'],
  'D': ['000a4a69614000'],
  'R': ['0a005061645505', '256a'],
  'N': ['0a006a60'],
  'S': ['61100103145566695a1a09'],
  'G': ['61501001091a5a696535'],
  'T': ['0060', '303a'],
  'F': ['0a0060', '0555'],
  'L': ['000a6a'],
  'B': ['0a005061635405', '045465695a0a'],
  'C': ['61501001091a5a69'],
  'I': ['0060', '303a', '0a6a'],
  'W': ['001a365a60'],
  'V': ['003a60'],
  'O': ['105061695a1a090110'],
  'E': ['60000a6a', '0555'],
  'U': ['00091a5a6960'],
  'X': ['006a', '600a'],
  'Y': ['003560', '353a'],
  'Z': ['00600a6a'],
  'A': ['0a10606a', '0555'],
  '-': ['0565'],
  '+': ['0565', '3139'],
  '/': ['600a'],
  '.': ['293a'],
}


def printline(key, word, x, y, z, h, mat, parent, slant=0):
  verts = []
  faces = []
  for i, letter in enumerate(word):
    if letter == ' ':
      continue
    for path in GLYPHS[letter]:
      pairs = list(zip(path[::2], path[1::2]))
      points = [
        (
          x
          + (i - (len(word) - 1) / 2) * h * 0.843
          + (int(a) - 3) * h * 0.098
          + (5 - int(b, 16)) * h * 0.1 * slant,
          y + (5 - int(b, 16)) * h * 0.1,
        )
        for a, b in pairs
      ]
      for (u, v), (s, t) in pairwise(points):
        r = ((u - s) ** 2 + (v - t) ** 2) ** 0.5
        if not r:
          continue
        dx = (s - u) * h * 0.065 / r
        dy = (t - v) * h * 0.065 / r
        n = len(verts)
        for p, q, k in ((u, v, -1), (s, t, 1)):
          for j in (-k, k):
            verts.append(xyz((p + k * dx * 0.6 - j * dy, q + k * dy * 0.6 + j * dx, z)))
        faces.append((n + 1, n + 2, n + 3, n))
  mesh(key, verts, faces, mat, parent, smooth=False)
