// The 79A bench switches terrain cells when repositioned from 350 to 110.
// Start the terrain at 110 instead; keep the exact pose, speed and raw tape.
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { mountainSimulation } from '../../../src/mountain-simulation';
import { TrackPosition } from '../../../src/shared/circuit/track';
import { computeEffectiveMu } from '../../../src/physics/tire-model';
import { SURFACES } from '../../../src/shared/surfaces';
import { makeInput } from '../../headless/scenarios';
import { frozen } from '../frozen';
import { hairpin } from '../hairpin';
import { cars, type Car } from './line';

const base = '15ffb65a8018fa315fef2ce4ad9d3e06e8ce068d',
  root = process.argv[2];
assert(root);
const { entry, k, input } = await frozen(root, base);
const previous: typeof mountainSimulation = (
  await import(pathToFileURL(resolve(root, 'src/mountain-simulation.ts')).href)
).mountainSimulation;
const source = execFileSync('git', ['rev-parse', 'HEAD'], { encoding: 'utf8' }).trim();

async function check(create: typeof mountainSimulation, id: Car) {
  const track = hairpin(1);
  const sim = await create(track, 110, id, 731);
  try {
    const v = sim.getSnapshot(),
      spec = sim.getPreset(),
      rig = sim['rig'];
    const field = sim.createCircuitField([{ preset: spec, mode: 'Sport' }]);
    field.stage(0, 110, 0, 34 / 3.6);
    rig['drivetrainState'].engineRpm = 4000;
    Object.assign(v, { engineRpm: 4000 });
    const loc = new TrackPosition(track, 110);
    loc.update(v.position);
    const body = rig['chassisBody'],
      at = body.applyImpulseAtPoint,
      correct = rig['applyYawImpulse'];
    let contact = 0,
      direct = 0;
    body.applyImpulseAtPoint = function (j, pos, awake) {
      if (pos === rig['scratchVecA']) {
        const c = rig['scratchComWorld'];
        contact += 120 * ((pos.z - c.z) * j.x - (pos.x - c.x) * j.z);
      }
      return at.call(this, j, pos, awake);
    };
    rig['applyYawImpulse'] = function (j: number) {
      direct += 120 * j * rig['scratchUp'].y;
      correct.call(rig, j);
    };
    const gates = [130, 160, 210],
      crossings = [],
      samples = [];
    let edge: null | number[] = null;
    let light = 0,
      maxOffset = 0,
      excess = 0;
    const cmd = makeInput(0, 0, 0, 0, false);
    for (let i = 0; i < entry.length && gates.length; i++) {
      const [gas, steer, brake] = entry[i]!;
      cmd.throttle = gas;
      cmd.steer = steer;
      cmd.brake = brake;
      const s = loc.s,
        y = loc.lateral,
        speed = v.speedKmh;
      direct = contact = 0;
      sim.step(cmd);
      loc.update(v.position);
      if (v.groundedWheels !== 4) light++;
      for (const w of v.wheels) {
        if (!w.grounded) continue;
        if (w.surface !== 'asphalt' && !edge) edge = [i, loc.s, loc.lateral, w.index];
        const cap =
          computeEffectiveMu(
            spec.tire,
            SURFACES[w.surface].gripMultiplier,
            w.normalLoadN,
            w.index < 2,
          ) * w.normalLoadN;
        excess = Math.max(excess, Math.hypot(w.longitudinalForceN, w.lateralForceN) - cap);
      }
      maxOffset = Math.max(maxOffset, Math.abs(loc.lateral));
      if (loc.s >= gates[0]!) {
        const gate = gates.shift()!,
          t = (gate - s) / (loc.s - s);
        crossings.push([gate, y + t * (loc.lateral - y), speed + t * (v.speedKmh - speed)]);
      }
      if ([0, 1, 59, k - 1, k + 11].includes(i))
        samples.push({
          i,
          s: loc.s,
          offset: loc.lateral,
          speed: v.speedKmh,
          wheels: v.groundedWheels,
          load: v.wheels.map((w) => w.normalLoadN),
          steer: v.wheels[0].steerAngleRad,
          yaw: v.yawRateRadS,
          contact,
          direct,
        });
      if (v.totalCollisions || v.penalty) break;
    }
    return {
      id,
      crossings,
      missed: gates,
      edge,
      light,
      collisions: v.totalCollisions,
      maxOffset,
      excess,
      samples,
    };
  } finally {
    sim.dispose();
  }
}
const before = [],
  after = [];
for (const id of cars) {
  before.push(await check(previous, id));
  after.push(await check(mountainSimulation, id));
}
console.log(
  JSON.stringify({ base, source, input, before, after }, (key, x: unknown) =>
    typeof x === 'number' && key !== 'excess' ? +x.toFixed(7) : x,
  ),
);
