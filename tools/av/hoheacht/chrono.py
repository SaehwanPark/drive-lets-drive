"""Two displays around the centre tachometer, plus the stopwatch pod.

Geometry uses local millimetres on each face. The slender lit bars are
parented at their lower stops, so their length follows the current engine
speed. The blue cue has its own substrate and sim-time flashing circuit.
"""

from math import cos, radians, sin

from kit import lathe, material, mesh, mount
from lettering import printline
from meuspath.form import boxpath, molded, run, seam, xyz

from .cell import pad


def barrel(key, x, y, profile, mat, p, n=56):
  return lathe(key, [xyz(q) for q in profile], mat, p, 2, xyz((x, y, 0)), n)


def arc(key, p, x, y, z, rin, rout, lo, hi, mat, n=84):
  verts = []
  faces = []
  for i, a in enumerate(run(lo, hi, n)):
    for r in (rin, rout):
      verts.append(xyz((x + r * cos(radians(a)), y + r * sin(radians(a)), z)))
    if i:
      u = 2 * i
      faces.append((u - 2, u - 1, u + 1, u))
  mesh(key, verts, faces, mat, p, smooth=False)


def needle(key, p, x, y, z, length, r, mat, m, start=90, sweep=360, window=None):
  axis = mount(key, xyz((x, y, z)), p)
  if window:
    axis['windowX'], axis['windowY'] = window
    axis['start'], axis['sweep'] = radians(start), radians(sweep)
    axis.rotation_euler.y = -radians(start)
  theta = radians(0 if window else 90)
  molded(
    key + 'Pointer',
    [
      [
        (u * cos(theta) - v * sin(theta), u * sin(theta) + v * cos(theta), d)
        for u, v in (
          (-r * 1.82, -r * 0.209),
          (length - 1, -r * 0.135),
          (length, 0),
          (length - 1, r * 0.135),
          (0, r * 0.24),
          (-r * 1.82, r * 0.209),
        )
      ]
      for d in (-0.26, 0.27)
    ],
    mat,
    axis,
    smooth=False,
  )
  if r:
    barrel(
      key + 'Cap',
      x,
      y,
      [(z + 0.14, 0.12), (z + 0.16, r), (z + 0.84, r), (z + 1.5, r * 0.88), (z + 1.77, 0.12)],
      m['cnc'],
      p,
      28,
    )


