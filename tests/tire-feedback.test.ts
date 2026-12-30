import { expect, it } from 'vitest';
import { HeadlessSimulation } from '../src/core/simulation';
import { WHITEBOX_TEST_TRACK } from '../src/data/whitebox-track';
import { makeInput } from '../dev/headless/scenarios';
import { rollingError } from '../dev/headless/rolling-check';
import { SkidMarkPool } from '../src/renderer/skid-marks';
import { VEHICLE_PRESETS } from '../src/shared/presets';
import { applyUpgradeLoadout } from '../src/shared/upgrades';
import { skidPressure } from '../src/shared/skid-contact';
import { isRollingSpeed, rollingGrip, tireCue } from '../src/shared/tire-feedback';

const track = {
  ...WHITEBOX_TEST_TRACK,
  halfExtentM: 1000,
  testBoxSpawnPos: { x: 800, y: 5.5, z: 800 },
  walls: [],
  curbs: [],
  cones: [],
  surfacePads: [],
};

it('protects the whole displayed 65 km/h band and fades continuously to unassisted tires', () => {
  expect(isRollingSpeed(65.49 / 3.6)).toBe(true);
  expect(isRollingSpeed(65.51 / 3.6)).toBe(false);
  expect(rollingGrip(66 / 3.6)).toBe(1);
  expect(rollingGrip(85 / 3.6)).toBe(0);
  for (let i = 66; i < 85; i++) {
    const delta = rollingGrip(i / 3.6) - rollingGrip((i + 1) / 3.6);
    expect(delta).toBeGreaterThan(0);
    expect(delta).toBeLessThan(0.08);
  }
});

it('clears scrub on regaining elastic grip even when combined utilization stays high', async ({
  onTestFinished,
}) => {
  const sim = await HeadlessSimulation.create({ layout: track });
  onTestFinished(() => sim.dispose());
  const v = { ...structuredClone(sim.getSnapshot()) };
  v.speedMs = 25;
  v.groundedWheels = 4;
  v.engineLoad = 1;
  v.maxGripUtilization = 1;
  for (const w of v.wheels) w.grounded = true;
  const wheel = v.wheels[0];
  wheel.gripUtilization = 1;
  for (const limit of [0.1, 0.12]) {
    const sequence = [limit, limit + 0.02, limit + 0.005, limit, 0.06].map((slip) => {
      wheel.slipRatio = slip;
      return (v.tireCue = tireCue(v, 1, limit));
    });
    expect(sequence).toEqual(['quiet', 'scrub', 'scrub', 'quiet', 'quiet']);
  }
  // Loading one tire and steering another is not a single slipping contact.
  const other = v.wheels[1];
  other.slipAngleRad = 0.07;
  expect(tireCue(v, 1, 0.1)).toBe('quiet');
  other.gripUtilization = 0.8;
  expect(tireCue(v, 1, 0.1)).toBe('scrub');
  other.slipAngleRad = 0;
  other.slipRatio = -0.07;
  v.brakingLightsOn = true;
  expect(tireCue(v, 1, 0.1)).toBe('scrub');
});

it('keeps wheelspin distinct from drag and stops depositing rubber on recovery', async ({
  onTestFinished,
}) => {
  const sim = await HeadlessSimulation.create({ layout: track });
  const marks = new SkidMarkPool();
  onTestFinished(() => {
    marks.dispose();
    sim.dispose();
  });
  const v = { ...structuredClone(sim.getSnapshot()), groundedWheels: 1 };
  const wheel = v.wheels[0];
  wheel.grounded = true;
  wheel.normalLoadN = 3600;
  wheel.gripUtilization = 1;
  wheel.slipRatio = 0.25;
  for (const cue of ['quiet', 'scrub', 'lock'] as const) {
    v.tireCue = cue;
    expect(skidPressure(v)).toBe(0);
    marks.update(v);
  }
  expect(marks.mesh.count).toBe(0);
  v.tireCue = 'spin';
  expect(skidPressure(v)).toBe(1);
  marks.update(v);
  expect(marks.mesh.count).toBe(1);

  wheel.slipRatio = -0.25;
  v.tireCue = 'lock';
  expect(skidPressure(v)).toBeGreaterThan(0);
  v.tireCue = 'slide';
  expect(skidPressure(v)).toBe(0);
  wheel.slipAngleRad = -0.2;
  expect(skidPressure(v)).toBeGreaterThan(0);
  v.tireCue = 'quiet';
  wheel.worldPos.z -= 1;
  marks.update(v);
  expect(skidPressure(v)).toBe(0);
  expect(marks.mesh.count).toBe(1);
});

