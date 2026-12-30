import * as T from 'three';
import { positionWorld, smoothstep } from 'three/tsl';
import { SeededRng } from '../shared/math';
import { MeshBatch, type Point } from './mesh-batch';
import type { StreetJob } from './street-kit';

// The side lawn begins outside the concrete walk. The cut ends clear
// the junctions at both ends of each diagonal.
export function parkGrass() {
  function strip(x: number, z: number, endX: number, endZ: number, width: number) {
    const length = Math.hypot(endX - x, endZ - z);
    const u = (endX - x) / length,
      v = (endZ - z) / length;
    const dx = positionWorld.x.sub(x),
      dz = positionWorld.z.sub(z);
    const along = dx.mul(u).add(dz.mul(v));
    const across = dz.mul(u).sub(dx.mul(v)).abs();
    const cut = along.min(along.negate().add(length)).sub(16.4);
    const band = across.sub(11.1).min(across.negate().add(width));
    return cut.min(band);
  }
  const x = positionWorld.x,
    z = positionWorld.z;
  // In front of the six clubhouses, keep a straight paved launch path
  // from every centre door and a second walk parallel to Kelly Drive.
  const forecourt = x.add(637).abs().negate().add(23.5).min(z.add(730).abs().negate().add(83));
  const path = z.add(808).div(26).fract().sub(0.5).abs().mul(26);
  const bays = path.sub(4.9).min(x.add(647).abs().sub(1.7)).min(forecourt);

  const gallery = x.add(520).abs();
  const east = gallery
    .negate()
    .add(38)
    .min(gallery.sub(13.75))
    .min(z.add(673).abs().negate().add(19));
  const edge = strip(-52, -52, -220, -210, 15.92)
    .max(strip(-420, -420, -620, -620, 25.87))
    .max(bays)
    .max(east);
  return {
    grass: smoothstep(-0.08, 0.04, edge),
    wear: smoothstep(0.01, 1.64, edge.abs()).oneMinus(),
  };
}

// Pass through existing gaps between the island trees to the inside of the
// four diagonal walks. Each path ends under the back edge of the concrete.
export const loganPaths = [53, 134, 207, 292].map((degrees) => {
  const yaw = (degrees * Math.PI) / 180;
  const sx = Math.sin(yaw),
    sz = Math.cos(yaw);
  const length = (24.54 * Math.SQRT2) / (Math.abs(sx) + Math.abs(sz));
  return { sx, sz, length };
});

export function paths() {
  const paving = new MeshBatch();
  const rng = new SeededRng(2249);
  const tints = [0xc6b396, 0xc5b396, 0xb6a993, 0xcbbb9d, 0xcfb491];
  for (const { sx, sz, length } of loganPaths) {
    const stone = (color: number, a: number, b: number, near: number, far: number, y: number) => {
      const pt = (d: number, u: number): Point => [sx * d + sz * u, y, sz * d - sx * u];
      paving.quad(color, pt(near, a), pt(far, a), pt(far, b), pt(near, b));
    };
    stone(0x67584b, -1.456, 1.456, 5.548, length, 0.014);
    const count = Math.ceil((length - 5.55) / 0.88);
    const step = (length - 5.55) / count;
    for (let i = 0; i < count; i++) {
      const start = 5.55 + step * i;
      const end = start + step - 0.018;
      const middle = start + step / 2;
      const splash = Math.exp(-(middle - 5.55) * 0.95);
      const entry = Math.max(0, 1 - (length - middle) / 3.9);
      for (let j = -2; j < 2; j++) {
        const inside = j === -1 || j === 0;
        const tint = new T.Color(tints[Math.floor(rng.next() * 5)]!)
          .lerp(new T.Color(0x716657), inside ? 0.06 : 0.24 + entry * 0.32)
          .lerp(new T.Color(0x496564), splash * 0.86);
        stone(tint.getHex(), 0.591 * j + 0.009, 0.591 * (j + 1) - 0.009, start, end, 0.018);
      }
      for (const side of [-1, 1]) {
        stone(
          new T.Color(i % 3 === 0 ? 0x92593b : 0xad7251)
            .lerp(new T.Color(0x503d31), Math.max(entry, splash) * 0.82)
            .getHex(),
          side * 1.324 - 0.122,
          side * 1.324 + 0.122,
          start,
          end,
          0.019,
        );
      }
    }
  }
  return paving.build();
}

export function loganWalks(x: number, z: number, { group, owned }: StreetJob) {
  const paving = paths();
  const material = new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.893 });
  const slab = new T.Mesh(paving, material);
  slab.position.set(x, 0, z);
  slab.receiveShadow = true;
  group.add(slab);
  owned.push(paving, material);
}
