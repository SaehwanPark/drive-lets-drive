import { readFileSync } from 'node:fs';
import { it, expect } from 'vitest';
import { parseTrack, trackRotation } from '../src/shared/circuit/track';
import { edge } from '../src/shared/circuit/ribbon';
import { offset } from '../src/renderer/circuit-location';
import { foxProfile, rolled, wire } from '../src/renderer/fox-profile';
import { relief } from '../src/renderer/circuit-relief';
import type { Plant } from '../src/renderer/circuit-grove';
import { trees } from '../src/renderer/fox-trees';
import { ValleySide } from '../src/audio/valley-returns';

const route = parseTrack(JSON.parse(readFileSync('public/circuits/north.json', 'utf8')), 'north');
it('keeps the hillside below the riding surface and new crowns behind the rail', () => {
  const { contour } = foxProfile(route),
    field = relief(route, contour);
  const stands: { spruce: Plant[]; birch: Plant[]; hazel: Plant[] } = {
    spruce: [],
    birch: [],
    hazel: [],
  };
  try {
    trees(route, field, stands);
    let gap = Infinity,
      headroom = Infinity;
    for (const [i, p] of route.points.entries()) {
      if (!rolled(i)) continue;
      for (const k of [-4, -2, 0, 2, 4]) {
        const [x, y, z] = offset(p, edge(p, k), 0);
        headroom = Math.min(headroom, y - field.ground(x, z));
      }
    }
    for (const group of Object.values(stands)) {
      expect(group.length).toBeGreaterThan(0);
      for (const t of group) {
        const [x, , z] = t.center;
        gap = Math.min(gap, field.closest(x, z).d - 0.5 * t.size[0]);
      }
    }
    expect(headroom).toBeGreaterThan(0.04);
    expect(gap).toBeGreaterThan(2.29);
    expect(wire(1279, 1)).toBe(false);
    expect(wire(1488, -1)).toBe(true);
    expect(wire(3757, 1)).toBe(true);
  } finally {
    field.geometry.dispose();
  }
});
it('changes the soft return from left to right then both and releases it past the crest', () => {
  const sides = [-1, 1].map((s) => new ValleySide(route, s));
  const listen = (at: number, back = false) => {
    const p = route.points[at]!;
    for (const side of sides)
      side.follow({ position: p, rotation: trackRotation(p), freelookYaw: 0 }, back);
    return sides.map((s) => s.level);
  };
  const approach = listen(1264);
  expect(approach[0]).toBeGreaterThan(approach[1]!);
  const mid = listen(1377);
  expect(mid[0]).toBeLessThan(mid[1]!);
  expect(Math.min(...listen(1488))).toBeGreaterThan(0.8);
  expect(sides[0]!.pan).toBeLessThan(0);
  listen(1488, true);
  expect(sides[0]!.pan).toBeGreaterThan(0);
  expect(listen(1605)).toEqual([0, 0]);
});
