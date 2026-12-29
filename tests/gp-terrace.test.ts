import { readFileSync } from 'node:fs';
import { expect, it } from 'vitest';
import { parseTrack } from '../src/shared/circuit/track';
import { relief } from '../src/renderer/circuit-relief';
import { apronLift, setback, gpBays, wallFoot } from '../src/shared/circuit/gp-terrace';
import { posts } from '../src/renderer/gp-grounds';
import { seating } from '../src/audio/grandstand';

const track = parseTrack(JSON.parse(readFileSync('public/circuits/gp.json', 'utf8')), 'gp');

function gap(x: number, z: number) {
  let d = Infinity;
  for (const p of track.points) {
    d = Math.min(d, Math.hypot(x - p.x, z - p.z) - Math.max(p.left, p.right) - p.runoff);
  }
  return d;
}

it('stays beyond the wall and all return roads, including the narrow GP infield', () => {
  const count = [...gpBays(track)];
  expect(count.filter((b) => b.first)).toHaveLength(4);
  let minimum = Infinity;
  for (const bay of count) {
    for (const z of [-3.2, 0, 3.2])
      for (const d of [-3.7, 0, 14.58]) {
        const [x, , outside] = bay.at(d, 0, z);
        minimum = Math.min(minimum, gap(x, outside));
      }
  }
  expect(minimum).toBeGreaterThan(4);
  for (const [i, side, depth] of posts) {
    const p = wallFoot(track.points[i]!, side, depth);
    expect(gap(p.x, p.z)).toBeGreaterThan(3.6);
  }
});

it('joins neighbouring terraces at both lips and keeps the microphone out of the stair', () => {
  const sources = seating(track)!;
  const bays = [...gpBays(track)];
  for (const [i, bay] of bays.entries()) {
    for (const depth of [0, 14.58]) {
      if (bay.last) continue;
      expect(bay.at(depth, 0, bay.side * 3.2)).toEqual(bays[i + 1]!.at(depth, 0, -bay.side * 3.2));
    }
    for (const z of [0, -2.04, 2.04]) {
      const [x, , outside] = bay.at(6.83, 0, z);
      expect(sources.some((q) => q.x === x && q.z === outside)).toBe(bay.aisle ? z !== 0 : z === 0);
    }
  }
});

it('lifts the service walk clear of the existing GP hairpin bank', () => {
  const ground = relief(track);
  let gap = Infinity;
  for (let i = 734; i <= 806; i++) {
    const span = setback(i, 11);
    const d = wallFoot(track.points[i]!, -1, span);
    gap = Math.min(gap, d.y + apronLift(span) + 0.45 - ground.ground(d.x, d.z));
  }
  ground.geometry.dispose();
  expect(gap).toBeGreaterThan(0.16);
});
