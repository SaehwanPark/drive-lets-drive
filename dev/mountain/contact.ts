// Run once from the candidate, passing a clean checkout of the parent revision.
// Only the bench and controller in that checkout generate the frozen 79A tape.
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import type { CircuitDriver as Driver } from '../../src/core/competition/driver';
import { TrackPosition } from '../../src/shared/circuit/track';
import { bench } from './bench';
import { hairpin } from './hairpin';

const root = process.argv[2];
assert(root, 'Pass the 79B baseline worktree');
const git = (...args: string[]) =>
  execFileSync('git', ['-C', root, ...args], { encoding: 'utf8' }).trim();
assert.equal(git('rev-parse', 'HEAD'), '43b3629387337e5658f5a070d1054df0f780d5b6');
assert.equal(git('status', '--porcelain'), '');
const source = (file: string) => pathToFileURL(resolve(root, file)).href;
const { bench: baseline }: { bench: typeof bench } = await import(source('dev/mountain/bench.ts'));
const { CircuitDriver }: { CircuitDriver: typeof Driver } = await import(
  source('src/core/competition/driver.ts')
);

type Pedals = [gas: number, steer: number, brake: number];
type Rig = Awaited<ReturnType<typeof bench>>;
const tape: Pedals[] = [];
const ref = await baseline('gc8', hairpin(1));
try {
  ref.stage(34, 110);
  const loc = new TrackPosition(ref.track, 110);
  const driver = new CircuitDriver(ref.track, 731);
  while (tape.length < 1600) {
    loc.update(ref.v.position);
    if (loc.s >= 170) break;
    const { throttle, steer, brake } = driver.roll({ loc, state: ref.v, spec: ref.p }, 34 / 3.6);
    tape.push([throttle, steer, brake]);
    ref.drive(throttle, steer, brake);
  }
} finally {
  ref.sim.dispose();
}
const digest = (rows: Pedals[]) =>
  createHash('sha256').update(new Float64Array(rows.flat())).digest('hex');
assert.equal(digest(tape), '1c65d9af1bcd43392e97a09dde454b1c8a849f642ad42b00310c232c803597ae');
const k = 772;
const entry = Array.from({ length: 1800 }, (_, i): Pedals =>
  i < 60 ? [0, 0, 0.19] : i < k ? tape[i]! : [0.85, tape[i]?.[1] ?? 0, 0],
);
console.log(JSON.stringify({ tape: digest(tape), entry: digest(entry) }));

function sample({ v, sim }: Rig) {
  const rig = sim['rig'],
    filtered = rig['inputAssistState'],
    drive = rig['scratchDriveOut'];
  const wheels = v.wheels.map((w) => [
    w.normalLoadN,
    w.driveTorqueNm,
    w.longitudinalForceN,
    w.lateralForceN,
    w.slipRatio,
    w.slipAngleRad,
  ]);
  return {
    speed: v.speedKmh,
    gear: v.gear,
    rpm: v.engineRpm,
    steer: [
      filtered.smoothedSteerNorm,
      v.steeringAngleRad,
      v.wheels[0].steerAngleRad,
      v.wheels[1].steerAngleRad,
    ],
    yaw: v.yawRateRadS,
    slip: v.slipAngleDeg,
    g: [v.weightTransfer.longG, v.weightTransfer.latG],
    coast: [drive.engineBrakeFrontExtraN, drive.engineBrakeRearExtraN],
    pedals: [v.engineLoad, rig['scratchProcessedInput'].brake, v.tractionThrottle],
    assists: [filtered.absFactor, rig['drivetrainState'].tcsFactor, v.countersteerRad],
    wheels,
  };
}

