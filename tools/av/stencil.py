"""Stroke drawing for the workshop. Original open, monoline glyphs on a 6-by-9 grid."""

from itertools import pairwise
from math import hypot

from kit import mesh

# Each digit pair is (column, height) above the baseline.
PENS = {
  '0': '020719496762501002',
  '1': '173930 1050',
  '2': '071949676554010060',
  '3': '08194967655424 446362501001',
  '4': '50590464',
  '5': '59090545546362501001',
  '6': '584919070210506253441403',
  '7': '09696820',
  '8': '144456674919071514 44636250100214',
  '9': '014050626749190716254565',
  'A': '00294960 0464',
  'B': '00094967654404 4463625000',
  'C': '6859190702105061',
  'D': '0009395867624100',
  'E': '69090060 0454',
  'F': '000969 0454',
  'G': '68591907021050626434',
  'H': '0009 6069 0464',
  'I': '1959 3930 1050',
  'J': '196962501002',
  'K': '0009 0269 2460',
  'L': '090060',
  'M': '0009356960',
  'N': '00096069',
  'O': '020719496762501002',
  'P': '00094967655404',
  'Q': '030719496762501003 3260',
  'R': '00094967655404 3460',
  'S': '685919071514546362501001',
  'T': '0969 3930',
  'U': '090210506269',
  'V': '0914305469',
  'W': '0910355069',
  'X': '0069 0960',
  'Y': '093569 3530',
  'Z': '09690060',
  '.': '3031',
  ':': '3233 3637',
  '/': '0069',
  '-': '1454',
  '+': '0464 3137',
  ' ': '',
}


class Ink:
  """Local XY artwork. Z controls clearance from the physical card."""

  def __init__(self, z):
    self.z = z
    self.p = []
    self.f = []

  def line(self, a, b, width):
    x, y = a
    u, v = b
    t = 0.5 * width / hypot(u - x, v - y)
    dx = (u - x) * t
    dy = (v - y) * t
    n = len(self.p)
    # Square-ended strokes overlap at turns.
    self.p.extend(
      [
        (x - dx + dy, y - dy - dx, self.z),
        (u + dx + dy, v + dy - dx, self.z),
        (u + dx - dy, v + dy + dx, self.z),
        (x - dx - dy, y - dy + dx, self.z),
      ]
    )
    self.f.append((n, n + 1, n + 2, n + 3))

  def text(self, text, x, y, h, *, aspect=0.66, weight=0.109, slope=0, tracking=0.199):
    w = aspect * h
    advance = w + tracking * h
    start = x - (advance * (len(text) - 1) + w) * 0.5
    for j, ch in enumerate(text):
      for path in PENS[ch].split():
        points = []
        for k in range(0, len(path), 2):
          t = int(path[k + 1]) / 9 - 0.5
          points.append((start + j * advance + w * int(path[k]) / 6 + h * t * slope, y + h * t))
        for a, b in pairwise(points):
          self.line(a, b, h * weight)

  def apply(self, label, m, node):
    return mesh(label, self.p, self.f, m, node)
