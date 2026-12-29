import type { Track } from '../shared/circuit/track';
import { SeededRng, smoothstep, lerp } from '../shared/math';
import type { grove } from './circuit-grove';
import type { relief } from './circuit-relief';
import type { Tree } from './haruna-coppice';
import { basin } from './haruna-shoulders';
import { transform } from './haruna-bank';

type Field = ReturnType<typeof relief>;
type Stands = ReturnType<typeof grove>;

function limit(s: number, side: number) {
  const radius = (side > 0 ? 76 : 124) + 21 * Math.sin(s * 0.014 + side) + 11 * Math.cos(s * 0.037);
  return lerp(radius, 29, smoothstep(1050, 1370, s));
}

// The elevation survey shows a broad, shallow floor. A wall of old
// 25–35 m conifers masked both sides and made it read as a cutting.
// Lower, continuous crowns follow the shoulders of the basin.
export function summitWood(stands: Stands, field: Field) {
  const rng = new SeededRng(54183);
  const distant: Stands['beech'] = [];
  const conifers: Stands['fir'] = [];
  for (const row of Object.values(stands)) {
    const kept = row.filter(({ center: [x, y, z], size: [w, h], yaw }) => {
      const d = field.closest(x, z).d;
      if (d < 21) return false;
      const { along: s, cross: r } = basin(x, z);
      if (h < 7) return true;
      if (!Number.isFinite(field.ground(x, z))) return false;
      if (s > 1530 || Math.abs(r) > 808) {
        if (row !== stands.fir && row !== stands.spruce) return true;
        const band = Math.sin(x * 0.043 + z * 0.029) + Math.cos(z * 0.031 - x * 0.064);
        // Darker cedar pockets remain on the wooded slopes. The old
        // isolated needles stuck up through the rest of the canopy.
        const cedar = band > -0.12 && rng.next() > 0.27;
        const high = Math.min(cedar ? 23 : 17, h * 0.68 + band * 1.43);
        const width = Math.min(23, w * (cedar ? 0.83 : 1.09));
        const shade = cedar
          ? band > 0.8
            ? 0x697e64
            : 0x58725a
          : band > -0.78
            ? 0x737e43
            : 0x808959;
        (cedar ? conifers : distant).push({
          center: [x, y, z],
          size: [width, high, width],
          yaw,
          color: shade,
        });
        return false;
      }
      const edge = limit(s, Math.sign(r));
      const room = Math.abs(r) - edge;
      if (room < 19 && s < 1350 && s > -284) return false;
      const band = Math.sin(x * 0.043 + z * 0.042) + Math.cos(z * 0.065 - x * 0.057);
      const crown = smoothstep(-5, 82, room) * 0.25 + 0.72;
      const shade =
        band > 1.61 ? 0xb47532 : band > 0.81 ? 0x99823f : band < -0.61 ? 0x677d4a : 0x8b904a;
      const wide = Math.min(23, w * 0.83 + 2.1) * crown;
      const high = Math.min(15, h * 0.39 + 3.9 + band * 1.18) * crown;
      distant.push({
        center: [x, y, z],
        size: [wide, high, wide * rng.range(0.79, 1.09)],
        yaw,
        color: shade,
      });
      return false;
    });
    row.length = 0;
    for (const tree of kept) row.push(tree);
  }
  for (const tree of distant) stands.beech.push(tree);
  for (const tree of conifers) stands.fir.push(tree);
  ridgeCrown(stands, field, rng);
}

// Irregular drifts of straw and round-headed thickets. Plant against
// the actual road triangle in the dense part of the plateau.
export function apron(track: Track, field: Field, stands: Stands) {
  const result: Tree[] = [];
  const rng = new SeededRng(104026);
  for (let i = 0; i < 445; i++) {
    for (const side of [-1, 1]) {
      const at = transform(track, i, side);
      const edge = limit(i * 3, side);
      for (let r = 5.65; r < edge * 0.67; r += rng.range(3.4, 6.4)) {
        const [x, , z] = at(r, 0, rng.range(0, 3));
        const band = Math.cos(0.27 * x - 0.12 * z) + Math.sin(0.16 * x + 0.084 * z);
        if (rng.next() > 0.48 + 0.21 * band || field.closest(x, z).d < 5.41) continue;
        const y = field.ground(x, z);
        const width = rng.range(3.23, 6.9);
        const dx = (field.ground(x + 1, z) - field.ground(x - 1, z)) * 0.5;
        const dz = (field.ground(x, z + 1) - field.ground(x, z - 1)) * 0.5;
        if (!Number.isFinite(y + dx + dz)) continue;
        const color = band > 0.72 ? 0xc0a154 : band > -0.51 ? 0xa08c43 : 0x747039;
        stands.bracken.push({
          center: [x, y - 0.118, z],
          size: [width, rng.range(0.64, 1.52), width],
          yaw: rng.range(0, 6.28),
          color,
          grade: [dx, dz],
        });
      }
      for (let k = 0; k < 4; k++) {
        const r = edge - 23 + 11 * k + rng.range(-9.7, 11);
        if (r < 18) continue;
        const [x, , z] = at(r, 0, rng.range(0, 3));
        const density = Math.sin(x * 0.053 + z * 0.05) + Math.cos(x * 0.068 - z * 0.059);
        if (rng.next() > 0.37 + 0.23 * density + k * 0.045 || field.closest(x, z).d < 14) continue;
        const y = field.ground(x, z);
        if (!Number.isFinite(y)) continue;
        const sapling = k === 0 || rng.next() < 0.24;
        const wide = rng.range(0.58, 1.1);
        result.push({
          x,
          y,
          z,
          form: sapling ? 10 + Math.floor(rng.next() * 4) : Math.floor(rng.next() * 6),
          tall: rng.range(0.47, 0.87) * (1 + 0.07 * density),
          wide,
          deep: wide * rng.range(0.78, 0.98),
          yaw: rng.range(0, 6.28),
          warm: density * 0.57,
          gold: smoothstep(0.6, 2, density) * 0.74,
          light: rng.range(0.86, 1.18),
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
      const band = Math.cos(x * 0.037 - z * 0.084) + Math.sin(x * 0.054 + z * 0.041);
      const color = band > 1.21 ? 0x977d46 : band < -0.47 ? 0x617957 : 0x747d4a;
      const w = rng.range(18.8, 29),
        h = rng.range(11, 18) + band * 1.45;
      stands.beech.push({
        center: [x, y - 0.34 * h, z],
        size: [w, h, w],
        yaw: rng.range(0, 6.28),
        color,
      });
    }
  }
}
