import * as T from 'three';
import type { Track } from '../shared/circuit/track';
import { SeededRng, smoothstep } from '../shared/math';
import type { grove } from './circuit-grove';
import type { relief } from './circuit-relief';
import type { Tree } from './haruna-coppice';
import { boundary, grassland, habitat, patch } from './haruna-ecotopes';
import { transform } from './haruna-bank';
import { eastMeadowShare, westDrift } from './haruna-grassland';

type Field = ReturnType<typeof relief>;
type Stands = ReturnType<typeof grove>;

// The documented plots are local dominants. Allow seed heads and older
// leaves to mingle across sunlit hollows on both sides of the carriageway.
function straw(x: number, z: number, side: number, wet: number, light: number) {
  const swath = patch(x + 9, z, 23.7) + 0.41 * patch(x, z, 6.34);
  return smoothstep(
    -0.72,
    0.86,
    (side < 0 ? 0.36 : -0.21) + 0.66 * swath + 0.47 * (light - wet) - 0.13,
  );
}

function forestFloor(field: Field) {
  const positions = field.geometry.getAttribute('position');
  const colors = field.geometry.getAttribute('color');
  const tint = new T.Color(),
    base = new T.Color(),
    target = new T.Color();
  for (let i = 0; i < positions.count; i++) {
    const x = positions.getX(i),
      z = positions.getZ(i);
    const { open, cross, path } = grassland(x, z);
    // The shaded floor between distant crowns belongs to the same
    // woodland. Avoid exposing a bright pasture on a steep back slope.
    const gap = field.closest(x, z).d;
    const { wet, cliff, light, opening } = habitat(x, z);
    const drift = patch(x, z, 7.6);
    tint.setHex(0x73613f).lerp(target.setHex(0x404f35), wet).lerp(target.setHex(0x5f554b), cliff);
    tint.multiplyScalar(0.73 + 0.23 * light + 0.13 * opening + 0.092 * drift);
    if (open) {
      base.setHex(0x777747).lerp(target.setHex(0x9e885c), straw(x, z, cross, wet, light));
      base.lerp(target.setHex(0x576449), 0.46 * wet);
      base.multiplyScalar(0.93 + 0.11 * drift + 0.1 * opening);
      base.lerp(target.setHex(0x97805c), smoothstep(3.4, 0.5, path) * 0.68);
      tint.lerp(base, open);
    }

    if (gap > 38 && open < 1) {
      const forest = patch(x, z, 56) - 0.29 * patch(x, z, 28);
      base.setHex(0x384c43).lerp(target.setHex(0x59683f), smoothstep(-0.68, 0.57, forest));
      tint.lerp(base, smoothstep(38, 64, gap) * (1 - open));
    }
    colors.setXYZ(i, tint.r, tint.g, tint.b);
  }
}

// Keep mixed, fully branched trees in front of the terrain silhouettes.
// Scatter the dark conifer cohorts below the rim. Avoid isolated towers
// on thin soils or boles hanging out over a steep drop.
export function summitWood(stands: Stands, field: Field) {
  forestFloor(field);
  const rng = new SeededRng(54183);
  const next: Pick<Stands, 'birch' | 'beech' | 'spruce'> = { birch: [], beech: [], spruce: [] };
  for (const row of Object.values(stands)) {
    const kept = row.filter(({ center: [x, , z], size: [w, h], yaw }) => {
      const d = field.closest(x, z).d;
      if (d < 21) return false;
      const { open, path } = grassland(x, z);
      if (path < w * 0.47 + 1.13) return false;
      if (h < 7) return open < 0.29;
      const y = field.ground(x, z);
      if (!Number.isFinite(y)) return false;
      const site = habitat(x, z);
      if (open > 0.67 || rng.next() > 0.7 + site.cover * 0.56 - 0.9 * open) return false;
      const cedar = rng.next() < site.cedar * (1 - open) && d < 64;
      const layer = (1 - 0.56 * open) * site.height;
      const height = Math.min(cedar ? 18.7 : 18.1, (8.7 + h * 0.39) * layer);
      const width = Math.min(cedar ? 19.8 : 22, (w * 0.56 + 7.8) * Math.sqrt(layer));
      const shade = new T.Color(cedar ? 0x4b6650 : 0x607141);
      if (!cedar) shade.lerp(new T.Color(0xb18b42), smoothstep(0.53, 0.96, site.warmth));
      shade.multiplyScalar((0.61 + site.light * 0.63) * rng.range(0.76, 1.12));
      const kind = cedar ? 'spruce' : d < 62 ? 'birch' : 'beech';
      next[kind].push({
        center: [x, y - (d < 62 ? 0.36 : height * 0.21), z],
        size: [width, height, width * rng.range(0.77, 1.13)],
        yaw,
        color: shade.getHex(),
      });
      return false;
    });
    row.length = 0;
    for (const tree of kept) row.push(tree);
  }
  for (const kind of ['birch', 'beech', 'spruce'] as const)
    for (const tree of next[kind]) stands[kind].push(tree);
  ridgeCrown(stands, field, rng);
}

