// One short pass per condition. The live browser drive is separate.
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { chassisInertia } from '../../../src/physics/chassis-load';
import { recordRevision } from '../../../src/shared/circuit/revisions';
import { parseTrack, TrackPosition } from '../../../src/shared/circuit/track';
import { bench } from '../bench';
import { frozen, type Pedals } from '../frozen';
import { hairpin } from '../hairpin';

const base = '15ffb65a8018fa315fef2ce4ad9d3e06e8ce068d';
const git = (...args: string[]) => execFileSync('git', args, { encoding: 'utf8' }).trim();
const source = git('rev-parse', 'HEAD');
assert.equal(git('status', '--porcelain', '--', 'src', 'public/circuits'), '');
const car = process.argv[3];
assert(car === 'ff_compact' || car === 'ae86' || car === 'nsx');
const id = car;
assert.deepEqual(recordRevision(id), { physics: 7, version: 2 });
const { baseline, entry, k, input } = await frozen(process.argv[2], base);
const course = readFileSync('public/circuits/haruna.json');
const hash = (x: string | Uint8Array) => createHash('sha256').update(x).digest('hex');
const hill = parseTrack(JSON.parse(course.toString()), 'haruna');
type Rig = Awaited<ReturnType<typeof bench>>;
type Trial = 'entry' | 'brake' | 'power' | 'reverseSteer' | 'lift' | 'hold' | 'exit';
const fork = 135;

function commands(name: Trial, i: number): Pedals {
  switch (name) {
    case 'entry':
      return entry[i]!;
    case 'brake':
      return [0, 0, 1];
    case 'power':
      return [1, 0, 0];
    case 'reverseSteer':
      return [0.22, i < 120 ? 0.25 : -0.3, 0];
  }
  if (i < 55) return [0.18, 0.185, 0];
  if (i < 95) return [0, 0.23, 0.18];
  if (i < fork) return [0.21, 0.29, 0];
  return [name === 'hold' ? 0.21 : name === 'lift' ? 0 : 0.8, 0.42, 0];
}

function sample({ v, sim, p }: Rig) {
  const rig = sim['rig'],
    drive = rig['scratchDriveOut'],
    assist = rig['inputAssistState'];
  const brake = rig['scratchProcessedInput'].brake;
  const a = (v.wheels[0].steerAngleRad + v.wheels[1].steerAngleRad) / 2;
  return {
    speed: v.speedKmh,
    gear: v.gear,
    rpm: v.engineRpm,
    pedals: [v.engineLoad, brake, v.tractionThrottle],
    steer: [
      assist.smoothedSteerNorm,
      v.steeringAngleRad,
      v.wheels[0].steerAngleRad,
      v.wheels[1].steerAngleRad,
    ],
    yaw: v.yawRateRadS,
    curvaturePerSteer: Math.abs(a) > 0.01 && v.speedMs > 1 ? v.yawRateRadS / v.speedMs / a : null,
    slip: v.slipAngleDeg,
    g: [v.weightTransfer.longG, v.weightTransfer.latG],
    coast: [drive.engineBrakeFrontExtraN ?? 0, drive.engineBrakeRearExtraN],
    service: [p.frontBrakeBias, 1 - p.frontBrakeBias].map((x) => x * brake * p.brakeForceMaxN),
    assists: [assist.absFactor, rig['drivetrainState'].tcsFactor, v.countersteerRad],
    wheels: v.wheels.map((w) => [
      w.normalLoadN,
      w.driveTorqueNm,
      w.longitudinalForceN,
      w.lateralForceN,
      w.slipRatio,
      w.slipAngleRad,
      w.gripUtilization,
    ]),
  };
}

const poses = new Map<number, string>(),
  histories = new Map<boolean, string>();