def grades(p, key, x, y, z, r, lo, sweep, count, inc, font, labels, m):
  for hot in (False, True):
    verts = []
    faces = []
    for i in range(count * inc + 1):
      if (key == 'Rev' and i >= 9 * inc) != hot:
        continue
      n = len(verts)
      theta = radians(lo - sweep * i / (count * inc))
      a, b = cos(theta), sin(theta)
      major = i % inc == 0
      width = (0.139 if major else 0.058) * font
      bottom = r - (1.34 if major else 0.61) * font
      for u, v in [(bottom, -width), (r, -width), (r, width), (bottom, width)]:
        verts.append(xyz((x + u * a - v * b, y + u * b + v * a, z)))
      faces.append((n, n + 1, n + 2, n + 3))
      if major and (label := labels[i // inc]):
        radius = r - font * (2.97 if key == 'Velocity' else 2.14)
        printline(
          key + 'Num' + str(i // inc),
          label,
          x + a * radius,
          y + b * radius,
          z,
          font,
          m['face' if key in {'Timer', 'Rev'} else 'porcelain'],
          p,
          0.087,
        )
    if faces:
      mesh(
        key + ('Limit' if hot else 'Graduations'),
        verts,
        faces,
        m['redline' if hot else 'porcelain'],
        p,
        smooth=False,
      )


def stopwatch(trim, m):
  pod = mount('Chronometer', xyz((0, 914, -486)), trim)
  pod.rotation_euler.x = -0.174
  rows = []
  for z, r, dy in [
    (-127, 15, -21),
    (-100, 36, -9),
    (-50, 49, -2),
    (-12, 50, 0),
    (18, 49, 0),
    (20, 48, 0),
    (17, 45, 0),
    (-20, 45, 0),
  ]:
    rows.append(
      [(r * cos(radians(a)), r * sin(radians(a)) + dy, z) for a in run(-12, 192, 35)]
      + [(-0.96 * r, -46, z), (0.96 * r, -46, z)]
    )
  molded('StopwatchHood', rows, m['velvet'], pod)
  barrel(
    'TimerCup',
    0,
    0,
    [(-45, 0.3), (-45, 46), (1, 46), (5, 43), (3, 41), (-1, 40), (-1, 0.3)],
    m['gun'],
    pod,
  )
  arc('TimerPlate', pod, 0, 0, 0, 0.08, 42, 0, 360, m['face'])
  arc('SportBand', pod, 0, 0, 0.3, 27, 35, 0, 360, m['chartreuse'])
  grades(
    pod,
    'Timer',
    0,
    0,
    0.54,
    39,
    90,
    360,
    12,
    5,
    3.54,
    ['12', *[str(i) for i in range(1, 12)], ''],
    m,
  )
  printline('StopwatchUnit', 'S', 0, -13, 0.53, 3.9, m['porcelain'], pod)
  needle('ChronoHour', pod, 0, 0, 1, 16, 2.9, m['cnc'], m)
  needle('ChronoMinute', pod, 0, 0, 2.1, 26, 2.6, m['porcelain'], m)
  needle('ChronoSecond', pod, 0, 0, 3.1, 37, 2.38, m['chartreuse'], m)


def status(parent, k, x, y, w, h, m):
  pad(k, x, y, -1.7, w + 4, h + 3, 2.95, 1.1, m['deep'], parent)
  border = [(u, v, -0.64) for u, v in boxpath(x, y, w / 2 + 1.94, h / 2 + 1.41, 1.62)]
  seam(k + 'Edge', border + [border[0]], 0.62, m['lcd'], parent, 5)


def screens(p, m):
  # Both displays sit behind a single smoked visor. The model carries no
  # imaginary temperature, tyre pressure or navigation information.
  pad('PanelEdge', 0, 19, -36, 424, 128, 44, 19, m['gun'], p)
  pad('UnderGlass', 0, 19, -16, 417, 121, 9, 4.2, m['lcd'], p)
  for s, k in ((-1, 'L'), (1, 'R')):
    x = s * 120
    pad('ReadoutScreen' + k, x, 20, -11, 165, 108, 4, 1.91, m['face'], p)
    arc('ReadoutFrame' + k, p, x, 20, -8.53, 47.7, 48.4, -40, 220, m['dull'])
    arc('ReadoutDial' + k, p, x, 20, -8.12, 0.1, 47.5, -180, 180, m['lcd'])
    arc(
      'ReadoutWing' + k,
      p,
      s * 207,
      20,
      -8.1,
      27,
      27.66,
      -30 if s < 0 else 135,
      45 if s < 0 else 210,
      m['dull'],
    )
    for t in range(4):
      pad(
        'ReadoutDash' + k + str(t), s * (184 + t * 3.3), 28, -7.9, 1.37, 5, 1.5, 0.36, m['dull'], p
      )
    if s < 0:
      grades(
        p,
        'Velocity',
        x,
        20,
        -7.84,
        46,
        217,
        218,
        6,
        4,
        4.05,
        ['0', '60', '120', '180', '240', '300', '360'],
        m,
      )
      needle('RoadSpeed', p, x, 20, -6.28, 44, 2.86, m['porcelain'], m, 217, 218, (-85, 2))
    else:
      printline('ShiftAt', '8840', x, 46, -7.83, 5.1, m['chartreuse'], p)
      printline('PdkGearbox', 'PDK 7', x, 36, -7.83, 4.4, m['porcelain'], p)
      arc('PeakArc', p, x, 20, -7.85, 45, 46, -47, 15, m['chartreuse'])
    printline('Unit' + k, 'KM/H' if s < 0 else 'RPM', s * 86, -17, -7.88, 4.6, m['porcelain'], p)
    status(
      p,
      'DisplayRoadSpeed' if s < 0 else 'DisplayEngineSpeed',
      s * 85,
      2,
      39.6 if s < 0 else 43.7,
      16.4,
      m,
    )
    # The inner pair rises upward, followed by a simultaneous blue flash.
    xx = s * 67
    pad('ReadoutBarRecess' + k, xx, 38, -6, 10, 49, 4, 1.9, m['deep'], p, (0, 0, -s * 0.083))
    pillar = mount('Assist' + k, xyz((xx - 1.86 * s, 15, -3)), p)
    pillar.rotation_euler.y = s * 0.083
    for name, mat, d in (('ShiftGold', 'lampYellow', 0), ('ShiftBlue', 'lampBlue', 1)):
      origin = mount(name + k, xyz((0, 0, d)), pillar)
      pad('Pixels' + name + k, 0, 23, 0, 7.3, 46, 0.94, 0.39, m[mat], origin)
    for i in range(1, 6):
      pad('Divider' + k + str(i), 0, 46 * i / 6, 1.61, 8, 0.96, 0.47, 0.15, m['face'], pillar)


def instruments(cabin, trim, m):
  m.update(
    face=material('InstrumentBlack', 0x15171D, 0.69, 0.04),
    lcd=material('LCD', 0x060913, 0.37, 0.23, 0x091324),
    dull=material('DuskRing', 0x708294, 0.39, 0.33, 0x798399),
    porcelain=material('CeramicPrint', 0xF0F0F0, 0.51, 0, 0xE1E5FD),
    chartreuse=material('TachBand', 0xD7A613, 0.54, 0.026, 0x855404),
    redline=material('TachRed', 0xE31219, 0.59, 0, 0xFA0712),
    lampYellow=material('BarGold', 0xFDCA08, 0.56, 0, 0xFFD500),
    lampBlue=material('BarBlue', 0x0049E8, 0.56, 0, 0x005BFF),
  )
  stopwatch(trim, m)
  p = mount('DialMount', (0, -0.298, -0.625), cabin)
  p.rotation_euler.x = -0.19
  screens(p, m)
  barrel(
    'TachBezel',
    0,
    20,
    [(-23, 0.3), (-23, 61), (-1, 61), (2, 59), (2, 57), (-9.38, 54), (-9.48, 0.31)],
    m['bell'],
    p,
    90,
  )
  barrel(
    'TachLip',
    0,
    20,
    [(0.5, 59), (2.5, 59.33), (3, 58.25), (2.2, 57.88), (0.7, 57.7)],
    m['gun'],
    p,
    90,
  )
  arc('TachBlack', p, 0, 20, -8.84, 0.12, 56.31, -180, 180, m['face'])
  arc('TachBand', p, 0, 20, -8.31, 34.65, 45.2, -180, 180, m['chartreuse'])
  arc('TachEnd', p, 0, 20, -7.98, 50.4, 54.32, -25, -2.5, m['redline'])
  grades(p, 'Rev', 0, 20, -7.43, 53.9, 205, 230, 10, 5, 6.24, [str(i) for i in range(11)], m)
  printline('Legend', 'GT3-R', 0, 34, -7.51, 5.3, m['dull'], p, 0.31)
  printline('Power', 'X1000', 0, -31, -7.55, 3.46, m['porcelain'], p)
  needle('EngineSpeed', p, 0, 20, -5.95, 53, 4.54, m['lampYellow'], m, 205, 230 * 0.9, (85, 2))
  status(p, 'GearWindow', 0, -1, 14, 23, m)
