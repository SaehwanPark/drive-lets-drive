import { lerp, smoothstep } from '../shared/math';
import type { Track } from '../shared/circuit/track';
import { transform } from './haruna-bank';
import { type Knot, StripMesh } from './haruna-sweep';

// The wire on the uphill left has a dead end before the line of W-beams.
// The opposite line rises behind a lip on the open drainage ditch.
export const highlandJoint = 432;
export const wireHeights = [0.328, 0.532, 0.736] as const;
export function terminals(track: Track) {
  const casting = new StripMesh(),
    iron = new StripMesh();
  for (const side of [-1, 1]) {
    const at = transform(track, highlandJoint, side);
    function corner(s: number, x: number, y: number, b: number): Knot {
      return [at(x, y, s), (s + 0.35 * x) / 1.76, (y + 0.13 * x) / 1.63, b];
    }
    let previous: Knot[] = [];
    for (let j = 0; j <= 15; j++) {
      const t = j / 15,
        s = t * 2.76;
      const top = lerp(side > 0 ? 0.849 : 0.106, 0.822, smoothstep(0.08, 0.85, t));
      const u = 0.083 + 0.024 * t;
      const strip = [
        corner(s, u, -0.43, 0.36),
        corner(s, u, top - 0.072, 0.9),
        corner(s, u + 0.036, top - 0.012, 0.97),
        corner(s, u + 0.052, top, 1.1),
        corner(s, 0.513, top, 1.02),
        corner(s, 0.534, top - 0.023, 0.85),
        corner(s, 0.534, -0.43, 0.47),
      ];
      if (!j) casting.face(0x85827a, ...strip);
      else
        for (let n = 1; n < strip.length; n++)
          casting.face(0x9a998b, previous[n - 1]!, previous[n]!, strip[n]!, strip[n - 1]!);
      previous = strip;
    }
    casting.face(0x85827a, ...previous);
    if (side > 0)
      for (const y of wireHeights) {
        iron.strand(
          [at(0.024, y, -0.01), at(0.024, y, 0.071), at(0.139, y, 0.142)],
          0.021,
          0x5f6062,
          8,
        );
        iron.strand([at(0.026, y, -0.19), at(0.024, y, 0.04)], 0.029, 0x777978, 8);
      }
    for (let j = 0; j < 2; j++) {
      const s = 0.229 + j * 1.67;
      iron.strand([at(0.122, 0.613, s), at(0.013, 0.613, s)], 0.036, 0x7f8386, 8);
    }
  }
  return { anchor: casting.geometry(), ferrule: iron.geometry() };
}
