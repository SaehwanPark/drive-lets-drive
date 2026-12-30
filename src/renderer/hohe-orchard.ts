import { SeededRng } from '../shared/math';
import { anchor, type Load } from './south-village';
import { farmsteads } from './south-farm';
import type { Field } from './hohe-fence';
import type { grove } from './circuit-grove';
import type { Plot } from './eifel-inlay';

// Western continuation of the two village lanes on HKTK25 5607 (1960).
// Group, orientation and spacing inferred from small map symbols and SU13.
// ©GeoBasis-DE / LVermGeoRP 2026, dl-de/by-2-0, www.lvermgeo.rlp.de [Daten bearbeitet]
export const yards = [
  ['Farm', -2266, 1780, 1.83, 1.11, 0xffefd4],
  ['Barn', -2291, 1751, 2.07, 0.89, 0xbeb893],
  ['Farm', -2332, 1762, 3.42, 0.98, 0xebe9e3],
  ['Farm', -2386, 1762, 1.42, 0.82, 0xe3e2db],
  ['Barn', -2436, 1739, 1.32, 1.03, 0xf9dfce],
  ['Farm', -2458, 1752, 1.21, 1.08, 0xe7c5a1],
  ['Farm', -2491, 1730, 2.92, 0.91, 0xf8f6e5],
  ['Farm', -2524, 1788, 1.26, 1.03, 0xd6d6c6],
  ['Farm', -2270, 1656, 1.89, 0.94, 0xfce1bf],
  ['Farm', -2302, 1668, 1.18, 1.12, 0xe1ded4],
  ['Barn', -2326, 1665, 1.72, 0.96, 0xcbc9b7],
  ['Farm', -2355, 1704, 2.41, 1.03, 0xf7e4c8],
  ['Farm', -2396, 1672, 0.72, 0.87, 0xddc1a6],
  ['Barn', -2455, 1696, 1.35, 0.84, 0xd6cebf],
  ['Farm', -2507, 1640, 1.67, 1.07, 0xfff4e9],
] as const;

// Outlying roofs and orchard roots cross the 8 m / 32 m fan joins.
// Use the actual triangles here too, not a second interpolation of the DGM.
export function villageGround(field: Field) {
  const p = field.geometry.getAttribute('position');
  const idx = field.geometry.index!;
  const faces: number[] = [];
  for (let i = 0; i < idx.count; i += 3) {
    const a = idx.getX(i);
    if (p.getX(a) < -1990 && p.getX(a) > -2640 && p.getZ(a) > 1490 && p.getZ(a) < 2030)
      faces.push(i);
  }
  return (x: number, z: number) => {
    for (const i of faces) {
      const a = idx.getX(i);
      const u = x - p.getX(a),
        v = z - p.getZ(a);
      if (Math.abs(u) > 32 || Math.abs(v) > 32) continue;
      const b = idx.getX(i + 1),
        c = idx.getX(i + 2);
      const bx = p.getX(b) - p.getX(a),
        bz = p.getZ(b) - p.getZ(a);
      const cx = p.getX(c) - p.getX(a),
        cz = p.getZ(c) - p.getZ(a);
      const det = bx * cz - cx * bz;
      const m = (u * cz - cx * v) / det,
        n = (bx * v - u * bz) / det;
      if (m >= 0 && n >= 0 && m + n <= 1)
        return p.getY(a) * (1 - m - n) + p.getY(b) * m + p.getY(c) * n;
    }
    return NaN;
  };
}

// Irregular garden boundaries below the long field strips. Break the rows
// at the lane entrances, keeping gaps in the skyline between gables.
const borders: readonly (readonly Plot[])[] = [
  [
    [-2230, 1794],
    [-2272, 1819],
    [-2316, 1805],
    [-2358, 1792],
    [-2423, 1806],
  ],
  [
    [-2461, 1859],
    [-2465, 1804],
    [-2502, 1764],
    [-2546, 1753],
  ],
  [
    [-2445, 1694],
    [-2394, 1719],
    [-2340, 1727],
    [-2302, 1717],
    [-2246, 1708],
  ],
  [
    [-2344, 1641],
    [-2423, 1640],
    [-2497, 1613],
  ],
  [
    [-2103, 1835],
    [-2173, 1844],
    [-2232, 1835],
    [-2282, 1865],
  ],
  [
    [-2094, 1868],
    [-2216, 1880],
    [-2223, 1917],
  ],
];

export function footing(land: ReturnType<typeof villageGround>, plot: (typeof yards)[number]) {
  const [name, x, z, yaw, k] = plot;
  const at = anchor([x, 0, z], yaw, k);
  const w = name === 'Farm' ? 4.4 : 5.65,
    l = name === 'Farm' ? 5.7 : 7.65;
  let sill = land(x, z) - 0.1;
  for (const u of [-w, w])
    for (const v of [-l, l]) {
      const [a, , b] = at(u, 0, v);
      sill = Math.max(sill, land(a, b) - 0.76 * k);
    }
  return Number.isFinite(sill) ? anchor([x, sill, z], yaw, k) : undefined;
}

export function outskirts(
  field: Field,
  stands: ReturnType<typeof grove>,
  props: Load,
  glass: Load,
) {
  const land = villageGround(field);
  for (const plot of yards) {
    const [name, , , , , tint] = plot;
    const frame = footing(land, plot);
    if (!frame) continue;
    props.add(name, frame, tint);
    if (name === 'Farm') glass.add('Parlour', frame);
  }
  const rng = new SeededRng(5607);
  for (const [group, row] of borders.entries()) {
    for (let i = 1; i < row.length; i++) {
      const [ax, az] = row[i - 1]!,
        [bx, bz] = row[i]!;
      const len = Math.hypot(bx - ax, bz - az);
      for (let t = 0; t < len; t += rng.range(4.1, 9.2)) {
        if (rng.next() < 0.19) continue;
        const x = ax + ((bx - ax) * t) / len + rng.range(-3, 3);
        const z = az + ((bz - az) * t) / len + rng.range(-3.1, 3.1);
        if (
          yards.some(([, a, b]) => Math.hypot(a - x, b - z) < 14) ||
          farmsteads.some(([, a, , b]) => Math.hypot(a - x, b - z) < 14) ||
          field.closest(x, z).d < 26
        )
          continue;
        const y = land(x, z);
        if (!Number.isFinite(y)) continue;
        const shrub = group === 5 || rng.next() < 0.28;
        const h = shrub ? rng.range(2.6, 5.6) : rng.range(7.7, 13.7);
        const w = h * rng.range(0.76, 1.09);
        stands[shrub ? 'hazel' : rng.next() < 0.74 ? 'beech' : 'birch'].push({
          center: [x, y - 0.31, z],
          size: [w, h, w],
          color: shrub ? 0x798548 : rng.next() < 0.37 ? 0x98a355 : 0x638053,
          yaw: rng.range(0, 6.28),
        });
      }
    }
  }
}
