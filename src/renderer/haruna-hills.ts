import * as T from 'three';
import { SeededRng, clamp01 } from '../shared/math';
import { cutFirst, cutLast, valleyBend, escarpmentSide } from '../shared/haruna-section';
import { edge } from '../shared/circuit/ribbon';
import type { Track } from '../shared/circuit/track';
import { offset } from './circuit-location';
import { cutHeight } from './haruna-bank';
import type { grove } from './circuit-grove';

export function eastSlope(
  height: (x: number, z: number) => number,
  stands: ReturnType<typeof grove>,
  sculpt?: (x: number, z: number, height: number) => number,
) {
  // Trim only after the regular seeded planting. Outside this view the
  // choice of every earlier grove must stay unchanged.
  for (const trees of Object.values(stands)) {
    for (let i = trees.length - 1; i >= 0; i--) {
      const [x, , z] = trees[i]!.center;
      if (z < -756 || z > -47 || x < 680 || x > 1446) continue;
      if (x > 736 || x > 679 + 0.34 * Math.abs(z + 390)) trees.splice(i, 1);
    }
  }
  const cols = 175,
    rows = 171;
  const indices: number[] = [],
    coords: number[] = [],
    tints: number[] = [];
  const original: number[] = [];
  const c = new T.Color();
  for (let j = 0; j < rows; j++) {
    for (let i = 0; i < cols; i++) {
      const x = 738 + i * 4,
        z = -726 + j * 4;
      const base = height(x, z);
      const y = sculpt ? sculpt(x, z, base) : base;
      const seam = clamp01(Math.min(i / 4, (cols - 1 - i) / 14, j / 12, (rows - 1 - j) / 12));
      if (sculpt) original.push(87 + (base - 87) * seam);
      coords.push(x, 87 + (y - 87) * seam, z);
      const shade = 0.35 * Math.sin(x * 0.064 - z * 0.107) + 0.31 * Math.sin(z * 0.042 + x * 0.095);
      c.setHex(shade > 0.22 ? 0x536443 : shade < -0.22 ? 0x425750 : 0x415343);
      c.multiplyScalar(0.86 + 0.13 * Math.cos(y + z));
      tints.push(c.r, c.g, c.b);
      if (!i || !j) continue;
      const k = j * cols + i;
      indices.push(k - cols - 1, k - 1, k - cols, k - cols, k - 1, k);
    }
  }
  const geo = new T.BufferGeometry();
  geo.setAttribute('position', new T.Float32BufferAttribute(coords, 3));
  geo.setAttribute('color', new T.Float32BufferAttribute(tints, 3));
  geo.setIndex(indices);
  geo.computeVertexNormals();
  function ground(x: number, z: number, prior = false) {
    const px = (x - 738) / 4,
      pz = (z + 726) / 4;
    const i = Math.floor(px),
      j = Math.floor(pz);
    const a = j * cols + i;
    const u = px - i,
      v = pz - j;
    const h = (k: number) => (prior && sculpt ? original[k]! : coords[k * 3 + 1]!);
    return u + v <= 1
      ? h(a) * (1 - u - v) + h(a + 1) * u + h(a + cols) * v
      : h(a + cols + 1) * (u + v - 1) + h(a + 1) * (1 - v) + h(a + cols) * (1 - u);
  }
  return { geo, ground };
}

export function margin(track: Track, stands: ReturnType<typeof grove>) {
  const rng = new SeededRng(8023);
  for (let i = cutFirst; i < cutLast; i++) {
    const p = track.points[i]!;
    for (const side of [-1, 1]) {
      const wall = escarpmentSide(i) === side;
      const crest = wall ? cutHeight(i) * 6.37 : 0;
      const light = valleyBend(i) && side === 1;
      const patch = Math.sin(i * 0.44 + side) + Math.cos(i * 0.17);
      function bush(d: number, h: number, w: number, j: number) {
        const c = offset(
          p,
          edge(p, 4 * side) + side * d,
          crest - 0.25 + 0.19 * Math.cos(i * 1.6),
          rng.range(-1.6, 1.6),
        );
        const color = patch > 0.86 ? 0x959642 : patch < -0.81 ? 0x55712c : 0x738c40;
        const kind = j % 3 ? 'bracken' : 'hazel';
        // Keep the inside verge below the line from the chase camera
        // to the exit. Use the same seeded samples beyond this hairpin.
        if (side === -1 && valleyBend(i)) {
          h = Math.min(h, 0.64);
          w = Math.min(w, 1.23);
        }
        stands[kind].push({ center: c, size: [w, h, w], yaw: rng.range(0, 6.28), color });
      }
      for (let n = 0; n < 4; n++) {
        const d = wall ? rng.range(3.9, 4.8) : rng.range(1.33, 4.65);
        const limit = light ? 1.33 : wall ? 2.14 : 2.75;
        const h = rng.range(0.63, limit);
        bush(d, h, Math.min((d - 0.36) * 1.55, h * 1.86), n);
      }
      if (light || rng.next() < (wall ? 0.24 : 0.55)) continue;
      const h = rng.range(2.15, 5.62),
        w = rng.range(3.32, 6.7);
      bush(4.76, h, w, 3);
    }
  }
}
