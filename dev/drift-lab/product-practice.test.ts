// Isolated product entry-point test, intentionally outside normal Vitest suite.
// The route-aware controller below is ONLY a test driver supplying actual
// keyboard states and the same keyThrottle pedal used by InputAdapter.
import { it, expect } from 'vitest';
import { readFileSync, mkdirSync, writeFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { parseTrack, TrackPosition } from '../../src/shared/circuit/track';
import { PracticeTimer } from '../../src/shared/circuit/practice';
import { mountainSection } from '../../src/shared/mountain';
import { mountainSimulation, replayMountainPractice } from '../../src/mountain-simulation';
import { keyThrottle } from '../../src/input/key-throttle';
import { Drift } from '../../src/shared/drift-input';
import { applyReplaySample, parseReplayDocument } from '../../src/core/replay';
import { computeMaxSteerAngleRad } from '../../src/physics/input-assist';
import { clamp, radToDeg, yawFromQuat } from '../../src/shared/math';
import type { VehicleSnapshot, RawInputFrame } from '../../src/shared/types';
import type { MountainCar } from '../../src/shared/mountain-cars';
import { makeInput } from '../headless/scenarios';
import { targetPoint, type LabCourse } from './course';

const track = parseTrack(JSON.parse(readFileSync('public/circuits/haruna.json', 'utf8')), 'haruna');
const drill = 'switchbacks';
const start = new PracticeTimer(track, mountainSection(track, drill)).start;
const course: LabCourse = {
  track,
  entry: track.points[2133]!.s,
  apex: track.points[2155]!.s,
  exit: track.points[2178]!.s,
  spec: { radiusM: 50, approachM: 45, halfWidthM: 3, recoveryM: 12 },
};
const target = 62;
const lead = Number(process.env.DRIFT_PRODUCT_LEAD_M ?? 7.5);
type Sim = Awaited<ReturnType<typeof mountainSimulation>>;
function sample(sim: Sim, loc: TrackPosition, raw: Readonly<RawInputFrame>, i: number) {
  const v = sim.getSnapshot(),
    f = sim.driftPhysics;
  return {
    tick: v.tick,
    i,
    s: loc.s,
    lateral: loc.lateral,
    x: v.position.x,
    z: v.position.z,
    kph: v.speedKmh,
    beta: v.slipAngleDeg,
    yaw: v.yawRateRadS,
    steer: raw.steer,
    throttle: raw.throttle,
    brake: raw.brake,
    bits: raw.driftInput ?? 0,
    angle: radToDeg(v.steeringAngleRad),
    arm: f.arm,
    gain: f.gain,
    support: f.support,
    action: sim.drift.action,
    phase: sim.drift.intent.phase,
    ground: v.groundedWheels,
    hits: v.totalCollisions,
    penalty: v.penalty ?? null,
    wheel: v.wheels.map((w) => ({
      alpha: radToDeg(w.slipAngleRad),
      use: w.gripUtilization,
      load: w.normalLoadN,
      fx: w.longitudinalForceN,
      fy: w.lateralForceN,
      steer: radToDeg(w.steerAngleRad),
      surface: w.surface,
    })),
  };
}
type Row = ReturnType<typeof sample>;
function physical(rows: readonly Row[]) {
  return rows.map((r) => {
    const { arm: _a, gain: _g, support: _s, action: _ac, phase: _p, ...rest } = r;
    return rest;
  });
}
function metric(rows: readonly Row[], stop: string) {
  const r = rows.filter((x) => x.i >= 0);
  let count = 0,
    joint = 0;
  for (const x of r) {
    const yes =
      Math.abs(x.beta) >= 5 &&
      Math.max(x.wheel[2]!.use, x.wheel[3]!.use) >= 0.9 &&
      Math.max(Math.abs(x.wheel[2]!.alpha), Math.abs(x.wheel[3]!.alpha)) >= 3 &&
      x.kph >= 28.8 &&
      x.ground === 4 &&
      x.wheel.every((w) => w.surface === 'asphalt');
    count = yes ? count + 1 : 0;
    joint = Math.max(joint, count);
  }
  const last = r.at(-1)!;
  return {
    stop,
    entry: rows.find((x) => x.i === -1 && x.tick === r[0]!.tick - 1)?.kph ?? r[0]!.kph,
    peakBeta: Math.max(...r.map((x) => Math.abs(x.beta))),
    joint,
    maxOffset: Math.max(...r.map((x) => Math.abs(x.lateral))),
    endS: last.s,
    endSpeed: last.kph,
    endBeta: last.beta,
    endYaw: last.yaw,
    maxArm: Math.max(...r.map((x) => x.arm)),
    maxGain: Math.max(...r.map((x) => x.gain)),
    transfer: r.filter((x) => x.action === 'transfer').length,
    recover: r.filter((x) => x.action === 'recover').length,
  };
}
function desiredSteer(v: Readonly<VehicleSnapshot>, loc: TrackPosition, sim: Sim) {
  const goal = targetPoint(course, loc.s + Math.max(5, v.speedMs * 0.46));
  const err = Math.atan2(v.position.x - goal.x, v.position.z - goal.z) - yawFromQuat(v.rotation);
  return (
    clamp(3.1 * Math.atan2(Math.sin(err), Math.cos(err)), -1, 1) *
    computeMaxSteerAngleRad(v.forwardSpeedMs, sim.getPreset().assist)
  );
}
async function drive(
  car: MountainCar,
  version: 0 | 1 | 2,
  kind: 'grip' | 'assist' | 'cancel',
  tape?: ReadonlyArray<Readonly<RawInputFrame>>,
  hold = 105,
) {
  const sim = await mountainSimulation(
    track,
    start,
    car,
    71,
    version ? drill : undefined,
    version || 1,
  );
  sim.reset();
  const v = sim.getSnapshot(),
    loc = new TrackPosition(track, start);
  let enter = -1,
    stop = 'time',
    heldPedal = 0,
    steer = 0,
    steerUntil = 0,
    sampleIndex = 0;
  const frames: RawInputFrame[] = [],
    rows: Row[] = [];
  try {
    for (let tick = 0; tick < 2200; tick++) {
      loc.update(v.position);
      if (enter < 0 && loc.s >= course.entry - lead) enter = tick;
      const i = enter < 0 ? -1 : tick - enter;
      if (tape && !tape[tick]) {
        stop = 'tape-end';
        break;
      }
      let raw: RawInputFrame;
      if (tape) raw = { ...tape[tick]! };
      else {
        const pressing = kind !== 'grip' && i >= 0 && i < hold;
        const cancel = kind === 'cancel' && i >= 6;
        if (pressing && !cancel) steer = -1;
        else if (tick >= steerUntil) {
          // User-like digital taps (minimum four ticks); never fractional steer.
          const desired = desiredSteer(v, loc, sim);
          const diff = desired - v.steeringAngleRad;
          steer = Math.abs(diff) < 0.012 ? 0 : Math.sign(diff);
          steerUntil = tick + 4;
        }
        const useGas = (i < 0 || kind === 'grip' || i >= 95 || cancel) && v.speedKmh < target + 0.3;
        const brake = v.speedKmh > target + 2.0 ? 1 : 0;
        heldPedal = useGas && !brake ? keyThrottle(heldPedal, v, steer) : 0;
        raw = makeInput(heldPedal, brake, steer, 0, true);
        const side = steer < 0 ? Drift.Right : steer > 0 ? Drift.Left : 0;
        raw.driftInput =
          kind === 'grip'
            ? 0
            : cancel && i === 6
              ? Drift.Enabled | Drift.Cancel
              : Drift.Enabled |
                side |
                (pressing && !cancel ? Drift.Held : 0) |
                (i === 0 ? Drift.Pressed : 0);
      }
      frames.push(raw);
      sim.step(raw);
      loc.update(v.position);
      rows.push(sample(sim, loc, raw, i));
      if (v.totalCollisions || v.penalty || v.uprightDot < 0.75) {
        stop = 'collision';
        break;
      }
      if (
        i >= 0 &&
        (v.groundedWheels < 4 ||
          v.wheels.some((w) => w.surface !== 'asphalt') ||
          Math.abs(loc.lateral) > loc.width)
      ) {
        stop = 'left-asphalt';
        break;
      }
      if (i >= 0 && loc.s >= course.exit + 12) {
        stop = 'exit';
        break;
      }
    }
    if (enter < 0) throw Error('Did not enter actual turn');
    const replay = version ? sim.captureReplay() : undefined;
    if (version === 2 && replay) {
      const parsed = parseReplayDocument(JSON.parse(JSON.stringify(replay)));
      expect(parsed?.driftPractice?.version).toBe(2);
      const player = await replayMountainPractice(track, parsed!);
      try {
        const v2 = player.getSnapshot(),
          pos2 = new TrackPosition(track, start),
          raw2 = makeInput(),
          repeated = [];
        for (let j = 0; j < rows.length; j++) {
          while (sampleIndex < parsed!.samples.length && parsed!.samples[sampleIndex]!.tick === j) {
            applyReplaySample(raw2, parsed!.samples[sampleIndex]!);
            sampleIndex++;
          }
          player.step(raw2);
          pos2.update(v2.position);
          repeated.push(sample(player, pos2, raw2, rows[j]!.i));
        }
        expect(JSON.stringify(repeated)).toBe(JSON.stringify(rows));
      } finally {
        player.dispose();
      }
    }
    return { car, version, kind, enter, stop, frames, rows, summary: metric(rows, stop), replay };
  } finally {
    sim.dispose();
  }
}
it('runs product keyboard practice and versioned replay on the real downhill bend', async () => {
  const cars = (process.env.DRIFT_PRODUCT_CARS ?? 'ae86,nsx').split(',') as MountainCar[];
  const hold = Number(process.env.DRIFT_PRODUCT_HOLD ?? 105);
  const trials = [];
  for (const car of cars) {
    const base = await drive(car, 2, 'grip');
    const ordinary = await drive(car, 0, 'grip', base.frames);
    expect(JSON.stringify(physical(base.rows))).toBe(JSON.stringify(physical(ordinary.rows)));
    expect(base.summary.maxArm).toBe(0);
    trials.push(base, ordinary);
    const assisted = await drive(car, 2, 'assist', undefined, hold);
    const v1 = await drive(car, 1, 'assist', assisted.frames);
    const off = await drive(car, 0, 'assist', assisted.frames);
    expect(JSON.stringify(physical(assisted.rows.slice(0, assisted.enter)))).toBe(
      JSON.stringify(physical(off.rows.slice(0, off.enter))),
    );
    trials.push(assisted, v1, off);
  }
  const cancel = await drive('ae86', 2, 'cancel');
  expect(cancel.rows.find((r) => r.i === 6)?.arm).toBe(0);
  expect(cancel.rows.find((r) => r.i === 6)?.gain).toBe(0);
  trials.push(cancel);
  mkdirSync('artifacts/drift-lab80', { recursive: true });
  const out = process.env.DRIFT_PRODUCT_OUT ?? 'artifacts/drift-lab80/product.json';
  if (!out.startsWith('artifacts/drift-lab80/')) throw Error('Use isolated artifacts');
  writeFileSync(
    out,
    JSON.stringify({
      sha: execFileSync('git', ['rev-parse', 'HEAD'], { encoding: 'utf8' }).trim(),
      start,
      course: { entry: course.entry, apex: course.apex, exit: course.exit },
      trials,
    }),
    { flag: 'wx' },
  );
});

it('keeps the explicit full-course mode versioned, unarmed at rest, and cancels an accepted request', async () => {
  const sim = await mountainSimulation(track, 10, 'nsx', 71, 'full', 2);
  sim.reset();
  const raw = makeInput(0, 0, 1, 0, true);
  try {
    raw.driftInput = Drift.Enabled | Drift.Held | Drift.Pressed | Drift.Left;
    sim.step(raw);
    expect(sim.driftPhysics.arm).toBe(0);
    expect(sim.drift.action).toBe('input');
    let pedal = 0;
    raw.driftInput = 0;
    raw.steer = 0;
    // Real start; accelerate with the actual W-key pedal contract.
    for (let i = 0; i < 850 && sim.getSnapshot().speedKmh < 50; i++) {
      pedal = keyThrottle(pedal, sim.getSnapshot(), 0);
      raw.throttle = pedal;
      sim.step(raw);
    }
    const v = sim.getSnapshot();
    expect(v.speedKmh).toBeGreaterThan(45);
    expect(v.groundedWheels).toBe(4);
    raw.steer = 1;
    raw.throttle = 0;
    raw.driftInput = Drift.Enabled | Drift.Held | Drift.Pressed | Drift.Left;
    sim.step(raw);
    raw.driftInput = Drift.Enabled | Drift.Held | Drift.Left;
    for (let i = 0; i < 6; i++) sim.step(raw);
    expect(sim.driftPhysics.arm).toBeGreaterThan(0);
    raw.driftInput = Drift.Enabled | Drift.Cancel;
    raw.steer = 0;
    sim.step(raw);
    expect(sim.driftPhysics.arm).toBe(0);
    expect(sim.driftPhysics.gain).toBe(0);
    expect(sim.drift.action).toBe('input');
    const recorded = parseReplayDocument(JSON.parse(JSON.stringify(sim.captureReplay())))!;
    expect(recorded.driftPractice).toEqual({
      version: 2,
      car: 'nsx',
      drill: 'full',
      uphill: false,
    });
    const replay = await replayMountainPractice(track, recorded);
    try {
      const data = makeInput();
      let next = 0;
      for (let tick = 0; tick < recorded.totalTicks; tick++) {
        while (recorded.samples[next]?.tick === tick)
          applyReplaySample(data, recorded.samples[next++]!);
        replay.step(data);
      }
      expect(replay.getSnapshot()).toEqual(sim.getSnapshot());
    } finally {
      replay.dispose();
    }
  } finally {
    sim.dispose();
  }
});
