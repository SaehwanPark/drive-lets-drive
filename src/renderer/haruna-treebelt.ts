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
import type { relief } from './circuit-relief';
import type { Hillside } from './haruna-earth';
import type { Tree } from './haruna-coppice';
import { grassland, habitat } from './haruna-ecotopes';
import { transform } from './haruna-bank';

type Field = ReturnType<typeof relief>;

function breakInTrees(i: number, side: number) {
  if (i < meadowEnd) return 0;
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
      const sightline = breakInTrees(i, side);
      // The open ground below the summit is bounded by irregular bands of
      // small trees. Nearer the pass, three cohorts overlap above the road.
      for (let layer = 0; layer < 5; layer++) {
        const shrub = layer === 0,
          under = layer === 1 || layer === 4;
        const distance =
          [6.72, 8.97, 11.81, 17.92, 20.66][layer]! + rng.range(-0.5, 0.82) * (layer + 1) * 0.55;
        const [x, base, z] = at(distance, 0, rng.range(0.04, 2.92));
        const { open, path } = grassland(x, z);
        const gap = Math.max(open, sightline);
        const site = habitat(x, z);
        const density = shrub ? 0.83 : under ? 0.54 : layer === 2 ? 0.57 : 0.52;
        const growth = density * (0.44 + site.cover) * (1 - 0.33 * site.cliff);
        const limit = shrub ? 0.87 : under ? 0.97 : 1;
        if (path < (shrub ? 1.96 : under ? 4.1 : 7.6) || rng.next() > growth * (1 - gap * limit))
          continue;
        const other = field.closest(x, z).d;
        if (other < distance - 0.48 || other < 5.89) continue;
        const y = hill.ground(x, z);
        if (!Number.isFinite(y)) continue;
        const crest = y - base;
        const fall = smoothstep(0.4, 7, -crest);
        const cedar = !shrub && !under && rng.next() < site.cedar;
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
          (shrub ? 1.07 + 0.13 * site.wet : under ? 1 : site.height) *
          rng.range(0.73, 1.34) *
          (1 - gap * 0.36) *
          (1 - gap * 0.4 * fall);
        const heat = site.warmth + 0.126 * site.opening + rng.range(-0.12, 0.12);
        result.push({
          x,
          z,
          y,
          form,
          tall,
          wide,
          deep: wide * rng.range(0.78, 1),
          yaw: rng.range(0, 2 * Math.PI),
          gold: cedar
            ? 0
            : smoothstep(0.62, 0.98, heat) *
              (open > 0.34 ? 0.62 : i >= villageApproach ? 0.36 : 0.48),
          warm: 1.44 * (heat - 0.37),
          light:
            (0.69 + 0.43 * site.light - 0.076 * site.wet + 0.094 * open) * rng.range(0.76, 1.18),
        });
      }
    }
  }
  return result;
}
