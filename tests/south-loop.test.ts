import { readFileSync } from 'node:fs';
import { expect, it } from 'vitest';
import { parseTrack, trackRotation } from '../src/shared/circuit/track';
import {
  ridgeCrowd,
  ridgeOffset,
  gridBay,
  passages,
  covered,
} from '../src/shared/circuit/south-fields';
import { edge } from '../src/shared/circuit/ribbon';
import { offset } from '../src/renderer/circuit-location';
import { relief } from '../src/renderer/circuit-relief';
import { highlands, replacement } from '../src/renderer/south-highlands';
import { villageProfile, historicVerge } from '../src/renderer/south-farm';
import { seating } from '../src/audio/grandstand';
import { ValleySide } from '../src/audio/valley-returns';

const south = parseTrack(JSON.parse(readFileSync('public/circuits/south.json', 'utf8')), 'south');
it('keeps the full rolling surface above the terrain and the two independent verge kits disjoint', () => {
  const profile = highlands(south, {
    contour: villageProfile(south),
    install: () => {},
    dispose: () => {},
  });
  const field = relief(south, profile.contour);
  try {
    let clearance = Infinity;
    for (const [i, p] of south.points.entries()) {
      if (historicVerge(i)) expect(replacement(i)).toBe(false);
      for (const k of [-4, -2, 0, 2, 4]) {
        const [x, y, z] = offset(p, edge(p, k), 0);
        clearance = Math.min(clearance, y - field.ground(x, z));
      }
    }
    expect(clearance).toBeGreaterThan(0.03);
    for (const f of profile.sites) {
      const gap = field.closest(f.x, f.z).d;
      expect(gap).toBeGreaterThan(f.name === 'Enamel' ? 3 : 1.68);
      expect(Number.isFinite(field.ground(f.x, f.z))).toBe(true);
    }
  } finally {
    field.geometry.dispose();
  }
});
it('clears the pit frontage and locates the seven additional voices on the elevated fence line', () => {
  const seats = seating(south)!;
  for (const i of ridgeCrowd) {
    const p = south.points[i]!;
    const [x, , z] = offset(p, ridgeOffset, 0);
    expect(seats).toContainEqual({ x, z });
    expect(
      Math.min(...south.points.map((q) => Math.hypot(q.x - x, q.z - z) - Math.abs(edge(q, 4)))),
    ).toBeGreaterThan(8);
  }
  let roof = 0;
  for (let j = gridBay.start; j < gridBay.end; j++) {
    const p = south.points.at(j * 2)!;
    expect(gridBay.left + 0.721).toBeLessThan(edge(p, -4));
    if (covered(j)) {
      roof++;
      expect(14.4).toBeGreaterThan(edge(p, 4));
    }
  }
  expect(roof).toBe(37);
});
it('ties early lateral reflections to the south bridges and pit only', () => {
  const banks = [-1, 1].map((s) => new ValleySide(south, s));
  const at = (i: number) => {
    const p = south.points[i]!;
    for (const bank of banks)
      bank.follow({ position: p, rotation: trackRotation(p), freelookYaw: 0 }, false);
    return banks.map((b) => b.level);
  };
  for (const i of passages) expect(Math.min(...at(i))).toBeGreaterThan(0.71);
  expect(Math.min(...at(0))).toBeGreaterThan(0.45);
  expect(banks[0]!.pan * banks[1]!.pan).toBeLessThan(0);
  for (const i of [280, 625, 1247, 1486, 1748]) expect(at(i)).toEqual([0, 0]);
});
