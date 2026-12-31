import type { Station, Track } from '../shared/circuit/track';
import { meadowEnd } from '../shared/haruna-districts';
import { lerp, smoothstep } from '../shared/math';
import type { Tree } from './haruna-coppice';
import { habitat, patch } from './haruna-ecotopes';
import type { Furrow } from './haruna-undergrowth';

const along = (p: Station, x: number, z: number) => (x - p.x) * p.rz - (z - p.z) * p.rx;

// The first wooded left below the plateau lies outside the hairpin's
// skylight volume. Estimate competition for light from the planted crowns
// once, after all the original seed streams have produced their roots.
export function woodline(track: Track, planted: readonly Tree[]) {
  const start = track.points[meadowEnd]!,
    end = track.points[520]!;
  function reach(x: number, z: number) {
    if (x < start.x - 30 || x > end.x + 30) return 0;
    return smoothstep(0, 24, Math.min(along(start, x, z), -along(end, x, z)));
  }
  const crowns = planted.filter((t) => t.form < 10 && reach(t.x, t.z));
  function shelter(x: number, y: number, z: number, t?: Tree) {
    let sky = 1;
    for (const b of crowns) {
      if (b === t) continue;
      // Half spans from the forest kit, with a soft skirt for oblique sky.
      const radius = (b.form < 6 ? 6.81 : 5.43) * (b.wide + b.deep) * 0.83;
      const d2 = (x - b.x) ** 2 + (z - b.z) ** 2;
      if (d2 >= radius * radius) continue;
      const above = smoothstep(0, 6, b.y + 13 * b.tall - y - (t && t.form < 10 ? 12 * t.tall : 2));
      sky *= 1 - 0.78 * above * smoothstep(radius * radius, 0, d2);
    }
    return 1 - sky;
  }

  const trees: Tree[] = [];
  const herbs: Furrow[] = [];
  for (const t of planted) {
    const weight = reach(t.x, t.z);
    if (!weight) {
      trees.push(t);
      continue;
    }
    const { x, y, z } = t;
    const { wet, light, runoff } = habitat(x, z);
    const shade = shelter(x, y, z, t);
    const dry = smoothstep(0.43, 0.18, wet);
    const edge = patch(x, z, 9) + 0.32 * patch(x, z, 3.7);
    if (t.form < 10) {
      // Exposed oak groups turn first. Leave the conifer silhouettes and
      // every mature bole, crown extent and ground contact in place.
      const autumn = dry * smoothstep(0.46, 1.04, edge + light - 0.34 * shade);
      const gold = t.gold ?? 0;
      trees.push({
        ...t,
        gold: t.form < 6 ? lerp(gold, Math.max(gold, 0.17 * autumn), weight) : gold,
        light: t.light * (1 + weight * (0.12 * light - 0.29 * shade)),
        warm: t.warm - weight * (0.56 * shade + 0.25 * wet),
      });
      continue;
    }

    // Open pockets support full shrubs. Under overlapping crowns saplings
    // narrow and a few existing shrub sites give way to lower herbs.
    const room = smoothstep(-0.37, 0.48, edge + 0.37 * wet - 0.29 * dry - 0.55 * shade);
    const loss = weight * (1 - room);
    const shrub = t.form >= 14;
    const value = t.light * (1 - weight * (0.36 * shade + 0.11 * wet));
    if (shrub && loss > 0.86 && wet < 0.39) {
      const kind = runoff > 0.32 ? 'fern' : dry > 0.61 && shade < 0.48 ? 'straw' : 'bamboo';
      herbs.push([kind, [x, y, z], Math.min(1.12, t.wide), value]);
      continue;
    }
    const width = 1 - loss * (shrub ? 0.53 : 0.65);
    trees.push({
      ...t,
      wide: t.wide * width,
      deep: t.deep * width,
      tall: t.tall * (1 - loss * (shrub ? 0.72 : 0.38)),
      light: value,
      warm: t.warm - weight * (0.65 * shade + 0.38 * wet),
    });
  }
  return { trees, herbs, reach, shelter };
}
