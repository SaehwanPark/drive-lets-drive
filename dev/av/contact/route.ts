import { HeadlessSimulation } from '../../../src/core/simulation';
import { circuitLayout, parseTrack } from '../../../src/shared/circuit/track';
import type { SimEvent, VehicleSnapshot } from '../../../src/shared/types';
import { makeInput } from '../../headless/scenarios';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { gzipSync } from 'node:zlib';
import { join } from 'node:path';
import assert from 'node:assert/strict';
export type Spot = 'line' | 'kerb' | 'wall';
export interface Point {
  v: VehicleSnapshot;
  events: SimEvent[];
}
export type Route = Record<Spot, Point[]>;
const root = process.argv[2]!;
assert(root);
mkdirSync(root, { recursive: true });
const course = parseTrack(JSON.parse(readFileSync('public/circuits/gp.json', 'utf8')), 'gp');
const layout = circuitLayout(course, 0);
const sim = await HeadlessSimulation.create({
  seed: 71,
  layout,
  presetId: 'ff_compact',
  drivingMode: 'Sport',
});
const v = sim.getSnapshot();
const events: SimEvent[] = [];
sim.eventBus.subscribe((e) => {
  if (e.type === 'collision' || e.type === 'shift') events.push(structuredClone(e));
});
function drive(name: Spot, index: number, x: number, speed: number, yaw: number, steps: number) {
  sim['rig'].stage(index, x, speed, yaw);
  const frames: Point[] = [];
  events.length = 0;
  const u = makeInput(0, 0, 0, 0, false);
  for (let i = 0; i < steps; i++) {
    if (name === 'line') {
      u.throttle = i < 64 ? 0.55 : 0;
      u.brake = i >= 72 && i < 208 ? 0.87 : 0;
      u.steer = i < 84 ? 0 : i < 125 ? 0.36 : i < 186 ? -0.39 : 0;
    }
    if (name === 'wall') {
      u.steer = -0.72;
      u.throttle = 0.56;
    }
    sim.step(u);
    frames.push({ v: structuredClone(v), events: events.splice(0) });
  }
  const first = (test: (v: VehicleSnapshot) => boolean) => frames.findIndex((p) => test(p.v));
  console.log(
    name,
    frames.length,
    'kerb',
    first((s) => s.wheels.some((w) => w.grounded && w.surface === 'kerb')),
    'wall',
    first((s) => s.impact.wall > 1),
    'count',
    frames.filter((s) => s.v.impact.wall > 1).length,
    'brake',
    first((s) => s.brakingLightsOn),
    'cues',
    Array.from(new Set(frames.map((s) => s.v.tireCue))),
    'hits',
    frames
      .flatMap((p) => p.events)
      .filter((e) => e.type === 'collision')
      .map((e) => e.tick),
  );
  writeFileSync(join(root, name + '.json.gz'), gzipSync(JSON.stringify(frames)));
}
try {
  if (!process.argv[3] || process.argv[3] === 'line') drive('line', 2, -1.5, 38, 0, 252);
  if (!process.argv[3] || process.argv[3] === 'kerb') drive('kerb', 194, -6.07, 26, 0, 108);
  if (!process.argv[3] || process.argv[3] === 'wall') drive('wall', 55, 18.1, 30, -0.093, 160);
} finally {
  sim.dispose();
}
