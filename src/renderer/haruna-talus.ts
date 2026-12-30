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
    // Keep the same plant clearings and random stream upstream.
    const variant = rng.next() > 0.5 ? 'Talus1' : 'Talus0';
    const light = rng.range(0.92, 1.39) - 0.31 * damp;
    if (s >= (1395 - scarpStart) * 3) return;
    contact(s, r, span * 0.86, depth * 0.89);
    stone.add(
      variant,
      (u, v, w) => {
        const a = c * u - t * w;
        const [x, y, z] = seat(s + a * span, r - (t * u + c * w) * depth + lean * a);
        const h = (v - 0.041) * relief;
        return [x + h * n.x, y + h * n.y, z + h * n.z];
      },
      damp > 0.44 ? 0xced6b5 : 0xfff5e7,
      light,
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
  return { growth, ledges: exitLedges(seat), stone: stone.build(kit), litter: litter.geometry() };
}

// Broken seams at the exit. Each rim is buried vertically at its own
// triangle, including where the cut rolls onto the shallow toe.
function exitLedges(seat: Scarp['seat']) {
  const rock = new StripMesh();
  const rng = new SeededRng(1396);
  function flake(s: number, r: number, length: number, width: number, height: number, dip: number) {
    const { wash, damp } = weathering(seat(s, r));
    if (wash > 0.17) return;
    const tint = rng.next() < 0.4 ? 0x928572 : 0x837e6e;
    const point = (u: number, v: number, h: number, shade: number): Knot => {
      const a = s + u * length,
        b = r + v * width + dip * u;
      const [x, y, z] = seat(a, b);
      return [[x, y + h, z], a, b + y * 0.45, shade * (1 - 0.26 * damp)];
    };
    const crest = point(-0.14, 0.08, height, 1.16);
    const sides = 5 + Math.floor(rng.next() * 4);
    const rim = Array.from({ length: sides }, (_, i) => {
      const angle = ((i + rng.range(-0.19, 0.19)) * 2 * Math.PI) / sides;
      const u = Math.cos(angle) * rng.range(0.8, 1.15),
        v = Math.sin(angle) * rng.range(0.68, 1.1);
      const bevel = rng.range(0.42, 0.83);
      return {
        foot: point(u, v, -Math.min(0.1, height * 0.6), 0.64),
        lip: point(
          u * bevel,
          v * bevel,
          height * (rng.range(0.5, 0.8) - 0.18 * v),
          rng.range(0.85, 1.18),
        ),
      };
    });
    for (const [i, a] of rim.entries()) {
      const b = rim[(i + 1) % sides]!;
      rock.face(tint, a.foot, b.foot, b.lip, a.lip);
      rock.face(tint, a.lip, b.lip, crest);
    }
  }
  // Leave soil exposed between the low, crumbling nose and the
  // higher fracture. Only the toe traps the smallest fragments.
  const low = (1398 - scarpStart) * 3;
  flake(low - 0.74, 1.23, 0.78, 0.23, 0.32, 0.16);
  flake(low + 0.41, 1.49, 0.48, 0.18, 0.24, 0.11);
  flake(low - 0.32, 0.91, 0.41, 0.16, 0.22, 0.08);
  const high = (1402 - scarpStart) * 3;
  flake(high - 1.26, 2.24, 0.61, 0.23, 0.29, -0.21);
  flake(high, 1.85, 0.92, 0.31, 0.43, -0.26);
  flake(high + 1.32, 1.43, 0.56, 0.24, 0.33, -0.15);
  flake(high + 0.45, 1.22, 0.37, 0.21, 0.19, -0.08);
  for (const [base, count] of [
    [low - 0.58, 8],
    [high + 0.94, 15],
  ] as const) {
    for (let i = 0; i < count; i++) {
      const size = rng.range(0.05, 0.23);
      flake(
        base + rng.range(-1.2, 1.6) * rng.next(),
        rng.range(0.26, 0.65),
        size,
        size * 0.64,
        size * 0.69,
        rng.range(-0.06, 0.06),
      );
    }
  }
  return rock.geometry();
}
