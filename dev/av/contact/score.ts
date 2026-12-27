import type { Point, Route } from './route';

// The first three excerpts are unmodified 120 Hz GP runs. Finish with two
// isolated contracts for a street surface and a vehicle impact.
export function score(input: Route) {
  const frames: Point[] = [];
  const clear = () => structuredClone(input.line[35]!);
  const quiet = () => {
    const p = clear();
    p.v.speedMs = 0;
    p.v.groundedWheels = 0;
    p.v.wheels.forEach((w) => {
      w.grounded = false;
    });
    return p;
  };
  for (const section of [input.line, input.kerb, input.wall]) {
    frames.push(...section, ...Array.from({ length: 32 }, quiet));
  }
  for (let i = 0; i < 96; i++) {
    const p = clear();
    if (i < 72) for (const j of [1, 3]) p.v.wheels[j]!.surface = 'cobblestone';
    frames.push(p);
  }
  const tap = clear();
  tap.v.impact.vehicle = 5100;
  tap.events.push({
    type: 'collision',
    targetKind: 'npc',
    surface: 'asphalt',
    worldPos: tap.v.position,
    tick: tap.v.tick,
    simTimeSec: tap.v.simTimeSec,
    impulseNs: 5100,
  });
  frames.push(tap, ...Array.from({ length: 75 }, quiet));
  return frames;
}
