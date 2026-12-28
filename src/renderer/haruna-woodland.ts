import { SeededRng, smoothstep } from '../shared/math';
import { retaining, signClearance } from './haruna-contours';
import type { Hillside } from './haruna-earth';
import type { linePoles } from './haruna-feeders';

type Tree = {
  x: number;
  y: number;
  z: number;
  yaw: number;
  form: number;
  wide: number;
  deep: number;
  tall: number;
  light: number;
  warm: number;
};

// Each elevation band has its own clearings. Slope moisture changes
// slowly across adjacent trees, crown shape and age change per stem.
function forest(x: number, z: number) {
  const cedar =
    Math.sin(0.091 * x - 0.037 * z) +
    Math.cos(0.074 * z + 0.037 * x) +
    0.42 * Math.cos(0.227 * x + 0.162 * z);
  const sun =
    Math.cos(0.37 * x + 0.19 * z) +
    Math.sin(0.049 * x - 0.107 * z) +
    0.57 * Math.sin(0.105 * x + 0.36 * z);
  const moss =
    Math.sin(0.31 * x - 0.13 * z) +
    Math.cos(0.17 * x + 0.44 * z) +
    0.45 * Math.sin(0.94 * x - 0.31 * z);
  return { cedar, sun, moss };
}

export function woodland(hill: Hillside, poles: ReturnType<typeof linePoles>) {
  const trees: Tree[] = [];
  const cells = new Map<number, Tree[]>();
  const key = (x: number, z: number) => x * 4096 + z;
  function room(x: number, z: number, r: number) {
    const i = Math.floor(x / 5),
      j = Math.floor(z / 5);
    for (let u = i - 1; u <= i + 1; u++)
      for (let v = j - 1; v <= j + 1; v++) {
        const row = cells.get(key(u, v));
        if (row?.some((b) => (x - b.x) ** 2 + (z - b.z) ** 2 < r * r)) return false;
      }
    return poles.every((p) => (x - p.x) ** 2 + (z - p.z) ** 2 > Math.min(3.61, r * r));
  }
  // Use a separate seed per layer, independent of the course seed and
  // the pre-existing plantings beyond these two arms.
  function sow(layer: number, pitch: number) {
    const rng = new SeededRng(72985 + layer * 3789);
    const high = layer === 0,
      shrub = layer === 2;
    for (let u = 409; u < 800; u += pitch)
      for (let v = -607; v < -312; v += pitch) {
        const x = u + rng.next() * pitch,
          z = v + rng.next() * pitch;
        const { gap, index, side, height, reach, outskirts } = hill.survey(x, z);
        if (reach <= 0.002 || outskirts < 9 || gap > (high ? 70 : shrub ? 10 : 27)) continue;
        const face = retaining(index, side);
        if (gap < (high ? 1.97 : shrub ? 1.29 : 2.84) + face * 0.457) continue;
        const hilltop = hill.ground(x, z);
        if (!Number.isFinite(hilltop)) continue;
        const { cedar, sun, moss } = forest(x, z);
        // G18 shows a canopy across the approach, with a longer break on
        // the north leg after it turns west. Shrubs continue under that gap.
        const sky = smoothstep(1983, 1992, index) * smoothstep(2021, 2004, index);
        const cover = high
          ? 1 + 0.14 * sun - 0.58 * sky * smoothstep(12, 2, gap)
          : shrub
            ? 0.78 + 0.22 * moss - 0.56 * smoothstep(4, 10, gap)
            : 0.65 + 0.23 * sun - 0.34 * smoothstep(13, 27, gap);
        if (rng.next() > cover || !room(x, z, high ? 3.55 : shrub ? 0.94 : 1.92)) continue;
        const fir = high && rng.next() < 0.12 + 0.62 * smoothstep(0.37, 1.9, cedar) && gap > 5.1;
        const form = shrub
          ? 14 + Math.floor(3 * rng.next())
          : !high
            ? 10 + Math.floor(4 * rng.next())
            : fir
              ? 6 + Math.floor(4 * rng.next())
              : Math.floor(6 * rng.next());
        const tall = high
          ? rng.range(0.81, 1.28) + 0.064 * sun + (fir ? 0.139 : 0)
          : shrub
            ? rng.range(0.39, 1.12) + 0.09 * moss
            : rng.range(0.54, 1.24);
        // Avoid low branches over the pavement, including downhill trunks
        // whose first live whorl might otherwise reach the roof of the car.
        const width = high
          ? rng.range(0.79, 1.17) + 0.046 * sun
          : shrub
            ? rng.range(0.59, 1.2) + 0.051 * moss
            : rng.range(0.67, 1.14);
        const above = hilltop - height + (fir ? 1.2 : 5.13) * tall;
        const limit =
          high && above > 4.97
            ? 1.42
            : (gap + 0.38) / (shrub ? 1.83 : !high ? 4.32 : fir ? 6.41 : 8.64);
        const wide = Math.min(limit, width),
          deep = Math.min(limit, width * rng.range(0.78, 1.14));
        if (high && wide < 0.55) continue;
        const tree = {
          x,
          y: hilltop,
          z,
          form,
          tall,
          wide,
          deep,
          yaw: rng.range(0, Math.PI * 2),
          light: rng.range(0.84, 1.31) + 0.088 * sun + 0.084 * moss,
          warm: rng.range(-1, 1) + 0.38 * sun - 0.23 * cedar,
        };
        if (shrub) {
          const f = signClearance(index, side, gap);
          tree.tall *= f;
          tree.wide *= 0.39 + 0.61 * f;
          tree.deep *= 0.39 + 0.61 * f;
        }
        const k = key(Math.floor(x / 5), Math.floor(z / 5));
        if (!cells.has(k)) cells.set(k, []);
        cells.get(k)!.push(tree);
        trees.push(tree);
      }
  }
  sow(0, 5.76);
  sow(1, 4.21);
  sow(2, 1.68);
  return trees;
}
