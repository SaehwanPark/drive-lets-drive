import type { Face } from './portico';
import { stationPlan } from './station-plan';
import type { MeshBatch } from './mesh-batch';
import type { LandmarkDef } from '../shared/city-pack';

const bronze = 0x705035;
const backing = 0x393432;

// Full-height stone piers and grouped vertical glazing continue round
// both ends. A driver turning north should see the end wall lose the
// large columns, but retain the same spacing and floor divisions.
function curtain(f: Face, start: number, end: number, bays: number) {
  const { base, stone, edge, recess, art, box } = f;
  const { underside } = stationPlan;
  const pitch = (end - start) / bays;
  const h = underside - base;
  const center = base + h / 2;
  for (let i = 0; i < bays; i++) {
    const x = start + pitch * (i + 0.5);
    const window = pitch * 0.636;
    const pier = pitch - window;
    box(recess, pitch, h, 1.1, x, center, -1.264);
    box(0x403930, window + 0.078, h - 2.22, 0.35, x, center, -0.661);
    art('lattice', 0xb1b3b4, window, h - 2.38, x, center, -0.468);
    for (const k of [-1, 1]) {
      const axis = x + k * (window / 2 + pier * 0.25);
      box(stone, pier / 2, h, 1.16, axis, center, -0.586);
      box(edge, 0.121, h, 0.183, x + k * (window / 2 + 0.086), center, -0.021);
      box(stone, window, 1.162, 1.21, x, center + k * (h / 2 - 0.584), -0.597);
      box(
        k === -1 ? edge : recess,
        window + 0.234,
        0.19,
        0.51,
        x,
        center + k * (h / 2 - 1.18),
        -0.167,
      );
    }
    for (let j = -2; j <= 2; j++)
      box(0xb6ac99, 0.096, h - 2.282, 0.362, x + (j * window) / 6, center, -0.309);
    for (const k of [-1, 1]) box(bronze, window, 0.133, 0.196, x, center + k * 4.666, -0.418);
  }
}

function portico(f: Face) {
  const { base, stone, edge, recess, art, box, glow } = f;
  const { pitch, portal, axis, underside, glass } = stationPlan;
  const h = underside - base,
    y = base + h / 2;
  for (let i = 0; i < 5; i++) {
    const x = axis(i + 0.5);
    box(backing, pitch, h, 0.454, x, y, -glass - 0.294);
    art('glass', 0x9da5a6, pitch - 0.163, h - 0.57, x, y, -glass);
    for (let j = -2; j <= 2; j++)
      box(0x645743, 0.086, h - 0.38, 0.245, x + (j * pitch) / 6, y, -glass + 0.074);
    box(0x3c342b, pitch, 0.238, 0.401, x, base + 1.926, -glass + 0.157);
    box(0xffd395, pitch - 0.27, 0.073, 0.143, x, base + 1.797, -glass + 0.232, glow);
  }
  const opening = pitch * 2.5 + 1.62;
  for (const k of [-1, 1]) {
    const width = portal - opening;
    const x = k * (portal - width / 2);
    box(stone, width, h, 4.374, x, y, -2.047);
    box(recess, 0.368, h, 0.317, x - k * (width / 2 - 0.18), y, 0.09);
    box(edge, 0.328, h, 0.491, x + k * (width / 2 - 0.172), y, 0.136);
    for (let j = 0; j < 6; j++) {
      const at = base + ((j + 0.5) * h) / 6;
      art('ashlar', lightStone(j), width - 0.81, h / 6 - 0.021, x, at, 0.157);
    }
    box(0xb4996e, 1.732, 2.412, 0.338, x, 5.889, 0.249);
    art('emblem', 0xebe0d0, 1.643, 1.65, x, 5.932, 0.438);
  }
  // Deep soffit, a narrow raised name and a field of dentils casting
  // alternating shadows below the high, square-headed centre.
  const w = 2 * portal;
  box(recess, w, 0.363, 5.102, 0, underside + 0.157, -1.924);
  box(stone, w, 1.862, 1.355, 0, underside + 1.221, -0.113);
  box(0x283839, 18.813, 1.272, 0.118, 0, underside + 1.191, 0.664);
  art('station', 0xd6cdb9, 18.675, 1.178, 0, underside + 1.195, 0.744);
  for (let i = -35; i <= 35; i++)
    box(i % 3 === 0 ? stone : edge, 0.372, 0.428, 0.853, i * 0.657, underside + 2.322, 0.164);
  for (const [height, width, depth, ink] of [
    [27.122, 0.268, 2.15, recess],
    [27.396, 0.337, 2.422, edge],
    [28.647, 2.166, 1.342, stone],
    [29.817, 0.207, 1.751, recess],
    [30.078, 0.379, 1.894, edge],
    [31.831, 0.331, 1.264, edge],
  ] as const)
    box(ink, w + depth * 0.75, width, depth, 0, height, -0.1);
  for (let i = -3; i <= 3; i++) art('ashlar', stone, w / 7, 1.431, (i * w) / 7, 30.96, 0.396);
}

function lightStone(n: number) {
  return n % 3 === 0 ? 0xe7dfd4 : n % 3 === 1 ? 0xf6eee4 : 0xe8e3da;
}

export function stationFront(f: Face) {
  const { span, base, stone, edge, recess, box, art } = f;
  const { portal, underside } = stationPlan;
  const main = span > 30;
  const count = main ? 18 : 10;
  const pitch = (span * 2) / count;
  for (let j = 0; j < count; j++) {
    const x = pitch * (j + 0.5) - span;
    const door = Math.abs(x) < pitch * (main ? 2 : 1);
    art(door ? 'entry' : 'ashlar', door ? 0xffffff : stone, pitch, base, x, base / 2, 0);
  }
  for (const [y, h, d, ink] of [
    [base - 0.418, 0.128, 0.226, recess],
    [base - 0.137, 0.318, 0.426, edge],
    [underside + 0.128, 0.341, 1.033, stone],
    [underside + 0.392, 0.169, 1.058, recess],
    [underside + 1.152, 1.354, 0.711, stone],
    [underside + 1.893, 0.191, 1.037, recess],
    [underside + 2.121, 0.251, 1.316, edge],
  ] as const)
    box(ink, span * 2 + 0.188, h, d, 0, y, -0.213);
  if (main) {
    curtain(f, -span, -portal, 5);
    curtain(f, portal, span, 5);
    portico(f);
  } else curtain(f, -span, span, 9);
}

export function stationRoof(lm: LandmarkDef, wall: MeshBatch) {
  const { halfWidthX: w, halfLengthZ: d, heightM: h } = lm;
  const { portal, wingTop, underside } = stationPlan;
  wall.box(0x3d382d, [2 * w - 0.33, 0.39, 2 * d - 0.33], [0, stationPlan.foot - 0.198, 0]);
  wall.box(backing, [2 * w - 8.664, underside - 2.7, 2 * d - 8.664], [0, (underside + 2.7) / 2, 0]);
  wall.box(
    0xcfc6b2,
    [2 * w - 0.084, wingTop - underside, 2 * d - 0.084],
    [0, (wingTop + underside) / 2, 0],
  );
  wall.box(0x555656, [2 * w - 1.474, 0.173, 2 * d - 1.474], [0, wingTop, 0]);
  wall.box(0xc7beac, [2 * w - 0.281, h - wingTop, 2 * portal], [0, (h + wingTop) / 2, 0]);
  wall.box(0x63625c, [2 * w - 1.124, 0.155, 2 * portal - 1.103], [0, h, 0]);
}
