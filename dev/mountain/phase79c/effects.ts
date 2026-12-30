// Short, single-variable checks. Reference rows are the existing fixed trials.
// Usage: node --import tsx dev/mountain/phase79c/effects.ts <fixed json dir>
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { makeInput } from '../../headless/scenarios';
import { chassisInertia } from '../../../src/physics/chassis-load';
import { parseTrack, TrackPosition } from '../../../src/shared/circuit/track';
import { STOCK_ASSISTS } from '../../../src/shared/driver-settings';
import { bench } from '../bench';
import { cars, type Car } from './line';
import { fork, hillInput, sample } from './measure';

const source = execFileSync('git', ['rev-parse', 'HEAD'], { encoding: 'utf8' }).trim();
const folder = process.argv[2];
assert(folder);
const track = parseTrack(JSON.parse(readFileSync('public/circuits/haruna.json', 'utf8')), 'haruna');
type Treatment =
  'freewheel' | 'swapAxle' | 'upshift' | 'noStability' | 'equalWidths' | 'lowDrag' | 'highDrag';

async function contrast(id: Car, treatment: Treatment, pre: string) {
  const r = await bench(id, track, false);
  const { v, p, sim } = r;
  try {
    r.stage(39.6, 1973);
    sim['rig']['drivetrainState'].engineRpm = 4000;
    Object.assign(v, { engineRpm: 4000 });
    const loc = new TrackPosition(track, 1973);
    loc.update(v.position);
    for (let i = 0; i < fork; i++) {
      const raw = hillInput('hold', i);
      r.drive(...raw);
      loc.update(v.position);
      if (i === fork - 1) {
        const row = { i, raw, s: loc.s, offset: loc.lateral, ...sample(r) };
        assert.equal(createHash('sha256').update(JSON.stringify(row)).digest('hex'), pre);
      }
    }
    // Change only the installed lab clone, after the matching history.
    const d = p.drivetrain;
    const lift = ['freewheel', 'noStability', 'lowDrag', 'highDrag'].includes(treatment);
    switch (treatment) {
      case 'freewheel':
        delete d.overrunCc;
        d.liftOffOversteerFactor = 0;
        break;
      case 'lowDrag':
      case 'highDrag': // Swept volume enters only the linear pressure * volume term.
        d.overrunCc = d.overrunCc! * (treatment === 'lowDrag' ? 0.75 : 1.25);
        break;
      case 'swapAxle':
        d.frontTorqueSplit = 1 - d.frontTorqueSplit;
        break;
      case 'equalWidths':
        delete p.tire.axleReferenceN;
        break;
    }
    const [gas, steer, brake] = hillInput(lift ? 'lift' : 'exit', fork);
    const cmd = makeInput(gas, brake, steer, 0, false);
    if (treatment === 'noStability') cmd.assists = { ...STOCK_ASSISTS, stability: 0 };
    for (let i = 0; i < 60; i++) {
      cmd.gearShiftRequest = treatment === 'upshift' && i === 0 ? 1 : 0;
      sim.step(cmd);
      loc.update(v.position);
      assert(!v.totalCollisions && !v.penalty && v.groundedWheels === 4);
    }
    return {
      treatment,
      against: lift ? 'lift' : 'exit',
      offset: loc.lateral,
      s: loc.s,
      ...sample(r),
    };
  } finally {
    sim.dispose();
  }
}

async function load(id: Car) {
  const r = await bench(id);
  const { p, v, sim, stage, drive } = r;
  try {
    stage(0);
    for (let i = 0; i < 360; i++) drive(0);
    const fz = v.wheels.map((w) => w.normalLoadN);
    const front = fz[0]! + fz[1]!,
      total = front + fz[2]! + fz[3]!;
    const error = front / total - p.massDistribution!.frontFraction;
    const body = sim['rig']['chassisBody'];
    const inertia = chassisInertia(p);
    const actual = body.principalInertia();
    for (const axis of ['x', 'y', 'z'] as const)
      assert(Math.abs(actual[axis] / inertia[axis] - 1) < 1e-5);
    assert(Math.abs(error) < 0.02 && Math.abs(total / p.massKg / 9.81 - 1) < 0.03);
    const height = body.worldCom().y;
    stage(50);
    const start = v.position.z;
    let ticks = 0;
    while (v.speedKmh > 1 && ticks < 480) {
      drive(0, 0, 1);
      ticks++;
    }
    assert(v.speedKmh <= 1);
    return {
      massKg: body.mass(),
      height,
      frontFraction: front / total,
      shareError: error,
      fz,
      inertia,
      brake50To1M: start - v.position.z,
      ticks,
    };
  } finally {
    sim.dispose();
  }
}

async function reversal(
  id: Car,
  change: 'frontFraction' | 'height' | 'yaw' | 'box',
  delta: number,
) {
  const { sim, p, v, stage, drive } = await bench(id);
  try {
    const { frontFraction, cgHeightM } = p.massDistribution!;
    const { x, y, z } = chassisInertia(p);
    const massDistribution = {
      frontFraction: frontFraction + (change === 'frontFraction' ? delta : 0),
      cgHeightM: cgHeightM + (change === 'height' ? delta : 0),
      ...(change !== 'box' && {
        inertiaKgM2: [x, y * (1 + (change === 'yaw' ? delta : 0)), z] as const,
      }),
    };
    sim.loadPreset({ ...p, massDistribution }, true);
    stage(43.2);
    sim['rig']['drivetrainState'].engineRpm = 4000;
    Object.assign(v, { engineRpm: 4000 });
    let first = 0,
      flip = 0;
    for (let i = 0; i < 132; i++) {
      drive(0.22, i < 120 ? 0.25 : -0.3);
      if (i === 11) first = v.yawRateRadS;
      if (i >= 120 && !flip && v.yawRateRadS < 0) flip = i - 119;
    }
    return {
      change,
      delta,
      first,
      flip,
      returnYaw: v.yawRateRadS,
      frontN: v.wheels[0].normalLoadN + v.wheels[1].normalLoadN,
      slip: v.slipAngleDeg,
    };
  } finally {
    sim.dispose();
  }
}

const results = [];
for (const id of cars) {
  const ref = JSON.parse(readFileSync(folder + '/' + id + '.json', 'utf8'));
  const pre: string = ref.after.find((v: { name: string }) => v.name === 'hold').pre;
  const stationary = await load(id);
  const checks: Treatment[] = ['freewheel', 'swapAxle', 'noStability'];
  if (id === 'ff_compact') checks.push('lowDrag', 'highDrag');
  if (id === 'ae86') checks.push('upshift');
  if (id === 'nsx') checks.push('equalWidths');
  const hill = [];
  for (const treatment of checks) hill.push(await contrast(id, treatment, pre));
  const steer = [await reversal(id, 'box', 0)];
  const variable = id === 'ff_compact' ? 'frontFraction' : id === 'ae86' ? 'height' : 'yaw';
  const delta = id === 'ff_compact' ? 0.02 : id === 'ae86' ? 0.05 : 0.1;
  for (const sign of [-1, 1]) steer.push(await reversal(id, variable, delta * sign));
  results.push({ id, pre, stationary, steer, hill });
}
console.log(
  JSON.stringify({ source, results }, (_k, v: unknown) =>
    typeof v === 'number' ? +v.toFixed(7) : v,
  ),
);
