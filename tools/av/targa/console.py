"""Falling centre stack, dual temperature keys and climbing 7MT surround (B194–228)."""

from itertools import pairwise
from math import cos, pi, sin, tau

from kit import block, lathe, mount, rail, sheet
from profiles import closed, oval, samples, stations
from stencil import Ink

from .five import disk


def pcm(p, m):
  frame = mount('Stack', (0.028, 0.622, -0.414), p)
  frame.rotation_euler = (-0.157, 0, 0.051)
  block('HeadUnit', (0, 0, -0.023), (0.213, 0.224, 0.057), m['neutral'], frame, 0.018)
  block('GlassFrame', (0, 0.034, 0.009), (0.197, 0.139, 0.016), m['gloss'], frame, 0.007)
  block('LCD', (0, 0.035, 0.019), (0.176, 0.115, 0.006), m['navy'], frame, 0.0027)
  # Original side elevation in the car page, no fake navigation feed.
  ink = Ink(0.0226)
  contour = [
    (-0.071, 0.032),
    (-0.068, 0.043),
    (-0.053, 0.047),
    (-0.032, 0.052),
    (-0.007, 0.065),
    (0.021, 0.067),
    (0.052, 0.051),
    (0.067, 0.046),
    (0.071, 0.033),
    (0.061, 0.031),
  ]
  for a, b in pairwise(contour):
    ink.line(a, b, 0.00108)
  ink.line((-0.036, 0.031), (0.036, 0.031), 0.00088)
  ink.line((0.014, 0.067), (0.014, 0.051), 0.0034)
  ink.line((-0.031, 0.052), (0.05, 0.052), 0.00063)
  for x in [-0.048, 0.048]:
    ring = [(x + 0.011 * cos(t), 0.033 + 0.011 * sin(t)) for t in samples(0, tau, 25)]
    for a, b in pairwise(ring):
      ink.line(a, b, 0.00114)
  ink.text('RITTENHOUSE S', 0, 0.002, 0.0097, slope=0.17, tracking=0.283)
  ink.apply('CarMenu', m['white'], frame)
  block('DiscMouth', (0, -0.034, 0.015), (0.185, 0.005, 0.007), m['foil'], frame, 0.002)
  labels = Ink(0.0216)
  for i, name in enumerate(['TUNER', 'MEDIA', 'PHONE', 'NAV', 'MAP']):
    x = (i - 2) * 0.036
    block('Mode' + str(i), (x, -0.048, 0.016), (0.035, 0.017, 0.01), m['black'], frame, 0.002)
    labels.text(name, x, -0.048, 0.0044)
  for s, k in [(-1, 'L'), (1, 'R')]:
    x = 0.056 * s
    lathe(
      'Knurl' + k,
      [
        (0, 0.013),
        (0.007, 0.017),
        (0.027, 0.017),
        (0.029, 0.015),
        (0.029, 0.014),
        (0.021, 0.012),
        (0, 0.012),
      ],
      m['gloss'],
      frame,
      axis=2,
      center=(x, -0.081, 0.014),
      steps=36,
    )
    disk('DialSilver' + k, frame, m['foil'], x, -0.081, 0.041, 0.0135, 0.002)
    disk('DialTip' + k, frame, m['seat'], x, -0.081, 0.043, 0.011, 0.003)
    for j, label in enumerate(('SOUND', 'SRC') if s < 0 else ('INFO', 'CAR')):
      y = -0.069 - 0.022 * j
      block(f'Key{j}' + k, (s * 0.023, y, 0.014), (0.03, 0.019, 0.013), m['seat'], frame, 0.003)
      labels.text(label, s * 0.023, y, 0.0047)
    block('Cabinet' + k, (s * 0.112, 0.002, -0.028), (0.023, 0.225, 0.095), m['tan'], frame, 0.011)
  labels.apply('RDS', m['white'], frame)
  climate(p, m)


def climate(p, m):
  p = mount('Climate', (0.022, 0.52, -0.302), p)
  p.rotation_euler = (-1.236, 0, 0.037)
  block('ClimateTray', (0, 0, 0), (0.201, 0.122, 0.026), m['seat'], p, 0.011)
  block('SetPoint', (0, 0.028, 0.016), (0.092, 0.039, 0.009), m['navy'], p, 0.004)
  ink = Ink(0.021)
  ink.text('70    70', 0, 0.028, 0.0121)
  ink.text('A/C', 0, 0.03, 0.0049)
  ink.apply('Temperature', m['white'], p)
  ink = Ink(0.0268)
  for s, k in [(-1, 'L'), (1, 'R')]:
    for j, label in enumerate(['TEMP', 'AUTO']):
      x = s * (0.081 - 0.024 * j)
      block(f'HVAC{j}' + k, (x, 0.028, 0.018), (0.023, 0.036, 0.015), m['black'], p, 0.005)
      ink.text(label, x, 0.036, 0.00467)
      block(f'HVACrim{j}' + k, (x, 0.018, 0.026), (0.017, 0.004, 0.004), m['blade'], p, 0.0016)
    for j, label in enumerate(['1', '2', '3']):
      x = s * (0.032 + 0.025 * j)
      block(f'BlowerButton{j}' + k, (x, -0.009, 0.018), (0.024, 0.021, 0.015), m['black'], p, 0.004)
      ink.text(label, x, -0.009, 0.0052)
    block('HeatSeat' + k, (s * 0.068, -0.034, 0.017), (0.042, 0.02, 0.014), m['neutral'], p, 0.005)
    ink.text('SEAT', s * 0.068, -0.034, 0.0047)
  ink.apply('HeatKeys', m['white'], p)
  block('FanWheel', (0, -0.017, 0.019), (0.021, 0.039, 0.024), m['gloss'], p, 0.008)
  block('FanRib', (0, -0.014, 0.031), (0.018, 0.005, 0.004), m['mill'], p, 0.0018)


