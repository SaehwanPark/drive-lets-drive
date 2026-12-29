import { cutFirst } from '../shared/haruna-section';
import { openingEnd } from './haruna-opening';
import { lerp, smoothstep } from '../shared/math';
import type { Track } from '../shared/circuit/track';
import { transform } from './haruna-bank';
import { type Knot, StripMesh } from './haruna-sweep';

// Retain the exact 1.18 m outside sheet at each tie-in. A short tapered
// anchor block takes the old stack down to the open steel beam. All of the
// footing and the returned cap are in the first or last surveyed chord.
export function terminals(track: Track) {
  const casting = new StripMesh(),
    iron = new StripMesh();
  for (const side of [-1, 1])
    for (const start of [true, false]) {
      const at = transform(track, start ? cutFirst : openingEnd - 1, side);
      function vertex(s: number, x: number, h: number, b: number): Knot {
        return [at(x, h, start ? s : 3 - s), (s + x * 0.293) / 1.76, (h + x * 0.36) / 1.63, b];
      }
      function surround(s: number) {
        const u = smoothstep(0.17, 2.39, s);
        const top = lerp(1.183, 0.247, u);
        const inset = 0.071 + 0.028 * u;
        const toe = 0.479 - 0.134 * u;
        const wet = 0.92 + 0.08 * Math.sin(s * 7.3);
        return [
          vertex(s, inset, -0.27, 0.31),
          vertex(s, inset, 0.065, 0.54),
          vertex(s, inset + 0.034, top - 0.058, 0.87 * wet),
          vertex(s, inset + 0.061, top - 0.008, wet),
          vertex(s, inset + 0.089, top, 1),
          vertex(s, toe - 0.027, top, 0.94),
          vertex(s, toe, top - 0.032, 0.76),
          vertex(s, toe, -0.27, 0.38),
        ];
      }
      let prior = surround(0);
      casting.face(0x787873, ...prior);
      for (let j = 1; j <= 19; j++) {
        const next = surround((j / 19) * 2.56);
        for (let k = 1; k < next.length; k++)
          casting.face(0x98948a, prior[k - 1]!, prior[k]!, next[k]!, next[k - 1]!);
        prior = next;
      }
      casting.face(0x787873, ...prior);

      // Fold the end over the exposed edge of each corrugation. The small
      // offset at the seam is the lip of the bolted splice, never a wall.
      const rings = [
        [0, -0.006, 0.66],
        [0.038, -0.015, 0.83],
        [0.183, -0.015, 0.91],
        [0.205, -0.003, 1.06],
        [0.22, 0.097, 0.74],
      ] as const;
      let strip: Knot[] = [];
      for (const [s, x, d] of rings) {
        const row = [
          vertex(s, x, 0.002, d * 0.52),
          vertex(s, x, 1.154, d),
          vertex(s, x + 0.017, 1.18, d * 1.06),
          vertex(s, 0.148, 1.185, d * 1.17),
          vertex(s, 0.158, 1.165, d * 0.87),
        ];
        if (strip.length)
          for (let k = 1; k < row.length; k++)
            iron.face(0xadb4b9, strip[k - 1]!, row[k - 1]!, row[k]!, strip[k]!);
        strip = row;
      }
      iron.face(0x818786, ...strip);
      for (const y of [0.101, 0.302, 0.51, 0.708, 0.895, 1.091]) {
        const point = (r: number, m: number, d: number, b: number) => {
          const a = (m * Math.PI) / 6;
          return vertex(0.114 + r * Math.sin(a), d, y + r * Math.cos(a), b);
        };
        for (let k = 0; k < 12; k++) {
          const a = point(0.029, k, -0.019, 0.87),
            b = point(0.029, k + 1, -0.019, 0.87);
          const c = point(0.017, k + 1, -0.035, 1.21),
            d = point(0.017, k, -0.035, 1.21);
          iron.face(0x565c61, a, b, c, d);
          iron.face(0xa7a9a8, d, c, point(0, 0, -0.036, 0.92));
        }
      }
    }
  return { anchor: casting.geometry(), ferrule: iron.geometry() };
}
