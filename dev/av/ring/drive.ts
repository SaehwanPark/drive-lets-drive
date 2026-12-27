import { HeadlessSimulation } from '../../../src/core/simulation';
import { parseTrack, circuitLayout } from '../../../src/shared/circuit/track';
import { LapClock } from '../../../src/shared/circuit/timing';
import { PracticeTimer, sections } from '../../../src/shared/circuit/practice';
import type { VehicleSnapshot } from '../../../src/shared/types';
import { Driver } from '../../circuit/driver';
import maps from '../../../src/data/generated/circuit-index.json';
import assert from 'node:assert/strict';
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';
import { gzipSync } from 'node:zlib';
export type Spot = {
  state: VehicleSnapshot;
  station: number;
  distance: number;
  tag: string;
  id: 'north' | 'south';
};
const root = process.argv[2]!;
mkdirSync(root, { recursive: true });
const save = (key: string, data: unknown) =>
  writeFileSync(join(root, key + '.json.gz'), gzipSync(JSON.stringify(data), { level: 9 }));
const stills: Record<string, Spot> = {};
const sound: Spot[] = [];
for (const id of ['north', 'south'] as const) {
  const track = parseTrack(JSON.parse(readFileSync('public/circuits/' + id + '.json', 'utf8')), id);
  const drill = sections(id, maps[id])[0]!;
  const timer = new PracticeTimer(track, drill);
  const sim = await HeadlessSimulation.create({
    layout: circuitLayout(track, timer.start),
    presetId: 'ff_compact',
    drivingMode: 'Comfort',
    seed: 71,
  });
  const marks: Record<string, number> =
    id === 'north'
      ? { approach: 11812, entry: 11964, bank: 12072, release: 12142, escape: 12189 }
      : { slope: 3672, field: 3804, bend: 3896, fence: 3991, hill: 4105 };
  const controls = [],
    path = [];
  try {
    sim.reset();
    const v = sim.getSnapshot(),
      d = new Driver(track, sim.getPreset(), 71);
    const c = new LapClock(track, timer.start);
    const start = structuredClone(v.position);
    let first = 0;
    while (!timer.done && v.tick < 8100) {
      const action = d.drive(v, c.loc);
      controls.push(structuredClone(action));
      sim.step(action);
      c.tick(v);
      timer.advance(v.tick, c.loc.s, v.speedKmh, c.fault);
      if (!first && timer.started) first = v.tick;
      const { s: distance, index: station } = c.loc;
      const snap = (tag: string): Spot => ({
        tag,
        id,
        distance,
        station,
        state: structuredClone(v),
      });
      if (id === 'north' && distance >= 11984 && distance < 12173 && v.tick % 2 === 0)
        sound.push(snap('voice'));
      path.push([
        v.tick,
        distance,
        c.loc.lateral,
        v.position.x,
        v.position.y,
        v.position.z,
        v.gear,
        v.groundedWheels,
        v.dominantSurface,
        c['gate'],
      ]);
      for (const [tag, s] of Object.entries(marks))
        if (distance >= s && !stills[tag]) stills[tag] = snap(tag);
    }
    assert(timer.done && !timer.fault && !v.totalCollisions);
    const finish = {
      from: timer.section.from,
      to: timer.section.to,
      first,
      tick: v.tick,
      time: timer.elapsed,
      entry: timer.entry,
      exit: timer.exit,
    };
    if (id === 'north') {
      sim.reset();
      assert.deepEqual(v.position, start);
      assert.equal(v.tick, 0);
      assert.equal(v.speedMs, 0);
      sim.step(controls[0]!);
      assert.equal(v.groundedWheels, 4);
      assert.deepEqual([v.position.x, v.position.y, v.position.z], path[0]!.slice(3, 6));
    }
    const restart =
      id === 'north'
        ? { at: timer.start, tick: v.tick, wheels: v.groundedWheels, position: v.position }
        : null;
    console.log(id, finish, restart);
    save(id, { finish, restart, path, controls });
  } finally {
    sim.dispose();
  }
}
for (const p of Object.values(stills))
  console.log(
    p.tag,
    p.distance.toFixed(1),
    p.state.tick,
    p.state.groundedWheels,
    p.state.dominantSurface,
  );
save('stills', stills);
save('clips', sound);
