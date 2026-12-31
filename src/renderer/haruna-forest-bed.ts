import { Color, Vector3 } from 'three';
import type { Track } from '../shared/circuit/track';
import { meadowEnd } from '../shared/haruna-districts';
import { SeededRng, smoothstep } from '../shared/math';
import type { relief } from './circuit-relief';
import { transform } from './haruna-bank';
import type { Hillside } from './haruna-earth';
import { habitat, patch } from './haruna-ecotopes';
import { rock } from './haruna-humus';
import { StripMesh, type Knot } from './haruna-sweep';
import type { Furrow } from './haruna-undergrowth';
import type { woodline } from './haruna-woodline';

// Beyond the existing scuffed gravel shelf and planted batter, the ground
// is the 4 m survey mesh. Its actual triangles support all three layers.
export function forestBed(
  track: Track,
  field: ReturnType<typeof relief>,
  hill: Hillside,
  { reach, shelter }: ReturnType<typeof woodline>,
) {
  const rng = new SeededRng(477494);
  const herbs: Furrow[] = [];
  const litter = new StripMesh();
  const ground = field.ground;
  function floor(x: number, y: number, z: number) {
    const { wet, runoff, light } = habitat(x, z);
    const shade = shelter(x, y, z);
    const fringe = 0.57 * patch(x, z, 5.7) + 0.26 * patch(x, z, 2.1);
    const moss = smoothstep(0.18, 0.74, wet + 0.22 * shade + fringe);
    return { moss, shade, runoff, light };
  }

  // Stain the shared earth itself. Never bridge the grade with a second
  // sheet of soil or adjust heights underneath the original root flares.
  const p = field.geometry.getAttribute('position');
  const colors = field.geometry.getAttribute('color');
  const green = new Color(0x536339);
  const tint = new Color(),
    original = new Color();
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i),
      z = p.getZ(i);
    const weight = reach(x, z);
    if (!weight) continue;
    const gap = field.closest(x, z).d;
    const amount = weight * smoothstep(4.5, 9, gap) * smoothstep(29, 19, gap);
    if (amount === 0) continue;
    const { moss, shade } = floor(x, p.getY(i), z);
    tint
      .setHex(0x695137)
      .lerp(green, moss)
      .multiplyScalar(1 - 0.47 * shade + 0.17 * patch(x, z, 3));
    original.fromBufferAttribute(colors, i).lerp(tint, amount);
    colors.setXYZ(i, original.r, original.g, original.b);
  }

  // Fold a fallen leaf over the same face as its buried stem.
  function leaf(x: number, z: number) {
    const a = rng.range(0, Math.PI * 2),
      length = rng.range(0.05, 0.105);
    const c = Math.cos(a) * length,
      s = Math.sin(a) * length;
    function tip(u: number, v: number, h: number, value: number): Knot {
      const px = x + c * u - s * v,
        pz = z + s * u + c * v;
      return [[px, ground(px, pz) + h, pz], px, pz, value];
    }
    const base = tip(-0.91, 0, -0.005, 0.47),
      end = tip(1, 0, 0.009, 0.94),
      fold = tip(0, 0, 0.016, 0.79);
    const color = rng.next() < 0.68 ? 0x916638 : 0xac8e53;
    litter.face(color, base, tip(-0.2, 0.42, 0.008, 0.61), end, fold);
    litter.face(color, base, fold, end, tip(-0.11, -0.39, 0.006, 1.1));
  }

  // Irregular colonies follow the moisture field across station joints.
  // Let dry mineral seams interrupt them, including under dense crowns.
  for (let i = meadowEnd; i < 520; i++)
    for (const side of [-1, 1]) {
      const at = transform(track, i, side);
      for (let k = 0; k < 36; k++) {
        const [x, , z] = at(rng.range(6.8, 23), 0, rng.range(0, 3));
        const gap = field.closest(x, z).d;
        if (gap < 6.7 || rng.next() > reach(x, z) * smoothstep(23, 16, gap)) continue;
        const y = ground(x, z);
        const { moss, shade, runoff, light } = floor(x, y, z);
        const broken = patch(x, z, 1.7);
        const growth = smoothstep(0.04, 0.84, moss + 0.36 * light + 0.25 * broken - 0.21 * shade);
        if (rng.next() < 0.23 + 0.69 * growth) {
          const fern = runoff + 0.27 * shade + 0.19 * broken > 0.42;
          const kind = fern ? 'fern' : growth > 0.42 ? 'bamboo' : 'sedge';
          const size = (0.46 + 0.42 * growth) * (fern ? 1.48 : 0.89);
          for (let j = 0; j < 3; j++) {
            const u = x + rng.range(-0.62, 0.62),
              v = z + rng.range(-0.62, 0.62);
            const h = ground(u, v);
            const normal = new Vector3(
              ground(u - 0.2, v) - ground(u + 0.2, v),
              0.67,
              ground(u, v - 0.2) - ground(u, v + 0.2),
            ).normalize();
            herbs.push([
              kind,
              [u, h - 0.017, v],
              size * rng.range(0.64, 1.14),
              0.76 + 0.33 * light - 0.21 * shade,
              normal,
            ]);
          }
        } else if (shade > 0.45 || gap < 10) {
          for (let j = 0; j < 6; j++) {
            const u = x + rng.range(-0.51, 0.51),
              v = z + rng.range(-0.51, 0.51);
            if (gap < 10 && broken < 0 && j < 3)
              rock(litter, hill, u, v, rng.range(0.032, 0.105), rng);
            else leaf(u, v);
          }
        }
      }
    }
  return { herbs, litter: litter.geometry() };
}
