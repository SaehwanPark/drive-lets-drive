import { raceGrid } from '../../../src/core/competition/grid';
import { Race } from '../../../src/core/competition/race';
import { CircuitDriver } from '../../../src/core/competition/driver';
import { HeadlessSimulation } from '../../../src/core/simulation';
import { raceChoice } from '../../../src/shared/circuit/grid';
import { parseSetup } from '../../../src/shared/circuit/setup';
import { parseTrack, circuitLayout } from '../../../src/shared/circuit/track';
import type { VehicleSnapshot } from '../../../src/shared/types';
import { writeFileSync, readFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';
import { gzipSync } from 'node:zlib';
import assert from 'node:assert/strict';

const root = process.argv[2]!;
mkdirSync(root, { recursive: true });
const track = parseTrack(JSON.parse(readFileSync('public/circuits/gp.json', 'utf8')), 'gp');
const grid = { ...raceChoice('gp'), count: 8 as const };
const entries = raceGrid(track, parseSetup({ id: 'gp', car: 'ff_compact', mode: 'Sport' }), grid);
const me = entries[0]!;
const sim = await HeadlessSimulation.create({
  layout: circuitLayout(track, me.start),
  presetId: me.preset.id,
  drivingMode: me.mode,
  seed: grid.seed,
});
sim.loadPreset(me.preset, true);
const race = new Race(sim, track, entries, grid.laps, grid.seed);
const pilot = new CircuitDriver(track, grid.seed, me.pace, me.style, me.preset);
export interface Point {
  tick: number;
  rank: number[];
  distances: number[];
  gates: number[];
  marks: number[];
  poses: VehicleSnapshot[];
}
const stills: Record<string, Point> = {};
const clips: Point[] = [];
const axes: number[][] = [];
const swaps: number[][] = [];
let order = '';
const { field, progress, board } = race;
const car = field.cars[0]!;
const stops = new Map([
  [-117, 'line'],
  [-39, 'grid'],
  [76, 'pit'],
  [225, 'boxes'],
  [425, 'brake'],
  [477, 'hundred'],
  [540, 'fifty'],
  [668, 'exit'],
  [711, 'out'],
]);
const frame = (): Point => ({
  tick: race.ticks,
  rank: Array.from(board.rank),
  distances: progress.map((p) => p.distance),
  gates: progress.map((p) => p.gate),
  marks: field.cars.map((c) => c.loc.index),
  poses: field.cars.map((c) => structuredClone(c.state)),
});
try {
  while (race.countdown) race.step(pilot.input);
  const first = frame();
  while (car.distance < 730 && race.ticks < 9000) {
    const control = pilot.drive(field.cars, 0);
    axes.push([control.throttle, control.brake, control.steer]);
    race.step(control);
    const current = board.rank.join(',');
    if (current !== order) {
      swaps.push([race.ticks, ...board.rank]);
      order = current;
    }
    if (race.ticks % 4 === 0 && (race.ticks <= 288 || (car.distance >= -64 && car.distance < 375)))
      clips.push(frame());
    for (const [at, id] of stops)
      if (car.distance >= at) {
        stills[id] = frame();
        stops.delete(at);
      }
    if (car.distance > 376 && car.state.brakingLightsOn && !stills.lift) stills.lift = frame();
  }
  assert.equal(stops.size, 0);
  assert(stills.lift);
  for (const [name, f] of Object.entries({ first, ...stills })) {
    const expected = f.gates.map(
      (g, i) =>
        1 +
        f.distances.filter((d, j) => f.gates[j]! > g || (f.gates[j] === g && d > f.distances[i]!))
          .length,
    );
    assert.deepEqual(f.rank, expected, name);
    console.log(
      name,
      f.tick,
      f.distances[0]!.toFixed(1),
      f.poses[0]!.speedKmh.toFixed(1),
      f.rank.join(''),
    );
  }
  for (const [name, data] of Object.entries({ stills, clips, controls: { grid, swaps, axes } }))
    writeFileSync(join(root, name + '.json.gz'), gzipSync(JSON.stringify(data)));
} finally {
  sim.dispose();
}