const staged = new Map<string, string>();
type Trial = 'entry' | 'brake' | 'power' | 'reverseSteer';
async function run(create: typeof bench, trial: Trial) {
  const turn = trial === 'entry';
  const r = await create('evo6', turn ? hairpin(1) : undefined);
  const { p, sim, v, track } = r;
  try {
    const index = turn ? 110 : 350;
    r.stage(turn ? 34 : 12 * 3.6, index);
    const initial = JSON.stringify([
      v.position,
      v.rotation,
      v.linearVelocity,
      v.angularVelocity,
      v.gear,
      v.engineRpm,
      v.steeringAngleRad,
    ]);
    if (staged.has(trial)) assert.equal(initial, staged.get(trial));
    staged.set(trial, initial);
    const loc = new TrackPosition(track, index);
    loc.update(v.position);
    let distance = 0,
      steerFlip = 0,
      yawFlip = 0,
      abs = 0,
      tcs = 0,
      light = 0,
      unloadedNm = 0;
    let minAbs = 1,
      minTcs = 1,
      maxOffset = 0;
    const targets = turn ? [130, 160, 210] : [];
    const crossings: number[][] = [];
    const snapshots = [];
    const count = turn ? entry.length : trial === 'power' ? 120 : 240;
    let ticks = 0;
    for (let i = 0; i < count; i++) {
      const raw: Pedals = turn
        ? entry[i]!
        : trial === 'brake'
          ? [0, 0, 1]
          : trial === 'power'
            ? [1, 0, 0]
            : [0.22, i < 120 ? 0.25 : -0.3, 0];
      const { x, z } = v.position,
        from = loc.s,
        y = loc.lateral,
        speed = v.speedKmh;
      const { front, rear } = r.drive(...raw);
      ticks++;
      assert(Math.abs(front - rear) < 1e-6);
      loc.update(v.position);
      distance += Math.hypot(v.position.x - x, v.position.z - z);
      maxOffset = Math.max(maxOffset, Math.abs(loc.lateral));
      if (v.groundedWheels !== 4) light++;
      for (const w of v.wheels)
        if (!w.grounded) {
          unloadedNm = Math.max(unloadedNm, Math.abs(w.driveTorqueNm!));
          assert(w.longitudinalForceN === 0 && w.lateralForceN === 0);
        }
      abs += Number(v.absActive);
      tcs += Number(v.tcsActive);
      minAbs = Math.min(minAbs, sim['rig']['inputAssistState'].absFactor);
      minTcs = Math.min(minTcs, sim['rig']['drivetrainState'].tcsFactor);
      if (trial === 'reverseSteer' && i >= 120) {
        if (!steerFlip && v.wheels[0].steerAngleRad < 0) steerFlip = i - 119;
        if (!yawFlip && v.yawRateRadS < 0) yawFlip = i - 119;
      }
      if (targets.length && loc.s >= targets[0]!) {
        const s = targets.shift()!;
        const t = (s - from) / (loc.s - from);
        crossings.push([s, y + t * (loc.lateral - y), speed + t * (v.speedKmh - speed)]);
      }
      const end = turn ? !targets.length : trial === 'brake' ? v.speedMs <= 1 : i === count - 1;
      if (end || (turn ? [59, k - 1, k + 11, k + 119].includes(i) : [11, 59, 119, 131].includes(i)))
        snapshots.push({ i, raw, s: loc.s, y: loc.lateral, ...sample(r) });
      if (end) break;
    }
    const meta = p.mountain!;
    console.log(
      JSON.stringify({
        trial,
        p: meta.physics,
        v: meta.version,
        ticks,
        distance,
        light,
        unloadedNm,
        abs,
        tcs,
        minAbs,
        minTcs,
        maxOffset,
        steerFlip,
        yawFlip,
        crossings,
        snapshots,
      }),
    );
    assert(!targets.length && maxOffset < 12 && (trial !== 'brake' || v.speedMs <= 1));
  } finally {
    sim.dispose();
  }
}

for (const trial of ['entry', 'brake', 'power', 'reverseSteer'] as const) {
  await run(baseline, trial);
  await run(bench, trial);
}