// The treeline narrows on the NW side first. Patchier islands of oak
// occupy the ground between the annual cut and the edge of the woods.
export function apron(track: Track, field: Field, stands: Stands) {
  const result: Tree[] = [];
  const rng = new SeededRng(104026);
  for (let i = 0; i < 445; i++) {
    for (const side of [-1, 1]) {
      const at = transform(track, i, side);
      const edge = boundary(i * 3, side > 0 ? 2 : 1);
      for (let r = 5.65; r < edge + 5; r += rng.range(2.1, 4.72)) {
        const along = rng.range(0, 3);
        const [x, , z] = at(r, 0, along);
        const { path, open, edge: margin } = grassland(x, z);
        const { wet, light } = habitat(x, z);
        const band = patch(x, z, 8.3);
        const width = rng.range(3.6, 8.1);
        if (
          path < width * 0.42 + 1.04 ||
          rng.next() > open * (0.59 + 0.37 * band + 0.18 * wet) ||
          field.closest(x, z).d < 5.41
        )
          continue;
        const y = field.ground(x, z);
        const dx = (field.ground(x + 1, z) - field.ground(x - 1, z)) * 0.5;
        const dz = (field.ground(x, z + 1) - field.ground(x, z - 1)) * 0.5;
        if (!Number.isFinite(y + dx + dz)) continue;
        const gold = straw(x, z, side, wet, light);
        const color = new T.Color(0x848353)
          .lerp(new T.Color(0xb6a16f), gold)
          .lerp(new T.Color(0x697352), smoothstep(0.31, 0.89, wet) * 0.64)
          .multiplyScalar(0.85 + light * 0.37 + 0.19 * band);
        const spread = 0.77 + patch(x, z, 3) * 0.23;
        // Keep a broken layer below the stems. Preserve every draw so
        // the oak islands and the rest of the pass stay in place.
        const share =
          side < 0
            ? westDrift(i + along / 3, x, z, margin, wet)
            : eastMeadowShare(i + along / 3, x, z);
        const base = width * (1 - 0.58 * share);
        stands.bracken.push({
          center: [x, y - 0.056, z],
          size: [
            base,
            (0.59 + 0.47 * gold) * rng.range(0.52, 1.19) * (1 + 0.47 * band) * (1 - 0.67 * share),
            base * spread,
          ],
          yaw: rng.range(0, 6.28),
          color: color.getHex(),
          grade: [dx, dz],
        });
      }
      for (let k = 0; k < 4; k++) {
        const r = edge - 21 + 11 * k + rng.range(-9.7, 11);
        if (r < 18) continue;
        const [x, , z] = at(r, 0, rng.range(0, 3));
        const { cover, wet, light, warmth, height } = habitat(x, z);
        const { path, open } = grassland(x, z);
        if (
          path < 5 ||
          rng.next() > cover * (0.69 + 0.12 * k - 0.36 * open) ||
          field.closest(x, z).d < 14
        )
          continue;
        const y = field.ground(x, z);
        if (!Number.isFinite(y)) continue;
        const sapling = k === 0 || rng.next() < 0.24 + open * 0.36;
        const wide = rng.range(0.58, 1.1);
        result.push({
          x,
          y,
          z,
          form: sapling ? 10 + Math.floor(rng.next() * 4) : Math.floor(rng.next() * 6),
          tall: rng.range(0.47, 0.87) * height,
          wide,
          deep: wide * rng.range(0.78, 0.98),
          yaw: rng.range(0, 6.28),
          warm: warmth - 0.44,
          gold: smoothstep(0.54, 0.93, warmth) * 0.63,
          light: (0.76 + 0.43 * light - 0.14 * wet) * rng.range(0.86, 1.18),
        });
      }
    }
  }
  return result;
}

// At the 32 m boundary an isolated canopy per vertex leaves regular
// holes on the horizon. Distribute the remote trees over the actual
// triangles, including the transition fans. Root their lowest branches.
function ridgeCrown(stands: Stands, field: Field, rng: SeededRng) {
  const mesh = field.geometry;
  const pos = mesh.getAttribute('position'),
    tris = mesh.getIndex()!;
  for (let i = 0; i < tris.count; i += 3) {
    const a = tris.getX(i),
      b = tris.getX(i + 1),
      c = tris.getX(i + 2);
    const s = pos.getX(b) - pos.getX(a),
      t = pos.getZ(b) - pos.getZ(a);
    const u = pos.getX(c) - pos.getX(a),
      v = pos.getZ(c) - pos.getZ(a);
    const area = Math.abs(s * v - t * u) * 0.5;
    if (area <= 8) continue;
    const n = Math.floor(area / 178 + rng.next());
    for (let j = 0; j < n; j++) {
      const r = Math.sqrt(rng.next()),
        f = r * rng.next(),
        g = r - f;
      const x = pos.getX(a) + f * s + g * u,
        z = pos.getZ(a) + f * t + g * v;
      const y = pos.getY(a) * (1 - r) + pos.getY(b) * f + pos.getY(c) * g;
      const site = habitat(x, z);
      const band = patch(x, z, 58) + 0.28 * patch(x, z, 17);
      const color = site.warmth + band * 0.21 > 0.82 ? 0x908453 : band < -0.2 ? 0x547159 : 0x697954;
      const w = rng.range(16.8, 27.3),
        h = rng.range(10, 16) * site.height + band * 2.15;
      stands.beech.push({
        center: [x, y - 0.34 * h, z],
        size: [w, h, w * (0.86 + band * 0.13)],
        yaw: rng.range(0, 6.28),
        color,
      });
    }
  }
}