def trunk(p, m):
  # Shape the high bridge independently from the engine bay behind it.
  levels = [
    (-0.49, 0.146, 0.68, 0.025),
    (-0.381, 0.129, 0.539, 0.024),
    (-0.282, 0.12, 0.493, 0.02),
    (-0.232, 0.116, 0.472, 0.018),
    (-0.12, 0.108, 0.457, 0.012),
    (0.025, 0.094, 0.459, 0.003),
    (0.169, 0.09, 0.475, 0),
    (0.38, 0.109, 0.537, 0),
    (0.555, 0.125, 0.546, 0),
  ]
  height = stations(levels)

  def top(z, a, v, d=0):
    w, h, x = height(z)
    return x + w * a, h + 0.008 * (1 - a * a) + v, z + d

  closed(
    'Spine',
    [
      [(x + w * u, 0.26 + (0.5 + 0.5 * v) * (h - 0.262), z) for u, v in oval(22, 0.425)]
      for z, w, h, x in levels
    ],
    m['seat'],
    p,
  )
  for s, k in [(-1, 'L'), (1, 'R')]:
    rows = []
    for z in samples(-0.402, 0.472, 36):
      x, y, _ = top(z, s, 0)
      rows.append([(x + 0.019 * u, y - 0.033 + 0.045 * v, z) for u, v in oval(16, 0.506)])
    closed('TunnelTrim' + k, rows, m['tan'], p)
    rail(
      'TunnelThread' + k,
      [(r[4][0], r[4][1] + 0.001, r[4][2]) for r in rows],
      0.00113,
      m['welt'],
      p,
      steps=6,
    )
  sheet(
    'TunnelInsert',
    [[top(z, a, 0.002) for a in samples(-0.906, 0.906, 19)] for z in samples(-0.261, 0.288, 48)],
    m['alloy'],
    p,
    flip=True,
  )
  sheet(
    'Switchboard',
    [[top(z, a, 0.006) for a in samples(-0.759, 0.759, 11)] for z in samples(-0.042, 0.218, 20)],
    m['neutral'],
    p,
    flip=True,
  )
  block(
    'TunnelPocket',
    (0, 0.482, 0.165),
    (0.061, 0.017, 0.08),
    m['liner'],
    p,
    0.006,
    angles=(-0.205, 0, 0),
  )
  block(
    'LeatherRest',
    (0, 0.519, 0.337),
    (0.182, 0.103, 0.247),
    m['tan'],
    p,
    0.043,
    angles=(-0.13, 0, 0),
  )
  block('Flap', (0, 0.458, 0.254), (0.143, 0.039, 0.062), m['gasket'], p, 0.016)
  for i, (x, z, w) in enumerate([(-0.039, -0.014, 0.043), (0.029, -0.014, 0.049)]):
    a, b, c = top(z, x / 0.1, 0.011)
    block('Lock' + str(i), (a, b, c), (w, 0.01, 0.032), m['seat'], p, 0.003)
  ink = Ink(0)
  ink.line((-0.005, -0.004), (0.005, -0.004), 0.0017)
  ink.line((-0.005, -0.004), (0, 0.005), 0.0017)
  ink.line((0.005, -0.004), (0, 0.005), 0.0017)
  signal = mount('Warning', (-0.033, 0.483, -0.014), p)
  signal.rotation_euler = (-pi / 2, 0, 0)
  ink.apply('HazardTriangle', m['brake'], signal)
  for s, k in [(-1, 'L'), (1, 'R')]:
    for j, z in enumerate(samples(0.014, 0.118, 4)):
      loc = top(z, s * 0.521, 0.012)
      pad = mount(f'Bank{j}' + k, loc, p)
      pad.rotation_euler = (-pi / 2 - 0.11, 0, 0)
      block('ModeSwitch' + str(j) + k, (0, 0, 0), (0.029, 0.024, 0.011), m['black'], pad, 0.003)
      block(
        'ChromeKey' + str(j) + k, (0, -0.009, 0.005), (0.026, 0.002, 0.002), m['blade'], pad, 0.0009
      )
      labels = Ink(0.006)
      labels.text(
        (['SPORT', 'PLUS', 'PASM', 'OFF', ''] if s < 0 else ['WING', 'A', '', '', ''])[j],
        0,
        0.001,
        0.004,
      )
      if labels.p:
        labels.apply(f'DriveMode{j}' + k, m['white'], pad)
  block(
    'TopSwitch',
    (0, 0.486, 0.064),
    (0.036, 0.011, 0.103),
    m['alloy'],
    p,
    0.005,
    angles=(-0.093, 0, 0),
  )
  for j, z in enumerate([0.044, 0.084]):
    block(
      'RoofKey' + str(j),
      (0.001, 0.493 + 0.004 * j, z),
      (0.029, 0.012, 0.039),
      m['jacket'],
      p,
      0.004,
    )
