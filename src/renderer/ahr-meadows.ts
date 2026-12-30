import { Color } from 'three';
import { smoothstep } from '../shared/math';
import type { Survey } from './eifel-grid';
import type { Field } from './ahr-paths';
import type { Plot } from './eifel-inlay';

// Estimated field boundaries beside the straight. DOP20 supplies the
// arrangement, not cadastral edges or the crop in a given racing season.
// Contiguous parcels share a drift in colour along the direction of work.
const parcels: readonly [number, readonly Plot[]][] = [
  [
    0x979e61,
    [
      [1493, -1336],
      [1616, -1381],
      [1644, -1335],
      [1561, -1289],
    ],
  ],
  [
    0xb5a772,
    [
      [1504, -1318],
      [1625, -1363],
      [1644, -1335],
      [1561, -1289],
    ],
  ],
  [
    0x6a8745,
    [
      [1441, -1495],
      [1574, -1444],
      [1617, -1457],
      [1610, -1385],
      [1476, -1338],
      [1422, -1408],
    ],
  ],
  [
    0x939160,
    [
      [1622, -1378],
      [1692, -1401],
      [1697, -1366],
      [1644, -1338],
    ],
  ],
  [
    0x898f57,
    [
      [1420, -1408],
      [1477, -1338],
      [1440, -1318],
      [1399, -1386],
    ],
  ],
  [
    0x729056,
    [
      [1388, -1486],
      [1427, -1405],
      [1388, -1379],
      [1363, -1392],
      [1344, -1455],
    ],
  ],
  [
    0xb1aa79,
    [
      [1392, -1386],
      [1356, -1459],
      [1248, -1413],
      [1298, -1350],
    ],
  ],
  [
    0x97a45e,
    [
      [1441, -1321],
      [1467, -1339],
      [1498, -1307],
      [1391, -1286],
    ],
  ],
  [
    0x788641,
    [
      [1312, -1351],
      [1396, -1379],
      [1434, -1323],
      [1376, -1287],
    ],
  ],
  [
    0xa79a6c,
    [
      [1823, -1451],
      [1794, -1503],
      [2032, -1601],
      [2043, -1567],
    ],
  ],
  [
    0x749149,
    [
      [1783, -1526],
      [1790, -1509],
      [2017, -1601],
      [1925, -1601],
    ],
  ],
  [
    0x819345,
    [
      [1558, -1126],
      [1583, -1194],
      [1425, -1126],
    ],
  ],
  [
    0xb3a472,
    [
      [1555, -1099],
      [1581, -1112],
      [1537, -1018],
      [1500, -1018],
    ],
  ],
  [
    0x61904c,
    [
      [1449, -1110],
      [1529, -1120],
      [1493, -1017],
      [1400, -1018],
    ],
  ],
  [
    0xb3a472,
    [
      [1375, -1073],
      [1432, -1104],
      [1403, -1017],
      [1320, -1017],
    ],
  ],
];
function contains(poly: readonly Plot[], x: number, z: number) {
  let inside = false;
  for (let j = 0, k = poly.length - 1; j < poly.length; k = j++) {
    const [u, v] = poly[j]!,
      [s, t] = poly[k]!;
    if (v > z !== t > z && x < u + ((z - v) * (s - u)) / (t - v)) inside = !inside;
  }
  return inside;
}

export function fields(field: Field, survey: Survey) {
  const p = field.geometry.getAttribute('position');
  const color = field.geometry.getAttribute('color');
  const tint = new Color(),
    turf = new Color();
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i),
      z = p.getZ(i);
    if (x < 1210 || x > 2050 || z < -1612 || z > -990) continue;
    const q = survey.sample(x, z);
    if (!q || q.cover > 0.13) continue;
    const weight =
      smoothstep(11, 28, field.closest(x, z).d) *
      (1 - smoothstep(0.026, 0.13, q.cover)) *
      (1 - 0.69 * q.wet);
    if (!weight) continue;
    for (let j = parcels.length - 1; j >= 0; j--) {
      const [tone, poly] = parcels[j]!;
      if (!contains(poly, x, z)) continue;
      const [u, v] = poly[0]!,
        [s, t] = poly[1]!;
      const across = ((x - u) * (t - v) - (z - v) * (s - u)) / Math.hypot(t - v, s - u);
      const light = 1 + 0.064 * Math.cos(across * 0.235) + 0.055 * Math.sin(across * 0.144 + j);
      turf
        .fromBufferAttribute(color, i)
        .lerp(tint.setHex(tone).multiplyScalar(light), weight * 0.83);
      color.setXYZ(i, turf.r, turf.g, turf.b);
      break;
    }
  }
}
