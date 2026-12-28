import { readFileSync } from 'node:fs';
import { expect, it } from 'vitest';
import { parseTrack } from '../src/shared/circuit/track';
import { cutFirst, cutLast } from '../src/shared/haruna-section';
import { relief } from '../src/renderer/circuit-relief';
import { transform } from '../src/renderer/haruna-bank';
import { fitHillside } from '../src/renderer/haruna-earth';
import { buried, rim } from '../src/renderer/haruna-spur';
import { eastSlope } from '../src/renderer/haruna-hills';

it('turns the outer cut into a drop without raising soil through either arm of the road', () => {
  const down = parseTrack(
    JSON.parse(readFileSync('public/circuits/haruna.json', 'utf8')),
    'haruna',
  );
  const field = relief(down, buried);
  const east = eastSlope(rim, {
    fir: [],
    beech: [],
    spruce: [],
    birch: [],
    hazel: [],
    scree: [],
    bracken: [],
  });
  const hill = fitHillside(down, field, east.ground);
  for (let i = cutFirst - 1; i <= cutLast; i++) {
    for (const side of [-1, 1]) {
      const at = transform(down, i, side);
      for (const r of [-4, -2, -1, -0.6, -0.15, 0]) {
        for (let step = 0; step <= 12; step++) {
          const [x, y, z] = at(r, 0, step / 4);
          if (!(hill.ground(x, z) < y)) throw Error('Earth through pavement at ' + i);
        }
      }
    }
  }
  // D15, 16 m left/right of the centreline. Small-scale texture and
  // regridding account for the tolerance on these independent crossfalls.
  for (const [i, left, right] of [
    [1964, -4.3, 7.7],
    [1981, -1.2, -4.7],
    [2021, 3.8, -5.5],
  ] as const) {
    const p = down.points[i]!;
    for (const [r, above] of [
      [-16, left],
      [16, right],
    ] as const) {
      const h = hill.ground(p.x + r * p.rx, p.z + r * p.rz);
      expect(Math.abs(h - p.y - above)).toBeLessThan(0.6);
    }
  }
  for (const i of [cutFirst - 3, cutLast + 3]) {
    const p = down.points[i]!;
    expect(hill.survey(p.x, p.z).reach).toBe(0);
  }
});