it('recovers tuned cars already spinning as they decelerate across 65 km/h', async ({
  onTestFinished,
}) => {
  const sim = await HeadlessSimulation.create({
    seed: 20261219,
    layout: track,
  });
  onTestFinished(() => sim.dispose());
  // Recorded launch, then full left with handbrake, then service brake.
  for (const [id, mode, turnTick, brakeTick, digital, response, countersteer] of [
    ['awd_rally', 'Drift', 1199, 1380, true, 50, 100],
    ['rr_classic', 'Comfort', 1320, 1740, false, 150, 0],
  ] as const) {
    const { preset } = applyUpgradeLoadout(VEHICLE_PRESETS[id], {
      turbo: 2,
      brakes: 2,
      tires: 2,
      suspension: 2,
    });
    sim.loadPreset(preset);
    sim.setDrivingMode(mode);
    sim.reset(20261219);
    const v = sim.getSnapshot();
    const input = makeInput(0, 0, 0, 0, digital);
    input.keyboardResponse = 150;
    input.assists = { response, stability: 0, countersteer };
    let sideways = false;
    for (let i = 0; i < 2200; i++) {
      input.throttle = Number(i >= 120 && i < turnTick);
      input.steer = Number(i >= turnTick);
      input.handbrake = Number(i >= turnTick && i < brakeTick);
      input.brake = Number(i >= brakeTick);
      sim.step(input);
      if (i < turnTick) continue;
      if (v.speedKmh >= 85 && Math.abs(v.slipAngleDeg) > 45) sideways = true;
      const issue = rollingError(v, preset.tire.slipRatioPlateauStart);
      if (issue) throw Error('tick ' + v.tick + ' ' + issue);
      if (v.speedKmh < 20) break;
    }
    expect(sideways).toBe(true);
    expect(v.speedKmh).toBeLessThan(20);
    expect(v.totalCollisions).toBe(0);
  }
});

it('keeps the skills course quiet and leaves real high-speed slides and locking visible', async () => {
  const sim = await HeadlessSimulation.create({
    layout: track,
  });
  const marks = new SkidMarkPool();
  try {
    for (const [car, input, expected] of [
      ['ff_compact', makeInput(0, 0, 1), 'slide'],
      // The SiR service brake reaches scrub but stays below lock. A harder
      // service brake and a held rear handbrake must still leave marks.
      ['ff_compact', makeInput(0, 1), 'scrub'],
      ['ff_exec', makeInput(0, 1), 'lock'],
      ['ff_compact', makeInput(0, 0, 0, 1), 'lock'],
    ] as const) {
      sim.loadPreset(VEHICLE_PRESETS[car]);
      for (const entry of [50, 95]) {
        sim.reset();
        const v = sim.getSnapshot();
        for (let i = 0; i < 1600 && v.speedKmh < entry; i++) sim.step(makeInput(1));
        expect(v.speedKmh).toBeGreaterThanOrEqual(entry);
        const cues = new Set<string>();
        const version = marks.mesh.instanceMatrix.version;
        const { wheelRadiusM, tire } = sim.getPreset();
        let rollingSpeedError = 0;
        // Follow a genuine high-speed slide back down through the same band.
        const braking = makeInput(0, 1, input.steer);
        for (let i = 0; i < 120 || (i < 600 && v.speedKmh > 40); i++) {
          sim.step(i < 120 ? input : braking);
          const problem = rollingError(v, tire.slipRatioPlateauStart);
          if (problem) throw Error(problem + ' at tick ' + v.tick);
          if (isRollingSpeed(v.speedMs) && input.steer === 0 && v.forwardSpeedMs > 4)
            for (const w of v.wheels)
              rollingSpeedError = Math.max(
                rollingSpeedError,
                Math.abs(w.angularVelocity * wheelRadiusM - v.forwardSpeedMs),
              );
          cues.add(v.tireCue);
          marks.update(v);
        }
        expect(v.speedKmh).toBeLessThanOrEqual(40);
        expect(v.tireCue).toBe('quiet');
        expect(rollingSpeedError).toBeLessThan(0.25);
        if (entry === 50) {
          expect([...cues]).toEqual(['quiet']);
          expect(marks.mesh.instanceMatrix.version).toBe(version);
        } else if (expected === 'scrub') {
          expect([...cues]).toEqual(['scrub', 'quiet']);
          expect(marks.mesh.instanceMatrix.version).toBe(version);
        } else {
          expect(cues).toContain(expected);
          expect(marks.mesh.instanceMatrix.version).toBeGreaterThan(version);
        }
      }
    }
    const v = { ...structuredClone(sim.getSnapshot()) };
    v.speedMs = 25;
    v.engineLoad = 1;
    v.brakingLightsOn = false;
    v.slipAngleDeg = 0;
    v.maxGripUtilization = 1;
    v.tireCue = 'quiet';
    for (const w of v.wheels) {
      w.slipRatio = 0;
      w.slipAngleRad = 0;
    }
    const observed = [0.19, 0.21, 0.19, 0.205, 0.17, 0.14].map((r) => {
      v.wheels[0].slipRatio = r;
      return (v.tireCue = tireCue(v, 1, 0.1));
    });
    expect(observed).toEqual(['scrub', 'spin', 'spin', 'spin', 'spin', 'scrub']);
    v.tireCue = 'slide';
    v.slipAngleDeg = 21;
    v.speedMs = 65 / 3.6;
    expect(tireCue(v, 1, 0.1)).toBe('quiet');
  } finally {
    marks.dispose();
    sim.dispose();
  }
});
