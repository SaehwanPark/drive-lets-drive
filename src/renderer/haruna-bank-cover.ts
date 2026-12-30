import * as T from 'three';
import { SeededRng, smoothstep } from '../shared/math';
import type { Point } from './mesh-batch';
import type { Tree } from './haruna-coppice';
import type { Furrow } from './haruna-undergrowth';
import type { Hillside } from './haruna-earth';
import { grassland, habitat, patch, regrowth } from './haruna-ecotopes';
import type { Repeated, WaysideKit } from './haruna-wayside';

// Work on the triangle that survived the join to the road, then sink
// each root collar slightly. Rocks follow the face. Shoots seek the light.
export function bankCover(
  hill: Hillside,
  tufts: Repeated,
  kit: WaysideKit,
  stems: T.Material,
  grit: T.Material,
) {
  const growth: Furrow[] = [],
    shrubs: Tree[] = [];
  const rng = new SeededRng(519321);
  function stone(p: Point, normal: T.Vector3, size: number, wet: number, keep: boolean) {
    const type = rng.next() < 0.5 ? 'Talus0' : 'Talus1';
    const [x, y, z] = p;
    const rotation = new T.Quaternion().setFromUnitVectors(new T.Vector3(0, 1, 0), normal);
    const angle = rng.range(0, Math.PI * 2);
    const c = Math.cos(angle) * size,
      s = Math.sin(angle) * size;
    const depth = rng.range(0.43, 0.94) * size;
    const light = rng.range(0.71, 1.09) - 0.16 * wet;
    if (!keep) return;
    tufts.place(
      type,
      kit[type],
      grit,
      (u, v, w) => {
        const a = new T.Vector3(
          u * c - w * s,
          v * depth - 0.04 * size,
          u * s + w * c,
        ).applyQuaternion(rotation);
        return [x + a.x, y + a.y, z + a.z];
      },
      wet > 0.54 ? 0xb0b796 : 0xd9cdbb,
      light,
    );
  }
  function seat(p: Point, q: Point, r: Point) {
    const u = new T.Vector3().fromArray(q).sub(new T.Vector3().fromArray(p));
    const v = new T.Vector3().fromArray(r).sub(new T.Vector3().fromArray(p));
    u.cross(v).normalize();
    return u.y < 0 ? u.negate() : u;
  }

  function sow(
    p: [number, number, number],
    gap: number,
    meadow: boolean,
    side: number,
    k: number,
    a: Point,
    b: Point,
    c: Point,
    keep: boolean,
  ) {
    if (gap < 0.64) return;
    const [x, , z] = p;
    const ground = hill.ground(x, z);
    const onGrid = ground > p[1];
    if (onGrid) p[1] = ground;
    const site = habitat(x, z),
      field = grassland(x, z);
    const patchiness = patch(x, z, 2.43),
      band = patch(x, z, 5.8);
    const mown = meadow ? 0.67 + 0.25 * band + 0.12 * patchiness : 0.08 + 0.13 * site.light;
    const wear = regrowth(gap, field.path, mown);
    const normal = () => {
      if (!onGrid) return seat(a, b, c);
      const h = hill.ground;
      return new T.Vector3(
        h(x - 0.3, z) - h(x + 0.3, z),
        0.6,
        h(x, z - 0.3) - h(x, z + 0.3),
      ).normalize();
    };
    if (!meadow) {
      const scree =
        site.cliff * 0.25 + 0.14 * site.ridge + 0.095 * (1 - site.cover) + 0.17 * patchiness;
      if (gap > 1.67 && rng.next() < scree) {
        stone(
          p,
          normal(),
          Math.min(gap - 0.73, rng.range(0.31, 1.11) + 0.43 * site.cliff),
          site.wet,
          keep,
        );
        if (rng.next() > site.wet * 0.33) return;
      }
    }
    if (rng.next() > wear.density) return;
    const light = 0.72 + 0.34 * site.light + 0.081 * patchiness + 0.079 * band;
    if (meadow) {
      const reed = side < 0 ? 0.84 : 0.09;
      const short = wear.height < 0.36 || rng.next() < 0.11;
      const plume = reed + 0.32 * band - 0.13 * site.wet > rng.next();
      const type = short
        ? rng.next() > 0.5
          ? 'Sedge0'
          : 'Sedge1'
        : plume
          ? rng.next() > 0.5
            ? 'Susuki0'
            : 'Susuki1'
          : rng.next() > 0.5
            ? 'Sasa0'
            : 'Sasa1';
      const height = wear.height * rng.range(0.59, 1.14) * (0.96 + 0.23 * band + 0.17 * patchiness);
      const radius = Math.min(gap - 0.35, rng.range(0.64, 1.16) * (0.56 + 0.46 * wear.height));
      const angle = plume && !short ? rng.range(-0.71, 0.74) : rng.range(0, 6.28);
      const dx = radius * Math.cos(angle),
        dz = radius * Math.sin(angle);
      const n = normal();
      const tip = 0.83 / Math.max(0.55, n.y);
      tufts.place(
        type,
        kit[type],
        stems,
        (u, v, w) => {
          const sx = dx * u - dz * w,
            sz = dz * u + dx * w;
          return [x + sx, p[1] - 0.011 + height * v - tip * (n.x * sx + n.z * sz), z + sz];
        },
        site.wet > 0.57 ? 0xe3edcf : 0xfff3dc,
        light * rng.range(0.84, 1.22),
      );
      return;
    }
    if (rng.next() > 0.47 + site.cover * 0.67 + 0.18 * band + 0.21 * patchiness) return;
    const value = light * (1 - 0.11 * site.wet);
    if (gap > 2.56 && k >= 5 && rng.next() < 0.045 + site.cover * 0.196 + band * 0.105) {
      const wide = rng.range(0.52, 1.29);
      const shrub: Tree = {
        x,
        z,
        y: p[1] - 0.044,
        wide,
        tall: rng.range(0.41, 1.14) * site.height,
        deep: wide * rng.range(0.69, 1.12),
        yaw: rng.range(0, 6.28),
        form: 14 + Math.floor(rng.next() * 3),
        warm: site.warmth - 0.34,
        light: value,
        gold: smoothstep(0.61, 1, site.warmth) * 0.32,
      };
      if (keep) shrubs.push(shrub);
    } else {
      const kind =
        gap < 1.46
          ? 'sedge'
          : site.wet + 0.14 * band > 0.47
            ? 'fern'
            : site.light + 0.31 * patchiness > 0.72
              ? 'straw'
              : 'bamboo';
      const scale =
        Math.min(gap * 0.55, rng.range(0.69, 1.53)) * (0.88 + 0.31 * site.wet + 0.21 * band);
      // Keep both seeded sequences in step outside the replaced bank.
      growth.push([keep ? kind : null, p, scale * wear.height, value]);
    }
  }
  return { sow, growth, shrubs };
}
