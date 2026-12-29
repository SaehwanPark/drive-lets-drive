import * as T from 'three';
import { positionWorld, smoothstep, mix, vec3 } from 'three/tsl';
import { SeededRng } from '../shared/math';
import { MeshBatch } from './mesh-batch';
import { NearbyInstances, type Placement } from './nearby-instances';
import { streetRanges } from './street-range';
import type { StreetJob } from './street-kit';

// The apron can be crossed, so keep all beds flush. Long gaps for
// Market, Arch and Vine. No trees or new hard edges in a driveway.
const shore = [-818, -662];
export function bankFinish() {
  const x = positionWorld.x,
    z = positionWorld.z.abs();
  const across = (center: number, half: number) =>
    smoothstep(half - 0.05, half + 0.05, x.sub(center).abs()).oneMinus();
  const along = (lo: number, hi: number) =>
    smoothstep(lo, lo + 0.06, z).mul(smoothstep(hi - 0.06, hi, z).oneMinus());
  const ring = z.add(63).mod(85);
  const border = smoothstep(3.18, 3.31, ring).mul(smoothstep(81.71, 81.83, ring).oneMinus());
  const shoreMask = across(shore[0]!, 23.2)
    .max(across(shore[1]!, 23.2))
    .mul(along(22, 192))
    .mul(border);
  const grass = shoreMask
    .max(across(-883, 5.25).mul(along(21.5, 187)).mul(border))
    .max(across(-936, 58).mul(along(226, 396)).mul(border));
  const court = across(-940, 46).mul(along(64, 189));
  const row = x.add(983).mod(18);
  const edge = smoothstep(0.09, 0.138, row.sub(5.25).abs()).oneMinus();
  const stripe = smoothstep(0.05, 0.09, z.mod(2.82).sub(1.41).abs())
    .oneMinus()
    .mul(smoothstep(5.25, 5.32, row).oneMinus());
  const paint = edge.max(stripe).mul(court).mul(along(68, 184));
  const tint = mix(vec3(1), vec3(0.298, 0.336, 0.381), court);
  return { grass, tint: mix(tint, vec3(1.37, 1.34, 1.15), paint) };
}

function stems() {
  const b = new MeshBatch(),
    rng = new SeededRng(678);
  for (let i = 0; i < 57; i++) {
    const x = rng.range(-1.3, 1.3),
      z = rng.range(-1.25, 1.25);
    const tone = [0x59683c, 0x768041, 0x707948, 0x748346, 0x4d612f][i % 5]!;
    for (let j = 0; j < 3; j++) {
      const a = rng.range(0, Math.PI * 2);
      const h = rng.range(0.33, 0.87),
        dx = 0.15 * Math.sin(a),
        dz = 0.15 * Math.cos(a);
      const u = x - dz * 2.23,
        v = z + dx * 2.23;
      b.quad(
        tone,
        [x - dx, 0, z - dz],
        [x + dx, 0, z + dz],
        [u + 0.044 * dx, h, v + 0.044 * dz],
        [u, h, v],
      );
      if (((j + 1) * i) % 11 === 0)
        b.quad(
          0xb29d65,
          [u, h - 0.03, v],
          [u + 0.25 * dx, h - 0.06, v + 0.25 * dz],
          [u - dz * 0.75, h + 0.211, v + dx * 0.75],
          [u - dz * 0.75 - 0.02, h + 0.211, v + dx * 0.75 - 0.012],
        );
    }
  }
  return b.build();
}

export function riverBeds({ range, group, nearby, owned }: StreetJob) {
  const rows: Placement[] = [];
  const rng = new SeededRng(3117);
  for (const sign of [-1, 1]) {
    for (const x of [-883, -838, -799, -682, -642, -881, -897]) {
      const lawn = x === -881 || x === -897;
      for (let z = lawn ? 229 : 24; z < (lawn ? 394 : 185); z += rng.range(1.6, 3.3)) {
        if (Math.abs(((z + 20.5) % 85) - 42.5) < 5.74 || rng.next() < 0.2) continue;
        const size = rng.range(0.67, 1.23);
        rows.push({
          center: [x + rng.range(-1.11, 1.11), 0, sign * z],
          size: [size, size, size],
          color: rng.next() < 0.3 ? 0xe0e9ca : 0xffffff,
          yaw: rng.range(0, 6.28),
        });
      }
    }
  }
  const mat = range.surface(streetRanges.furniture, {
    vertexColors: true,
    side: T.DoubleSide,
    roughness: 0.94,
  });
  const clump = new NearbyInstances(rows, stems(), mat, streetRanges.furniture);
  clump.mesh.receiveShadow = true;
  group.add(clump.mesh);
  nearby.push(clump);
  owned.push(clump);
}
