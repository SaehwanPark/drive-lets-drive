import { describe, expect, it } from 'vitest';
import { legendPreset } from '../src/shared/circuit/legends';
import { TrackDynamics } from '../src/physics/track-dynamics';
import { chassisInertia } from '../src/physics/chassis-load';

const p = legendPreset('one');
const track = p.track!;
const battery = track.electric!;
const dt = 1 / 120;
const radius = p.wheelRadiusM;
const eta = p.drivetrain.drivetrainEfficiency;

// A single transmission step with known contacts. Force rejection here is
// after torque allocation, like the combined-slip clamp in VehiclePhysicsRig.
function bench(initialKWh = battery.initialKWh) {
  const d = new TrackDynamics({ ...track, electric: { ...battery, initialKWh } });
  const e = d.electric!,
    h = d.split!;
  function step(
    kmh: number,
    {
      gear = 7,
      from,
      throttle = 1,
      brakeN = 0,
      left = kmh / 3.6,
      leftGrip = 20000,
      peak = 20000,
      accepted = 1,
      rolling = true,
    }: {
      gear?: number;
      from?: number;
      throttle?: number;
      brakeN?: number;
      left?: number;
      leftGrip?: number;
      peak?: number;
      accepted?: number;
      rolling?: boolean;
    } = {},
  ) {
    const out = {
      frontLeftTorqueNm: 0,
      frontRightTorqueNm: 0,
      rearLeftTorqueNm: 0,
      rearRightTorqueNm: 0,
      engineBrakeRearExtraN: 0,
      tcsActive: false,
      shiftedFrom: from ?? gear,
      shiftedTo: gear,
    };
    const speed = kmh / 3.6;
    Object.assign(d.input, { speed, throttle, rpm: 2500, brake: brakeN ? 0.6 : 0 });
    h.resetContacts();
    for (const i of [0, 1, 2, 3] as const) {
      if (rolling && (i || leftGrip)) h.observe(i, i ? speed : left, i ? 20000 : leftGrip, peak);
    }
    d.drive(p, out, dt);
    const torques = [
      out.frontLeftTorqueNm,
      out.frontRightTorqueNm,
      out.rearLeftTorqueNm,
      out.rearRightTorqueNm,
    ];
    for (const i of [0, 1, 2, 3] as const) {
      if (rolling && (i || leftGrip))
        h.contact(
          i,
          (accepted * torques[i]!) / radius,
          brakeN,
          i < 2 ? 0 : out.engineBrakeRearExtraN / 2,
        );
    }
    h.settle(p, dt);
    expect(d.axleFrontNm).toBe(out.frontLeftTorqueNm + out.frontRightTorqueNm);
    expect(d.axleRearNm).toBe(out.rearLeftTorqueNm + out.rearRightTorqueNm);
    expect(h.outputKW).toBeCloseTo(
      h.wheelKW + h.gearLossKW + h.clutchLossKW + h.frontSlipKW + h.rearSlipKW,
      9,
    );
    expect(h.outputKW).toBeCloseTo(h.engineKW + h.crankKW + h.frontKW, 9);
    expect(e.motorKW).toBeCloseTo(h.crankKW + h.frontKW + h.compressorKW, 9);
    expect(h.generatorKW * (h.compressorKW + e.regenKW)).toBe(0);
    expect(e.regenN + e.frictionN).toBeCloseTo(e.serviceN, 9);
    expect(e.energyKWh).toBeCloseTo(initialKWh + e.recoveredKWh - e.deliveredKWh - e.lossesKWh, 11);
    return out;
  }
  return { step, d, e, h };
}