async function trial(create: typeof bench, name: Trial) {
  const bend = name === 'entry',
    onHill = ['lift', 'hold', 'exit'].includes(name);
  const index = bend ? 110 : onHill ? 1973 : 350;
  const r = await create(id, bend ? hairpin(1) : onHill ? hill : undefined, !onHill);
  const { sim, v, p, track } = r;
  try {
    r.stage(bend ? 34 : onHill ? 39.6 : 43.2, index);
    // Only the lab initial condition is imposed. Keep each car's ride
    // equilibrium, tyre radii, torque split and subsequent RPM coupling.
    const stagedRpm = v.engineRpm;
    assert.equal(v.gear, 1);
    sim['rig']['drivetrainState'].engineRpm = 4000;
    Object.assign(v, { engineRpm: 4000 });
    const initial = [
      v.position.x,
      v.position.z,
      v.rotation,
      v.linearVelocity,
      v.angularVelocity,
      v.gear,
      v.engineRpm,
      v.steeringAngleRad,
    ];
    const pose = hash(JSON.stringify(initial));
    if (poses.has(index)) assert.equal(poses.get(index), pose);
    poses.set(index, pose);
    const y = v.position.y;
    const loc = new TrackPosition(track, index);
    loc.update(v.position);
    const targets = bend ? [130, 160, 210] : [];
    const crossings: number[][] = [],
      samples = [];
    let distance = 0,
      maxOffset = 0,
      steerFlip = 0,
      yawFlip = 0,
      light = 0,
      abs = 0,
      tcs = 0,
      ticks = 0;
    let minAbs = 1,
      minTcs = 1,
      maxSlip = 0;
    const length = bend
      ? entry.length
      : onHill
        ? fork + 120
        : name === 'power'
          ? 120
          : name === 'brake'
            ? 360
            : 240;
    const checkpoints = bend
      ? [59, k - 1, k + 11, k + 119]
      : onHill
        ? [94, fork - 1, fork + 11, fork + 59]
        : name === 'reverseSteer'
          ? [11, 119, 131]
          : [11, 59];
    const stream = createHash('sha256');
    for (let i = 0; i < length; i++) {
      const raw = commands(name, i);
      const { x, z } = v.position,
        from = loc.s,
        prev = loc.lateral,
        speed = v.speedKmh;
      stream.update(new Float64Array(raw));
      try {
        const { front, rear } = r.drive(...raw);
        assert.equal(id === 'ff_compact' ? rear : front, 0);
      } catch (e) {
        if (!v.totalCollisions && !v.penalty) throw e;
      }
      ticks++;
      loc.update(v.position);
      distance += Math.hypot(v.position.x - x, v.position.z - z);
      maxOffset = Math.max(maxOffset, Math.abs(loc.lateral));
      maxSlip = Math.max(maxSlip, Math.abs(v.slipAngleDeg));
      if (v.groundedWheels !== 4) light++;
      for (const w of v.wheels)
        if (!w.grounded) assert(w.longitudinalForceN === 0 && w.lateralForceN === 0);
      abs += Number(v.absActive);
      tcs += Number(v.tcsActive);
      minAbs = Math.min(minAbs, sim['rig']['inputAssistState'].absFactor);
      minTcs = Math.min(minTcs, sim['rig']['drivetrainState'].tcsFactor);
      if (name === 'reverseSteer' && i >= 120) {
        if (!steerFlip && v.wheels[0].steerAngleRad < 0) steerFlip = i - 119;
        if (!yawFlip && v.yawRateRadS < 0) yawFlip = i - 119;
      }
      if (targets.length && loc.s >= targets[0]!) {
        const s = targets.shift()!,
          t = (s - from) / (loc.s - from);
        crossings.push([s, prev + t * (loc.lateral - prev), speed + t * (v.speedKmh - speed)]);
      }
      const end =
        (bend && targets.length === 0) ||
        (name === 'brake' && v.speedMs <= 1) ||
        !!v.totalCollisions ||
        !!v.penalty ||
        i === length - 1;
      if (end || checkpoints.includes(i)) {
        const row = { i, raw, s: loc.s, offset: loc.lateral, ...sample(r) };
        if (onHill && i === fork - 1) {
          const pre = hash(JSON.stringify(row));
          if (histories.has(create === bench)) assert.equal(histories.get(create === bench), pre);
          histories.set(create === bench, pre);
        }
        if (!onHill || name === 'hold' || i >= fork) samples.push(row);
      }
      if (end) break;
    }
    if (name === 'brake') assert(v.speedMs <= 1);
    if (onHill) assert(ticks > fork);
    const common = {
      name,
      pose,
      y,
      stagedRpm,
      commands: stream.digest('hex'),
      ticks,
      distance,
      light,
      collisions: v.totalCollisions,
      penalty: !!v.penalty,
      maxOffset,
      maxSlip,
      abs,
      tcs,
      minAbs,
      minTcs,
    };
    return {
      ...common,
      ...(bend && { crossings, missed: targets }),
      ...(name === 'reverseSteer' && { steerFlip, yawFlip }),
      ...(onHill && { pre: histories.get(create === bench) }),
      ...(name === 'power' && { inertia: chassisInertia(p) }),
      samples,
    };
  } finally {
    sim.dispose();
  }
}

const before = [],
  after = [];
for (const name of ['entry', 'brake', 'power', 'reverseSteer', 'hold', 'lift', 'exit'] as const) {
  before.push(await trial(baseline, name));
  after.push(await trial(bench, name));
}
console.log(
  JSON.stringify(
    {
      base,
      source,
      car,
      original: id === 'ff_compact' ? [3, 1] : [5, 1],
      revision: recordRevision(id),
      input,
      course: hash(course),
      before,
      after,
    },
    (_key, x: unknown) => (typeof x === 'number' ? +x.toFixed(7) : x),
  ),
);
