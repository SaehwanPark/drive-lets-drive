import { Vector3 } from 'three';
import { SeededRng, smoothstep } from '../shared/math';
import { patch } from './haruna-ecotopes';
import { RoadLayer } from './haruna-mesh';
import { scarpLength, scarpStart, scarpWidth, weathering, type Scarp } from './haruna-scarp';
import { StripMesh, type Knot } from './haruna-sweep';
import type { Furrow } from './haruna-undergrowth';
import type { WaysideKit } from './haruna-wayside';

export function dressScarp({ seat, contact }: Scarp, kit: WaysideKit) {
  const rng = new SeededRng(37267);
  const stone = new RoadLayer<'Talus0' | 'Talus1'>();
  const litter = new StripMesh();
  const growth: Furrow[] = [];
  const ledges: { s: number; r: number; span: number; depth: number }[] = [];
  const up = new Vector3(0, 1, 0);

  function normal(s: number, r: number) {
    const p = new Vector3(...seat(s + 0.11, r)).sub(new Vector3(...seat(s - 0.11, r)));
    const q = new Vector3(...seat(s, r + 0.07)).sub(new Vector3(...seat(s, r - 0.07)));
    return p.cross(q).normalize();
  }

  // The kit contains several separate chips. Fit their individual rims
  // to the cut, rather than balancing the whole piece on a tangent plane.
  function outcrop(s: number, r: number, span: number) {
    const { wash, damp } = weathering(seat(s, r));
    if (wash > 0.17) return;
    const n = normal(s, r);
    const angle = rng.range(0, 2 * Math.PI);
    const c = Math.cos(angle),
      t = Math.sin(angle);
    const depth = span * n.y * rng.range(0.42, 0.82);
    const relief = span * rng.range(0.38, 0.76);
    const lean = rng.range(-0.13, 0.13) * depth;
    if (span > 0.42) ledges.push({ s, r, span, depth });
    const bedded = smoothstep((1388 - scarpStart) * 3, (1396 - scarpStart) * 3, s);
    contact(s, r, span * 0.86, depth * (0.89 - 0.19 * bedded));
    stone.add(
      rng.next() > 0.5 ? 'Talus1' : 'Talus0',
      (u, v, w) => {
        const a = c * u - t * w;
        const [x, y, z] = seat(s + a * span, r - (t * u + c * w) * depth + lean * a);
        // Translate the toe and lip against the actual seat of each
        // vertex, not the tangent normal of the whole boulder. A local
        // normal offset on this steep cut can move a rock out of the
        // substrate and expose a black underside. The exit's bedrock
        // ribs are low, exposed surfaces; preserve the smaller chips.
        const h = (v - 0.041) * relief;
        const exposed = (v - 0.135) * relief * (span > 0.42 ? 0.59 : 0.8);
        return [
          x + (1 - bedded) * h * n.x,
          y + (1 - bedded) * h * n.y + bedded * exposed,
          z + (1 - bedded) * h * n.z,
        ];
      },
      damp > 0.44 ? 0xced6b5 : 0xfff5e7,
      rng.range(0.92, 1.39) - 0.31 * damp,
    );
  }

  // Broken stone ledges follow the harder ribs. Detached debris collects
  // below them, thinning towards the maintained shelf behind the rail.
  for (const band of [1.66, 3.81]) {
    for (let s = 2; s < scarpLength - 2; s += rng.range(0.46, 1.32)) {
      const r = band + 0.78 * patch(s, band * 11, 4.7) + rng.range(-0.21, 0.21);
      const { rib, pocket } = weathering(seat(s, r));
      if (rib < 0.36 || pocket < -0.34) continue;
      const size = rng.range(0.71, 1.49) * (0.52 + 0.67 * rib);
      outcrop(s, r, size);
      outcrop(s + size * 0.36, r - 0.33, size * rng.range(0.18, 0.47));
      outcrop(s + rng.range(-0.38, 0.62), rng.range(0.37, 0.87), rng.range(0.17, 0.46));
    }
  }

  // The toe breaks through on the dry noses between washes. Let the
  // larger blocks run into the soil and scatter their chips downslope.
  for (const [station, size] of [
    [1369.2, 1.48],
    [1378.5, 1.79],
    [1402, 1.21],
  ] as const) {
    const s = (station - scarpStart) * 3;
    outcrop(s, 1.16, size);
    outcrop(s + size * 0.51, 0.88, size * 0.56);
    outcrop(s - size * 0.29, 0.63, size * 0.27);
  }

  function leaf(s: number, r: number) {
    const a = rng.range(-Math.PI, Math.PI);
    const u = Math.cos(a),
      v = Math.sin(a);
    const length = rng.range(0.038, 0.096);
    const tint = rng.next() < 0.6 ? 0x906532 : 0xb59151;
    const point = (x: number, z: number, h: number, shade: number): Knot => {
      const [px, py, pz] = seat(s + length * (x * u - z * v), r + length * (x * v + z * u));
      return [[px, py + h, pz], px, pz, shade];
    };
    const stem = point(-0.76, 0, -0.004, 0.51);
    const tip = point(1, 0, 0.014, 0.96),
      mid = point(0, 0, 0.011, 0.87);
    litter.face(tint, stem, point(-0.12, 0.31, 0.018, 0.78), tip, mid);
    litter.face(tint, stem, mid, tip, point(-0.08, -0.36, 0.021, 1.18));
  }

  for (let s = 0.9; s < scarpLength - 0.9; s += rng.range(0.15, 0.42)) {
    const toe = rng.range(0.18, 0.62);
    const { damp, pocket, wash } = weathering(seat(s, toe));
    if (wash < 0.14 && pocket + damp > 0.11) {
      outcrop(s, toe, rng.range(0.08, 0.23));
      for (let j = 0; j < 5; j++) leaf(s + rng.range(-0.21, 0.21), toe + rng.range(-0.05, 0.21));
    }
    for (const r of [
      rng.range(0.03, 0.96),
      rng.range(0.84, 3.42),
      rng.range(3.42, scarpWidth - 0.91),
    ]) {
      const site = weathering(seat(s, r));
      if (
        site.wash > 0.12 ||
        site.damp - 0.28 * site.rib + 0.21 * site.pocket < rng.range(-0.16, 0.62)
      )
        continue;
      const mown = smoothstep(0, 0.89, r);
      const fern = site.damp > 0.33 && mown > 0.38;
      const kind = fern ? (r > 3.64 ? 'bamboo' : 'fern') : r < 1 ? 'sedge' : 'straw';
      for (const offset of [0, rng.range(-0.36, 0.36), rng.range(-0.63, 0.63)]) {
        const u = s + offset;
        const v = r + rng.range(-0.27, 0.26) * mown;
        const p = seat(u, v);
        if (weathering(p).wash > 0.14) continue;
        if (
          ledges.some(
            ({ s, r, span, depth }) => ((u - s) / span) ** 2 + ((v - r) / depth) ** 2 < 0.21,
          )
        )
          continue;
        const size = (0.19 + 0.69 * mown) * (fern ? 1.28 : 0.81) * rng.range(0.44, 1.16);
        const n = normal(u, v);
        contact(u, v, size * 0.37, n.y * size * 0.35);
        const base = new Vector3(...p).addScaledVector(n, -0.043 * size);
        growth.push([
          kind,
          base.toArray(),
          size,
          rng.range(0.89, 1.33),
          n.lerp(up, fern ? 0.62 : 0.32).normalize(),
        ]);
      }
    }
  }
  return { growth, stone: stone.build(kit), litter: litter.geometry() };
}