describe('V6 hybrid', () => {
  it('keeps both front reductions independent of the gear, clutch and opposite contact', () => {
    const { h, d, step } = bench();
    const first = step(90, { gear: 1 });
    const second = step(90, { gear: 2, from: 1 });
    expect(second.frontLeftTorqueNm).toBe(first.frontLeftTorqueNm);
    expect(second.frontRightTorqueNm).toBe(first.frontRightTorqueNm);
    expect(d.axleRearNm).toBe(0);
    expect(h.engineKW + h.crankKW).toBe(0);
    expect(h.selectorSec).toBeGreaterThan(0);
    for (let i = 1; i < 14; i++) step(90, { gear: 2 });
    expect(d.axleRearNm).toBe(0);
    expect(d.axleFrontNm).toBeCloseTo(2 * first.frontLeftTorqueNm);
    step(90, { gear: 2 });
    expect(h.clutch).toBeGreaterThan(0);
    expect(h.clutch).toBeLessThan(0.1);
    for (let i = 0; i < 14; i++) step(90, { gear: 2 });
    expect(h.clutch).toBe(1);
    expect(d.axleRearNm).toBeCloseTo((h.engineNm + h.crankNm) * 9.267 * eta);
    expect(h.crankRpm).toBeCloseTo(((h.wheels[2].treadMs / radius) * 9.267 * 30) / Math.PI);
    const fast = step(180, { left: 65 });
    expect((fast.frontLeftTorqueNm * h.wheels[0].treadMs) / radius / eta).toBeCloseTo(120000);
    expect((fast.frontRightTorqueNm * h.wheels[1].treadMs) / radius / eta).toBeCloseTo(120000);
    // Match the previous right contact too. Its slip now drives rotor speed.
    const independent = bench();
    independent.step(180, { left: 65 });
    const reference = bench();
    reference.step(180, { left: 65 });
    for (const loss of [{ leftGrip: 0 }, { left: 104 }]) {
      const limited = independent.step(180, loss);
      expect(limited.frontLeftTorqueNm).toBe(0);
      expect(limited.frontRightTorqueNm).toBe(reference.step(180).frontRightTorqueNm);
    }
    const weak = independent.step(180, { leftGrip: 1000 });
    expect(weak.frontLeftTorqueNm).toBeCloseTo(1000 * radius);
    expect(weak.frontRightTorqueNm).toBe(reference.step(180).frontRightTorqueNm);
  });

  it('opens the standing clutch and bounds only positive demand by each tire’s elastic slip', () => {
    const { h, step } = bench();
    step(0, { gear: 1, throttle: 0 });
    expect(h.clutch).toBe(0);
    const first = step(0, { gear: 1 });
    expect(h.clutch).toBeCloseTo(dt / 0.12);
    expect(first.frontLeftTorqueNm).toBeGreaterThan(0);
    expect(first.rearLeftTorqueNm).toBeGreaterThan(0);
    expect(h.wheelKW).toBe(0);
    expect(h.clutchLossKW).toBeGreaterThan(0);
    const dyno = bench();
    const dry = dyno.step(45, { gear: 1, peak: 5500 });
    expect(dry.frontLeftTorqueNm / radius).toBeCloseTo((5500 * 0.075 * 0.95) / 0.12);
    expect(dry.rearLeftTorqueNm).toBeCloseTo(dry.frontLeftTorqueNm);
    expect(dyno.h.wheels[2].driveSlip).toBeCloseTo(0.075);
    const light = dyno.step(45, { gear: 1, peak: 2750 });
    expect(light.rearLeftTorqueNm).toBeCloseTo(dry.rearLeftTorqueNm / 2);
    expect(dyno.h.frontSlipKW + dyno.h.rearSlipKW).toBeCloseTo(dyno.h.wheelKW * 0.075);
    expect(dyno.h.gearboxSpeed(12.5)).toBeCloseTo(12.5 * 1.075);
    dyno.step(45, { gear: 1, peak: 5500, brakeN: 4000 });
    expect(dyno.e.serviceN).toBe(16000);
    expect(dyno.h.frontSlipKW + dyno.h.rearSlipKW).toBe(0);
    expect(dyno.h.gearboxSpeed(12.5)).toBe(12.5);
  });

  it('bounds the V6, crank and two independent motors and withdraws demand at 352 km/h', () => {
    const { step, h } = bench();
    h.boost = 1;
    step(351.4);
    expect(h.engineKW).toBeCloseTo(422);
    expect(h.crankKW).toBeCloseTo(120);
    expect(h.frontKW).toBeCloseTo(240);
    expect(h.outputKW).toBeCloseTo(782);
    step(351.7);
    expect(h.governor).toBeCloseTo(0.5);
    expect(h.outputKW).toBeCloseTo(391);
    for (const v of [352, 365]) {
      step(v);
      expect(h.outputKW).toBe(0);
    }
    step(135, { gear: 1 });
    expect(h.crankRpm).toBeGreaterThan(11000);
    expect(h.engineKW + h.crankKW).toBe(0);
    expect(h.frontKW).toBeGreaterThan(0);
  });

  it('cannot borrow from exhaust recovery, credits only transmitted work and prices launch slip', () => {
    const { step, h, e } = bench(0);
    const empty = step(0, { gear: 1 });
    expect(empty.frontLeftTorqueNm).toBe(0);
    expect(h.crankNm).toBe(0);
    expect(h.wheelKW).toBe(0);
    expect(h.clutchLossKW).toBeGreaterThan(0);
    step(290);
    expect(h.frontKW + h.crankKW + h.compressorKW).toBe(0);
    expect(h.generatorKW).toBeGreaterThan(0);
    expect(e.energyKWh).toBeCloseTo((h.generatorKW * dt * battery.recovery) / 3600, 12);
    step(290);
    expect(h.frontKW).toBeGreaterThan(0);
    const rejected = bench(5);
    rejected.step(185, { accepted: 0 });
    expect(rejected.h.outputKW + rejected.h.generatorKW).toBe(0);
    expect(rejected.h.compressorKW).toBeGreaterThan(0);
    const reverse = rejected.step(-15, { gear: -1 });
    expect(reverse.rearLeftTorqueNm).toBeLessThan(0);
    expect(rejected.h.frontKW + rejected.h.crankKW + rejected.h.generatorKW).toBe(0);
  });

  it('uses only forward front service work and fills lost recovery with friction, closing DRS', () => {
    for (const room of [0, 0.0001, 2]) {
      const { step, h, e } = bench(battery.capacityKWh - room);
      e.opening = 1;
      step(180, { brakeN: 4000 });
      expect(h.ventRad).toBe(0.49);
      expect(e.opening).toBe(0);
      expect(h.engineBrakeKW).toBeGreaterThan(0);
      expect(e.serviceN).toBe(16000);
      expect(h.wheels[2].regenN + h.wheels[3].regenN).toBe(0);
      expect(e.motorKW + h.outputKW + h.generatorKW).toBe(0);
      expect(e.regenKW).toBeCloseTo(Math.min(240, (room * 3600) / dt / battery.recovery), 6);
      expect(h.frictionKW + e.regenKW).toBeCloseTo(800);
    }
    const { step, h, e } = bench(5);
    step(180, { brakeN: 4000, leftGrip: 0 });
    expect(h.wheels[0].regenN).toBe(0);
    expect(e.regenKW * eta).toBeCloseTo(120);
    step(5, { brakeN: 4000 });
    expect(e.regenKW).toBe(0);
    step(180, { brakeN: 4000, rolling: false });
    expect(e.serviceN + e.regenKW).toBe(0);
  });

  it('installs the ONE before the first impulse, preserving charge on recovery until restart', async () => {
    const { HeadlessSimulation } = await import('../src/core/simulation');
    const { circuitLayout } = await import('../src/shared/circuit/track');
    const { straight } = await import('../dev/legends/straight');
    const { makeInput } = await import('../dev/headless/scenarios');
    const sim = await HeadlessSimulation.create({
      layout: circuitLayout(straight(), 350),
      presetId: p.id,
      drivingMode: 'Sport',
    });
    try {
      sim.loadPreset(p, true);
      const body = sim['rig']['chassisBody'];
      expect(body.mass()).toBeCloseTo(1770);
      expect(body.localCom().y).toBeCloseTo(p.comOffsetYM, 6);
      expect(body.localCom().z).toBeCloseTo(0.132, 6);
      const expected = chassisInertia(p);
      for (const axis of ['x', 'y', 'z'] as const)
        expect(body.principalInertia()[axis] / expected[axis]).toBeCloseTo(1, 5);
      const gas = makeInput(1, 0, 0, 0, false);
      for (let i = 0; i < 12; i++) sim.step(gas);
      const before = sim.getSnapshot().track!.electric!;
      expect(before.energyKWh).toBeLessThan(battery.initialKWh);
      sim.recoverCircuit(350);
      const restored = sim.getSnapshot().track!.electric!;
      expect(restored.energyKWh).toBe(before.energyKWh);
      expect(restored.deliveredKWh).toBe(before.deliveredKWh);
      expect(restored.motorKW).toBe(0);
      sim.reset();
      expect(sim.getSnapshot().track!.electric!.energyKWh).toBe(battery.initialKWh);
    } finally {
      sim.dispose();
    }
  });
});
