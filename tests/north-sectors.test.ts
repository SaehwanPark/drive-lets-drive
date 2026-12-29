import { readFileSync } from 'node:fs';
import { expect, it } from 'vitest';
import { parseTrack, trackRotation } from '../src/shared/circuit/track';
import { crossings, visitors } from '../src/shared/circuit/north-sectors';
import { edge } from '../src/shared/circuit/ribbon';
import { offset } from '../src/renderer/circuit-location';
import { relief } from '../src/renderer/circuit-relief';
import { northGround, adenau } from '../src/renderer/north-ground';
import { seating } from '../src/audio/grandstand';
import { ValleySide } from '../src/audio/valley-returns';

const track = parseTrack(JSON.parse(readFileSync('public/circuits/north.json', 'utf8')), 'north');

it('leaves the full Nordschleife clear through the abutments, uplands and village', () => {
  const field = relief(track, northGround(track, undefined).contour);
  try {
    let headroom = Infinity;
    for (const p of track.points) {
      for (const k of [-4, -2, 0, 2, 4]) {
        const [x, y, z] = offset(p, edge(p, k), 0);
        headroom = Math.min(headroom, y - field.ground(x, z));
      }
    }
    expect(headroom).toBeGreaterThan(0.03);
    for (const [house, x, , z] of adenau)
      expect(field.closest(x, z).d).toBeGreaterThan(house === 'Inn' ? 13 : 8);
    for (const [i, , half] of crossings) {
      const p = track.points[i]!;
      for (const side of [-1, 1]) {
        const r = edge(p, side * 4);
        // Test the nearest overhanging fascia edge and the full road camber.
        expect(Math.abs(r)).toBeLessThan(11.23);
        expect(
          5.72 + 0.65 - Math.abs(p.grade * (half + 0.25)) - Math.abs(r * p.bank),
        ).toBeGreaterThan(5.42);
      }
    }
  } finally {
    field.geometry.dispose();
  }
});
it('locates all outdoor voices on a spectator bank and no audience above the T13 panels', () => {
  const seats = seating(track)!;
  expect(seats).toHaveLength(27);
  expect(seats).toEqual(Array.from(visitors(track), ({ x, z }) => ({ x, z })));
  const grid = track.points[0]!;
  for (const p of seats) expect(Math.hypot(p.x - grid.x, p.z - grid.z)).toBeGreaterThan(97);
});
it('pairs the two short returns under each span and resolves a single sound wall', () => {
  const banks = [-1, 1].map((s) => new ValleySide(track, s));
  const at = (i: number) => {
    const p = track.points[i]!;
    for (const bank of banks)
      bank.follow({ position: p, rotation: trackRotation(p), freelookYaw: 0 }, false);
    return banks.map((b) => b.level);
  };
  for (const [i] of crossings) expect(Math.min(...at(i))).toBeGreaterThan(0.74);
  expect(at(2463)[0]).toBe(0);
  expect(at(2463)[1]).toBeGreaterThan(0.5);
  expect(at(6090)).toEqual([0, 0]);
});
