import { expect, it } from 'vitest';
import { chassisInertia, prepareChassis } from '../src/physics/chassis-load';
import { TrackDynamics } from '../src/physics/track-dynamics';
import { legendPreset } from '../src/shared/circuit/legends';
import { equilibriumY } from '../src/shared/presets';

const p = legendPreset('idr'),
  track = p.track!,
  spec = track.electric!;
const dt = 1 / 120;
const radius = p.wheelRadiusM;
const ratio = p.drivetrain.finalDriveRatio;
const efficiency = p.drivetrain.drivetrainEfficiency;

// Each row supplies rolling speed, current longitudinal budget and the actual
// service force after the tire solve. Omitting a row lifts that wheel.
type Contact = [speed: number, grip: number, brake?: number];
function tick(front: Contact[], rear: Contact[], throttle: number, initialKWh = 80, gear = 1) {
  const d = new TrackDynamics({ ...track, electric: { ...spec, initialKWh } });
  const out = {
    frontLeftTorqueNm: 0,
    frontRightTorqueNm: 0,
    rearLeftTorqueNm: 0,
    rearRightTorqueNm: 0,
    shiftedFrom: gear,
    shiftedTo: gear,
    engineBrakeRearExtraN: 0,
    tcsActive: false,
  };
  const m = d.motors!,
    e = d.electric!;
  m.resetContacts();
  const rows = [
    [m.front, front],
    [m.rear, rear],
  ] as const;
  d.input.throttle = throttle;
  for (const [axle, wheels] of rows)
    for (const [v, grip, brake] of wheels) {
      axle.observe(v, grip);
      if (brake) d.input.brake = 0.6;
    }
  d.drive(p, out, dt);
  for (const [axle, wheels] of rows)
    for (const [v, , brake = 0] of wheels) {
      const force = (axle === m.front ? out.frontLeftTorqueNm : out.rearLeftTorqueNm) / radius;
      axle.contact(v, force, brake);
    }
  m.settle(p, dt);
  expect(e.energyKWh).toBeCloseTo(
    initialKWh - m.wheelKWh - m.gearLossKWh + e.recoveredKWh - e.lossesKWh,
    11,
  );
  expect(e.serviceN).toBeCloseTo(e.regenN + e.frictionN, 9);
  expect(e.regenKW).toBeCloseTo(m.front.regenKW + m.rear.regenKW, 9);
  expect(((m.frictionKWh + e.recoveredKWh) * 3600) / dt).toBeCloseTo(
    m.front.serviceKW + m.rear.serviceKW,
    9,
  );
  expect(e.motorKW * e.regenKW).toBe(0);
  return { d, out, e, m };
}

it('keeps mass and axle weights fixed while moving the moment of inertia inside the envelope', () => {
  const car = prepareChassis(p);
  expect(equilibriumY(car) + car.comOffsetYM).toBeCloseTo(0.21);
  expect(car.massKg).toBe(1090);
  expect(car.comOffsetZM).toBeCloseTo(0.075);
  const base = legendPreset('idr');
  delete base.massDistribution;
  const box = chassisInertia(base),
    moments = chassisInertia(car);
  const parts = p.massDistribution!.components!;
  const shell = 0.6,
    z = (0.075 - 0.15 * 0.8 - 0.05 * (1.465 - 1.385)) / shell;
  const shift =
    1090 *
    (shell * (z - 0.075) ** 2 +
      parts.reduce((a, c) => a + c.fraction * (c.centerZM - 0.075) ** 2, 0));
  const sum = (key: 'widthM' | 'lengthM' | 'heightM') =>
    parts.reduce((a, c) => a + (1090 * c.fraction * c[key] ** 2) / 12, 0);
  expect(moments.x).toBeCloseTo(shell * box.x + sum('heightM') + sum('lengthM') + shift, 9);
  expect(moments.y).toBeCloseTo(shell * box.y + sum('lengthM') + sum('widthM') + shift, 9);
  expect(moments.z).toBeCloseTo(shell * box.z + sum('heightM') + sum('widthM'), 9);
  expect(() =>
    prepareChassis({
      ...p,
      massDistribution: { ...p.massDistribution!, components: [{ ...parts[0]!, fraction: 1 }] },
    }),
  ).toThrow();
});

