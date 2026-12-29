import type { Track } from '../shared/circuit/track';
import {
  meadowEnd,
  outlook,
  villageStart,
  openingEnd,
  villageApproach,
} from '../shared/haruna-districts';
import { cutFirst } from '../shared/haruna-section';
import { SeededRng, smoothstep } from '../shared/math';
import type { grove } from './circuit-grove';
import type { relief } from './circuit-relief';
import type { Hillside } from './haruna-earth';
import type { Tree } from './haruna-coppice';
import { transform } from './haruna-bank';

type Field = ReturnType<typeof relief>;

// Keep the coarse treeline. The foreground is replanted on the actual
// triangles. The existing two local stands are installed separately.
export function clearPath(stands: ReturnType<typeof grove>, field: Field) {
  for (const row of Object.values(stands)) {
    const kept = row.filter(({ center: [x, , z] }) => field.closest(x, z).d >= 21);
    row.length = 0;
    for (const tree of kept) row.push(tree);
  }
}

function breakInTrees(i: number, side: number) {
  if (i < meadowEnd) {
    const margin = side > 0 ? 0.79 + 0.17 * Math.sin(i * 0.077) : 1;
    return smoothstep(meadowEnd + 4, meadowEnd - 49, i) * margin;
  }
  // Outside edges of the crossing and the last shoulder stay lower.
  const f =
    side > 0 ? Math.max(0, 1 - Math.abs(i - 2458) / 19) : Math.max(0, 1 - Math.abs(i - 2252) / 23);
  const window = outlook(i) && ((i < 2500 && side > 0) || (i > 2500 && side < 0));
  return Math.max(f * 0.89, window ? 0.95 : 0);
}

export function treebelt(track: Track, field: Field, hill: Hillside) {
  const result: Tree[] = [];
  const rng = new SeededRng(72337);
  for (const side of [-1, 1]) {
    for (let i = 0; i < villageStart + 6; i++) {
      if (i >= cutFirst && i < openingEnd) continue;
      const at = transform(track, i, side);
      const gap = breakInTrees(i, side);
      const meadow = i < meadowEnd - 46,
        lower = i >= villageApproach;
      const dark =
        (i >= 515 && i < 885) || (i >= 1490 && i < 1810) || (i >= 2334 && i < 2560) || lower;
      const wave =
        0.45 * Math.sin(i * 0.188 + side * 2.1) +
        0.37 * Math.sin(i * 0.057 + side * 0.75) +
        0.18 * Math.cos(i * 0.893);
      // The open ground below the summit is bounded by irregular bands of
      // small trees. Nearer the pass, three cohorts overlap above the road.
      for (let layer = 0; layer < 5; layer++) {
        const shrub = layer === 0,
          under = layer === 1 || layer === 4;
        let distance =
          [6.72, 8.97, 11.81, 17.92, 20.66][layer]! + rng.range(-0.5, 0.82) * (layer + 1) * 0.55;
        if (meadow) distance += side > 0 ? 3 + 9 * (wave + 1) : 13 + 18 * (0.76 - wave);
        const [x, base, z] = at(distance, 0, rng.range(0.04, 2.92));
        const density = shrub ? 0.83 : under ? 0.54 : layer === 2 ? 0.57 : 0.52;
        const growth = density + wave * 0.24 + (dark ? 0.083 : 0) - (meadow ? 0.083 : 0);
        const limit = shrub ? 0.28 : under ? 0.74 : 0.99;
        if (rng.next() > growth * (1 - gap * limit)) continue;
        const other = field.closest(x, z).d;
        if (other < distance - 0.48 || other < 5.89) continue;
        const y = hill.ground(x, z);
        if (!Number.isFinite(y)) continue;
        const crest = y - base;
        const fall = smoothstep(0.4, 7, -crest);
        const cedar = !shrub && !under && rng.next() < (dark ? 0.32 : 0.087) + 0.116 * wave;
        const form = shrub
          ? 14 + Math.floor(rng.next() * 3)
          : under
            ? 10 + Math.floor(rng.next() * 4)
            : cedar
              ? 6 + Math.floor(rng.next() * 4)
              : Math.floor(rng.next() * 6);
        const species = shrub ? 1.46 : under ? 4.35 : cedar ? 6.41 : 8.64;
        const scale =
          (shrub ? rng.range(0.83, 1.44) : under ? rng.range(0.69, 1.18) : rng.range(0.81, 1.17)) *
          (1 - 0.34 * gap);
        const wide = Math.min((other - 0.45) / species, scale);
        const tall =
          (shrub ? 1.171 : under ? 1 : dark ? 1.08 : 0.99) *
          rng.range(0.73, 1.34) *
          (1 - gap * 0.36) *
          (1 - gap * 0.4 * fall);
        const heat =
          Math.cos(x * 0.092 + z * 0.118) + Math.sin(z * 0.093 - x * 0.115) + 0.23 * wave;
        result.push({
          x,
          z,
          y,
          form,
          tall,
          wide,
          deep: wide * rng.range(0.78, 1),
          yaw: rng.range(0, 2 * Math.PI),
          gold: cedar ? 0 : smoothstep(0.73, 2.08, heat) * (meadow ? 0.78 : lower ? 0.42 : 0.51),
          warm: 0.49 * wave + 0.44 * heat,
          light: (dark ? 0.75 : meadow ? 1.15 : 0.91) * rng.range(0.76, 1.18),
        });
      }
    }
  }
  return result;
}
