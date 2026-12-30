// HKTK25 5607 (1960), simplified clearing, wood island, paddock,
// thalwegs and tracks. Hand readings transformed into scaled track metres.
// ©GeoBasis-DE / LVermGeoRP 2026, dl-de/by-2-0, www.lvermgeo.rlp.de [Daten bearbeitet]
import type { Plot } from './eifel-inlay';

export const farmland: readonly Plot[] = [
  [-2804, 1072],
  [-2424, 960],
  [-2083, 805],
  [-1921, 799],
  [-1833, 877],
  [-1725, 1010],
  [-1731, 1158],
  [-1576, 1286],
  [-1290, 1220],
  [-1156, 1126],
  [-861, 1226],
  [-757, 1354],
  [-555, 1332],
  [-447, 1418],
  [-541, 1586],
  [-661, 1729],
  [-825, 1751],
  [-1056, 1921],
  [-1088, 2065],
  [-1244, 2382],
  [-1550, 2570],
  [-2804, 2604],
];
export const bocksberg: readonly Plot[] = [
  [-1843, 1883],
  [-1823, 1793],
  [-1767, 1759],
  [-1679, 1769],
  [-1629, 1811],
  [-1647, 1853],
  [-1755, 1947],
  [-1827, 1925],
];
export const ridge: readonly Plot[] = [
  [-931, 593],
  [-779, 511],
  [-643, 507],
  [-367, 154],
  [-48, -333],
  [48, -353],
  [198, -154],
  [292, -88],
  [134, 126],
  [42, 172],
  [-170, 457],
  [-333, 629],
  [-597, 737],
  [-763, 655],
  [-851, 691],
];
export const ash: readonly Plot[] = [
  [-601, 1502],
  [-741, 1588],
  [-833, 1657],
  [-933, 1691],
  [-1000, 1685],
  [-1098, 1741],
  [-1258, 1753],
  [-1368, 1749],
  [-1420, 1741],
  [-1510, 1771],
  [-1560, 1803],
  [-1657, 1833],
  [-1693, 1889],
  [-1737, 1963],
  [-1775, 1973],
];
export const western: readonly Plot[] = [
  [-1745, 1951],
  [-1795, 1959],
  [-1841, 1911],
  [-1879, 1865],
  [-1955, 1857],
  [-1999, 1799],
  [-2115, 1751],
];
export const foot: readonly Plot[] = [
  [-851, 1625],
  [-988, 1651],
  [-1142, 1693],
  [-1378, 1699],
  [-1534, 1731],
  [-1655, 1763],
  [-1783, 1703],
  [-1901, 1667],
  [-2021, 1653],
];
export const edge: readonly Plot[] = [
  [-1088, 2023],
  [-1128, 1903],
  [-1216, 1893],
  [-1318, 1877],
  [-1392, 1933],
  [-1494, 1985],
  [-1586, 2023],
  [-1737, 2091],
  [-1881, 2039],
];
export const descent: readonly Plot[] = [
  [-1382, 1150],
  [-1224, 1026],
  [-1016, 917],
  [-931, 919],
  [-625, 1002],
  [-369, 1092],
];

export function inside(x: number, z: number, path: readonly Plot[]) {
  let hit = false;
  let [u, v] = path[path.length - 1]!;
  for (const [a, b] of path) {
    if (b > z !== v > z && x < a + ((z - b) * (u - a)) / (v - b)) hit = !hit;
    u = a;
    v = b;
  }
  return hit;
}

export function distance(x: number, z: number, path: readonly Plot[]) {
  let best = Infinity;
  for (let i = 1; i < path.length; i++) {
    const [a, b] = path[i - 1]!,
      [c, d] = path[i]!;
    const u = c - a,
      v = d - b;
    const t = Math.max(0, Math.min(1, ((x - a) * u + (z - b) * v) / (u * u + v * v)));
    best = Math.min(best, (x - a - u * t) ** 2 + (z - b - v * t) ** 2);
  }
  return Math.sqrt(best);
}

// The northern lanes and small branch by the hay loft are interpreted,
// not surveyed centre lines. Stop each one short of the racing corridor.
export const spur: readonly Plot[] = [
  [-1995, 1659],
  [-1984, 1711],
  [-1951, 1753],
  [-1955, 1797],
  [-1930, 1829],
  [-1894, 1841],
  [-1877, 1841],
];
export const loft: Plot = [-1970, 1807];
