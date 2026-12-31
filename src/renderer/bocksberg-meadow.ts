import { Color } from 'three';
import { SeededRng, smoothstep } from '../shared/math';
import type { Plant } from './circuit-grove';
import type { Survey } from './eifel-grid';
import type { Field, Give } from './hohe-fence';

// The open slope on sheet 5607 (1960) and the broken field edges in SU13
// inform the layout. The hay cut and these boundaries are inferred.
// u increases west, starting at the damp fold between the two shoulders.
const foot = (u: number) => 1985 + 0.1 * u + 2.45 * Math.cos(0.087 * u);
const stubble = new Color(0xc7ae6e);
const margin = new Color(0x556941);

export function meadowTint(pigment: Color, x: number, z: number, wet: number) {
  const u = -2058 - x;
  if (u < -90 || u > 78 || z < 1968 || z > 2066) return;
  const rise = z - foot(u);
  const fringe = Math.min(rise, 64 - rise, 69 - Math.abs(u + 6));
  const seam = Math.abs(u - 0.07 * rise);
  const rough = Math.min(seam, Math.abs(rise));
  const cut = smoothstep(2, 12, Math.min(fringe, seam)) * (1 - wet * 0.75);
  pigment.lerp(stubble, cut * (u < 0 ? 0.94 : 0.51));
  pigment.lerp(margin, (1 - smoothstep(2, 10, rough)) * smoothstep(-9, 1, fringe));
}

export function meadow(field: Field, survey: Survey, give: Give, hazel: Plant[]) {
  const rng = new SeededRng(3513);
  // Use the same terrain triangles for every stem and for the skirt of
  // each sheaf. The low spots keep long grass when the shoulders are cut.
  function place(
    part: 'Windrow' | 'Bent' | 'Yarrow',
    x: number,
    z: number,
    width: number,
    height: number,
  ) {
    const yaw = rng.range(0, 2 * Math.PI);
    const a = width * Math.cos(yaw),
      b = width * Math.sin(yaw);
    give(
      part,
      (u, h, v) => {
        const px = x + u * a - v * b,
          pz = z + v * a + u * b;
        return [px, field.ground(px, pz) + height * h, pz];
      },
      0xfff7e3,
      rng.range(0.77, 1.08),
    );
  }

  // Leave a headland below the cut and breaks between the wet pockets.
  // The second line climbs the fold instead of following the track.
  function tuft(u: number, rise: number, shelter: number) {
    const x = -2058 - u,
      z = foot(u) + rise;
    const wet = survey.sample(x, z)?.wet ?? 0;
    place('Yarrow', x, z, rng.range(1.15, 2.1), 0.82 + wet + 0.3 * shelter);
    if (shelter <= 0 || rng.next() > 0.4 + wet) return;
    const h = (1.8 + 1.75 * wet) * shelter;
    const w = h * rng.range(1.32, 1.98);
    hazel.push({
      center: [x, field.ground(x, z) - 0.12, z],
      size: [w, h, w * 0.83],
      yaw: rng.range(0, 2 * Math.PI),
      color: wet > 0.48 ? 0x627848 : 0x84914e,
    });
  }
  for (let u = -81; u < 67; u += rng.range(0.65, 1.63)) {
    const bank = Math.max(
      1 - Math.abs(u + 64) / 9,
      1 - Math.abs(u + 19) / 7,
      1 - Math.abs(u - 38) / 13,
    );
    tuft(u, rng.range(-1.1, 1.15), bank > 0.19 ? 0.29 + bank * rng.range(0.58, 1.05) : 0);
  }
  for (let t = 3; t < 62; t += rng.range(0.84, 1.82)) {
    const cover = Math.max(1 - Math.abs(t - 13) / 10, 1 - Math.abs(t - 42) / 14);
    tuft(0.07 * t + rng.range(-1.6, 1.6), t, cover > 0.2 ? cover * rng.range(0.85, 1.38) : 0);
  }

  // Two successive cuts on the drier eastern shoulder. Leave the wet
  // corner open, with short stubble around the gathered hay.
  for (const [u, t] of [
    [-52, 15],
    [-41, 15.6],
    [-34, 14],
    [-21, 16],
    [-16, 14.5],
    [-43, 31],
    [-27, 30.5],
    [-22, 32],
  ] as const) {
    const x = -2058 - u,
      z = foot(u) + t;
    place('Windrow', x, z, rng.range(0.84, 1.19), rng.range(0.79, 1.11));
    for (let i = 0; i < 7; i++) {
      place('Bent', x + rng.range(-2, 2), z + rng.range(-1.42, 1.42), 1.45, 1);
    }
  }
}
