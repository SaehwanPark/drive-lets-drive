import { clamp01, SeededRng, smoothstep } from '../shared/math';
import { sidewalk, type Placement } from '../shared/street-border';
import type { Garden } from './footway-beds';

// Metres in the compressed city. The back of the brick walk, not the
// kerb, is the seam. The existing crosswalk in the lawn bends at Z 315.
export const walkBack = 840 + 4.6 + sidewalk.offset + sidewalk.width / 2;
export const gardenAxis = 349;
export const terraceAxis = 276;
export const gardenCircle = { x: 860.7, z: gardenAxis, radius: 1.68 };
export const eastWalk = (z: number) => 875.8 + 5 * Math.sin(0.032 * z);

type Bed = readonly [west: number, north: number, east: number, south: number];
// Keep a continuous walk down the middle. The southern beds turn
// around a circular court. The terrace opens out behind the bench.
export const thirdBeds: readonly Bed[] = [
  [851, 229, 854.4, 249],
  [851, 254, 854.4, 267],
  [851, 282, 854.4, 302],
  [857.9, 229, 864.7, 249],
  [861, 254, 864.7, 266],
  [861, 282, 864.7, 294],
  [851, 324, 854.4, 343.8],
  [851, 354.2, 854.4, 374],
  [851, 378, 854.4, 399],
  [857.9, 324, 865, 334],
  [857.9, 338, 865, 343.8],
  [857.9, 354.2, 865, 374],
  [857.9, 378, 865, 399],
];

// The terrace is seen at a grazing angle from the northbound driver.
// Two legible approaches use the existing open ground and the already
// authorized gallery apron. They are flush paving, not new collision.
export const galleryWalks = [
  {
    width: 5.2,
    points: [
      [walkBack, 370],
      [867.8, 348.5],
      [875.5, 326.6],
      [884.3, 297],
      [884.3, 295],
    ],
  },
  {
    width: 4.4,
    points: [
      [walkBack, 241],
      [866.7, 233.9],
      [884.3, 224.8],
    ],
  },
] as const;

export function galleryWalkMargin(x: number, z: number) {
  let margin = Infinity;
  for (const { width, points } of galleryWalks) {
    for (let i = 1; i < points.length; i++) {
      const [a, b] = [points[i - 1]!, points[i]!];
      const dx = b[0] - a[0],
        dz = b[1] - a[1];
      const t = clamp01(((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz));
      margin = Math.min(margin, Math.hypot(x - a[0] - t * dx, z - a[1] - t * dz) - width / 2);
    }
  }
  return margin;
}

// Replace the old scatter only inside the two new garden rooms.
export const courts = [
  [224, 306],
  [320, 405],
] as const;
export function insideCourt(z: number) {
  return z >= 210 && z <= 420;
}

export function thirdPlanting(parts: Garden, gallery = false) {
  const rng = new SeededRng(349276);
  const tall: Placement[] = [];
  for (const [west, north, east, south] of thirdBeds) {
    // Low foliage at the stone edge, airy perennials inside it. Plant
    // the deeper beds around a grass centre rather than filling them.
    for (let z = north + 0.66; z < south - 0.59; z += rng.range(0.43, 0.69)) {
      const run = Math.sin(z * 0.69 + west) + 0.52 * Math.cos(z * 0.31);
      for (let x = west + 0.63; x < east - 0.55; x += rng.range(0.49, 0.7)) {
        const depth = Math.min(x - west, east - x, z - north, south - z);
        if (depth > 1.8) continue;
        const px = x + rng.range(-0.09, 0.09);
        const pz = z + rng.range(-0.09, 0.09);
        const yaw = rng.range(0, 2 * Math.PI);
        const wave = run + 0.69 * Math.cos(x * 1.87) + rng.range(-0.32, 0.32);
        if (depth > 0.98 && wave > -0.64) {
          const spread = rng.range(0.85, 1.24);
          // Taper the ends to keep the terrace entrances visible.
          const shoulder = smoothstep(0, 3, Math.min(z - north, south - z));
          const height =
            (west > 855 ? 1.18 : 0.93) * (0.59 + 0.41 * shoulder) +
            wave * 0.22 +
            rng.range(-0.13, 0.16);
          // Keep the eye-level vista open as well as the actual walk.
          // Retain the dry soil and lower edging outside the approach.
          const margin = gallery ? galleryWalkMargin(px, pz) : Infinity;
          if (margin < 1.7) continue;
          tall.push({
            center: [px, 0, pz],
            yaw,
            size: [spread, height, spread],
            color: run > 0.75 ? 0xfff7e3 : 0xcde5da,
          });
        } else {
          const plant =
            wave > 1.03 && depth > 0.76 ? 'Coneflower' : wave > -0.37 ? 'Liriope' : 'Sedge';
          const w = Math.min(rng.range(0.88, 1.32), (depth - 0.11) / 0.55);
          const h = rng.range(0.75, 1.31) * Math.min(1.21, depth);
          if (!gallery || galleryWalkMargin(px, pz) > w * 0.6)
            parts.add(plant, [px, 0, pz], yaw, [w, h, w]);
        }
      }
    }
  }
  for (let i = 0; i < 27; i++) {
    const a = i * 2.39996,
      r = Math.sqrt(i / 27) * 1.24;
    const x = gardenCircle.x + r * Math.cos(a),
      z = gardenAxis + r * Math.sin(a);
    parts.add(i < 12 ? 'Coneflower' : 'Liriope', [x, 0, z], a, [1, 1.6 - r * 0.68, 1]);
  }
  return tall;
}
