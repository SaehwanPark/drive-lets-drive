import { readFileSync } from 'node:fs';
import { expect, it } from 'vitest';
import { parseTrack, reverseRoute, trackRotation, type Track } from '../src/shared/circuit/track';
import { edge } from '../src/shared/circuit/ribbon';
import { roadLevel } from '../src/audio/pass/sound';
import { bendExposure } from '../src/shared/haruna-section';
import { PassTerrain } from '../src/audio/pass/terrain';
import { corridor } from '../src/audio/pass/corridor';
import { NearbyTraffic } from '../src/audio/nearby-traffic';
import { createNpcRenderBuffer } from '../src/shared/phase2-types';

const down = parseTrack(JSON.parse(readFileSync('public/circuits/haruna.json', 'utf8')), 'haruna');
const up = reverseRoute(down);
function at(track: Track, i: number) {
  return track === up ? track.points.length - 1 - i : i;
}
function pose(track: Track, i: number, lateral = 0, freelookYaw = 0) {
  const p = track.points[at(track, i)]!;
  return {
    position: { x: p.x + lateral * p.rx, y: p.y + lateral * p.bank, z: p.z + lateral * p.rz },
    rotation: trackRotation(p),
    freelookYaw,
  };
}
for (const track of [down, up]) {
  const direction = track.direction;
  const sign = track === up ? -1 : 1;
  it(direction + ' carries rolling contact across the joint while engine exposure fades', () => {
    const room = new PassTerrain(track);
    const bend = bendExposure(track);
    for (let n = 0; n <= 2228 - 2059; n++) {
      const i = track === down ? 2059 + n : 2228 - n;
      room.sample(pose(track, i), 'chase');
      expect(room.station).toBeCloseTo(i, 5);
      const mix = roadLevel(room.station, bend(room.s));
      if (i <= 2216 || i >= 2223) expect(mix).toBeCloseTo(i < 2223 ? 1 : 0, 4);
      else expect(mix > 0 && mix < 1).toBe(true);
      if (i >= 2069) expect(bend(room.s)).toBeCloseTo(0, 4);
    }
  });
  it(
    direction + ' keeps the stone in world space through a turn, look back and practice jump',
    () => {
      const room = new PassTerrain(track);
      for (const i of [1909, 2040, 1909]) {
        const side = sign * (i < 1981 ? 1 : -1);
        const p = track.points[at(track, i)]!;
        const a = pose(track, i);
        room.sample(a, 'cockpit');
        expect(room.station).toBeCloseTo(i, 5);
        expect(room.wall).toBeCloseTo(1);
        expect(room.side).toBeCloseTo(side, 3);
        const metres = Math.abs(edge(p, 4 * side)) + 1.27;
        expect(room.stone).toBeCloseTo(metres);
        expect((2 * room.stone) / 343).toBeCloseTo(0.03073, 4);
        room.sample(a, 'cockpit', true);
        expect(room.side).toBeCloseTo(-side, 3);
        room.sample(pose(track, i, 0, Math.PI / 2), 'chase');
        expect(Math.abs(room.side)).toBeLessThan(0.001);
        room.sample(pose(track, i, side * 1.4), 'hood');
        expect(room.stone).toBeCloseTo(metres - 1.4, 1);
        expect(room.view).toBe('hood');
      }
    },
  );
  it(direction + ' keeps the survey offsets once the wall falls away', () => {
    const room = new PassTerrain(track);
    for (const n of [
      0, 191, 465, 503, 1262, 1280, 1881, 1909, 1931, 1940, 1981, 2009, 2040, 2075, 2911, 2994,
      3120, 3152, 3234,
    ]) {
      room.sample(pose(track, n), 'chase');
      expect(room.station).toBeCloseTo(n, 4);
      expect(room.trees + room.wall + room.valley + room.town).toBeCloseTo(1, 5);
      if (n === 191) expect(room.valley).toBe(1);
      if (n === 503) expect(room.trees).toBe(1);
      if (n === 465 || n === 1262) expect(room.trees).toBeCloseTo(0.5, 3);
      if (n === 1280) expect(room.side).toBeCloseTo(-sign, 3);
      if (n === 2911) expect(room.town).toBe(0);
      if (n === 2994) expect(room.trees).toBe(1);
      if (n === 3120) expect(room.town).toBeCloseTo(0.5, 3);
      if (n === 3152) expect(room.town).toBe(1);
      if (n === 1981) expect(room.valley).toBeCloseTo(1);
      if (n === 1940 || n === 2009) {
        expect(room.trees).toBeCloseTo(1);
        expect(room.leftRange).toBeCloseTo(6.7);
        expect(room.rightRange).toBeCloseTo(6.7);
        expect(room.side).toBeCloseTo(0);
        room.sample(pose(track, n, 1.7), 'hood');
        expect(room.leftRange).toBeCloseTo(8.4, 1);
        expect(room.rightRange).toBeCloseTo(5, 1);
      }
    }
  });
  it(
    direction + ' never selects a rival on an overlapping arm, even inside the ambient radius',
    () => {
      for (const [a, b] of [
        [1909, 2050],
        [1940, 2023],
        [1965, 1995],
        [1972, 1988],
        [1974, 1986],
      ] as const) {
        for (const swap of [true, false]) {
          const j = at(track, swap ? b : a),
            v = track.points[j]!,
            other = track.points[at(track, swap ? a : b)]!;
          expect(Math.hypot(v.x - other.x, v.z - other.z)).toBeLessThan(66);
          expect(corridor(track, j, v.s, v, other.s, other.x, other.y, other.z)).toBe(0);
        }
      }
    },
  );
  it(direction + ' preserves same-road starts, visible straights and a progressive edge', () => {
    const j = at(track, 1906),
      v = track.points[j]!;
    for (const b of [1906, 1909, 1924]) {
      const w = track.points[at(track, b)]!;
      expect(corridor(track, j, v.s, v, w.s, w.x, w.y, w.z)).toBe(1);
    }
    const f = at(track, 1975),
      a = track.points[f]!,
      b = track.points[at(track, 1985)]!;
    const roll = corridor(track, f, a.s, a, b.s, b.x, b.y, b.z);
    expect(roll).toBeGreaterThan(0);
    expect(roll).toBeLessThan(1);
    expect(corridor(track, j, v.s, v, NaN, v.x, v.y, v.z)).toBe(0);
    expect(corridor(track, j, v.s, v, -5, v.x, v.y, v.z)).toBe(0);
  });
}
it('excludes screened engines before packing and restores their slot when they reappear', () => {
  const cars = createNpcRenderBuffer(5);
  cars.count = 5;
  cars.posX.set([1, 2, 3, 4, 5]);
  cars.id.set([7, 6, 5, 4, 3]);
  const voices = new NearbyTraffic();
  voices.update(0, 0, cars);
  expect([...voices.indices]).toEqual([0, 1, 2]);
  voices.update(0, 0, cars, new Float32Array([0, 0, 0, 1, 0.5]));
  expect([...voices.indices]).toEqual([3, 4, -1]);
  expect(voices.crowd).toBe(0);
  voices.update(0, 0, cars, new Float32Array(5));
  expect([...voices.indices]).toEqual([-1, -1, -1]);
  voices.update(0, 0, cars);
  expect([...voices.indices]).toEqual([0, 1, 2]);
});
