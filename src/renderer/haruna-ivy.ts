import type { Point } from './mesh-batch';
import { SeededRng } from '../shared/math';
import type { StripMesh, Knot } from './haruna-sweep';

type Wall = {
  at: (station: number, y: number, relief?: number) => Point;
  height: (station: number) => number;
};

function leaf(
  mesh: StripMesh,
  wall: Wall,
  rng: SeededRng,
  i: number,
  y: number,
  angle: number,
  distance: number,
  size: number,
  color: number,
  strength: number,
) {
  const u = Math.sin(angle);
  const v = Math.cos(angle);
  const reach = rng.range(0.16, 0.536);
  function knot(t: number, w: number, d: number, shade: number): Knot {
    const x = i + ((u * t + v * w) * size) / 3;
    return [
      wall.at(x, y + (u * w - v * t) * size, -distance - size * (d + t * reach)),
      0,
      0,
      strength * shade,
    ];
  }
  const mid = knot(0.43, 0, 0.21, 1.17);
  const top = knot(0.073, 0, 0, 0.58);
  const end = knot(1, 0, 0.077, 1.08);
  for (const s of [-1, 1]) {
    const value = s < 0 ? 0.66 : 0.89;
    const a = knot(-0.064, s * 0.276, 0.07, 0.88 * value);
    const b = knot(0.219, s * 0.331, 0.116, 1.05 * value);
    const c = knot(0.41, s * 0.531, 0.031, 0.97 * value);
    const e = knot(0.53, s * 0.247, 0.061, 0.88 * value);
    mesh.face(color, mid, top, a, b, c, e, end);
  }
}

// Leaves come down from the earthen side of the coping in occasional
// hanging mats. The open ends of the drain pipes stay uncovered.
export function ivy(mesh: StripMesh, wall: Wall, start: number, end: number, side: number) {
  const rng = new SeededRng(20867 + start);
  const colors = [0x647734, 0x85944a, 0x5e773f, 0x71834a, 0x627a3c, 0x738340];
  for (let i = start + 0.47; i < end - 0.43; i += rng.range(0.25, 1.63)) {
    if (wall.height(i) < 0.74) continue;
    const wet = Math.sin(0.79 * i + side) + 0.51 * Math.cos(i * 2.1);
    if (wet < -0.714) continue;
    const density = rng.range(3, 11) + wet * 4;
    for (let j = 0; j < density; j++) {
      const root = i + rng.range(-0.3, 0.3);
      const y = wall.height(root);
      const m = rng.range(0.036, 0.164);
      const drop = Math.min(y - 0.53, rng.range(0.236, 1.12) + wet * 0.374);
      if (drop < 0.16) continue;
      const d = rng.range(0.097, 0.218);
      const tint = colors[Math.floor(rng.next() * colors.length)]!;
      const path: Point[] = [
        wall.at(root, y + 0.036, 0.64),
        wall.at(root, y + m, 0.15),
        wall.at(root, y + m * 0.72, -d),
      ];
      const n = Math.ceil(drop / 0.059);
      let x = root;
      const lean = rng.range(-0.42, 0.37);
      for (let k = 0; k <= n; k++) {
        const t = k / n;
        x += rng.range(-0.024, 0.021) + lean * 0.019;
        const h = y - drop * t;
        const depth = d + 0.044 * Math.sin(Math.PI * t) + 0.031 * Math.sin(t * 13);
        const p = wall.at(x, h, -depth);
        path.push(p);
        const angle = (k % 2 ? 1 : -1) * rng.range(0.37, 1.356);
        leaf(
          mesh,
          wall,
          rng,
          x,
          h,
          angle,
          depth,
          rng.range(0.058, 0.192) * (1 - 0.453 * t),
          tint,
          rng.range(0.54, 1.24),
        );
        if (k % 3 === 0) {
          const q = x + (k % 2 ? -1 : 1) * 0.032;
          mesh.strand([p, wall.at(q, h - 0.039, -depth)], 0.0039, 0x544c29, 3);
          leaf(mesh, wall, rng, q, h - 0.039, -angle, depth, 0.122 * (1 - 0.421 * t), tint, 0.79);
        }
      }
      mesh.strand(path, 0.0058, 0x585737, 3);
    }
  }
}
