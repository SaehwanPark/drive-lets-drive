import type { Track } from '../shared/circuit/track';
import { cutFirst, cutLast } from '../shared/haruna-section';
import { aboveValley } from './haruna-opening';
import { transform } from './haruna-bank';
import { SeededRng, smoothstep } from '../shared/math';
import { retaining, signClearance } from './haruna-contours';
import type { Hillside } from './haruna-earth';
import type { linePoles } from './haruna-feeders';
import { growCrown, type Tree } from './haruna-coppice';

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

export function woodland(
  hill: Hillside,
  poles: ReturnType<typeof linePoles>,
  track: Track,
  coppice = false,
) {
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
  function sow(layer: number, pitch: number, extension = false) {
    const rng = new SeededRng((extension ? 90733 : 72985) + layer * 3789);
    const high = layer === 0,
      shrub = layer === 2;
    const [west, north, east, south] = extension
      ? ([280, -936, 616, -472] as const)
      : ([409, -607, 800, -312] as const);
    for (let u = west; u < east; u += pitch)
      for (let v = north; v < south; v += pitch) {
        const x = u + rng.next() * pitch,
          z = v + rng.next() * pitch;
        const section = extension ? hill.opening(x, z) : hill.survey(x, z);
        if (!section) continue;
        const { gap, index, side, height, reach, outskirts } = section;
        if (reach <= 0.002 || outskirts < 9 || gap > (high ? 70 : shrub ? 10 : 27)) continue;
        const face = retaining(index, side);
        if (gap < (high ? 1.97 : shrub ? 1.29 : 2.84) + face * 0.457) continue;
        const hilltop = hill.ground(x, z);
        if (!Number.isFinite(hilltop)) continue;
        const { cedar, sun, moss } = forest(x, z);
        // G18 shows a canopy across the approach, with a longer break on
        // the north leg after it turns west. Shrubs continue under that gap.
        // The ground below the first break falls 17 m in 32 m. Low
        // coppice follows the hollow while the opposite bank stays tall.
        const opening = extension && side > 0 ? aboveValley(index) : 0;
        const sky = extension
          ? opening
          : smoothstep(1983, 1992, index) * smoothstep(2021, 2004, index);
        const cover = high
          ? 1 + 0.14 * sun - 0.58 * sky * smoothstep(12, 2, gap)
          : shrub
            ? 0.78 + 0.22 * moss - 0.56 * smoothstep(4, 10, gap)
            : 0.65 + 0.23 * sun - 0.34 * smoothstep(13, 27, gap);
        const reveal = opening * smoothstep(49, 23, gap);
        const density = high ? 1 - 0.83 * reveal : shrub ? 1 - 0.22 * reveal : 1 - 0.65 * reveal;
        if (rng.next() > cover * density || !room(x, z, high ? 3.55 : shrub ? 0.94 : 1.92))
          continue;
        const fir = high && rng.next() < 0.12 + 0.62 * smoothstep(0.37, 1.9, cedar) && gap > 5.1;
        const form = shrub
          ? 14 + Math.floor(3 * rng.next())
          : !high
            ? 10 + Math.floor(4 * rng.next())
            : fir
              ? 6 + Math.floor(4 * rng.next())
              : Math.floor(6 * rng.next());
        const leader = high
          ? rng.range(0.81, 1.28) + 0.064 * sun + (fir ? 0.139 : 0)
          : shrub
            ? rng.range(0.39, 1.12) + 0.09 * moss
            : rng.range(0.54, 1.24);
        // Avoid low branches over the pavement, including downhill trunks
        // whose first live whorl might otherwise reach the roof of the car.
        const spread = high
          ? rng.range(0.79, 1.17) + 0.046 * sun
          : shrub
            ? rng.range(0.59, 1.2) + 0.051 * moss
            : rng.range(0.67, 1.14);
        const fall = smoothstep(0.2, 7.8, height - hilltop);
        const reduction = reveal * (0.61 + 0.19 * fall + 0.07 * sun);
        const tall = leader * (1 - reduction * (high ? 0.93 : shrub ? 0.43 : 0.81));
        const width = spread * (1 - reduction * (shrub ? 0.32 : 0.65));
        const above = hilltop - height + (fir ? 1.2 : 5.13) * tall;
        // A young tree can be rooted several metres below a rail. Its
        // widest tips are still at bumper height on the uphill side.
        // Allow the full packed leaf radii (4.34 and 1.52 m) here.
        const limit = !high
          ? (gap - 0.093) / (shrub ? 1.53 : 4.35)
          : above > 4.97
            ? 1.42
            : (gap + 0.38) / (fir ? 6.41 : 8.64);
        const wide = Math.min(limit, width),
          deep = Math.min(limit, width * rng.range(0.78, 1.14));
        if (high && wide < 0.55) continue;
        const tree: Tree = {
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
        // Shorter, narrower crowns on the exposed fall below the outer
        // rail. Derive the opening from the actual hillside. Leave the
        // sheltered wedge, tall stems at the lip and all roots in place.
        if (coppice && high && side > 0 && gap > 6) {
          const tip = smoothstep(1972, 1979, index) * smoothstep(1997, 1984, index);
          const steep = smoothstep(0.13, 0.43, (height - hilltop) / gap);
          const exposed = tip * steep * smoothstep(6, 11, gap) * smoothstep(47, 29, gap);
          const group = exposed * (0.838 + 0.162 * Math.cos(x * 0.33 + z * 0.19));
          tree.tall *= 1 - 0.47 * group;
          tree.wide *= 1 - 0.26 * group;
          tree.deep *= 1 - 0.26 * group;
        }
        if (extension) {
          const ochre = Math.sin(0.47 * x + 0.09 * z) + Math.sin(0.082 * x - 0.13 * z);
          tree.gold = !fir ? smoothstep(0.57, 1.97, ochre) * (shrub ? 0.68 : 0.39) : 0;
          tree.light *= 0.88 + 0.26 * opening + 0.07 * fall;
        } else if (coppice) growCrown(tree, hill, section);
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
  // Upper limbs cross the approach in G18. Continue them to the two
  // end chords, where the old roadside planting starts again. These are
  // rooted entirely in the new pass and don't consume the course RNG.
  const rng = new SeededRng(35349);
  for (const [s, r, form, yaw, width, tall, gold] of [
    [1889.83, -6.48, 1, 2.47, 1.35, 1.12, 0.46],
    [1889.48, 6.32, 4, -0.37, 1.3, 1.09, 0.72],
    [1891.7, -8.04, 5, 1.17, 1.32, 1.46, 0.25],
    [1957.38, 6.69, 3, 2.79, 1.26, 1.08, 0],
    [1961.31, -6.89, 2, -1.53, 1.53, 1.24, 0.03],
    [1964.2, 6.33, 4, -2.39, 1.52, 1.09, 0.13],
    [1967.65, 6.44, 5, 0.28, 1.62, 1.11, 0.04],
    [2063.38, -7.1, 0, -0.97, 1.19, 1.16, 0.48],
    [2065.77, -6.61, 2, 1.08, 1.28, 0.96, 0.97],
    [2067.65, 6.36, 1, 2.67, 1.47, 1.08, 0.29],
    [2068.45, -5.98, 4, 1.98, 1.4, 1.01, 0.68],
  ] as const) {
    const i = Math.floor(s);
    const [x, , z] = transform(track, i, Math.sign(r))(Math.abs(r) - 4, 0, 3 * (s - i));
    const y = hill.ground(x, z);
    if (trees.some((t) => t.form < 14 && (x - t.x) ** 2 + (z - t.z) ** 2 < 2.04)) continue;
    if (poles.some((t) => (x - t.x) ** 2 + (z - t.z) ** 2 < 3.44)) continue;
    trees.push({
      x,
      y,
      z,
      form,
      yaw,
      wide: width,
      deep: width * 0.97,
      tall,
      light: rng.range(0.84, 1.27),
      warm: rng.range(-0.21, 0.67),
      gold,
    });
  }
  for (const edge of [cutFirst, cutLast])
    for (const side of [-1, 1]) {
      for (let j = 0; j < 37; j++) {
        const s = edge + (edge === cutFirst ? 1 : -1) * rng.range(0.13, 2.94);
        const i = Math.floor(s);
        const d = rng.range(1.53, 6.97);
        const [x, , z] = transform(track, i, side)(d, 0, 3 * (s - i));
        if (trees.some((t) => (x - t.x) ** 2 + (z - t.z) ** 2 < 0.77)) continue;
        const sapling = d > 3.07 && j % 3 === 0;
        const form = (sapling ? 10 : 14) + Math.floor(rng.next() * (sapling ? 4 : 3));
        const limit = (d - 0.116) / (sapling ? 4.35 : 1.53);
        const wide = Math.min(limit, rng.range(0.84, 1.34));
        const y = hill.ground(x, z);
        trees.push({
          x,
          y,
          z,
          form,
          yaw: rng.range(-3, 3),
          tall: rng.range(0.89, 1.54),
          wide,
          deep: wide * rng.range(0.61, 1),
          light: rng.range(0.73, 1.1),
          warm: rng.range(-0.39, 1.21),
          gold: edge === cutLast ? rng.range(0, 0.54) : 0,
        });
      }
    }
  for (const tree of trees) {
    if (tree.form < 10) continue;
    const { index, side, gap } = hill.survey(tree.x, tree.z);
    if (gap > 11) continue;
    const stand = smoothstep(1897, 1889, index) + smoothstep(2058, 2069, index);
    if (stand > 0.013 && rng.next() < stand * 0.63)
      tree.gold = stand * rng.range(0.17, side < 0 ? 1 : 0.67);
  }
  sow(0, 5.26, true);
  sow(1, 4.13, true);
  sow(2, 1.6, true);
  return trees;
}
