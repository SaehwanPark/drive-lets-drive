import { readFileSync } from 'node:fs';
import { expect, it } from 'vitest';
import { seating } from '../src/audio/grandstand';
import { parseTrack } from '../src/shared/circuit/track';
import { fieldCrowd, ropeOffset } from '../src/shared/circuit/south-fields';
import { offset } from '../src/renderer/circuit-location';
import { relief } from '../src/renderer/circuit-relief';
import { farmsteads, villageProfile, historicVerge } from '../src/renderer/south-farm';

const south = parseTrack(JSON.parse(readFileSync('public/circuits/south.json', 'utf8')), 'south');
it('keeps farm terraces below the driving ribbon and seats every foundation on the reconstructed bank', () => {
  const field = relief(south, villageProfile(south));
  try {
    let clearance = Infinity;
    for (const [i, p] of south.points.entries()) {
      if (!historicVerge(i)) continue;
      for (const lateral of [-p.left, 0, p.right]) {
        const [x, y, z] = offset(p, lateral, 0);
        clearance = Math.min(clearance, y - field.ground(x, z));
      }
    }
    expect(clearance).toBeGreaterThan(0.15);
    for (const [name, x, y, z, angle, k] of farmsteads) {
      const c = Math.cos(angle) * k,
        s = Math.sin(angle) * k;
      const halfX = name === 'Farm' ? 4.35 : 5.6,
        halfZ = name === 'Farm' ? 5.65 : 7.6;
      for (const u of [-halfX, halfX])
        for (const v of [-halfZ, halfZ]) {
          const a = x + u * c + v * s,
            b = z - u * s + v * c;
          expect(field.closest(a, b).d).toBeGreaterThan(6);
          const foundation = field.ground(a, b) - y;
          expect(foundation).toBeGreaterThan(-1.71 * k);
          expect(foundation).toBeLessThan(0.48 * k);
        }
    }
  } finally {
    field.geometry.dispose();
  }
});
it('puts each group of course voices beyond the left rope before the right turn', () => {
  const sources = seating(south)!;
  for (const i of fieldCrowd) {
    const p = south.points[i]!;
    const [x, , z] = offset(p, ropeOffset, 0);
    expect(sources).toContainEqual({ x, z });
    const gap = Math.min(
      ...south.points.map(
        (p) => Math.hypot(x - p.x, z - p.z) - Math.max(p.left, p.right) - p.runoff,
      ),
    );
    expect(gap).toBeGreaterThan(8);
    expect(p.s).toBeLessThan(4000);
  }
});
