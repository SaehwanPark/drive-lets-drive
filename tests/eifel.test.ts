import { readFileSync } from 'node:fs';
import { it, expect } from 'vitest';
import { parseTrack } from '../src/shared/circuit/track';
import { slabFrequency } from '../src/shared/circuit/slabs';
import { edge } from '../src/shared/circuit/ribbon';
import { JointCrossings } from '../src/audio/slab-joints';
import { verge } from '../src/renderer/eifel';
import { offset } from '../src/renderer/circuit-location';

const course = (id: string) =>
  parseTrack(JSON.parse(readFileSync('public/circuits/' + id + '.json', 'utf8')), id);
const bank = course('north');
it('places both ends of the post cap above and outside the original contact face', () => {
  const valley = course('south');
  for (const [track, i] of [
    [bank, 3757],
    [valley, 1212],
  ] as const) {
    const a = track.points[i]!,
      b = track.points[i + 1]!;
    for (const side of [-1, 1]) {
      const fit = verge(a, b, side);
      for (const [p, z] of [
        [a, 0],
        [b, 3],
      ] as const) {
        const foot = offset(p, edge(p, side * 4), 0);
        const cap = fit(0.18, 1.22, z);
        expect(side * ((cap[0] - foot[0]) * p.rx + (cap[2] - foot[2]) * p.rz)).toBeCloseTo(0.18, 3);
        expect(cap[1] - foot[1]).toBeCloseTo(1.22 + 0.18 * side * p.bank, 4);
      }
    }
  }
});
it('sounds a painted concrete joint only on a loaded crossing, including reverse, and forgets a restart', () => {
  const p = bank.points[3757]!,
    q = bank.points[3758]!;
  const rate = slabFrequency(bank.length);
  const cut = (Math.floor(p.s * rate + 0.5) + 0.5) / rate;
  const contacts = new JointCrossings(bank);
  function frame(s: number, time: number) {
    const t = (s - p.s) / (q.s - p.s);
    const worldPos = {
      x: p.x + (q.x - p.x) * t,
      y: p.y + (q.y - p.y) * t,
      z: p.z + (q.z - p.z) * t,
    };
    const wheels = Array.from({ length: 4 }, (_, i) => ({
      grounded: i !== 1,
      worldPos,
      normalLoadN: i === 2 ? 0 : 4450,
      surface: i === 3 ? ('asphalt' as const) : ('concrete' as const),
    }));
    contacts.follow({ simTimeSec: time, speedMs: 12, wheels });
    return Array.from(contacts.pressure);
  }
  expect(frame(cut - 0.08, 10)).toEqual([0, 0, 0, 0]);
  expect(frame(cut + 0.08, 10.016)).toEqual([1, 0, 0, 0]);
  expect(frame(cut - 0.08, 10.032)).toEqual([1, 0, 0, 0]);
  expect(frame(cut + 0.08, 0)).toEqual([0, 0, 0, 0]);
});
