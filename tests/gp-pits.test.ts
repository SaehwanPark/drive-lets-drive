import { it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { parseTrack, trackRotation } from '../src/shared/circuit/track';
import { edge } from '../src/shared/circuit/ribbon';
import { mounts } from '../src/renderer/gp-marker';
import { boardPositions } from '../src/renderer/circuit-boards';
import { access, arcCount, arenaAxis } from '../src/shared/circuit/gp-arena';
import { seating } from '../src/audio/grandstand';
import { PitFront } from '../src/audio/gp-pits';

const track = parseTrack(JSON.parse(readFileSync('public/circuits/gp.json', 'utf8')), 'gp');
it('places the Arena 150 at its own station with its post beyond the collision rail', () => {
  const p = track.points[214]!;
  const board = boardPositions(track).brakes.find((b) => b.p === p)!;
  expect([board.index, board.side, p.s]).toEqual([0, 1, 687.442]);
  const marker = mounts(track, p, board.side, board.h)[0]!;
  expect(marker.post).toBeGreaterThan(edge(p, 4));
  expect(marker.x - 1).toBeGreaterThan(edge(p, 3));
  expect(marker.h).toBeGreaterThan(4);
});
it('follows the pit apron through the timing seam and releases it before braking', () => {
  const front = new PitFront(track);
  function listen(k: number) {
    const p = track.points[k]!;
    front.follow(
      { position: { x: p.x, y: p.y, z: p.z }, rotation: trackRotation(p), freelookYaw: 0 },
      false,
    );
    return front.gain;
  }
  expect(listen(track.points.length - 1)).toBeCloseTo(listen(0), 2);
  expect(front.range).toBeCloseTo(29.2, 0);
  expect(front.gain).toBeGreaterThan(0.85);
  expect(listen(135)).toBe(0);
});

it('keeps both Arena terraces and their audience outside every return road', () => {
  const sources = seating(track)!;
  for (let j = 0; j < arcCount; j++) {
    const p = arenaAxis(track, j);
    const center = { x: p.x + 51 * p.rx, z: p.z + 51 * p.rz };
    expect(sources.some((q) => q.x === center.x && q.z === center.z)).toBe(!access(j));
    for (const side of [-0.5, 0, 0.5]) {
      const axis = arenaAxis(track, j + side);
      for (const radius of [44.45, 54, 63]) {
        const x = axis.x + radius * axis.rx,
          z = axis.z + radius * axis.rz;
        const gap = Math.min(
          ...track.points.map(
            (q) => Math.hypot(q.x - x, q.z - z) - Math.max(q.left, q.right) - q.runoff,
          ),
        );
        expect(gap).toBeGreaterThan(4);
      }
    }
  }
});