it('bounds both machines independently under unequal path speeds, weak grip and overspeed', () => {
  const free: Contact[] = [
    [18, 5000],
    [22, 5000],
  ];
  const easy = tick(free, free, 0.5);
  expect(easy.d.axleFrontNm / (easy.d.axleFrontNm + easy.d.axleRearNm)).toBeCloseTo(0.43);
  const limited = tick(
    [
      [18, 400],
      [22, 5000],
    ],
    free,
    0.5,
  );
  expect(limited.m.front.driveN).toBeCloseTo(800);
  expect(limited.d.axleFrontNm + limited.d.axleRearNm).toBeCloseTo(325 * ratio * efficiency);
  expect(limited.d.axleRearNm).toBeGreaterThan(easy.d.axleRearNm);
  const fast = tick(
    [
      [58, 5000],
      [62, 5000],
    ],
    free,
    1,
  );
  expect(fast.m.front.wheelKW / efficiency).toBeCloseTo(250);
  expect(fast.m.rear.driveN).toBeCloseTo((325 * ratio * efficiency) / radius);
  expect(fast.m.front.rpm).toBeCloseTo(3 * fast.m.rear.rpm);
  const over = tick(
    [
      [75, 5000],
      [75, 5000],
    ],
    free,
    1,
  );
  expect(over.d.axleFrontNm).toBe(0);
  expect(over.d.axleRearNm).toBeCloseTo(fast.d.axleRearNm);
  expect(tick([free[0]!], free, 1).d.axleFrontNm).toBe(0);
  expect(tick([], [], 1).e.energyKWh).toBe(80);
});

it('respects the last joules, a stationary empty pack, and reverse power flow', () => {
  const stop: Contact[] = [
    [0, 5000],
    [0, 5000],
  ];
  const reverse: Contact[] = [
    [-10, 5000],
    [-10, 5000],
  ];
  expect(tick(stop, stop, 1, 0).d.axleRearNm).toBe(0);
  const r = tick(reverse, reverse, 1, 0.00001, -1);
  expect(r.d.axleFrontNm).toBeLessThan(0);
  expect(r.e.energyKWh).toBeCloseTo(0, 14);
  expect(r.e.motorKW).toBeCloseTo((0.00001 * spec.efficiency * 3600) / dt, 9);
});

it('cannot book a forward request against rollback as positive drive work or recovery', () => {
  const rolling: Contact[] = [
    [-1, 5000],
    [-1, 5000],
  ];
  const { e, m } = tick(rolling, rolling, 0.1);
  expect(m.front.driveN).toBeGreaterThan(0);
  expect(e.motorKW).toBe(0);
  expect(e.recoveredKWh).toBe(0);
  expect(e.energyKWh).toBe(80);
});

it('shares charge room across both axles after tire limits and never charges off a lifted pair', () => {
  const a: Contact[] = [
    [48, 6000, 3500],
    [52, 6000, 4500],
  ];
  const b: Contact[] = [
    [43, 6000, 2800],
    [47, 6000, 3500],
  ];
  for (const room of [0, 0.0001, 1]) {
    const { e, m, d } = tick(a, b, 1, spec.capacityKWh - room);
    const mirror = tick(b, a, 0, spec.capacityKWh - room);
    expect(d.axleFrontNm + d.axleRearNm).toBe(0);
    expect(e.serviceN).toBe(14300);
    expect(e.regenKW).toBeCloseTo(Math.min(320, (room * 3600) / dt / spec.recovery), 6);
    expect(m.front.regenN).toBeCloseTo(mirror.m.rear.regenN);
    expect(m.rear.regenN).toBeCloseTo(mirror.m.front.regenN);
    expect(m.front.regenN).toBeLessThanOrEqual(7000);
    expect(m.rear.regenN).toBeLessThanOrEqual(5600);
    if (room) {
      expect(m.front.regenN).toBeGreaterThan(0);
      expect(m.rear.regenN).toBeGreaterThan(0);
    } else expect(e.frictionN).toBe(e.serviceN);
  }
  const low: Contact[] = [
    [1, 5000, 1000],
    [2, 5000, 1000],
  ];
  expect(tick([a[1]!], low, 0).e.regenKW).toBe(0);
  expect(tick([], [], 0).e.recoveredKWh).toBe(0);
});

it('installs the distributed mass before the first circuit impulse, including a preset change', async () => {
  const { HeadlessSimulation } = await import('../src/core/simulation');
  const { circuitLayout } = await import('../src/shared/circuit/track');
  const { straight } = await import('../dev/legends/straight');
  const sim = await HeadlessSimulation.create({
    layout: circuitLayout(straight(), 350),
    presetId: p.id,
    drivingMode: 'Sport',
  });
  try {
    const body = sim['rig']['chassisBody'];
    expect(body.mass()).not.toBeCloseTo(p.massKg);
    sim.loadPreset(p, true);
    expect(sim.getSnapshot().tick).toBe(0);
    expect(body.mass()).toBeCloseTo(p.massKg);
    expect(body.localCom().y).toBeCloseTo(p.comOffsetYM, 6);
    expect(body.localCom().z).toBeCloseTo(p.comOffsetZM, 6);
    const inertia = chassisInertia(p);
    const installed = body.principalInertia();
    for (const axis of ['x', 'y', 'z'] as const)
      expect(installed[axis] / inertia[axis]).toBeCloseTo(1, 5);
  } finally {
    sim.dispose();
  }
});
