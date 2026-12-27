"""A suspended lattice, slim horizontal datum and staggered garage canopies."""

from forms import Part


def build():
  shed = Part('Shed')
  pit = Part('Pavilion')
  stripe = Part('Screen')
  steel = 0x8598A6
  navy = 0x203041
  for s in [-1, 1]:
    z = s * 2.95
    for k in range(8):
      u = 17.62 + 2.023 * k
      a = (u, 13.71, z)
      b = (u + 1.011, 12.15, z)
      c = (u + 2.023, 13.71, z)
      shed.rod(a, b, 0.089, 0.085, steel)
      shed.rod(b, c, 0.089, 0.085, steel)
      shed.rod(a, c, 0.13, 0.12, 0xB7C1C5)
    shed.cuboid((25.84, 12.08, z), (16.26, 0.15, 0.16), steel)
    pit.rod((-27.04, 10.61, z), (-30.26, 13.51, z), 0.114, 0.111, steel)
    pit.rod((-30.26, 13.51, z), (-38, 10.62, z), 0.093, 0.09, steel)
    pit.rod((-27.04, 10.61, z), (-29.51, 5.69, z), 0.165, 0.161, 0xC4CED6)
    pit.rod((-30.22, 10.61, z), (-30.26, 13.51, z), 0.093, 0.089, steel)
  shed.cuboid((18.86, 13.91, 0), (4.52, 0.29, 6.42), navy)
  stripe.cuboid((16.63, 13.94, 0), (0.27, 1.42, 6.42), 0xECE8D7)
  for k in range(11):
    shed.cuboid((17 + k * 0.39, 13.57, 0), (0.114, 0.27, 6.42), 0xB1B9BB)
  pit.cuboid((-28.22, 10.41, 0), (2.36, 0.45, 6.41), 0x6393A5)
  stripe.cuboid((-26.91, 10.49, 0), (0.33, 0.65, 6.39), 0xE4DBDC)
  pit.cuboid((-28.86, 5.97, 0), (3.72, 0.24, 6.4), navy)
  for k in range(3):
    pit.cuboid((-28.22, 6.4 + 0.33 * k, 0), (0.126, 0.08, 6.41), steel)
  for k in range(4):
    pit.cuboid((-26.88, 5.69, k * 1.6 - 2.4), (0.86, 0.23, 0.136), steel)
  stripe.cuboid((-27.1, 5.43, 0), (0.21, 0.41, 6.39), 0xFFF8EF)
  return pit, shed, stripe
