import { describe, expect, it } from 'vitest';
import { legendPreset } from '../src/shared/circuit/legends';
import { TrackDynamics, aerodynamicLoads } from '../src/physics/track-dynamics';
import { chassisInertia } from '../src/physics/chassis-load';

const p = legendPreset('evo'),
  track = p.track!,
  battery = track.electric!,
  hybrid = track.hybrid!,
  eta = p.drivetrain.drivetrainEfficiency,
  radius = p.wheelRadiusM,
  dt = 1 / 120;
function bench(initialKWh = battery.initialKWh) {
  const d = new TrackDynamics({ ...track, electric: { ...battery, initialKWh } });
  const h = d.sprint!,
    e = d.electric!;
  function step(
    kmh: number,
    {
      gas = 1,
      gear = 7,
      from = gear,
      brake = 0,
      left = kmh / 3.6,
      leftGrip = 20000,
      rearGrip = 20000,
      steer = 0,
      yaw = 0,
    }: Partial<
      Record<
        'gear' | 'from' | 'gas' | 'brake' | 'left' | 'leftGrip' | 'rearGrip' | 'steer' | 'yaw',
        number
      >
    > = {},
  ) {
    const speed = kmh / 3.6;
    const out = {
      frontLeftTorqueNm: 0,
      frontRightTorqueNm: 0,
      rearLeftTorqueNm: 0,
      rearRightTorqueNm: 0,
      engineBrakeRearExtraN: 0,
      tcsActive: false,
      shiftedFrom: from,
      shiftedTo: gear,
    };
    Object.assign(d.input, { speed, throttle: gas, rpm: 2600, brake, lateral: yaw * speed });
    h.steer = steer;
    h.yaw = yaw;
    h.yawInertia = chassisInertia(p).y;
    h.resetContacts();
    for (const i of [0, 1, 2, 3] as const)
      h.observe(i, i === 0 ? left : speed, i === 0 ? leftGrip : i === 1 ? 20000 : rearGrip, 20000);
    d.drive(p, out, dt);
    expect(out.frontLeftTorqueNm).toBe(out.frontRightTorqueNm);
    expect(out.rearLeftTorqueNm + out.rearRightTorqueNm).toBeCloseTo(h.rear.torqueNm, 9);
    for (const i of [0, 1] as const) {
      const base = brake * p.brakeForceMaxN * p.frontBrakeBias * 0.5;
      h.contact(
        i,
        out.frontLeftTorqueNm / radius,
        Math.min(h.wheels[i].gripN, h.serviceDemand(i, base)),
        0,
      );
    }
    h.settle(p, dt);
    expect(h.crankKW + h.compressorKW + h.crankNm).toBe(0);
    expect(h.outputKW).toBeLessThanOrEqual(track.powerKW + 1e-8);
    const axle = h.rear;
    const disc =
      (axle.left.serviceN * Math.abs(axle.left.treadMs) +
        axle.right.serviceN * Math.abs(axle.right.treadMs)) /
      1000;
    expect(h.outputKW).toBeCloseTo(
      h.wheelKW +
        h.frontSlipKW +
        h.rearSlipKW +
        h.gearLossKW +
        h.clutchLossKW +
        axle.inertiaKW +
        axle.integrationKW +
        axle.lockKW +
        axle.rollingKW +
        axle.handKW +
        disc +
        h.engineBrakeKW,
      8,
    );
    expect(h.generatorKW).toBeLessThanOrEqual(hybrid.generatorKW + 1e-8);
    expect(e.motorKW).toBeCloseTo(h.frontKW, 9);
    expect(e.serviceN).toBeCloseTo(e.regenN + e.frictionN, 9);
    expect(e.energyKWh).toBeCloseTo(initialKWh + e.recoveredKWh - e.deliveredKWh - e.lossesKWh, 10);
    return out;
  }
  return { d, h, e, step };
}
describe('919 Evo single front MGU', () => {
  it('installs the full mass before input and keeps transfers on recovery until restart', async () => {
    const { HeadlessSimulation } = await import('../src/core/simulation');
    const { circuitLayout } = await import('../src/shared/circuit/track');
    const { straight } = await import('../dev/legends/straight');
    const sim = await HeadlessSimulation.create({
      layout: circuitLayout(straight(), 350),
      presetId: p.id,
      drivingMode: 'Sport',
    });
    try {
      sim.loadPreset(p, true);
      const body = sim['rig']['chassisBody'];
      expect(body.mass()).toBeCloseTo(949);
      expect(body.localCom().z).toBeCloseTo(0.052, 6);
      expect(body.localCom().y).toBeCloseTo(p.comOffsetYM, 6);
      const inertia = chassisInertia(p);
      for (const axis of ['x', 'y', 'z'] as const)
        expect(body.principalInertia()[axis] / inertia[axis]).toBeCloseTo(1, 5);
      const before = sim['rig']['dynamics']!.sprint!.electric;
      before.supply(200, dt);
      before.harvest(50, dt);
      sim.recoverCircuit(350);
      const restored = sim.getSnapshot().track!.electric!;
      for (const field of ['energyKWh', 'deliveredKWh', 'recoveredKWh', 'lossesKWh'] as const)
        expect(restored[field]).toBe(before[field]);
      expect(restored.motorKW).toBe(0);
      sim.reset();
      expect(sim.getSnapshot().track!.electric!.energyKWh).toBe(6);
    } finally {
      sim.dispose();
    }
  });
  it('uses one differential speed and both contacts, including in rear torque cuts', () => {
    const { step, h, e } = bench();
    const shift = step(200, { gear: 4, from: 3, left: 60 });
    expect(shift.rearLeftTorqueNm).toBe(0);
    expect(h.frontKW).toBeCloseTo(hybrid.frontKW, 8);
    const [l, r] = h.wheels;
    expect(e.motorRpm).toBeCloseTo(
      ((l.treadMs + r.treadMs) * 15 * hybrid.frontRatio) / (radius * Math.PI),
      8,
    );
    expect(h.frontKW).toBeCloseTo((h.mguTorqueNm * e.motorRpm * Math.PI) / 30000, 8);
    for (let i = 1; i < 6; i++) step(200, { gear: 4 });
    expect(h.clutch).toBe(0);
    step(200, { gear: 4, leftGrip: 1000 });
    expect(h.clutch).toBeGreaterThan(0);
    expect(h.wheels[0].driveN).toBeCloseTo(1000);
    expect(h.wheels[1].driveN).toBeCloseTo(1000);
    step(200, { gear: 4, leftGrip: 0 });
    expect(h.frontKW).toBe(0);
    expect(h.engineKW).toBeGreaterThan(0);
  });
  it('uses temporary assistance and prices only transmitted power, including simultaneous exhaust recovery', () => {
    const { step, h } = bench(4);
    step(160, { gear: 3, gas: 0.65 });
    expect(h.engineKW).toBeGreaterThan(0);
    expect(h.frontKW).toBe(0);
    expect(h.generatorKW).toBeGreaterThan(0);
    h.boost = 1;
    step(160, { gear: 3 });
    const steady = h.frontKW;
    step(160, { gear: 3, rearGrip: 500 });
    expect(h.frontKW).toBeGreaterThan(steady);
    expect(h.generatorKW).toBeGreaterThan(0);
    step(160, { gear: 3, leftGrip: 0, rearGrip: 0 });
    expect(h.frontKW + h.generatorKW + h.engineKW).toBe(0);
    step(160, { gear: 3, gas: 0 });
    expect(h.engineBrakeKW).toBeGreaterThan(0);
    expect(h.electric.regenKW).toBe(0);
  });
  it('limits by shaft speed and power without a 369.4 km/h velocity clamp', () => {
    const { step, h, e } = bench();
    h.boost = 1;
    step(369.4);
    expect(h.outputKW).toBeCloseTo(track.powerKW, 8);
    expect(h.crankRpm).toBeLessThan(p.drivetrain.maxRpm);
    expect(e.motorRpm).toBeLessThan(hybrid.sprintAxle!.maxRpm);
    expect(h.governor).toBe(1);
    const high = bench(),
      beyond = bench();
    high.step(390);
    expect(high.h.engineKW).toBe(0);
    expect(high.h.frontKW).toBeGreaterThan(0);
    beyond.step(460);
    expect(beyond.h.outputKW).toBe(0);
  });
  it('uses the opening balance and cannot spend the current exhaust deposit or reverse on KERS', () => {
    const { step, h, e } = bench(0);
    expect(step(0, { gear: 1 }).frontLeftTorqueNm).toBe(0);
    expect(h.clutchLossKW).toBeGreaterThan(0);
    expect(e.energyKWh).toBe(0);
    const moving = bench(0);
    expect(moving.step(120, { gear: 2 }).frontLeftTorqueNm).toBe(0);
    expect(moving.e.energyKWh).toBeGreaterThan(0);
    expect(moving.step(120, { gear: 2 }).frontLeftTorqueNm).toBeGreaterThan(0);
    const rev = bench(4);
    const out = rev.step(-15, { gear: -1 });
    expect(out.rearLeftTorqueNm).toBeLessThan(0);
    expect(out.frontLeftTorqueNm + rev.h.generatorKW + rev.e.regenKW).toBe(0);
  });
  it('keeps four brake requests independent of common KERS and preserves their axle sums under yaw trim', () => {
    const room = bench(4),
      full = bench();
    for (const b of [room, full]) {
      b.step(160, { gear: 3, brake: 0.4, steer: 0.04, left: 43 });
      const w = b.h.wheels;
      expect(b.h.brakeYawNm).toBeGreaterThan(0);
      expect(b.h.outputKW + b.h.generatorKW).toBe(0);
      expect(w[0].serviceN + w[1].serviceN).toBeCloseTo(
        0.4 * p.brakeForceMaxN * p.frontBrakeBias,
        8,
      );
      expect(w[2].serviceN + w[3].serviceN).toBeCloseTo(
        0.4 * p.brakeForceMaxN * (1 - p.frontBrakeBias),
        8,
      );
      expect(w[0].serviceN).toBeGreaterThan(w[1].serviceN);
      expect(w[0].regenN).toBe(w[1].regenN);
      expect(w[2].regenN + w[3].regenN).toBe(0);
    }
    expect(full.h.wheels.map((w) => w.serviceN)).toEqual(room.h.wheels.map((w) => w.serviceN));
    expect(full.e.regenN).toBe(0);
    expect(room.e.regenKW * eta).toBeCloseTo(hybrid.frontKW, 8);
    const moment = room.h.brakeYawNm;
    room.step(160, { gear: 3, brake: 0.4, steer: -0.04 });
    expect(room.h.brakeYawNm).toBeCloseTo(-moment, 8);
    room.step(160, { brake: 0.4, leftGrip: 700 });
    expect(room.e.regenN).toBeCloseTo(1400);
    room.step(160, { brake: 0.4, leftGrip: 0 });
    expect(room.e.regenN).toBe(0);
    expect(room.e.frictionN).toBeGreaterThan(0);
    room.step(5, { brake: 0.1 });
    expect(room.e.regenN).toBe(0);
    const last = bench(6 - 1e-8);
    last.step(160, { brake: 0.4 });
    expect(last.e.energyKWh).toBeCloseTo(6, 10);
    expect(last.e.regenKW).toBeCloseTo((1e-8 * 3600) / (dt * battery.recovery), 7);
  });
  it('moves both aerodynamic devices together and closes them on braking', () => {
    const { step, e, h, d } = bench();
    e.opening = 1;
    e['steady'] = 0.55;
    const measure = () => {
      aerodynamicLoads(track, p.dragAreaCdA, 80 ** 2, d);
      return [d.frontDownN, d.rearDownN, d.dragN];
    };
    step(288);
    const open = measure();
    expect(h.ventRad).toBe(0);
    step(288, { gas: 0, brake: 0.4 });
    expect(e.opening).toBe(0);
    expect(h.ventRad).toBeCloseTo(0.105);
    measure().forEach((value, i) => expect(open[i]! / value).toBeCloseTo(i === 2 ? 0.73 : 0.76, 8));
  });
});
