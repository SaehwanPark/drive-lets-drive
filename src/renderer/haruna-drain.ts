import { smoothstep } from '../shared/math';
import type { transform } from './haruna-bank';
import { retaining } from './haruna-contours';
import type { StripMesh, Knot } from './haruna-sweep';

export const inset = (i: number, side: number) => side < 0 && i >= 1968 && i < 1997;
export const hasDrain = (i: number, side: number) =>
  inset(i, side) || retaining(i + 0.5, side) > 0.13;

// Sump geometry in tools/av/haruna33/steel.py ends at -0.3965 and
// +0.0835 m. Pitch a patched concrete apron into the road-side lip and
// return the opposite edge under the battered wall. Never move the paint.
function joint(s: number) {
  const weather = 0.52 * Math.sin(s * 1.74) + 0.32 * Math.cos(s * 3.73) + 0.16 * Math.sin(s * 27.1);
  const width = 0.177 + 0.042 * weather + 0.013 * Math.sin(54 * s);
  return { weather, width };
}

function fade(i: number, t: number, side: number) {
  const start = hasDrain(i - 1, side) ? 1 : smoothstep(0, 0.34, t);
  const end = hasDrain(i + 1, side) ? 1 : smoothstep(1, 0.66, t);
  return start * end;
}

export function apronHeight(r: number, s: number, side: number) {
  if (r > -0.3965) return 0.024;
  const { width } = joint(s);
  const t = (-r - 0.3965) / width;
  if (t >= 1.09) return 0;
  const i = Math.floor(s);
  const mix = fade(i, s - i, side);
  const h = (0.011 + 0.008 * Math.min(1, t)) * (1 - smoothstep(0.92, 1.09, t));
  return Math.max(0, (h + 0.009) * mix - 0.009);
}

export function seatDrain(
  mesh: StripMesh,
  at: ReturnType<typeof transform>,
  i: number,
  side: number,
) {
  const low = inset(i, side);
  function section(t: number, groove = false) {
    const s = i + t;
    const { weather, width } = joint(s);
    const mix = fade(i, t, side);
    const damp = (0.89 + 0.13 * weather) * (groove ? 0.43 : 1);
    const point = (r: number, y: number, shade: number): Knot => [
      at(r, y * mix - (1 - mix) * 0.009, t * 3),
      s * 1.71,
      (r + y) * 0.79,
      damp * shade,
    ];
    const seam = groove ? 0.005 : 0;
    return [
      point(-0.3965 - width * 1.09, -0.002, 0.37),
      point(-0.3965 - width * 0.98, 0.011 - seam, 0.65),
      point(-0.3965 - width * 0.92, 0.018 - seam, 1.04),
      point(-0.427, 0.012 - seam, 0.84),
      point(-0.406, 0.011 - seam, 0.48),
      point(-0.393, 0.017, 0.61),
      // The outer seat disappears behind either wall. Leave the grate open.
      point(low ? -0.003 : 0.072, 0.018, 0.51),
      point(low ? 0.014 : 0.103, 0.053 - seam, 0.76),
      point(low ? 0.086 : 0.279, 0.079 - seam, 0.44),
    ];
  }
  const colors = [0x4b4036, 0x777269, 0x999282, 0x706250, 0x584c40, 0, 0x726d62, 0x746e5d];
  let last = section(0, true);
  function add(next: Knot[]) {
    for (const [k, color] of colors.entries()) {
      if (!color) continue;
      const a = last[k]!,
        b = next[k]!,
        c = next[k + 1]!,
        d = last[k + 1]!;
      if (side < 0) mesh.face(color, a, b, c, d);
      else mesh.face(color, d, c, b, a);
    }
    last = next;
  }
  for (let n = 0; n < 3; n++) {
    add(section(n / 3 + 0.004));
    for (let k = 1; k < 6; k++) add(section(n / 3 + k / 18));
    add(section((n + 1) / 3 - 0.004));
    add(section((n + 1) / 3, true));
  }
}
